from pathlib import Path
exec(Path('P754.py').read_text(encoding='utf-8-sig').split("if __name__")[0].replace('P751.json','P990.json'))
def split(a):
 link={}
 for i,row in enumerate(a):
  for p in row:link.setdefault(tuple(p.round(6)),[]).append(i)
 unseen=set(range(len(a)))
 while unseen:
  cur=[unseen.pop()];found=[]
  while cur:
   i=cur.pop();found.append(i)
   for p in a[i]:
    for j in link[tuple(p.round(6))]:
     if j in unseen:unseen.remove(j);cur.append(j)
  yield a[found]

exec(Path('P441.py').read_text(encoding='utf-8-sig').split('XX=')[0])
d=json.loads(Path('P990.json').read_text())
exec("def area(a):\n"+Path('P851.py').read_text(encoding='utf-8-sig').split("[:,:,[0,2]]")[1].split("out={}")[0])
X=np.array(json.loads(Path('P861.json').read_text())['X']);N=np.array(json.loads(Path('P865trace.json').read_text())['normals'])
out={}
for i,name in enumerate(['P289_0','P340_Arc']):
 t=mesh(name);p=[];F=[];rows=[]
 for x,R in zip(X,N):
  B,H,K=mats(x);world=coords(x,sole(x,full))[i]
  p.append(H[i].T@(B.T@(world-x[:3])-hp[i])+hp[i]);F.append(H[i].T@B.T@[0,0,R[i]])
 F=np.array(F)
 for y in -np.arange(24.01,37.02,.25):
  a=cut(t,np.array([0,1,0]),y)[:,:,[0,2]]
  groups=[v for v in split(a) if 66<abs(v[:,0,0].mean())<84 and 40<v[:,0,1].mean()<56 and np.ptp(v[:,0,1])<16 and len(v)>3]
  if len(groups)!=1:continue
  A,c,B,P=area(groups[0]);M=np.cross(np.array(p)-[c[0],y,c[1]],F)
  stress=(M[:,[2,0]]*[1,-1])@np.linalg.inv(B)@P.T+F[:,1:2]/A
  peak=abs(stress).max(1);k=int(peak.argmax())
  rows.append([round(float(v),4)for v in [y,A,k+1,peak[k],np.max(abs(M[:,1])),*c]])
 out[name]=rows
Path('P992.json').write_text(json.dumps(out))
