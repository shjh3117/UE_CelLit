from pathlib import Path
import subprocess,time,ctypes,ctypes.wintypes as w,re,json
import argparse
parser=argparse.ArgumentParser(description="Exercise demo keys on its own game window, not the user's desktop.")
parser.add_argument("--editor",type=Path,required=True)
parser.add_argument("--project",type=Path,default=Path(__file__).resolve().parents[1]/"CelLitDemo.uproject")
parser.add_argument("--output",type=Path,required=True)
args=parser.parse_args()
project=args.project.resolve()
exe=args.editor.resolve()
out=args.output.resolve()
out.mkdir(parents=True,exist_ok=True)
log=out/("demo-keys-"+time.strftime("%Y%m%d-%H%M%S")+".log")
assert not log.exists()
proc=subprocess.Popen([str(exe),str(project),"/Game/CelLitDemo/Maps/L_Gallery","-game","-d3d12","-sm6","-unattended","-nosplash","-NoSound","-NoLiveCoding","-NoSourceControl","-windowed","-ResX=960","-ResY=540",f"-abslog={log}","-ExecCmds=t.MaxFPS 60"],cwd=project.parent)
u=ctypes.windll.user32
windows=[]
@ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
def find(hwnd,param):
    owner=w.DWORD()
    u.GetWindowThreadProcessId(hwnd,ctypes.byref(owner))
    if owner.value==proc.pid and u.IsWindowVisible(hwnd) and u.GetWindowTextLengthW(hwnd)>0:
        windows.append(hwnd)
    return True
def read():
    return log.read_text(encoding="utf-8",errors="replace") if log.exists() else ""
bad=["Assertion failed:","Fatal error:","=== Critical error: ==="]
def wait(predicate,desc,seconds=35):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        t=read()
        if proc.poll() is not None or any(x in t for x in bad):
            raise RuntimeError("Engine failed: "+desc)
        if predicate(t):return t
        time.sleep(.25)
    raise RuntimeError("Timeout: "+desc+"\n"+read()[-1200:])
def key(k):
    scan=u.MapVirtualKeyW(k,0)
    # Target only the owned game's window; do not inject global keyboard events.
    u.PostMessageW(hwnd,0x100,k,1|(scan<<16))
    time.sleep(.13)
    u.PostMessageW(hwnd,0x101,k,1|(scan<<16)|(1<<30)|(1<<31))
def check(k,pattern,desc):
    before=len(read())
    key(ord(k))
    t=wait(lambda t: re.search(pattern,t[before:],re.I) is not None,desc,12)
    print("PASS "+desc,flush=True)
try:
    wait(lambda t:"CelLit: game viewport frame executed" in t,"Initial game frame",120)
    deadline=time.monotonic()+15
    while not windows and time.monotonic()<deadline:
        u.EnumWindows(find,0);time.sleep(.3)
    assert windows,"No game window"
    hwnd=windows[0]
    time.sleep(2)
    check("5",r"r\.CelLit\.Mode\s*=\s*[\x22']?4","5 -> ray visibility")
    check("1",r"r\.CelLit\.Mode\s*=\s*[\x22']?0","1 -> final")
    check("G",r"r\.CelLit\.MeshGI.*0","G -> GI off")
    check("G",r"r\.CelLit\.MeshGI.*1","G -> GI on")
    check("O",r"r\.CelLit\.Optics.*0","O -> optics off")
    check("O",r"r\.CelLit\.Optics.*1","O -> optics on")
    check("K",r"Bringing World /Game/CelLitDemo/Maps/L_LightLab","K -> light lab")
    check("L",r"Bringing World /Game/CelLitDemo/Maps/L_OpticsLab","L -> optics lab")
    check("J",r"Bringing World /Game/CelLitDemo/Maps/L_Gallery","J -> gallery")
    print("ALL_KEYS_PASS",flush=True)
finally:
    if proc.poll() is None:
        windows.clear();u.EnumWindows(find,0)
        for hwnd in windows:u.PostMessageW(hwnd,0x10,0,0)
        try:proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.terminate();proc.wait(timeout=10)
assert proc.returncode==0 and "LogExit: Exiting." in read()
assert not any(x in read() for x in bad)
print("CLEAN_EXIT_PASS",flush=True)