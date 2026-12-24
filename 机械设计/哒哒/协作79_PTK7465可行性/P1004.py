from pathlib import Path
exec(Path('P1003.py').read_text(encoding='utf-8-sig').split('out={}')[0])
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
def pace(name,limit):
 dt=np.array(rd("P1002")[name]['dt'])
 dt=np.maximum(dt,gaussian_filter1d(dt,1.3,mode='wrap'))
 history=[]
 for it in range(11):
  F,total,b,N,bot,top,R=state(dt);T,B,mu=angles(R,F,total)
  cmd=np.degrees(X[:,6:]);cmd[:,4:]-=np.degrees(T[:,4:]/2)
  acc=accel(cmd,dt)
  pk=abs(acc).max(1);peak=pk.max()
  history.append([dt.sum(),peak,int(pk.argmax())])
  if peak<limit:break
  a=np.sqrt(np.clip(pk/(limit*.955),1,2))
  slow=maximum_filter1d(np.maximum(a[1:],a[:-1]),3,mode='wrap')
  dt*=np.maximum(slow**.81,gaussian_filter1d(slow,2,mode='wrap'))
 return dict(dt=dt.tolist(),hist=history,metric=metrics(dt)[0],cases=assess(dt)['cases'],torques=T.tolist(),N=R.tolist())
out={}
for n,lim in [('1.8_0',4140),('1.45_0',4100),('1.8_0',3000)]:
 out[n+'_'+str(lim)]=pace(n,lim)
put('P1004',out)
