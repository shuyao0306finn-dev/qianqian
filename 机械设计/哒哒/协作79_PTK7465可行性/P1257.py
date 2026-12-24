from P1253 import *
trim=np.deg2rad(np.loadtxt('P1255.csv',delimiter=',',skiprows=1)[:,1:5])
src=Path('P1253.py').read_text(encoding='utf-8-sig').split("if __name__")[0].replace('x=x[stops];','x=x[stops].copy();x[:,10:]+=offset;').replace("['now','kit']","['now']").replace("['raw','comp']","['raw']")
exec(src)
out=[]
for adj in [1,0]:
 f=[]
 for signs in itertools.product([-1,1],repeat=4):
  offset=trim*adj+np.deg2rad(.5)*np.array(signs)
  for a in test():
   r=worst(a)[0]['nowraw']
   f.append(np.stack([(r[...,0]-h*r[...,3]).min((0,2)) for h in [0,.05]]))
 z=np.min(f,0)
 out.extend(z)
 np.savetxt('P1257.csv',np.c_[stops,np.array(out).T],delimiter=',',fmt='%.8f',header='hold,trial_flat,trial_h05,old_flat,old_h05',comments='')
 with open('P1257.txt','a') as fo:
  print(adj,z.min(1),(z<=0).sum(1),stops[z[1]>0],file=fo)
  for h in [0,.03]:
   ok=plan[np.isin(plan[:,2],stops[z[1]>h])]
   ts=[]
   for k in range(936):
    p=ok[ok[:,1]>=k]
    if len(p):ts.append((T[p[:,1].astype(int)]+p[:,4]).min()-T[k])
   print(h,len(ts),np.mean(ts) if ts else None,max(ts,default=None),file=fo)
