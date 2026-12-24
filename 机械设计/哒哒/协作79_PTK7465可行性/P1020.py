from pathlib import Path
exec(Path('P1003.py').read_text(encoding='utf-8-sig').split('out={}')[0])
dt=np.load("P1013_v.npz")['dt']
F,total,b,N,bot,top,R=state(dt)
T,B,mu=angles(R,F,total)
a=np.array(rd('P1005')['base']['met']['hipBend'])
put('P1020force',dict(normals=R.tolist(),torques=T.tolist()))
code=Path('P996.py').read_text(encoding='utf-8-sig').replace('P865trace','P1020force').replace("40.02","37.02")
for ref,n in [('P990','P1020a'),('P994','P1020b')]:
 exec(code.replace('P994',ref).replace('P996',n),dict(__file__=__file__))
r={}
for key,val in rd("P1020a").items():
 u=rd("P1020b")[key]
 pairs=[(a,b)for a in val for b in u if a[0]==b[0]]
 r[key]=dict(count=len(pairs),old=max(pairs,key=lambda ab:ab[0][3]),new=max(pairs,key=lambda ab:ab[1][3]),worse=[p for p in pairs if p[0][3]<p[1][3]-.001])
put('P1020',r)
