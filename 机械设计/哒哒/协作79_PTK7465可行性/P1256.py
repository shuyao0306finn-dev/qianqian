from P1253 import *
trim=np.deg2rad(np.loadtxt('P1255.csv',delimiter=',',skiprows=1)[:,1:5])
src=Path('P1253.py').read_text(encoding='utf-8-sig').split("if __name__")[0].replace('x=x[stops];','x=x[stops].copy();x[:,10:]+=offset;').replace("['now','kit']","['now']").replace("['raw','comp']","['raw']")
exec(src)
results=[]
for d in [.5,.25]:
 for adj in [1,0]:
  f=[]
  for a in test():
   offset=trim*adj
   x,P,B,L,N,*_=get(*a)
   for direction in [-1,1]:
    offset=trim*adj+direction*np.sign(L*N)*np.deg2rad(d)
    r=worst(a)[0]['nowraw']
    f.append(np.stack([(r[...,0]-h*r[...,3]).min((0,2)) for h in [0,.05]]))
  z=np.min(f,0)
  results.extend(z)
  with open('P1256.txt','a') as fo:print(d,adj,z.min(1), (z<=0).sum(1),z.max(1),file=fo)
np.savetxt('P1256.csv',np.c_[stops,np.array(results).T],delimiter=',',fmt='%.8f',header='hold,'+','.join(d+s+h for d in ['050','025'] for s in ['_trial','_old'] for h in ['_flat','_h05']),comments='')
