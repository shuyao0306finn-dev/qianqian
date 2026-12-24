from P1234 import *
T=np.r_[0,np.cumsum(np.tile(np.load("P1234.npz")['dt'][:312],4))]
def extend(X,L):
 # carry the last complete cycle forward in XY/yaw, anchored on the endpoint
 Y=X[625:].copy();yaw=(Rotation.from_rotvec(X[-1,3:6])*Rotation.from_rotvec(X[624,3:6]).inv()).as_rotvec()[2]
 rot=Rotation.from_rotvec([0,0,yaw])
 Y[:,:3]=rot.apply(Y[:,:3]-X[624,:3])+X[-1,:3]
 Y[:,3:6]=(rot*Rotation.from_rotvec(Y[:,3:6])).as_rotvec()
 return np.vstack([X,Y]),np.r_[L,L[625:]]
def schedule(minimum):
 valid=np.zeros(len(T),bool)
 for a,b in [(8,26),(84,90),(142,151),(167,171),(221,227),(286,289)]:
  valid|=(np.arange(len(T))%312>=a)&(np.arange(len(T))%312<=b)
 wins=np.flatnonzero(valid)
 data=[]
 for k in range(936):
  i=wins[np.searchsorted(T[wins],T[k]+minimum/2)]
  j=np.searchsorted(T,T[i]-minimum/2,side='right')-1
  data.append((k,j,i,T[j]-T[k],2*(T[i]-T[j]),2*T[i]-T[j]-T[k]))
 return np.array(data)
def index(i,j):
 old=np.arange(j,i+1);t=T[old]-T[j];d=t[-1]
 elapsed=2*d*(1-np.sqrt(np.maximum(0,1-t/d)))
 t=np.r_[T[j-1]-T[j] if j else -T[1],elapsed,2*d+.05,2*d+.55]
 w=np.r_[max(j-1,0),old,i,i]
 return w,np.diff(t)
def check(n,X,L,dt,P):
 X,L=extend(X,L)
 C=solve(X)[0];P=contact(X)[0]
 E=edges(P,L);B=Rotation.from_rotvec(X[:,3:6]).as_matrix()
 def evalblock(ind,dl,dr):
  def terms(p):
   a=2*((p[ind+1]-p[ind])/dr-(p[ind]-p[ind-1])/dl)/(dr+dl)+[0,0,9806.65]
   q=p[ind,:,:2]*a[:,:,2:]-p[ind,:,2:]*a[:,:,:2]
   return -(E[ind,:,:2]@q.transpose(0,2,1)+E[ind,:,2:]*a[:,None,:,2]),a[:,None,:,2]
  V,F=terms(C);alt=[]
  for i,o in enumerate(rows):
   k=o['name']
   if not k.startswith(('E02','W')):continue
   z=corners*(2 if k.startswith('E02') else ([25,25,10]if k=='Wout' else 6))
   if k=='W1':z=np.vstack([z,z+[-3,15,3]])
   alt.append((i,*terms(C[:,i:i+1]+z@B.transpose(0,2,1))))
  rr=[]
  for end in [-4,None]:
   t=V@nom/(F@nom)
   for _ in range(6):
    g=V-F*t[:,:,None];f=np.broadcast_to(F,g.shape).copy()
    for i,v,b in alt:
     z=v-b*t[:,:,None];g[:,:,i]=z.min(2);f[:,:,i]=np.take_along_axis(np.broadcast_to(b,v.shape),z.argmin(2)[:,:,None],2)[:,:,0]
    w=np.where(g<0,hi,lo);den=(w*f)[:,:,:end].sum(2);assert den.min()>0
    ch=(w*g)[:,:,:end].sum(2)/den;t+=ch
   assert abs(ch).max()<1e-5
   rr.append(t.min(1))
  return np.stack(rr,1)
 # expand each stop tail with its own repeated hold so finite differences never bridge tails
 inds=[];prev=[];nxt=[];bound=[]
 for j,i in pairs:
  w,d=index(i,j);inds.extend(w);prev.extend(np.r_[1,d]);nxt.extend(np.r_[d,1]);bound.append(len(inds))
 ix=np.array(inds);C=C[ix];B=B[ix];E=E[ix]
 ids=np.delete(np.arange(len(inds)),np.r_[np.array(bound)-1,0,np.array(bound[:-1])])
 vals=np.vstack([evalblock(u,np.array(prev)[u,None,None],np.array(nxt)[u,None,None]) for u in np.array_split(ids,len(ids)//1200+1)])
 v=np.minimum.reduceat(vals,np.r_[0,np.array(bound[:-1])-2*np.arange(1,len(bound))])
 return v,abs(P[np.array(pairs)[:,1],:,2]).max(1)
if __name__=='__main__':
 sched={h:schedule(h)for h in [.3,.2,.14]}
 pairs=sorted({(int(j),int(i))for a in sched.values()for k,j,i,*rest in a})
 obj={'pairs':pairs,'cases':{}}
 for args in test():
  v,z=check(*args);obj['cases'][args[0]]=[v.tolist(),z.tolist()]
  Path('P1242.json').write_text(json.dumps(obj))
