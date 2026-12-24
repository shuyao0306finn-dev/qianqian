from pathlib import Path
exec(Path('P1273.py').read_text(encoding='utf-8-sig').split('  p=[]')[0]+'  break')
pts=np.mgrid[-43:44,-36:23,65:88].reshape(3,-1).T
d=np.full(len(pts),8.)
for t in [a,m,n]+[v for i,v in enumerate(zones) if i not in [4,5]]:
 d=np.minimum(d,np.linalg.norm(np.maximum(0,abs(pts-t[:3])-np.array(t[3:])/2),axis=1))
for name,b,l,u in objs:
 if name in skip:continue
 h=np.linalg.norm(np.maximum(0,np.maximum(l-pts,pts-u)),axis=1)
 if name.startswith('E'):d=np.minimum(d,h);continue
 for i in np.flatnonzero((h<d)&(d>.65)):
  hit=b.find_nearest(Vector(pts[i]),float(d[i]))
  if hit[0] is not None:d[i]=hit[3]
np.save('P1279.npy',d.reshape(87,59,23))
