from P1190 import *
from scipy.ndimage import gaussian_filter1d
sub=code('倾身修正')
exec(sub[sub.index("g=read('P1061"):sub.index("def evaluate")])
def change(X,P,extra):
 B,H,K=mats(X)
 attached=mv(tr(K),mv(tr(H),mv(tr(B[:,None]),P-X[:,None,:3])-hp)+hp-kp)+kp
 tilt=Rotation.from_rotvec(np.deg2rad(extra))*Rotation.from_matrix(B)
 def pose(y):
  rv=Rotation.from_rotvec(y[:,3,None]*[0,0,1])*tilt
  return np.c_[X[:,:3]+y[:,:3],rv.as_rotvec(),X[:,6:]+y[:,4:]]
 y=np.zeros((len(X),12))
 for _ in range(6):
  q=pose(y);p=foot(q,attached);err=P-p
  if abs(err).max()<1e-6:break
  jac=np.stack([((foot(pose(y+v),attached)-p)/1e-7).reshape(-1,12) for v in np.eye(12)*1e-7],axis=2)
  y+=np.linalg.solve(jac,err.reshape(-1,12,1))[:,:,0]
 assert abs(err).max()<1e-5
 return q
def solve(X):
 B,H,K=mats(X);C=np.tile(cg,(len(X),1,1))
 for j,r in enumerate(rows):
  group=r['group']
  if group!='body':
   i=int(group[-1]);v=cg[j]
   if group.startswith('knee'):v=mv(K[:,i],v-kp[i])+kp[i]
   C[:,j]=mv(H[:,i],v-hp[i])+hp[i]
 C=mv(B[:,None],C)+X[:,None,:3]
 G=[]
 for i,hull in enumerate(full):
  v=(hull-kp[i])@tr(B@H[:,i]@K[:,i])+mv(B,mv(H[:,i],kp[i]-hp[i])+hp[i])[:,None,:]+X[:,None,:3]
  G.append(v[np.arange(len(v)),v[:,:,2].argmin(1)])
 return C,np.stack(G,axis=1)
def score(X,L,dt):
 C,P=solve(X);E=edges(P,L);B=mats(X)[0]
 def cf(p):
  a=acc(p,dt)+[0,0,9806.65]
  q=p[:,:,:2]*a[:,:,2:]-p[:,:,2:]*a[:,:,:2]
  return -(E[:,:,:2]@q.transpose(0,2,1)+E[:,:,2:]*a[:,None,:,2]),a[:,None,:,2]
 V,F=cf(C);t=V@nom/(F@nom);alt=[]
 for i,o in enumerate(rows):
  n=o['name']
  if not n.startswith(('E02','W')):continue
  z=corners*(2 if n.startswith('E02') else ([25,25,10]if n=='Wout'else 6))
  if n=='W1':z=np.vstack([z,z+[-3,15,3]])
  alt.append((i,*cf(C[:,i:i+1]+z@tr(B))))
 for _ in range(5):
  g=V-F*t[:,:,None];f=np.broadcast_to(F,g.shape).copy()
  for i,v,b in alt:
   z=v-b*t[:,:,None];g[:,:,i]=z.min(2);f[:,:,i]=np.take_along_axis(np.broadcast_to(b,v.shape),z.argmin(2)[:,:,None],2)[:,:,0]
  w=np.where(g<0,hi,lo);t+=(w*g).sum(2)/(w*f).sum(2)
 return t.min(1),P
for j,r in enumerate(rows):
 if r['name'].startswith(('HW_11','P20_PTK_')):lo[j]-=2.5
if __name__=='__main__':
 rep={}
 for tag in ['1047_1','1047_3','1046_3']:
  d=np.load('P1124_'+tag+'.npz');X=d['X'];P=d['P'];L=d['L'];dt=d['dt']/np.load('P1184.npz')['speed']
  sc=[]
  for a in [[0,0,0],[.12,0,0],[0,.12,0]]:
   q=change(X,P,np.tile(a,(len(X),1)));t,_=score(q,L,dt);sc.append(t)
  m=np.minimum.reduce(sc[0][:-1].reshape(3,-1));r=[]
  for k in range(0,312,13):
   j=m[k:k+13].argmin()+k;u=np.argmin(sc[0][j:936:312])*312+j
   if m[j]<2:r.append([int(j),*(round(t[u],3)for t in sc),np.degrees(X[u,8:10]).round(2).tolist()])
  rep[tag]=r;Path('P1192.json').write_text(json.dumps(rep))
