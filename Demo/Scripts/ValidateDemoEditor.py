"""Validate the demo in a disposable editor session. Never save test edits."""
import unreal,time,traceback
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ue=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
probe=unreal.CelLitEditorValidationLibrary
start=time.monotonic()
stage=0
busy=False
handle=None
glass=None
original=None
tag="demo-"+time.strftime("%Y%m%d-%H%M%S")
def log(v):unreal.log("CELLIT_DEMO_EDITOR "+v)
def require(v,label):
    if not v:raise RuntimeError(label)
    log(label+" PASS")
def cam(loc,rot):
    require(probe.set_lit_perspective_view(),"LIT_VIEW")
    ue.set_level_viewport_camera_info(unreal.Vector(*loc),unreal.Rotator(*rot))
    actors.set_selected_level_actors([])
    level.editor_invalidate_viewports()
def capture(name):
    require(probe.capture_level_viewport(tag+"-"+name),"CAPTURE_"+name)
def stop():
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.EditorPythonScripting.set_keep_python_script_alive(False)
def comp():
    return glass.get_component_by_class(unreal.CelLitOpticalMaterialComponent)
def tick(dt):
    global stage,start,busy,glass,original
    elapsed=time.monotonic()-start
    if busy or elapsed<1.4:return
    busy=True
    try:
        if stage==0:
            settings=unreal.get_default_object(unreal.load_class(None,"/Script/CelLitTools.CelLitSettings"))
            require(settings.get_editor_property("bEnableCelLit"),"PERSISTENT_ENABLE")
            require(probe.has_project_settings_section(),"SETTINGS_UI")
            require("L_Gallery" in ue.get_editor_world().get_path_name(),"GALLERY_LOADED")
            cam((-1020,-65,460),(0,-7,3))
            by={a.get_actor_label():a for a in actors.get_all_level_actors()}
            glass=by["02 | Clear dielectric"]
            original=comp().get_editor_property("transmission")
            require(original>.9,"SAVED_OPTICAL_COMPONENT")
            log("CAPTURE_TAG="+tag)
        elif stage==1:
            capture("gallery")
            require(probe.pick_actor(glass),"GALLERY_PICK")
        elif stage==2:
            capture("selected")
            actors.set_selected_level_actors([])
            comp().set_editor_property("transmission",0.0)
            level.editor_invalidate_viewports()
        elif stage==3:
            require(abs(list(probe.read_optical_record(glass))[6])<.001,"LIVE_OPAQUE")
            capture("opaque")
            comp().set_editor_property("transmission",original)
            level.editor_invalidate_viewports()
        elif stage==4:
            require(abs(list(probe.read_optical_record(glass))[6]-original)<.001,"LIVE_GLASS_RESTORE")
            capture("glass")
            level.editor_request_begin_play()
        elif stage==5:
            if not level.is_in_play_in_editor():
                if elapsed>45:raise RuntimeError("PIE did not start")
                return
            require(ue.get_game_world() is not None,"PIE_WORLD")
        elif stage==6:
            require(probe.capture_pie_viewport(tag+"-pie"),"PIE_CAPTURE")
            level.editor_request_end_play()
        elif stage==7:
            if level.is_in_play_in_editor():
                if elapsed>45:raise RuntimeError("PIE did not stop")
                return
            cam((-1020,-65,460),(0,-7,3))
        elif stage==8:
            capture("after-pie")
            require(level.load_level("/Game/CelLitDemo/Maps/L_LightLab"),"LIGHT_LAB_LOAD")
        elif stage==9:
            cam((-990,0,415),(0,-7,0))
        elif stage==10:
            capture("light-lab")
            require(level.load_level("/Game/CelLitDemo/Maps/L_OpticsLab"),"OPTICS_LAB_LOAD")
        elif stage==11:
            cam((-1170,0,460),(0,-6,0))
        elif stage==12:
            capture("optics-lab")
            require(level.load_level("/Game/CelLitDemo/Maps/L_Gallery"),"GALLERY_RETURN")
        elif stage==13:
            cam((-1020,-65,460),(0,-7,3))
        elif stage==14:
            capture("gallery-return")
            log("ALL_DEMO_EDITOR_TESTS_PASS")
            stop()
            return
        stage+=1
        start=time.monotonic()
    except Exception:
        unreal.log_error("CELLIT_DEMO_EDITOR_FAIL stage="+str(stage)+" "+traceback.format_exc())
        stop()
    finally:busy=False
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
handle=unreal.register_slate_post_tick_callback(tick)