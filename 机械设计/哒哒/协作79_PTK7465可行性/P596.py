from pathlib import Path
import sys,json
src=Path('P439.py').read_text(encoding='utf-8-sig').split("log=[]")[0]
exec(src)
idx=int(sys.argv[1]);out=[]
for dy in [2,1.5,2.5]:
 for a in [.4,.45,.5,.55,.6,.65,.7,.75,.8]:
  initial,finish=[(zero,stagger),(stagger,zero),(zero,zero)][idx]
  r=run(32,-dy,a,full,detail=True)
  if r['status']=='done' and r['hist'][-1][-1]<.0001:
   x=np.array([initial.tolist()]+[p['x']for p in r['path']]);r.update(X=x.tolist(),leg=[-1]+[p['leg']for p in r['path']])
   out.append([dy,a,*r['hist'][-1],float(abs(np.degrees(x[:,6:8])).max())])
   save(f'P596_{idx}_{len(out)}.json',r)
  save(f'P596_{idx}.json',dict(last=[dy,a],results=out))
