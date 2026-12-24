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
vol[np.isin(vol,[i for i,k in enumerate(names)if k.startswith("HW_")])]=0
with open('P1066.txt','w')as f:
 for x,y,z in hp:
  for dy in [-5.6,5.6]:
   print('axis',x,y,dy,file=f)
   for dx,yy,h,H in [(6.135,11.36,35.5,59.72),(6.135,16.195,52.8,55.43),(5,5,59.72,67.25)]:
    k=y+dy if yy>6 else y
    print(count(vol[box((x-dx,k-yy,h),(x+dx,k+yy,H))]),file=f)
  for z in [27,29,31,32,33,34,35,36,67,68.5,70,71,72,73,74,75,76]:
   ar=vol[box((x-8,y-8,z),(x+8,y+8,z))]
   print(z,[(str(names[i])[:5],round(np.min(np.linalg.norm(np.argwhere(ar==i)-16,axis=1))*.5,2))for i in np.unique(ar)if i],end=' ',file=f)
  print(file=f)
 print([r for r in rd('P999')['rows']if r['name'].startswith(('Unrouted','HW_11_MG90S_Hip_FR'))],file=f)
