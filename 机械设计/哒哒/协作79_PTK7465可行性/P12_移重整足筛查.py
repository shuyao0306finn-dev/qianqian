import bpy,bmesh,json,math
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector
folder=Path(__file__).resolve().parent
search=json.loads((folder/'P11_足缘移重搜索结果.json').read_text(encoding='utf8'))
def R(w,t):
 from mathutils import Quaternion
 return np.array(Quaternion(Vector(w),float(t)).to_matrix())
names=['PTK79_ClawRootReprofile_SkinCandidate','05c_FrontClaw_Mirrored_Planted','06a_RearLeg_Right_Teardrop_Orange','06b_RearLeg_Left_Teardrop_Orange']
points=[]
for n in names:
 o=bpy.data.objects[n];points.append(np.array([tuple(o.matrix_world@v.co)for v in o.data.vertices]))
np.savez(folder/'P12_整足原网格输入.npz',**{f'foot{i}':p for i,p in enumerate(points)})
out=[]
for row in search['attempts']:
 if not row['passed_endpoint_necessary_checks']:continue
 h=np.array(row['hips_design_mm']);k=np.array(row['knees_mm']);a=np.array(row['knee_axes_design']);x=np.array(row['design_pose_14']);B=R(x[3:6]/np.linalg.norm(x[3:6]),np.linalg.norm(x[3:6]));t=x[:3];z=[]
 for i in range(4):
  p=points[i].copy()
  if i>=2:p=(R([0,0,1],math.radians(row['layout_rear_offset_deg']*(-1 if i==2 else 1)))@(p-h[i]).T).T+h[i]
  H=R([0,0,1],x[6+i]);K=R(a[i],x[10+i]);p=(B@((H@((K@(p-k[i]).T).T+k[i]-h[i]).T).T+h[i]).T).T+t
  z.append({'mesh':names[i],'min_z_mm':float(p[:,2].min())})
 out.append({'released':row['released_foot'],'axis_design_mode':row['axis_design_mode'],'whole_mesh_ground':z})
(folder/'P12_整足接地结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(out,ensure_ascii=False),flush=True)
