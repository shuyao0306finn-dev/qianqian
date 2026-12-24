from pathlib import Path
import json,struct,hashlib
import numpy as np
folder=Path(__file__).resolve().parent;out=[]
for file in sorted((folder/'内部网格验证_禁止打印').glob('P94_NOT_FOR_PRINT_*.stl')):
 raw=file.read_bytes();n=struct.unpack_from('<I',raw,80)[0];assert len(raw)==84+50*n
 dt=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('attribute','<u2')]);tri=np.frombuffer(raw,dt,count=n,offset=84)['v'].astype(float);verts,ids=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True);faces=ids.reshape(-1,3);edges=np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]));keys=np.sort(edges,axis=1);unique,eid,count=np.unique(keys,axis=0,return_inverse=True,return_counts=True);orientation=np.bincount(eid,weights=np.where(edges[:,0]<edges[:,1],1,-1));area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
 out.append({'file':file.name,'sha256':hashlib.sha256(raw).hexdigest(),'triangles':n,'unique_exact_float32_vertices':len(verts),'non_two_incident_edges':int(sum(count!=2)),'orientation_unbalanced_edges':int(sum(orientation!=0)),'zero_area_triangles':int(sum(area==0)),'area_below_1e_8_mm2':int(sum(area<1e-8)),'bbox_mm':np.array([verts.min(0),verts.max(0)]).T.tolist()})
(folder/'P95_原始二进制网格检查结果.json').write_text(json.dumps({'scope':'Raw binary STL exact float32 vertices and directed edge incidence, no repair or tolerance welding. Not self-intersection, strength or print approval.','files':out},ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(out,ensure_ascii=False))
