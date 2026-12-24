"""Four PTK knees, four existing MG hips. Actual Blender geometry and an editable rig.
Design-axis assembly, not motor calibration or physical/printing acceptance.
"""
import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
folder=Path(__file__).resolve().parent;scene=bpy.context.scene;scene.frame_set(1)
source_sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
pathdata=json.loads((folder/'P17_预移重与抬后足路径.json').read_text(encoding='utf8'));paths=pathdata['paths']
assert len(paths)==2 and all(r['pre_shift_and_10mm_lift_samples_pass']for r in paths)
hippos=[Vector(p)for p in paths[0]['hip_mm']];kneepos=[Vector(p)for p in paths[0]['knee_mm']];axes=[Vector(p)for p in paths[0]['knee_axes']]
objects=bpy.data.objects;Ms=objects['PTK79_Frame_ConditionalPackagingOnly'].matrix_world.copy()
oldfeet=['PTK79_ClawRootReprofile_SkinCandidate','05c_FrontClaw_Mirrored_Planted','06a_RearLeg_Right_Teardrop_Orange','06b_RearLeg_Left_Teardrop_Orange']
uppernames=['A67_P_UpperLink','04f_Femur_Revised_MinusX','04c_Femur_RearRight_Black','04d_Femur_RearLeft_Black']
startobjects=list(objects)
col=bpy.data.collections.new('P20_四PTK四MG_新装配');scene.collection.children.link(col)
mat=objects['P16_U_PortNeck'].data.materials[0]
def link(o,name):
 o.name=name
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);return o
def clone(src,name,T=None):
 o=objects[src].copy();o.data=o.data.copy();col.objects.link(o);o.name=name;o.hide_set(False);o.hide_render=False
 o.parent=None;o.matrix_world=(T@objects[src].matrix_world)if T is not None else objects[src].matrix_world.copy();return o
def parent_keep(o,p):
 bpy.context.view_layer.update();m=o.matrix_world.copy();o.parent=p;o.matrix_world=m
def empty(n,world):
 o=bpy.data.objects.new(n,None);col.objects.link(o);o.matrix_world=world;return o
def beam(n,a,b,r,parent):
 a=Vector(a);b=Vector(b);v=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=v.length+.6,location=(a+b)/2);o=link(bpy.context.object,n);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);parent_keep(o,parent);return o
def box(n,p,size,parent):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=link(bpy.context.object,n);o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);parent_keep(o,parent);return o
def frame(X,Y,q):
 Y=Y.normalized();X=(X-Y*X.dot(Y)).normalized();Z=X.cross(Y).normalized()
 M=Matrix(((X.x,Y.x,Z.x,0),(X.y,Y.y,Z.y,0),(X.z,Y.z,Z.z,0),(0,0,0,1)));M.translation=q-Y*26.6;return M
