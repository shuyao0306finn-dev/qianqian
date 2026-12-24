import numpy as np,json,itertools,traceback
from pathlib import Path
def read(n):return json.loads(Path(n+'.json').read_text())
def save(n,r):Path(n+'.json').write_text(json.dumps(r,indent=1))
d=read('P494path');X=np.array(d['X']);L=np.array(d['leg']);J,V,G=np.array(read('P494geom')).transpose(1,0,2)
z=np.where(L[:,None]==np.arange(4),np.maximum(0,G),0)
a=J*V
def mx(y):return float(np.max(np.abs(y)))
def solve(fps):
 r=read('P494_'+str(fps));a0=read('P496trace');N=np.array(a0['normals']);T=-2*np.radians(a0['bias_deg'])
 low=np.max(np.where(V>0,-N/V,-np.inf),1);high=np.min(np.where(V<0,-N/V,np.inf),1)
 swing=(L>=0) & ~np.isin(np.arange(len(L))%248,[108,216]);ii=np.where(swing)[0];jj=L[ii]
 def evaluate(offset,K,eps):
  u=np.sum(V*(z+J*(offset+T/K)),1);h=np.sum(a*a/K,1)
  delta=np.radians(eps)*np.sum(abs(a),1)
  lam=np.clip(np.stack([(-u-delta)/h,(-u+delta)/h]),low,high)
  R=N[None,:,:]+lam[:,:,None]*V
  assert R.min()>-1e-7
  contact=R[:,ii,jj].max(0)
  min3=np.where(np.arange(4)==jj[:,None],np.inf,R[:,ii,:]).min()
  return [mx(R-N),mx(contact),int((contact>.001).sum()),float(min3),float(R.max())],R
 cmd=-T/2
 rows={}
 for key,offset,K,eps in [('passive',0,2,0),('matched',cmd,2,0),('e1',cmd,2,.1),('e2',cmd,2,.2),('soft',cmd,1,0),('hard',cmd,4,0)]:
  rows[key],RR=evaluate(offset,K,eps)
  if key=='passive':passive=RR[0]
  if key=='matched':assert rows[key][0]<1e-6
 for tol in [0,.05,.1,.2]:
  results=[evaluate(cmd,2*(1+tol*np.array(s)),.1)[0] for s in itertools.product([-1,1],repeat=4)]
  rows['K'+str(tol)]=[float(f(np.array(results)[:,i]))for i,f in enumerate([max,max,max,min,max])]
 def speed(y):return [round(mx(np.degrees(np.diff(y,n=i,axis=0)))*fps**i,3)for i in (1,2,3)]
 out=dict(rate=fps,rows=rows,delta=mx(np.degrees(cmd)),raw=speed(X[:,10:]),biased=speed(X[:,10:]+cmd),maxNm=max(r['Nm']),mu=r['mu'],margin=r['margin'],budget=r['allowed_mm'])
 if fps==105:save('P497trace',dict(target=N.tolist(),passive=passive.tolist(),bias_deg=np.degrees(cmd).tolist()))
 return out
try:
 save('P497',[solve(f) for f in [105]])
except:Path('P497err.txt').write_text(traceback.format_exc())




