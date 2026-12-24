from pathlib import Path
import numpy as np,json
d=np.load('P1064.npz');vol=d['vol'];names=list(d['names'])
def put(n,x):Path(n+'.json').write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
def rd(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
def idx(a):return np.rint((np.array(a)+[120,100,0])*2).astype(int)
def xyz(a):return np.asarray(a)*.5-[120,100,0]
def box(p,q):
 a,b=idx(p),idx(q)
 return tuple(slice(l,h+1) for l,h in zip(a,b))
def count(a):
 k,v=np.unique(a,return_counts=True)
 return {str(names[i]):int(j)for i,j in zip(k,v)if i}
hp=np.array([r['hip_mm']for r in rd('P1061')['axes']])
with open("P1067.txt","w")as f:
 for x,y,z in hp:
  print(x,y,file=f)
  for h in np.arange(26,36,.5).tolist()+list(np.arange(67,73,.5)):
   ar=vol[box((x-8,y-8,h),(x+8,y+8,h))][:,:,0]
   q=np.unique(ar)
   print(h,' '.join(str(names[i])[:5]+str(np.round([np.min(np.linalg.norm(np.argwhere(ar==i)-16,axis=1))*.5,np.max(np.linalg.norm(np.argwhere(ar==i)-16,axis=1))*.5],1))for i in q if i),file=f)
