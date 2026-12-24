from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
import numpy as np
def pts(o):return np.array([list(o.matrix_world@v.co)for v in o.data.vertices])
def axes(i):
 h=next(o for o in obs if 'HornPlan' in o.name and o.name.endswith(str(i)))
 shaft=D['P20_PTK_%d_SHAFT'%i]
 p=pts(h);c=pts(shaft).mean(0);a=p[:42];b=p[42:];n=b.mean(0)-a.mean(0);n/=np.linalg.norm(n)
 if np.dot(n,p.mean(0)-pts(D['P20_PTK_%d_BODY'%i]).mean(0))<0:n=-n
 u=p.mean(0)-c;u-=n*np.dot(n,u);u/=np.linalg.norm(u)
 return h,shaft,c,np.array([u,np.cross(n,u),n]).T
out={};ts={o:geo(o)for o in obs}
for i in range(4):
 h,sf,c,R=axes(i)
 o=D[['P289_2','P170_FrontLower_1','P316_Rear_2','P316_Rear_3'][i]]
 m=o.data;m.calc_loop_triangles()
 p=(pts(o)-c)@R;f=np.array([list(t.vertices)for t in m.loop_triangles]);t=p[f];t=t[(t[:,:,1].min(1)<.013)&(t[:,:,1].max(1)>.013)]
 out[str(i)]=t.tolist()
 results={}
 for a in obs:
  if a==h or a==sf:continue
  for radius in [0,.5,1,1.5,1.9,2.00]:
   for j in range(48):
    w=j*math.pi/24
    p=Vector(c+R@np.array([radius*math.cos(w),radius*math.sin(w),1.63]))
    d=ts[a].ray_cast(p,Vector(R[:,2]),75)[3]
    if d!=None:results[a.name]=min(results.get(a.name,100),round(d,4))
 print(i,results)
for o in obs:
 if 'Hip_F' in o.name:
  t=ts[D['S71_UpperShell_InternalSeat_CandidateA']]
  values=[]
  for v in pts(o):
   q,n,_,d=t.find_nearest(Vector(v))
   if d<.9:values.append([d,t.ray_cast(q-n*.002,-n,10)[3]])
  print(o.name,min(v[0]for v in values),min(v[1]for v in values if v[1]!=None))
for o in obs:
 if o.name.startswith(('C71_DFR','E16_DFR','S71_','HW_11_MG90S_Hip_FL')):
  m=o.data;m.calc_loop_triangles();t=pts(o)[np.array([list(t.vertices)for t in m.loop_triangles])]
  if 'DFR'in o.name:u=t[:,:,0]-5.01
  else:u=t[:,:,2]-66.753
  out[o.name]=t[(u.min(1)<0)&(u.max(1)>0)].tolist()
Path('P951.json').write_text(json.dumps(out))
