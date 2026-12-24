import bpy, bmesh, json, math, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
root=Path.cwd()
folder=root/'机械设计/哒哒/协作67_前腿机构收口'
objects=bpy.context.scene.objects
def coords(obj):
    return [obj.matrix_world@v.co for v in obj.data.vertices]
def pretty(values):
    return [round(float(v),6) for v in values]
def average(values):
    return sum(values,Vector())/len(values)
def world_bmesh(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=ev.to_mesh()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(ev.matrix_world)
    ev.to_mesh_clear()
    return bm
def bounds(obj):
    pts=coords(obj)
    return [[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
def intersection(a,b):
    probe=a.copy()
    bpy.context.scene.collection.objects.link(probe)
    mod=probe.modifiers.new('Transient measurement','BOOLEAN')
    mod.operation='INTERSECT'
    mod.solver='EXACT'
    mod.object=b
    bm=world_bmesh(probe)
    volume=bm.calc_volume(signed=False)
    bm.free()
    bpy.data.objects.remove(probe,do_unlink=True)
    return volume

scene=bpy.context.scene
folder=root/'机械设计/哒哒/协作70_全件安装续接'
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1200;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.world.use_nodes=True
bg=next((n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND'),None)
if bg is None:
 bg=scene.world.node_tree.nodes.new('ShaderNodeBackground');outworld=next(n for n in scene.world.node_tree.nodes if n.type=='OUTPUT_WORLD');scene.world.node_tree.links.new(bg.outputs[0],outworld.inputs[0])
bg.inputs['Color'].default_value=(.8,.8,.8,1);bg.inputs['Strength'].default_value=.7
for light in objects:
 if light.type=='LIGHT':light.data.energy*=15
cam=scene.camera;cam.data.type='ORTHO'
def render(name,loc,look,span):
 cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=span;scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
for o in objects:
 if o.name.startswith(('BODY CAD','HW_01b')):o.hide_render=True
render('过程08_外观保持',(205,-455,180),(0,-12,43),304)
objects['02_UpperShell_Orange'].hide_render=True
objects['Visual_OLED_Screen_Glass'].hide_render=True;objects['Visual_OLED_Eyes_Preview'].hide_render=True
render('过程08_开壳布局',(170,-220,265),(0,0,45),205)
objects['03_Upper_Deck_Tray_Printable'].hide_render=True
objects['E03_S2_PCB'].hide_render=True;objects['E04_S2_headers_components'].hide_render=True
objects['E05_S3_PCB'].hide_render=True;objects['E06_S3_connector_and_module'].hide_render=True
render('过程08_下层布局',(140,-175,270),(0,0,34),185)

for o in objects:
 if o.type=='MESH':o.hide_render=o.name not in ('03_Upper_Deck_Tray_Printable','E08_NKK_switch_body','E09_NKK_terminal_sleeves','E05_S3_PCB','E06_S3_connector_and_module','StudioFloor')
render('过程08_托盘缺口核对',(100,-120,200),(0,5,54),135)
for o in objects:
 if o.type=='MESH':o.hide_render=o.name not in ('02_UpperShell_Orange','01_LowerBelly_Black','E08_NKK_switch_body','E09_NKK_terminal_sleeves','E17_NKK_flange_ENVELOPE','E18_NKK_rocker_ENVELOPE','StudioFloor')
red=bpy.data.materials.new('AnalysisOnly_Conflict_Red');red.diffuse_color=(.7,.015,.01,1);red.use_nodes=True
next(n for n in red.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.7,.015,.01,1)
objects['E17_NKK_flange_ENVELOPE'].data=objects['E17_NKK_flange_ENVELOPE'].data.copy()
objects['E17_NKK_flange_ENVELOPE'].data.materials.clear();objects['E17_NKK_flange_ENVELOPE'].data.materials.append(red)
render('过程08_后开关待解',(100,235,130),(0,45,59),120)

