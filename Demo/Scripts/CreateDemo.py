"""Create original CelLit demo maps in a NEW content project.

Run via UnrealEditor-Cmd -run=pythonscript -script=... -NullRHI -unattended.
No existing assets are overwritten. Engine BasicShapes are referenced, not copied.
"""
import math
import struct
from pathlib import Path
import unreal

ROOT = "/Game/CelLitDemo"
if unreal.EditorAssetLibrary.does_directory_exist(ROOT):
    raise RuntimeError("Demo assets already exist. Generate only in a fresh project.")

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
materials = unreal.MaterialEditingLibrary
shapes = {name: unreal.load_asset(f"/Engine/BasicShapes/{name}.{name}")
          for name in ("Cube", "Sphere", "Cylinder", "Cone", "Plane")}
assert all(shapes.values())

# Colors are deliberately subdued linear values because the experimental demo has no tonemapper.
# Secondary uniform data matches the actual UE material on each mesh.
palette = {
    "Ivory": ((.71,.66,.56),0,.82,0,1.5,0,(0,0,0)),
    "Sand": ((.30,.22,.14),0,.92,0,1.5,0,(0,0,0)),
    "Ink": ((.075,.10,.14),0,.88,0,1.5,0,(0,0,0)),
    "Slate": ((.24,.32,.39),0,.76,0,1.5,0,(0,0,0)),
    "Floor": ((.38,.40,.42),0,.92,0,1.5,0,(0,0,0)),
    "Coral": ((.72,.24,.13),0,.74,0,1.5,0,(0,0,0)),
    "Teal": ((.07,.55,.48),0,.65,0,1.5,0,(0,0,0)),
    "Cobalt": ((.065,.14,.52),0,.72,0,1.5,0,(0,0,0)),
    "Gold": ((.52,.31,.10),.78,.18,0,1.5,0,(0,0,0)),
    "Chrome": ((.87,.89,.92),1,.015,0,1.5,0,(0,0,0)),
    "Satin": ((.87,.89,.92),1,.36,0,1.5,0,(0,0,0)),
    "MatteMetal": ((.87,.89,.92),1,.88,0,1.5,0,(0,0,0)),
    "ClearGlass": ((.96,.98,1),0,.015,.98,1.46,.055,(0,0,0)),
    "DenseGlass": ((.95,.98,1),0,.015,.98,1.82,.18,(0,0,0)),
    "Porcelain": ((.84,.81,.72),0,.45,0,1.5,0,(0,0,0)),
    "Glow": ((.25,.08,.025),0,.7,0,1.5,0,(.42,.15,.045)),
    "CoolGlow": ((.035,.19,.26),0,.65,0,1.5,0,(.035,.32,.43)),
}
MATS = {}
for name, record in palette.items():
    base,metal,rough,tr,ior,absorption,emission=record
    m=asset_tools.create_asset("M_"+name, ROOT+"/Materials", unreal.Material, unreal.MaterialFactoryNew())
    if not m:
        raise RuntimeError("Material creation failed: "+name)
    def vector(value, prop, y):
        node=materials.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -450, y)
        node.set_editor_property("constant",unreal.LinearColor(*value,1))
        assert materials.connect_material_property(node,"",prop)
    def scalar(value,prop,y):
        node=materials.create_material_expression(m,unreal.MaterialExpressionConstant,-450,y)
        node.set_editor_property("r",value)
        assert materials.connect_material_property(node,"",prop)
    vector(base,unreal.MaterialProperty.MP_BASE_COLOR,0)
    scalar(metal,unreal.MaterialProperty.MP_METALLIC,180)
    scalar(rough,unreal.MaterialProperty.MP_ROUGHNESS,310)
    vector(emission,unreal.MaterialProperty.MP_EMISSIVE_COLOR,440)
    materials.recompile_material(m)
    assert unreal.EditorAssetLibrary.save_loaded_asset(m)
    MATS[name]=m

