from pathlib import Path
exec(Path('P1292.py').read_text(encoding='utf-8-sig').split('for k,t,l,u in objs:')[0])
pts=np.mgrid[-44:17,-43:6,48:89].reshape(3,-1).T
d=np.full(len(pts),7.)
zones=np.array(json.loads(Path('P1144zones.json').read_text()))[1:]
zones[4,:3]=[-19,11,78];zones[5]=[14,11,78,30,16,6]
for t in zones:
 d=np.minimum(d,np.linalg.norm(np.maximum(0,abs(pts-t[:3])-np.array(t[3:])/2),axis=1))
for name,b,l,u in objs:
 if name.startswith(('P1275_出线','E15')):continue
 h=np.linalg.norm(np.maximum(0,np.maximum(l-pts,pts-u)),axis=1)
 if name.startswith(('E','P1275')):d=np.minimum(d,h);continue
 for i in np.flatnonzero((h<d)&(d>.65)):
  hit=b.find_nearest(Vector(pts[i]),float(d[i]))
  if hit[0] is not None:d[i]=hit[3]
np.save('P1293.npy',d.reshape(61,49,41))
