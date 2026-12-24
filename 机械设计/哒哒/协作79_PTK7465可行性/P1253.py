from P1242 import *
from P1192 import mats,hp,kp,ka,mv
plan=np.loadtxt('P1247.csv',delimiter=',',skiprows=1)
stops=np.unique(plan[:,2]).astype(int)
def get(n,X,L,dt,P):
 x,l=extend(X,L);x=x[stops];assert (l[stops]<0).all()
 C=solve(x)[0];P=contact(x)[0]
 B,H,K=mats(x)
 axis=mv(B[:,None]@H,ka)
 center=mv(B[:,None],mv(H,kp-hp)+hp)+x[:,None,:3]
 lever=np.cross(axis,P-center)[:,:,2]
 Q=np.concatenate((np.ones((len(x),4,1)),P[:,:,:2]),2).transpose(0,2,1)
 N=np.linalg.svd(Q)[2][:,-1];N*=np.sign(N[:,0:1])
 R=np.linalg.pinv(Q)
 A=np.concatenate((np.ones(C.shape[:2]+(1,)),C[:,:,:2]),2).transpose(0,2,1)*.00980665
 coef=R@A
 base=coef[:,:,:-4]@nom[:-4]
 assert abs(Q@R-np.eye(3)).max()<1e-7
 return x,P,B,lever,N,Q,R,A,coef,base
def worst(args):
 x,P,B,L,N,Q,R,A,coef,base=get(*args)
 # mass distribution for min-norm reference plus worst wire and battery shifts
 worst=coef.copy()
 for i,o in enumerate(rows):
  k=o['name']
  if not k.startswith(('E02','W')):continue
  z=corners*(2 if k.startswith('E02')else ([25,25,10] if k=='Wout' else 6))
  if k=='W1':z=np.vstack([z,z+[-3,15,3]])
  worst[:,:,i]+=(R[:,:,1:]@B[:,:2]@z.T).min(2)*.00980665
 score=worst*np.where(worst>0,lo,hi)
 ans={}
 for mode in ['now','kit']:
  minF=score[:,:,:-4].sum(2) if mode=='now' else score.sum(2)
  for label in ['raw','comp']:
   result=[]
   for stiffness in itertools.product([1.6,2.4],repeat=4):
    c=L**2/(1000*np.array(stiffness))
    g=P[:,:,2].copy()
    if label=='comp':g-=L**2/2000*base
    d=(N**2*c).sum(1);G=N/d[:,None]
    M=np.eye(4)-G[:,:,None]*(N*c)[:,None,:]
    # mass transfer with fixed differential preload
    J=M@R;V=J@A
    for i,o in enumerate(rows):
     k=o['name']
     if not k.startswith(('E02','W')):continue
     z=corners*(2 if k.startswith('E02')else ([25,25,10] if k=='Wout' else 6))
     if k=='W1':z=np.vstack([z,z+[-3,15,3]])
     V[:,:,i]+=(J[:,:,1:]@B[:,:2]@z.T).min(2)*.00980665
    S=V*np.where(V>0,lo,hi)
    U=(S[:,:,:-4].sum(2) if mode=='now' else S.sum(2))-G*(N*g).sum(1)[:,None]
    nominal=(M@base[:,:,None])[:,:,0]-G*(N*g).sum(1)[:,None]
    slope=abs(G)*np.deg2rad(abs(L*N).sum(1)[:,None])
    floor=abs(G)*abs(N).sum(1)[:,None]
    result.append(np.stack([U,nominal,slope,floor,G],2))
   ans[mode+label]=np.stack(result)
 return ans,L,base
if __name__=='__main__':
 out={}
 for arg in test():
  R,L,b=worst(arg)
  np.savez_compressed('P1253_'+arg[0][-8:]+'.npz',stops=stops,lever=L,base=b,**R)
  out[arg[0]]={k:[float(a[:,:,:,0].min()),float(a[:,:,:,1].min()),float((a[:,:,:,0]-.5*a[:,:,:,2]).min())]for k,a in R.items()}
  Path('P1253.json').write_text(json.dumps(out))
