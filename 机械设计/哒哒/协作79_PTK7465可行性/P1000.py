from pathlib import Path
import numpy as np,json,math
def rd(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
def put(n,d):Path(n+'.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
code=next(Path('.').glob('P347*.py')).read_text(encoding='utf-8-sig').split('def margins')[0].replace('P345_同版质量轴线足面输入','P998').replace('P346_当前装配质量与静载结果','P999')
exec(code)
src=Path("P438.py").read_text(encoding="utf-8-sig")
exec(src[src.index('def thin'):src.index('free=np')])
g=rd('P995all')
for row in geo['parts']:
 n=row['name']
 if row['kind']=='printed':
  assert abs(g['parts'][n]['vol']-row['volume_mm3'])<max(.01,row['volume_mm3']*2e-5)
data=rd('P880');X=np.array(data['X']);N=len(X)
for a in ['hp','kp']:assert np.max(abs(np.array(data[a])-globals()[a]))<1e-4
rec={}
for i in [*range(881,886),880]:
 a=rd(f'P886_{i}')if i!=880 else data
 Y=np.array(a['X']);L=np.array(a['leg'])
 cc=[];ee=[];ff=[]
 for k,x in enumerate(Y):
  ms=mats(x);c,_=mass_centers(x,ms)
  p=coords(x,sole(x,full));ids=[j for j in range(4) if L[k]!=j]
  eq=ConvexHull(p[ids,:2]).equations
  ee.append(np.vstack([eq,eq[:1]])[:4])
  cc.append(c);ff.append(p)
 np.savez_compressed(f'P1000_{i}.npz',X=Y,L=L,C=cc,E=ee,P=ff)
 turn=np.where(L[1:]!=L[:-1])[0]+1
 rec[i]=dict(changes=turn[turn<=312].tolist(),nz=np.max(abs(Y-X),axis=0).tolist(),end=Y[-1,:3].tolist())
put('P1000',rec)
