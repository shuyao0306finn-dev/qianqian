from pathlib import Path
exec(Path('P1305.py').read_text(encoding='utf-8-sig').split('pts=np.mgrid')[0])
skip=('P1275_出线','E15','P1275_UBEC','P1302_band','P1302_lock','P1302_VIN','S71_Upper','P1289_输出线束试排_0')
zones=np.array(json.loads(Path('P1144zones.json').read_text()))[1:]
zones[4,:3]=[-19,11,78];zones[5]=[14,11,78,30,16,6]
R=np.load('P1306.npy')
for i in range(8):
 c=np.array([2,-7,81])+[0,-max(0,i-1),1.5*(i+1)]
 b,v=box(c,np.array([43,17,7]))
 print('BOARD',i+1,[k for k,t,_,_ in objs if not k.startswith(skip) and b.overlap(t)])
for j,arr in enumerate(R):
 x=arr.reshape(-1,3);dist={}
 for i,t in enumerate(zones):
  dist['zone'+str(i+1)]=np.linalg.norm(np.maximum(0,abs(x-t[:3])-np.array(t[3:])/2),axis=1)
 for name,b,l,u in objs:
  if name.startswith(skip) or j==2 and name.startswith('P1275_磁'):continue
  h=np.linalg.norm(np.maximum(0,np.maximum(l-x,x-u)),axis=1)
  if h.min()>6:continue
  dist[name]=h if name.startswith(('E','P1275')) else np.array([b.find_nearest(Vector(v))[3] for v in x])
 print('wire',j,sorted([(round(float(z.min()),3),k,int(z.argmin()//101+1))for k,z in dist.items()])[:4])