body=empty('P20_BodyPose',Matrix.Identity(4));H=[];K=[];J=[];legparts=[];footobjects=[];caseobjects=[];fixedparts=[]
for i in range(4):
 h=hippos[i];q=kneepos[i];a=axes[i].normalized()
 if i==0:Mi=Ms.copy()
 elif i==1:Mi=frame(Vector((-Ms[0][0],Ms[1][0],Ms[2][0])),a,q)
 else:Mi=frame(Vector((0,0,1)),(a if i==2 else -a),q)
 T=Mi@Ms.inverted();shaftsign=1 if Mi.col[1].xyz.dot(a)>0 else -1
 hp=empty(f'P20_Hip_{i}',Matrix.Translation(h));parent_keep(hp,body);H.append(hp)
 X=Mi.col[0].xyz.normalized();Y=a.cross(X).normalized();jj=Matrix(((X.x,Y.x,a.x,q.x),(X.y,Y.y,a.y,q.y),(X.z,Y.z,a.z,q.z),(0,0,0,1)))
 kn=empty(f'P20_Knee_{i}',jj);parent_keep(kn,hp);K.append(kn);J.append(kn.rotation_quaternion.copy() if kn.rotation_mode=='QUATERNION' else kn.rotation_euler.to_quaternion())
 hp.rotation_mode='QUATERNION';kn.rotation_mode='QUATERNION';parts=[]
 for src in ['PTK79_BODY_DrawingRebuild_23p9_12_26p6','PTK79_SHAFT_ENVELOPE_25T_NOT_TEETH']:
  o=clone(src,f'P20_PTK_{i}_'+('BODY'if 'BODY' in src else 'SHAFT'),T);parent_keep(o,kn);parts.append(o)
  if 'BODY'in src:caseobjects.append(o)
 # The clamping cap is rigid with the upper fork, not the servo body.
 for src in ['P16_U_BackRing','P16_U_FrontRing','P16_U_HornSaddleBase','P16_HornClampCap_PENDING']:
  o=clone(src,f'P20_KneeUpper_{i}_'+src,T);parent_keep(o,hp);parts.append(o)
 lug=h+Vector((12 if h.x>0 else -12,0,-7.25));entry=h+(q-h).normalized()*15;mid=h+(q-h)*.65
 specs=[('Lug',lug,entry,2.5),('Port',entry,mid,3),('Front',mid,Mi@Vector((-10,31,0)),3),('BackApproach',mid,Mi@Vector((25 if i<2 else -14,35,0)),2.2),('BackSide',Mi@Vector((25 if i<2 else -14,35,0)),Mi@Vector((25 if i<2 else -14,-6.5,0)),2.2),('BackReturn',Mi@Vector((25 if i<2 else -14,-6.5,0)),Mi@Vector((5,-4.5,0)),2.2)]
 for n,p0,p1,r in specs:parts.append(beam(f'P20_KneeUpper_{i}_{n}',p0,p1,r,hp))
 for src in [o.name for o in startobjects if o.name.startswith('P16_L_')and 'Foot' not in o.name]:
  o=clone(src,f'P20_KneeLower_{i}_'+src,T);parent_keep(o,kn);parts.append(o)
 # Bare orange feet remain the ground contact; no external pads.
 if i==1:
  mirror=Matrix.Diagonal(Vector((-1,1,1,1)));foot=clone(oldfeet[0],f'P20_Foot_{i}',mirror)
  bm=bmesh.new();bm.from_mesh(foot.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(foot.data);bm.free()
 else:foot=clone(oldfeet[i],f'P20_Foot_{i}')
 if i>=2:
  Z=Matrix.Translation(h)@Matrix.Rotation(math.radians(50*(-1 if i==2 else 1)),4,'Z')@Matrix.Translation(-h);foot.matrix_world=Z@foot.matrix_world
 parent_keep(foot,kn);footobjects.append(foot);parts.append(foot)
 pts=[foot.matrix_world@v.co for v in foot.data.vertices]
 if i<2:
  sole=[p for p in pts if abs(p.z)<.002];target=sum(sole,Vector())/len(sole);target.z=3
  pad=box(f'P20_KneeLower_{i}_InternalPad',(target.x,target.y,1.95),(10,9,2.1),kn);parts.append(pad)
 else:
  band=[p for p in pts if 16<p.z<20];target=sum(band,Vector())/len(band);target.z=18
 for sign in [-1,1]:
  p0=Mi@Vector((5,-3.7,sign*7));p1=Mi@Vector((25 if i<2 else -14,-4.5,sign*7));parts.append(beam(f'P20_KneeLower_{i}_RibA{sign}',p0,p1,1.7,kn));parts.append(beam(f'P20_KneeLower_{i}_RibB{sign}',p1,target,1.7,kn))
 # Copy the first hip prototype. Front/rear horn clocking differs by180deg.
 for src in [o.name for o in startobjects if o.name.startswith(('P18_Rotor_','P18_Fixed_'))]:
  if i>=2 and 'TrayReturn'in src:continue
  rel=Matrix.Translation(h-hippos[0])
  if src.startswith('P18_Fixed_')and h.x<0:rel=Matrix.Translation(h)@Matrix.Diagonal(Vector((-1,1,1,1)))@Matrix.Translation(-hippos[0])
  if src.startswith('P18_Rotor_'):rel=Matrix.Translation(h)@Matrix.Diagonal(Vector((1 if h.x>0 else -1,-1 if i>=2 else 1,1,1)))@Matrix.Translation(-hippos[0])
  o=clone(src,f'P20_HipModule_{i}_'+src,rel)
  if rel.to_3x3().determinant()<0:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
  parent_keep(o,hp if 'Rotor'in src else body);parts.append(o)
  if 'Fixed'in src:fixedparts.append(o)
 hp['source']='Designed axis, MG body registration/horn seating pending sample';kn['source']='PTK drawing shaft line, not hardware calibration';kn['motor_shaft_sign_to_design_q']=shaftsign
 legparts.append(parts)
 print('BUILT_LEG',i,'parts',len(parts),flush=True)
# Hide superseded leg/reference models. Keep the original central geometry and all electronics.
for o in startobjects:
 if o.type=='MESH' and(o.name in oldfeet+uppernames or o.name.startswith(('P16_','P18_','PTK79_','B75_','HW_KneeServo','A67_P_Distal'))):o.hide_set(True);o.hide_render=True
for o in startobjects:
 if o.type=='MESH'and not o.hide_render and not o.hide_get()and o.name!='StudioFloor':parent_keep(o,body)
hipbase=[o.rotation_quaternion.copy()for o in H];kneebase=[o.rotation_quaternion.copy()for o in K]
def pose(x,frame):
 body.rotation_mode='QUATERNION';body.location=x[:3];v=Vector(x[3:6]);body.rotation_quaternion=Quaternion(v.normalized(),v.length)if v.length>1e-12 else Quaternion()
 body.keyframe_insert('location',frame=frame);body.keyframe_insert('rotation_quaternion',frame=frame)
 for i in range(4):
  H[i].rotation_quaternion=hipbase[i]@Quaternion(Vector((0,0,1)),x[6+i]);K[i].rotation_quaternion=kneebase[i]@Quaternion(Vector((0,0,1)),x[10+i])
  H[i].keyframe_insert('rotation_quaternion',frame=frame);K[i].keyframe_insert('rotation_quaternion',frame=frame)
 bpy.context.view_layer.update()
sequence=[]
for side,path in enumerate(paths):
 pre=path['pre_shift'];lift=path['lift'];seq=[p['pose14']for p in pre]+[p['pose14']for p in lift[1:]]+[lift[-1]['pose14']]*10+[p['pose14']for p in lift[-2::-1]]+[p['pose14']for p in pre[-2::-1]]
 for j,x in enumerate(seq):
  frame=1+side*130+j;pose(x,frame);sequence.append({'frame':frame,'released':path['released_foot'],'pose14':x})
for o in [body]+H+K:
 for fc in o.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
scene.render.fps=20;scene.frame_start=1;scene.frame_end=261;scene.frame_set(1)
scene['P20_scope']='FourPTK+fourMG design assembly. Rear stance50deg, retained front axes and new horizontal rear axes. Geometry sequence for unloading each rear foot10mm, NOT a walking gait, real calibration or printing/load acceptance.'
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.color_type='MATERIAL';scene.display.shading.light='STUDIO';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.render.resolution_x=1200;scene.render.resolution_y=900;scene.render.resolution_percentage=100
bpy.ops.object.camera_add(location=(245,-330,195));cam=bpy.context.object;cam.name='P20_ReviewCamera';cam.rotation_euler=(Vector((0,0,40))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=285;scene.camera=cam
file=folder/'P28_四PTK机内布置与后足移重_审核候选.blend';bpy.ops.wm.save_as_mainfile(filepath=str(file))
for frame,label in [(1,'站姿'),(41,'移重一'),(61,'抬后足一'),(171,'移重二'),(191,'抬后足二')]:
 scene.frame_set(frame);scene.render.filepath=str(folder/f'P28_过程_{label}.png');bpy.ops.render.render(write_still=True)
out={'source_sha256':source_sha,'model_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'scope':scene['P20_scope'],'active_PTK_bodies':[o.name for o in caseobjects],'leg_groups':[[o.name for o in part]for part in legparts],'foot_objects':[o.name for o in footobjects],'frames':sequence,'internal_layout_source':'P23, relocated fuse/DFR/distribution. P17 path retains older mass ledger; same-model updated load/stability not accepted.','all_geometry_collision_pass':False,'OEM_horn_lock_verified':False}
(folder/'P28_装配与动作身份.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
