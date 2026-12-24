from P754 import *
for k in ['P20_PTK_1_BODY','P340_Arc','S71_UpperShell_InternalSeat_CandidateA','P300_Joined']:
 t=mesh(k);out=[]
 for y in range(-20,-42,-2):
  a=cut(t,np.array([0,1,0]),y+.016);p=a.reshape(-1,3)
  pts=[]
  for b,c in a:
   pts.extend([b+(c-b)*u for u in np.linspace(0,1,61)])
  if not pts:continue
  w=np.array(pts);w=w[(w[:,2]>36)&(w[:,2]<55)&(abs(w[:,0]+69.4-.169*(y+19.35))<2.6)]
  out.append((y, np.round([w[:,2].min(),w[:,2].max()],2).tolist() if len(w)else []))
 with Path('P757.txt').open('a')as f:f.write(k+str(out)+'\n')
