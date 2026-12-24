from pathlib import Path
exec(Path('P1356.py').read_text(encoding='utf-8-sig').split("if __name__")[0])
from P1192 import ka
for n in range(10):
 y=np.load('P1374_%d.npz'%n);X,L,h,P=[y[k] for k in ['X','L','dt','P']]
 for i in np.flatnonzero((L==1)&(np.roll(L,1)<0)):
  q=X[i:i+10];B,H,K=mats(q)
  axis=mv(B[:,None]@H,ka);center=mv(B[:,None],mv(H,kp-hp)+hp)+q[:,None,:3]
  t=np.r_[0,np.cumsum(h[i:i+9])]
  target=np.maximum(P[i:i+10,1,2],1.3+1.2*ramp(t/.085))
  target=target+(P[i:i+10,1,2]-target)*ramp((t-.04)/.035)
  for _ in range(4):
   new=contact(q)[0];lever=np.cross(axis,new-center)[:,:,2]
   q[:,11]+=(target-new[:,1,2])/lever[:,1]
  P[i:i+10]=contact(q)[0]
  h[i-3:i+3]*=[1.08,1.32,1.66,1.35,1.17,1.05]
 np.savez_compressed('P1380_'+str(n)+'.npz',X=X,P=P,L=L,dt=h)