def mesh(label, shape, loc, size, material, yaw=0, pitch=0, roll=0, folder="Architecture", optical=False):
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc),unreal.Rotator(roll,pitch,yaw))
    if not a: raise RuntimeError("Actor failed: "+label)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    c=a.static_mesh_component
    c.set_static_mesh(shapes[shape])
    c.set_editor_property("mobility",unreal.ComponentMobility.STATIC)
    c.set_editor_property("use_as_occluder",True)
    a.set_actor_scale3d(unreal.Vector(*(v/100 for v in size)))
    c.set_material(0,MATS[material])
    base,metal,rough,tr,ior,ab,em=palette[material]
    if optical:
        subsystem=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        handles=subsystem.k2_gather_subobject_data_for_instance(a)
        new_handle,reason=subsystem.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0],new_class=unreal.CelLitOpticalMaterialComponent))
        data=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(new_handle)
        comp=unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
        assert isinstance(comp,unreal.CelLitOpticalMaterialComponent),str(reason)
        for prop,val in [("secondary_base_color",unreal.LinearColor(*base,1)),("metallic",metal),("roughness",rough),
                         ("ior",ior),("absorption",ab),("emission",unreal.LinearColor(*em,1)),
                         ("transmission",tr)]:
            comp.set_editor_property(prop,val)
        comp.apply_optical_material()
    else:
        c.set_default_custom_primitive_data_float_array(20,[314.,*base,metal,rough,tr,ior,ab,*em,1.])
    return a

def box(label, loc, size, material, **kwargs):
    return mesh(label,"Cube",loc,size,material,**kwargs)

def sphere(label, loc, diameter, material, **kwargs):
    return mesh(label,"Sphere",loc,(diameter,)*3,material,**kwargs)

def cylinder(label,loc,size,material,**kwargs):
    return mesh(label,"Cylinder",loc,size,material,**kwargs)

def directional(label,pitch,yaw,intensity,color):
    a=actors.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,850),unreal.Rotator(0,pitch,yaw))
    a.set_actor_label(label);a.set_folder_path("Lighting")
    c=a.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_editor_property("intensity",intensity)
    c.set_editor_property("light_color",unreal.Color(*color,255))
    c.set_editor_property("mobility",unreal.ComponentMobility.MOVABLE)
    return a

def point(label,loc,power,radius,color):
    a=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(*loc),unreal.Rotator())
    a.set_actor_label(label);a.set_folder_path("Lighting")
    c=a.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property("intensity",power)
    c.set_editor_property("attenuation_radius",radius)
    c.set_editor_property("light_color",unreal.Color(*color,255))
    c.set_editor_property("mobility",unreal.ComponentMobility.MOVABLE)
    return a

def begin():
    world=unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    if not world: raise RuntimeError("Unable to create map")
    return world

def camera(loc,pitch,yaw=0):
    a=actors.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(*loc),unreal.Rotator(0,pitch,yaw))
    a.set_actor_label("Overview | Player Start")
    a.set_folder_path("Navigation")
    cam=actors.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(*loc),unreal.Rotator(0,pitch,yaw))
    cam.set_actor_label("Overview | Editor Camera")
    cam.set_folder_path("Navigation")
    return a

def floor(width=2300,depth=2600):
    box("Gallery floor",(100,0,-24),(depth,width,48),"Floor")
    # Dark edge trim makes the platform read as an intentionally designed object.
    box("Front threshold",(-850,0,3),(20,width-160,6),"Ink")

def plinth(label,x,y,width=260,height=110,mat="Ivory"):
    box(label+" | base",(x,y,12),(width+30,width+30,24),"Ink",folder="Exhibits/"+label)
    box(label+" | plinth",(x,y,24+height/2),(width,width,height),mat,folder="Exhibits/"+label)
    return 24+height

