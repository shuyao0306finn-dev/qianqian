from pathlib import Path
exec(Path('P441.py').read_text(encoding='utf-8-sig').split("XX=")[0])
for case in range(562,568):
 d=json.loads(Path(f'P568_{case}.json').read_text());X=np.array(d['X']);L=d['leg']
 C=np.array([mass_centers(x,mats(x))[0] for x in X])
 acc=np.diff(np.vstack([C[:1],C,C[-1:]]),n=2,axis=0)*110**2
 F=(acc+[0,0,9806.65])*nom[None,:,None]*1e-6
 total=F.sum(axis=1);Q=(C[:,:,:2]*F[:,:,2:3]-C[:,:,2:3]*F[:,:,:2]).sum(axis=1)/total[:,2:3]
 rec=[]
 for k,x in enumerate(X):
  ids=[u for u in range(4) if u!=L[k]]
  p=coords(x,sole(x,full));E=ConvexHull(p[ids,:2]).equations
  rec.append([k,L[k],min(-E[:,:2]@(nom@C[k,:,:2]/nom.sum())-E[:,2]),min(-E[:,:2]@Q[k]-E[:,2]),total[k,2]])
 save(f'P569_{case}',rec) if False else save(f'P569_{case}.json',dict(stat=min(rec,key=lambda v:v[2]),dyn=min(rec,key=lambda v:v[3]),neg=sum(bool(v[3]<0) for v in rec),minN=min(v[4] for v in rec),all=rec))


