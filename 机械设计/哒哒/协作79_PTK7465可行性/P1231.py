from pathlib import Path
exec(Path('P1227.py').read_text(encoding='utf-8-sig').split("out={}\nfor args")[0])
from P1192 import solve
def build(X,L,dt,P):
 C=solve(X)[0];E=edges(P,L);B=Rotation.from_rotvec(X[:,3:6]).as_matrix()
 def coeff(p):
  d=np.diff(p,axis=0)/dt[:,None,None];a=acc(p,dt);v=(np.vstack([d[:1],d])+np.vstack([d,d[-1:]]))*.5
  def m(a):
   return a[:,:,2:]*(-(E[:,:,:2]@p[:,:,:2].transpose(0,2,1)+E[:,:,2:])).transpose(0,2,1)+p[:,:,2:]*(E[:,:,:2]@a[:,:,:2].transpose(0,2,1)).transpose(0,2,1)
  return np.stack([m(np.broadcast_to([0,0,1],p.shape)),m(a/9806.65),m(v/9806.65)],-1).transpose(0,2,1,3),np.stack([np.ones_like(p[:,:,2]),a[:,:,2]/9806.65,v[:,:,2]/9806.65],-1)
 alt=[]
 for i,o in enumerate(rows):
  k=o['name']
  if not k.startswith(('E02','W')):continue
  z=corners*(2 if k.startswith('E02') else ([25,25,10]if k=='Wout' else 6))
  if k=='W1':z=np.vstack([z,z+[-3,15,3]])
  alt.append((i,*coeff(C[:,i:i+1]+z@B.transpose(0,2,1))))
 return coeff(C),alt
def bounds(data,target,dt):
 (M,F),alts=data;A=M-target*F[:,None,:,:];Z=[(i,v-target*b[:,None,:,:]) for i,v,b in alts]
 # For each mass and wire corner, min over support inequalities at rest and unit speed.
 def lower(x,r):
  def dot(U):return U[...,0]+x*U[...,1]+r*U[...,2]
  g=dot(A)
  for i,V in Z:g[:,:,i]=dot(V).min(2)
  w=g*np.where(g<0,hi,lo)
  return np.minimum(w.sum(2),w[:,:,:-4].sum(2)).min(1)/nom.sum()
 return np.array([lower(x,r) for x in (0,1) for r in (0,-3.334,3.334)])
if __name__=='__main__':
 a=[]
 for n,X,L,dt,P in rerun():
  data=build(X,L,dt,P)
  a.append(bounds(data,0,dt))
  np.savez('P1231.npz',S=a,L=L,dt=dt)
  m=np.min(a,0)
  Path('P1231.json').write_text(json.dumps([len(a),[(s.min(),int(s.argmin()),int((s<1).sum()))for s in m]]))