# Original 5x7 signage lettering. No external font or texture files required.
GLYPHS = {
 "A":("01110","10001","10001","11111","10001","10001","10001"),
 "B":("11110","10001","10001","11110","10001","10001","11110"),
 "C":("01111","10000","10000","10000","10000","10000","01111"),
 "D":("11110","10001","10001","10001","10001","10001","11110"),
 "E":("11111","10000","10000","11110","10000","10000","11111"),
 "F":("11111","10000","10000","11110","10000","10000","10000"),
 "G":("01111","10000","10000","10111","10001","10001","01111"),
 "H":("10001","10001","10001","11111","10001","10001","10001"),
 "I":("11111","00100","00100","00100","00100","00100","11111"),
 "J":("00111","00010","00010","00010","10010","10010","01100"),
 "K":("10001","10010","10100","11000","10100","10010","10001"),
 "L":("10000","10000","10000","10000","10000","10000","11111"),
 "M":("10001","11011","10101","10101","10001","10001","10001"),
 "N":("10001","11001","10101","10011","10001","10001","10001"),
 "O":("01110","10001","10001","10001","10001","10001","01110"),
 "P":("11110","10001","10001","11110","10000","10000","10000"),
 "Q":("01110","10001","10001","10001","10101","10010","01101"),
 "R":("11110","10001","10001","11110","10100","10010","10001"),
 "S":("01111","10000","10000","01110","00001","00001","11110"),
 "T":("11111","00100","00100","00100","00100","00100","00100"),
 "U":("10001","10001","10001","10001","10001","10001","01110"),
 "V":("10001","10001","10001","10001","10001","01010","00100"),
 "W":("10001","10001","10001","10101","10101","11011","10001"),
 "X":("10001","10001","01010","00100","01010","10001","10001"),
 "Y":("10001","10001","01010","00100","00100","00100","00100"),
 "Z":("11111","00001","00010","00100","01000","10000","11111"),
 "0":("01110","10001","10011","10101","11001","10001","01110"),
 "1":("00100","01100","00100","00100","00100","00100","01110"),
 "2":("01110","10001","00001","00010","00100","01000","11111"),
 "3":("11110","00001","00001","01110","00001","00001","11110"),
 "4":("00010","00110","01010","10010","11111","00010","00010"),
 "5":("11111","10000","10000","11110","00001","00001","11110"),
 "6":("01110","10000","10000","11110","10001","10001","01110"),
 "7":("11111","00001","00010","00100","01000","01000","01000"),
 "8":("01110","10001","10001","01110","10001","10001","01110"),
 "9":("01110","10001","10001","01111","00001","00001","01110"),
 "/":("00001","00001","00010","00100","01000","10000","10000"),
 ".":("00000","00000","00000","00000","00000","00110","00110"),
 "-":("00000","00000","00000","11111","00000","00000","00000"),
 " ":("00000",)*7
}

def text(label, value, loc, size, color=(246,235,217)):
    name="Sign_"+''.join(c if c.isalnum() else '_' for c in label)
    # Unique material/texture names across the maps.
    name+="__"+''.join(c if c.isalnum() else '_' for c in value)
    w,h=1024,128
    pixels=bytearray(bytes((46,33,25,255))*(w*h))
    value=value.upper()
    scale=max(2,min(12,(w-48)//max(1,len(value)*6),(h-24)//7))
    x0=(w-len(value)*6*scale+scale)//2
    y0=(h-7*scale)//2
    for i,ch in enumerate(value):
        for y,row in enumerate(GLYPHS[ch]):
            for x,v in enumerate(row):
                if v=="1":
                    for yy in range(y0+y*scale,y0+(y+1)*scale):
                        for xx in range(x0+(i*6+x)*scale,x0+(i*6+x+1)*scale):
                            offset=(yy*w+xx)*4
                            pixels[offset:offset+4]=bytes((color[2],color[1],color[0],255))
    scratch=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()))/"CelLitDemoGenerated"
    scratch.mkdir(parents=True,exist_ok=True)
    f=scratch/(name+".tga")
    # BasicShapes Plane U follows local X (vertical after rotation).
    # Transpose the authored horizontal raster into the plane's UV basis.
    rotated=bytearray(len(pixels))
    for py in range(h):
        for px in range(w):
            src=(py*w+px)*4
            dst=(px*h+(h-1-py))*4
            rotated[dst:dst+4]=pixels[src:src+4]
    f.write_bytes(struct.pack("<BBBHHBHHHHBB",0,0,2,0,0,0,0,0,h,w,32,40)+rotated)
    t=unreal.AssetImportTask()
    for prop,val in [("filename",str(f)),("destination_path",ROOT+"/Signs"),("destination_name","T_"+name),
                     ("automated",True),("save",True),("replace_existing",False)]:
        t.set_editor_property(prop,val)
    asset_tools.import_asset_tasks([t])
    tex=unreal.load_asset(ROOT+"/Signs/T_"+name+".T_"+name)
    if not tex: raise RuntimeError("Sign texture import failed: "+name)
    tex.set_editor_property("srgb",True)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    m=asset_tools.create_asset("M_"+name,ROOT+"/Signs",unreal.Material,unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided",True)
    node=materials.create_material_expression(m,unreal.MaterialExpressionTextureSample,-300,0)
    node.set_editor_property("texture",tex)
    assert materials.connect_material_property(node,"RGB",unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    materials.recompile_material(m)
    assert unreal.EditorAssetLibrary.save_loaded_asset(m)
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc),unreal.Rotator(0,90,0))
    a.set_actor_label(label)
    a.set_folder_path("Signage")
    c=a.static_mesh_component
    c.set_static_mesh(shapes["Plane"])
    c.set_material(0,m)
    c.set_editor_property("mobility",unreal.ComponentMobility.STATIC)
    c.set_editor_property("cast_shadow",False)
    c.set_editor_property("visible_in_ray_tracing",False)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    # Plane local X maps to vertical Z; local Y maps to world Y.
    # Sign raster orientation is checked in the runtime screenshots.
    a.set_actor_scale3d(unreal.Vector(size/100,size*8/100,1))
    return a

