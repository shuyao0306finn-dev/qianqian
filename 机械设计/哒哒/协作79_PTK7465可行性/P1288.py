from pathlib import Path
exec(Path('P1279.py').read_text(encoding='utf-8-sig').split('pts=np.mgrid')[0])
parts=json.loads(Path('P1287.json').read_text())
results=[]
for j,arr in enumerate(parts):
 x=np.array(arr);dist={}
 for i,t in enumerate([m,n]+[v for i,v in enumerate(zones) if i not in [4,5]]):
  dist['zone'+str(i)]=float(np.linalg.norm(np.maximum(0,abs(x-t[:3])-np.array(t[3:])/2),axis=1).min())
 for name,b,l,u in objs:
  if name in skip:continue
  r=np.min(np.linalg.norm(np.maximum(0,np.maximum(l-x,x-u)),axis=1))
  if r>6:continue
  dist[name]=float(r) if name.startswith('E') else min(b.find_nearest(Vector(v))[3] for v in x)
 results.append([sorted(dist.items(),key=lambda t:t[1])[:4],float(np.linalg.norm(np.diff(x,axis=0),axis=1).max())])
Path('P1288.json').write_text(json.dumps(results,ensure_ascii=False),encoding='utf8')

