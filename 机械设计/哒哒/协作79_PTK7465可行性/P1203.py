from P1190 import *
o={}
for f in sorted(Path.cwd().glob('P1197_*.npz')):
 d=np.load(f);X,L,P,dt=[d[k]for k in ['X','L','P','dt']]
 spans=np.split(np.arange(len(L)),np.flatnonzero(np.diff(L))+1)
 lift=[P[a,L[a[0]],2].max() for a in spans if L[a[0]]>=0]
 o[f.stem]=dict(peaks=lift,travel=(X[-1,:3]-X[0,:3]).tolist(),speed=float(np.linalg.norm(X[-1,:2]-X[0,:2])/dt.sum()),rate=abs(np.degrees(np.diff(X[:,6:],axis=0))/dt[:,None]).max(0).tolist(),stance=float(abs(P[:,:,2][np.arange(4)[None,:]!=L[:,None]]).max()))
Path('P1203.json').write_text(json.dumps(o))