def save(world,name):
    assert unreal.EditorLoadingAndSavingUtils.save_map(world,ROOT+"/Maps/"+name),name
    unreal.log("CELLIT_DEMO_MAP_SAVED "+name)

# 01 - Gallery: a deliberately designed open-air exhibition.
world=begin()
floor()
# Rear colonnade and large color blocks make actual reflected and refracted geometry obvious.
for i,y in enumerate((-920,-690,-460,-230,0,230,460,690,920)):
    mat=("Slate","Ivory","Ivory","Teal","Ivory","Coral","Ivory","Ivory","Slate")[i]
    box("Backdrop | slat %02d"%i,(705,y,295),(100,148,590),mat)
box("Backdrop | header",(705,0,627),(138,2020,74),"Ink")
box("Backdrop | plinth",(705,0,36),(150,2020,72),"Ink")
# Low side wings frame the composition without closing the sky.
for sign in (-1,1):
    y=sign*1010
    box("Side pier "+str(sign),(235,y,232),(120,120,464),"Ivory")
    box("Side cap "+str(sign),(235,y,478),(166,166,28),"Gold")
    box("Side rail "+str(sign),(435,y,355),(410,55,55),"Slate")
# Exhibition islands, far enough apart to expose silhouettes.
h=plinth("01 Chrome",50,-565,310,145)
sphere("01 | Chrome sphere",(50,-565,h+180),360,"Chrome",folder="Exhibits/01 Chrome",optical=True)
h=plinth("02 Glass",-30,-55,330,116)
sphere("02 | Clear dielectric",(-30,-55,h+205),410,"ClearGlass",folder="Exhibits/02 Glass",optical=True)
box("02 | Coral refraction target",(435,-135,250),(95,115,500),"Coral",folder="Exhibits/02 Glass")
box("02 | Teal refraction target",(435,55,195),(95,115,390),"Teal",folder="Exhibits/02 Glass")
h=plinth("03 Cel shading",85,520,370,90)
cylinder("03 | Column",(60,520,h+165),(205,205,330),"Teal",folder="Exhibits/03 Cel shading")
sphere("03 | Porcelain crown",(60,520,h+330+120),240,"Porcelain",folder="Exhibits/03 Cel shading")
mesh("03 | Coral prism","Cube",(55,700,h+78),(140,140,155),"Coral",yaw=30,folder="Exhibits/03 Cel shading")
# Clear floor in front of the main three exhibits.
box("Front accent left",(-540,-690,5),(330,24,10),"Teal")
box("Front accent right",(-540,690,5),(330,24,10),"Coral")
# Two emissive color panels visible to reflection and mesh sampling.
box("Radiance panel | warm",(405,-865,290),(42,235,420),"Glow",yaw=-12,folder="Exhibits/05 Radiance")
box("Radiance panel | cool",(405,865,290),(42,235,420),"CoolGlow",yaw=12,folder="Exhibits/05 Radiance")
directional("Sun | Warm key",-60,5,17.0,(255,239,219))
directional("Sky | Cool rim",-32,-95,7.0,(170,215,255))
text("Title","CELLIT / LIGHT / OPTICS",(632,0,627),65)
text("Chrome plate","01  /  MIRROR",(-107,-565,98),31)
text("Glass plate","02  /  GLASS",(-197,-55,82),31)
text("Cel plate","03  /  CEL",(-102,520,68),31)
camera((-1020,-65,460),-7,3)
save(world,"L_Gallery")

