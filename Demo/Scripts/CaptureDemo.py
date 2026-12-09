import argparse, pathlib, subprocess, time, ctypes, ctypes.wintypes as w, json
from PIL import Image
p=argparse.ArgumentParser(description="Capture a CelLit demonstration frame using the persistent project setting.")
p.add_argument("--editor",type=pathlib.Path,required=True)
p.add_argument("--project",type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[1]/"CelLitDemo.uproject")
p.add_argument("--output",type=pathlib.Path,required=True)
p.add_argument("--map",choices=["Gallery","LightLab","OpticsLab"],default="Gallery")
p.add_argument("--tag",required=True)
p.add_argument("--mode",type=int,choices=range(8),default=0)
p.add_argument("--no-optics",action="store_true")
p.add_argument("--no-gi",action="store_true")
a=p.parse_args()
project=a.project.resolve()
exe=a.editor.resolve()
out=a.output.resolve()
out.mkdir(parents=True,exist_ok=True)
assert a.tag and all(c.isalnum() or c in "-_" for c in a.tag)
assert not any(c.isspace() for c in str(out)), "Choose a capture output folder without spaces"
png=out/(a.tag+".png")
log=out/(a.tag+".log")
assert not png.exists() and not log.exists()
cmd=f"r.CelLit.Mode {a.mode},r.CelLit.Optics {int(not a.no_optics)},r.CelLit.MeshGI {int(not a.no_gi)},t.MaxFPS 60,DisableAllScreenMessages,Shot filename={png.as_posix()} -nosuffix"
proc=subprocess.Popen([str(exe),str(project),"/Game/CelLitDemo/Maps/L_"+a.map,"-game","-d3d12","-sm6","-unattended","-nosplash","-NoSound","-NoLiveCoding","-NoSourceControl","-windowed","-ResX=1280","-ResY=720","-NoVSync",f"-abslog={log}",f"-ExecCmds={cmd}"],cwd=project.parent)
u=ctypes.windll.user32
@ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
def close(hwnd,lparam):
    owner=w.DWORD()
    u.GetWindowThreadProcessId(hwnd,ctypes.byref(owner))
    if owner.value==proc.pid and u.IsWindowVisible(hwnd):
        u.PostMessageW(hwnd,0x10,0,0)
    return True
bad=["Fatal error:","Assertion failed:","=== Critical error: ===","CelLit: GPU readback FAIL"]
try:
    end=time.monotonic()+180
    while time.monotonic()<end:
        t=log.read_text(encoding="utf-8",errors="replace") if log.exists() else ""
        if proc.poll() is not None or any(x in t for x in bad):
            raise RuntimeError("Game failed before capture: "+t[-1800:])
        if "CelLit: game viewport frame executed" in t and "Engine is initialized. Leaving FEngineLoop::Init()" in t and png.exists() and png.stat().st_size>2000:
            try:
                im=Image.open(png).convert("RGB");im.load()
                assert im.size==(1280,720)
                assert max(v[1]-v[0] for v in im.getextrema())>40
            except (OSError,AssertionError):
                time.sleep(.4);continue
            time.sleep(2)
            break
        time.sleep(.5)
    else:
        raise RuntimeError("Capture timeout")
finally:
    if proc.poll() is None:
        u.EnumWindows(close,0)
        try:proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.terminate();proc.wait(timeout=10)
t=log.read_text(encoding="utf-8",errors="replace")
assert proc.returncode==0 and "LogExit: Exiting." in t
assert not any(x in t for x in bad)
print(json.dumps({"map":a.map,"mode":a.mode,"resolution":[1280,720],"tag":a.tag,"clean_exit":True,"markers":[x.split("CelLit:",1)[1].strip() for x in t.splitlines() if "CelLit:" in x]}),flush=True)