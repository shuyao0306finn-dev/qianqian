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
folder=root/'机械设计/哒哒/协作71_局部接口与固定'
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.cycles.use_denoising=True
scene.render.resolution_x=1000;scene.render.resolution_y=760;scene.render.resolution_percentage=100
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

render('过程14_整机外观',(205,-455,180),(0,-12,43),304)
original={o.name:o.hide_render for o in objects}
objects['S71_UpperShell_LocalSeat_CandidateB'].hide_render=True
for n in ['Visual_OLED_Screen_Glass','Visual_OLED_Eyes_Preview']:objects[n].hide_render=True
render('过程14_双板边夹布局',(170,-220,265),(0,0,45),205)
traygroup=['03_Upper_Deck_Tray_Printable','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','E15_distribution_piece','C71_S2_RemovableRail','C71_S3_RemovableRail']
for o in objects:
 if o.name in traygroup or o.name.startswith(('F71_S2','F71_S3')):o.hide_render=True
render('过程14_下层可拆固定',(140,-175,270),(0,0,34),185)
objects['E02_battery_2S'].hide_render=True
render('过程14_承托与限位_移去电池示意',(140,-175,270),(0,0,34),185)
for o in objects:o.hide_render=original.get(o.name,True)
for o in objects:
 if o.type=='MESH':o.hide_render=not(o.name in ['Carrier71_T_Clean','C71_T_RemovableLid','E12_AM1015_mated_battery_half','E13_AM1015_mated_robot_half','StudioFloor'] or o.name.startswith('F71_T_'))
render('过程14_T插头可释放盖',( -115,-105,155),(-43,-4,48),76)
# Matched rear mounting views and actual X=0 half sections; inspection-only copies.
switches=['E08_NKK_switch_body','E09_NKK_terminal_sleeves','E17_NKK_flange_ENVELOPE','E18_NKK_rocker_ENVELOPE']
for tag,shell,dy in [('B','S71_UpperShell_LocalSeat_CandidateB',0),('A','S71_UpperShell_InternalSeat_CandidateA',-2)]:
 for o in list(objects):
  if o.type=='MESH':o.hide_render=o.name not in [shell,'StudioFloor']+switches
 for n in switches:objects[n].location.y+=dy
 bpy.context.view_layer.update()
 render('过程14_开关'+tag+'_同角度',(100,235,130),(0,45,59),120)
 copies=[]
 for n in [shell]+switches:
  old=objects[n];old.hide_render=True
  bm=world_bmesh(old)
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-5,plane_co=Vector((0,0,0)),plane_no=Vector((1,0,0)),clear_outer=True,clear_inner=False)
  edges=[e for e in bm.edges if e.is_boundary]
  if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
  me=bpy.data.meshes.new('SectionOnly_'+n);bm.to_mesh(me);bm.free()
  obj=bpy.data.objects.new('SectionOnly_'+n,me);scene.collection.objects.link(obj);obj.hide_render=False
  for mat in old.data.materials:me.materials.append(mat)
  copies.append(obj)
 render('过程14_开关'+tag+'_剖面候选',(145,65,88),(0,45,60),94)
 for obj in copies:bpy.data.objects.remove(obj,do_unlink=True)
 for n in switches:objects[n].location.y-=dy
for o in objects:o.hide_render=original.get(o.name,True)
(folder/'过程14_视图身份.json').write_text(json.dumps({'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'note':'All photos generated from the same saved process14 main. Lower view explicitly removes tray group; battery-out illustration is not extraction proof. Switch A internally shifts the switch group -Y2mm; sections use transient X=0 bisect copies. No CAD file saved by render task.','files':['过程14_整机外观.png','过程14_双板边夹布局.png','过程14_下层可拆固定.png','过程14_承托与限位_移去电池示意.png','过程14_T插头可释放盖.png','过程14_开关A_同角度.png','过程14_开关B_同角度.png','过程14_开关A_剖面候选.png','过程14_开关B_剖面候选.png']},ensure_ascii=False,indent=2),encoding='utf8')
print('RENDER_ALL_COMPLETE',flush=True)
