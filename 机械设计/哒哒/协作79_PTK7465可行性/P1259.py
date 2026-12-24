from P1253 import *
src=Path('P1253.py').read_text(encoding='utf-8-sig').split("if __name__")[0].replace('x=x[stops];','x=x[stops].copy();x[:,10:]+=offset;')
exec(src)
vals=[]
for signs in itertools.product([-1,1],repeat=4):
 offset=np.deg2rad(.5)*np.array(signs)
 for a in test():
  x,P,B,L,N,Q,R,A,coef,base=get(*a)
  p=P[:,:,:2]
  order=np.argsort(np.arctan2(*(p-p.mean(1,keepdims=True))[:,:,::-1].transpose(2,0,1)),axis=1)
  p=p[np.arange(len(p))[:,None],order]
  v=np.roll(p,-1,axis=1)-p
  u=v[:,:,::-1]*[-1,1]/np.linalg.norm(v,axis=2,keepdims=True)
  t=(u*p).sum(2)
  assert (u@p.transpose(0,2,1)-t[:,:,None]).min()>-1e-6
  e=u@(A[:,1:,:-4]/.00980665)-t[:,:,None]
  for i,o in enumerate(rows[:-4]):
   k=o['name']
   if not k.startswith(('E02','W')):continue
   z=corners*(2 if k.startswith('E02')else ([25,25,10] if k=='Wout' else 6))
   if k=='W1':z=np.vstack([z,z+[-3,15,3]])
   e[:,:,i]+=(u@B[:,:2]@z.T).min(2)
  vals.append((e*np.where(e>0,lo[:-4],hi[:-4])).sum(2).min(1)/hi[:-4].sum())
f=np.min(vals,0)
np.savetxt('P1259.csv',np.c_[stops,f],fmt=['%d','%.6f'],delimiter=',',header='hold,lower_bound_hull_mm',comments='')
Path('P1259.txt').write_text(str([float(f.min()),int(stops[f.argmin()]),float(f.max()),len(vals)]))
