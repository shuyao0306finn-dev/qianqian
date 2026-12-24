from P1253 import *
import P1254 as opt
args=list(test())
orig=[get(*a) for a in args]
w=np.mean([v[3]*v[4] for v in orig],axis=0)
trim=-opt.forces(.5,0)[1][:,None]*w/(w*w).sum(1)[:,None]
src=Path('P1253.py').read_text(encoding='utf-8-sig').split("if __name__")[0].replace('x=x[stops];','x=x[stops].copy();x[:,10:]+=offset;').replace("['now','kit']","['now']").replace("['raw','comp']","['raw']")
exec(src)
results=[]
for offset in [trim*0,trim]:
 stats=[];moves=[];switch=[]
 for arg,o in zip(args,orig):
  x,P,B,L,N,*_=get(*arg)
  a=worst(arg)[0]['nowraw']
  g=a[...,4]
  moves.append(np.linalg.norm((P-o[1])[:,:,:2],axis=2).max())
  vals=[]
  for deg,h in [(0,0),(.25,.05),(.5,0),(.5,.05),(.75,0)]:
   dif=[P*0]
   for sign in [-1,1]:
    y=x.copy();y[:,10:]+=sign*np.deg2rad(deg)
    dif.append(contact(y)[0]-P)
   if deg==.5:switch.append(np.linalg.norm(np.array(dif)[...,:2],axis=-1).max())
   z=np.array(dif)[...,2]*N
   v=np.where(g>0,z.max(0).sum(1)[:,None],z.min(0).sum(1)[:,None])
   vals.append((a[...,0]-g*v-h*a[...,3]).min((0,2)))
  stats.append(vals)
 f=np.min(stats,0)
 results.append(f)
 with open('P1255.txt','a') as fo:print(abs(np.rad2deg(offset)).max(),max(moves),max(switch),f.min(1), (f<=0).sum(1),stops[f[2]<=0],file=fo)
np.savetxt('P1255.csv',np.c_[stops,np.rad2deg(trim),results[0].T,results[1].T],delimiter=',',fmt='%.8f',header='hold,k0_deg,k1_deg,k2_deg,k3_deg,'+','.join(s+k for s in ['old_','trial_'] for k in ['ideal','025_h05','050','050_h05','075']),comments='')
