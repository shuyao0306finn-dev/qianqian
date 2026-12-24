from pathlib import Path
exec(Path('P1024.py').read_text(encoding='utf-8-sig').split('r={}')[0])
out=[]
for t in [1039,1040]:
 for i in range(5):
  d=dict(np.load(f'P{t}_v_{i}.npz'))
  a=robust(d).min(1);d['dt']*=10000;b=robust(d).min(1)
  ix=np.where(a<.5)[0]
  out.append([t,i,round(a.min(),3),round(b.min(),3),np.unique(ix%312).tolist()])
put('P1043',out)
