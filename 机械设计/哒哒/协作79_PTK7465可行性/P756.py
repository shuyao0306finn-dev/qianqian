from P754 import *
o=[]
for name,sg in [('P340_Arc',-1),('P289_0',1)]:
 t=mesh(name)
 for y in np.arange(-20.01,-43,-1):
  a=cut(t,np.array([0,1,0]),y)
  a=a[(a[:,:,2].max(1)>40)&(abs(a[:,:,0]).min(1)>63)]
  if len(a):
   p=a.reshape(-1,3)[:,[0,2]]
   o.append(f'{int(y)} {p.min(0).round(2)} {p.max(0).round(2)}')
Path('P756.txt').write_text('\n'.join(o))