# 02 - Lighting lab. Same material, independent direction groups and an occluder.
world=begin()
floor(1800,2300)
box("Lab backdrop",(560,0,275),(100,1600,550),"Slate")
for i,y in enumerate((-570,-190,190,570)):
    h=plinth("Light study %02d"%(i+1),70,y,245,80)
    sphere("Study %02d | porcelain"%(i+1),(70,y,h+122),244,"Porcelain",folder="Exhibits/Light studies")
# A slatted canopy and pillar produce angular real ray-query shadows on samples.
for i,y in enumerate((-610,-450,-290,-130,30,190,350,510,670)):
    box("Shadow louver %02d"%i,(-100,y,480),(430,45,35),"Ink",folder="Exhibits/Shadow caster")
for y in (-800,800):
    box("Canopy upright",(-100,y,236),(50,65,472),"Ink",folder="Exhibits/Shadow caster")
box("Shadow caster | coral cube",(-230,-390,105),(180,180,210),"Coral",yaw=27,folder="Exhibits/Shadow caster")
box("Shadow caster | teal block",(-180,380,72),(140,190,144),"Teal",yaw=-22,folder="Exhibits/Shadow caster")
directional("Group A | amber",-35,-42,13,(255,206,151))
directional("Group B | cyan",-35,108,9,(127,206,255))
text("Title","LIGHT / DIRECTION GROUPS",(508,0,495),63)
camera((-990,0,415),-7)
save(world,"L_LightLab")

# 03 - Optical and mesh-radiance lab.
world=begin()
floor(2100,2550)
for i,y in enumerate((-900,-675,-450,-225,0,225,450,675,900)):
    box("Reflection card %02d"%i,(650,y,285),(80,190,570),
        ("Ink","Ivory","Teal","Ivory","Coral","Ivory","Cobalt","Ivory","Ink")[i])
box("Top lintel",(650,0,600),(120,2020,60),"Ink")
# Equal sizes and matching materials reveal roughness and IOR differences.
for i,(y,mat) in enumerate(((-630,"Chrome"),(-210,"Satin"),(210,"ClearGlass"),(630,"DenseGlass"))):
    h=plinth("%02d %s"%(i+1,mat),60,y,300,115)
    sphere(mat,(60,y,h+166),332,mat,folder="Exhibits/Optical studies",optical=True)
# Geometric targets behind glass, contrasting panels.
box("Glass target | cobalt",(405,185,210),(90,145,420),"Cobalt",folder="Exhibits/Radiance targets")
box("Glass target | coral",(405,620,210),(90,145,420),"Coral",folder="Exhibits/Radiance targets")
box("Emissive card | warm",(245,-900,245),(45,200,380),"Glow",yaw=-20,folder="Exhibits/Radiance targets")
box("Emissive card | cool",(245,900,245),(45,200,380),"CoolGlow",yaw=20,folder="Exhibits/Radiance targets")
# A separate high-roughness receiver and metal receiver for the GI view.
for y,mat in ((-245,"MatteMetal"),(245,"Porcelain")):
    box("Receiver bench "+mat,(-420,y,50),(240,310,100),"Ink",folder="Exhibits/Radiance receivers")
    sphere("Receiver "+mat,(-420,y,182),164,mat,folder="Exhibits/Radiance receivers",optical=True)
directional("Sun | warm",-34,12,13,(255,236,214))
directional("Fill | cool",-32,-146,7,(157,208,255))
text("Title","OPTICS / RADIANCE",(588,0,600),53)
for y,label in ((-630,"MIRROR"),(-210,"SATIN"),(210,"IOR 1.46"),(630,"IOR 1.82")):
    text("Plate "+label,label,(-91,y,80),30)
camera((-1170,0,460),-6)
save(world,"L_OpticsLab")
unreal.log("CELLIT_DEMO_GENERATION_PASS")
