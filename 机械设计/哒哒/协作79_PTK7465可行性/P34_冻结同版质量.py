import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
folder=Path(__file__).resolve().parent
ledger=json.loads((folder/'可行性裁决_模型输入.json').read_text(encoding='utf8'));rows=ledger['cases'][0]['mass_sources'];feet=list(ledger['patches']);upper=['A67_P_UpperLink','04f_Femur_Revised_MinusX','04c_Femur_RearRight_Black','04d_Femur_RearLeft_Black']
orig={o.name:o.matrix_world.copy()for o in bpy.data.objects};oldkn={f:ledger['cases'][0]['joints'][f]for f in feet}
bpy.ops.wm.open_mainfile(filepath=str(folder/'P31_平放后膝与移重_审核候选.blend'));objects=bpy.data.objects;scene=bpy.context.scene;scene.frame_set(1)
identity=json.loads((folder/'P31_装配与动作身份.json').read_text(encoding='utf8'));paths=json.loads((folder/'P17_预移重与抬后足路径.json').read_text(encoding='utf8'))['paths']
def stats(o):
 bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);p=[v.co.copy()for v in bm.verts];vol=abs(bm.calc_volume());bm.free();lo=[min(v[i]for v in p)for i in range(3)];hi=[max(v[i]for v in p)for i in range(3)];corners=[Vector((x,y,z))for x in [lo[0],hi[0]]for y in [lo[1],hi[1]]for z in [lo[2],hi[2]]];return vol,p,corners
def margin(records,pts):
 # Three-point support: outward edge normals, orientation checked against triangle center.
 center=sum(pts,Vector())/len(pts);values=[];nominal=[];total=sum(sum(r['mass'])/2 for r in records);cg=sum((r['center']*sum(r['mass'])/2 for r in records),Vector())/total
 for p,q in zip(pts,pts[1:]+pts[:1]):
  n=Vector((q.y-p.y,p.x-q.x,0)).normalized()
  if n.dot(center-p)>0:n=-n
  coeff=[max(n.dot(v)for v in r['corners'])for r in records];ratio=sum(c*sum(r['mass'])/2 for c,r in zip(coeff,records))/total
  for unused in range(100):
   w=[r['mass'][1]if c>ratio else r['mass'][0]for c,r in zip(coeff,records)];new=sum(c*v for c,v in zip(coeff,w))/sum(w)
   if abs(new-ratio)<1e-10:break
   ratio=new
  values.append(n.dot(p)-new);nominal.append(n.dot(p-cg))
 return {'nominal_cg_mm':list(cg),'nominal_margin_mm':min(nominal),'interval_margin_mm':min(values),'mass_range_g':[sum(r['mass'][0]for r in records),sum(r['mass'][1]for r in records)]}
result=[]
for frame,side in [(1,0)]:
 scene.frame_set(frame);bpy.context.view_layer.update();rec=[]
 for r in rows:
  name=r['name']
  if name in upper:continue
  leg=next((i for i,f in enumerate(feet)if name in oldkn[f]['distal_group']),None)
  if leg is not None:
   group=oldkn[feet[leg]]['distal_group'];o=objects[f'P20_Foot_{leg}']if name==group[0]else objects[f'P20_PTK_{leg}_BODY'];vol,p,corners=stats(o)
   if name==group[0]:mass=[vol*.00124*.9,vol*.00124*1.1]
   elif name==group[1]:mass=[13,13]
   else:
    center=objects[f'P20_Knee_{leg}'].matrix_world.translation.copy();rec.append({'name':name,'mass':r['mass_range_g'],'center':center,'corners':[center]});continue
   center=sum(p,Vector())/len(p);rec.append({'name':name,'mass':mass,'center':center,'corners':corners});continue
  if name not in objects or name not in orig:continue
  T=objects[name].matrix_world@orig[name].inverted();rec.append({'name':name,'mass':r['mass_range_g'],'center':T@Vector(r['nominal_center']),'corners':[T@Vector(v)for v in r['corners']]})
 for i,parts in enumerate(identity['leg_groups']):
  for label in ['KneeUpper','KneeLower','HipModuleRotor','HipModuleFixed']:
   selected=[objects[n]for n in parts if (f'P20_{label}_{i}_'in n)or(label.startswith('HipModule')and f'P20_HipModule_{i}_'in n and ('P18_Rotor_'if label.endswith('Rotor')else'P18_Fixed_')in n)]
   if not selected:continue
   total=0;p=[]
   for o in selected:
    vol,pp,_=stats(o);total+=vol;p.extend(pp)
   lo=[min(v[j]for v in p)for j in range(3)];hi=[max(v[j]for v in p)for j in range(3)];corners=[Vector((x,y,z))for x in [lo[0],hi[0]]for y in [lo[1],hi[1]]for z in [lo[2],hi[2]]]
   rec.append({'name':f'new_{label}_{i}','mass':[0,total*.00136],'center':sum(p,Vector())/len(p),'corners':corners})
 for r in rec:
  name=r['name'];r['motion_group']='body'
  for i,f in enumerate(feet):
   if name in oldkn[f]['distal_group'] or name==f'new_KneeLower_{i}':r['motion_group']=f'knee_{i}'
   elif name in [f'new_KneeUpper_{i}',f'new_HipModuleRotor_{i}']:r['motion_group']=f'hip_{i}'
 frozen=[dict(r,center=list(r['center']),corners=[list(v)for v in r['corners']])for r in rec]
 (folder/'P34_同版移重质量输入.json').write_text(json.dumps({'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'mass_records':frozen},ensure_ascii=False,indent=2),encoding='utf8')
 import numpy as np
 np.savez(folder/'P34_同版足网格.npz',**{f'foot{i}':np.array([tuple(objects[f'P20_Foot_{i}'].matrix_world@v.co)for v in objects[f'P20_Foot_{i}'].data.vertices])for i in range(4)})
 pts=[Vector(v)for i,v in enumerate(paths[side]['fixed_material_contact_points_mm'])if i!=side+2]
 # Sort triangle around centroid to avoid self crossing.
 c=sum(pts,Vector())/3;pts.sort(key=lambda p:math.atan2(p.y-c.y,p.x-c.x))
 output={'frame':frame,**margin(rec,pts)};result.append(output);print(output,flush=True)
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Same P31 model, relocated existing-item matrices, replaced foot mesh masses and full PTK case-CG boxes. New printed groups0..sum-primitive-volume*density1.36g/cm3 upper assumption (overlap included); CG anywhere in group box. Foot shell density1.24g/cm3 with +-10percent design allowance, not measured. Motor13g budget not certified upper incl leads. Conservative planning envelope, no physical acceptance.','results':result}
(folder/'P34_站姿质量记录.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
