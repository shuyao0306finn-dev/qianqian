from pathlib import Path
exec(Path('P1227.py').read_text(encoding='utf-8-sig').split("out={}\nfor args")[0])
base=np.load('P1234.npz')['dt'];T=np.r_[0,base.cumsum()]
cases=np.loadtxt('P1236.csv',skiprows=1,delimiter=',')
def stop(d,k):
 _,j,i,wait,dur,_,_=cases[k];j=int(j);i=int(i)
 t=T[:i+1].copy()
 t[j:]=T[j]+dur*(1-np.sqrt(np.maximum(0,1-(T[j:i+1]-T[j])/(T[i]-T[j]))))
 x=d['X'][:i+1];l=d['L'][:i+1]
 return np.vstack([x,x[-1],x[-1]]),np.r_[l,-1,-1],np.r_[np.diff(t),.05,.5]
if __name__=='__main__':
 out={}
 exec(fn.replace('(3,6)','(6,)').replace('(0,1,2)','(0,)').replace('P1126.json','P1237.json'))
 for k in [258,380]:
  for tag in ['1047_4','1046_3','1047_2','1047_1','1046_4','1046_0','1046_1','1046_2','1047_3','1047_0']:
   d=np.load('P1226_P1220_'+tag+'_1.npz');x,l,dt=stop(d,k)
   if tag=='1047_4':np.savez('P1237_'+str(k)+'.npz',X=x,L=l,dt=dt)
   evaluate(str(k)+'_'+tag,x,l,dt,contact(x)[0])
