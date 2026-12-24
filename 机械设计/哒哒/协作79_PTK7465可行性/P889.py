from pathlib import Path
exec(Path('P441.py').read_text(encoding='utf-8-sig').split('XX=')[0])
from P851 import calc
out={}
for case in [701,861]:
 d=json.loads(Path('P%d.json'%case).read_text());X=np.array(d['X']);N=np.array(json.loads(Path('P%dtrace.json'%(725 if case==701 else 865)).read_text())['normals'])
 p=[];F=[]
 for x,R in zip(X,N):
  B,H,K=mats(x);world=coords(x,sole(x,full))[1]
  p.append(H[1].T@(B.T@(world-x[:3])-hp[1])+hp[1]);F.append(H[1].T@B.T@[0,0,R[1]])
 for y in [-27.01,-30.01]:
  for name in ['P340_Arc','new']:
   A,c,B,P=calc(name,y);M=np.cross(np.array(p)-[c[0],y,c[1]],F)
   stress=(M[:,[2,0]]*[1,-1])@np.linalg.inv(B)@P.T+np.array(F)[:,1:2]/A
   peak=abs(stress).max(1);k=int(peak.argmax())
   out[f'{case}_{name}_{y}']=dict(area=A,I=B[1,1],W=1/max(abs(P@np.linalg.inv(B)[:,1])),frame=k+1,force=N[k,1],moment=M[k].tolist(),sigma=peak[k])
save('P889.json',out)
