import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
folder=Path(__file__).resolve().parent
helper=(folder.parent/'协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(helper,'own71_geometry','exec'));folder=Path(__file__).resolve().parent
scene=bpy.context.scene;scene.frame_set(1);objects=bpy.data.objects
M=objects['PTK79_Frame_ConditionalPackagingOnly'].matrix_world.copy()
def clone(n,name):
 o=objects[n].copy();o.data=o.data.copy();scene.collection.objects.link(o);o.name=name;o.hide_set(False);o.hide_render=False;return o
def boolean(a,b,op):
 bpy.context.view_layer.objects.active=a
 print('BOOL_BEGIN',a.name,b.name,op,flush=True)
 mod=a.modifiers.new('Engineering '+op,'BOOLEAN');mod.operation=op;mod.solver='EXACT';mod.use_self=False;mod.use_hole_tolerant=False;mod.object=b
 bpy.ops.object.modifier_apply(modifier=mod.name)
 print('BOOL_END',a.name,len(a.data.polygons),flush=True)
def fuse(names,name):
 a=clone(names[0],name)
 for n in names[1:]:boolean(a,objects[n],'UNION')
 for n in names:objects[n].hide_set(True);objects[n].hide_render=True
 return a
def cylinder(name,c,r,depth):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth,location=c,rotation=(math.pi/2,0,0));o=bpy.context.object;o.name=name;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.matrix_world=M@o.matrix_world;return o
def cut(a,c):
 boolean(a,c,'DIFFERENCE');bpy.data.objects.remove(c,do_unlink=True)
def stats(o):
 bm=world_bmesh(o);todo=set(bm.verts);cc=[]
 while todo:
  stack=[todo.pop()];n=0
  while stack:
   v=stack.pop();n+=1
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in todo:todo.remove(w);stack.append(w)
  cc.append(n)
 r={'components':cc,'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'volume_mm3':abs(bm.calc_volume()),'min_z_mm':min(v.co.z for v in bm.verts)};bm.free();return r
upper=fuse([o.name for o in objects if o.name.startswith('P16_U_')],'P19_UpperFork_Integrated')
lower=fuse([o.name for o in objects if o.name.startswith('P16_L_')],'P19_LowerCore_Integrated')
for x in [-8.25,19.55]:cut(lower,cylinder('EarHole1p9',(x,15,0),.95,8))
cut(lower,cylinder('PassiveM2Access',(0,-3,0),1.2,12))
cut(upper,cylinder('PassiveBore5p4',(0,-4.5,0),2.7,7))
cut(upper,cylinder('OriginalHubAccess12',(0,32,0),6,10))
cap=objects['P16_HornClampCap_PENDING']
for z in [-5.5,5.5]:
 cut(upper,cylinder('SaddleM2',( -13,33,z),1.2,14));cut(cap,cylinder('SaddleCapM2',(-13,33,z),1.2,14))
bpy.ops.mesh.primitive_cube_add(size=1,location=(13,-1.5,0));port=bpy.context.object;port.dimensions=(8,6,6);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);port.matrix_world=M@port.matrix_world;cut(lower,port)
skin=objects['PTK79_ClawRootReprofile_SkinCandidate'];combined=clone(skin.name,'P19_ClawSkinAndCore_UnionCandidate');boolean(combined,lower,'UNION')
skin.hide_set(True);skin.hide_render=True;lower.hide_set(True);lower.hide_render=True
out={'source_model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Original front design axis retained. New two-sided clevis, passive printed journal and integrated ear-to-foot core. OEM horn seat/thread, tolerances, side-bearing pressure/friction and strength unverified. Not printing/load approval.','topology':{o.name:stats(o)for o in [upper,lower,combined,cap]},'pairs':[]}
body=objects['PTK79_BODY_DrawingRebuild_23p9_12_26p6']
for a,b in [(body,upper),(body,lower),(body,combined),(upper,combined),(upper,objects['01_LowerBelly_Black']),(upper,objects['S71_UpperShell_InternalSeat_CandidateA']),(lower,objects['01_LowerBelly_Black'])]:
 v=intersection(a,b);r={'a':a.name,'b':b.name,'intersection_mm3':v};out['pairs'].append(r);print(r,flush=True)
for n in [upper.name,combined.name]:objects[n]['fit_status']='OEM original horn and passive printed-journal clearances remain pending. CAD prototype only.'
rotor=fuse([o.name for o in list(objects)if o.name.startswith('P18_Rotor_')],'P19_HipRotor_Integrated')
stator=fuse([o.name for o in list(objects)if o.name.startswith('P18_Fixed_')],'P19_HipStator_Integrated')
out['topology'].update({o.name:stats(o)for o in [rotor,stator]})
for a,b in [(rotor,stator)]+[(a,objects[n])for a in [rotor,stator]for n in ['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','HW_11_MG90S_Hip_FL_PosX','03_Upper_Deck_Tray_Printable']]:
 v=intersection(a,b);r={'a':a.name,'b':b.name,'intersection_mm3':v};out['pairs'].append(r);print(r,flush=True)
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.color_type='MATERIAL';scene.display.shading.light='STUDIO';scene.render.resolution_x=1100;scene.render.resolution_y=850;scene.render.resolution_percentage=100
file=folder/'P19_前膝双侧承力实体_待装配审核.blend';bpy.ops.wm.save_as_mainfile(filepath=str(file));out['model_sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
(folder/'P19_承力实体检查.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('TOPOLOGY',out['topology'],flush=True)
