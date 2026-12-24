from P1216 import *
a=np.load('P1218_1047_0_0.4_1.22.npz')['X']-np.load('P1197_1047_0.npz')['X'][:313]
u=np.arange(313)/312;end=a[-1]-a[0];end[1]=0
a-=a[0]+(3*u*u-2*u*u*u)[:,None]*end
a=np.vstack([a,a[1:]+a[-1],a[1:]+2*a[-1]])
rep={}
for f in sorted(Path.cwd().glob('P1197_*.npz')):
 d=np.load(f);X=d['X'];P=d['P'];L=d['L'];dt=d['dt']
 for factor in [1,.55]:
  v=X+factor*a;t,G=score(v,L,dt)
  rep[f.stem+'_'+str(factor)]=[t.min(),int(t.argmin()),np.degrees(abs(v[:,8:10])).max(),v[0,1]-v[-1,1],drift(X,L),drift(v,L)]
  np.savez_compressed(f.stem.replace('1197','1220')+'_'+str(factor)+'.npz',X=v,L=L,P=G,dt=dt)
  Path('P1220.json').write_text(json.dumps(rep))
