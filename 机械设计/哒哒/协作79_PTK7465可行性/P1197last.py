from P1192 import *
rep=read('P1197.json')
for f in sorted(Path.cwd().glob('P1195_1047_4.npz')):
 d=np.load(f);X=d['X'];P=d['P'];L=d['L'];dt=d['dt'];u=np.arange(len(dt))%312
 def ramp(a,b):
  h=np.clip((u-a)/(b-a),0,1);return h*h*h*(10+h*(-15+6*h))
 dt=dt*(1+.37*(ramp(74,88)-ramp(103,116)))
 t,G=score(X,L,dt)
 rep[f.stem]=[t.min(),int(t.argmin()),dt.sum(),np.degrees(abs(X[312:625,6:]-X[:313,6:])).max(),np.degrees(abs(X[624:,6:]-X[:313,6:])).max(),np.min(G[np.arange(len(L))[L>=0],L[L>=0],2])]
 np.savez_compressed(f.stem.replace('1195','1197')+'.npz',X=X,P=P,L=L,dt=dt)
 Path('P1197.json').write_text(json.dumps(rep))

