from P1231 import *
D=list(rerun())
N=len(D[0][2]);u=np.arange(N-1)%312+.5
def profile(a,b,c):
 def ramp(i,j):
  t=np.clip((u-i)/(j-i),0,1);return t*t*t*(10+t*(-15+6*t))
 return 1+a*(ramp(225,251)-ramp(270,301))-b*(ramp(83,117)-ramp(141,158))+c*(ramp(156,181)-ramp(201,219))
if __name__=='__main__':
 arr=np.array([np.max(abs(P[:,:,2]),1) for n,X,L,dt,P in D])
 mm=np.max(arr[:,:936].reshape(10,3,312),axis=(0,1))
 stance=np.all([L[:936].reshape(3,312)<0 for n,X,L,dt,P in D],axis=(0,1))
 o={'windows':[[int(a[0]),int(a[-1]),int(a[mm[a].argmin()]),float(mm[a].min()),float(mm[a].max())]for a in np.split(np.where(stance)[0],np.where(np.diff(np.where(stance)[0])>1)[0]+1)]}
 for a,b,c in [(.45,.24,.1),(.55,.33,.13),(.6,.4,.15)]:
  sta=[]
  for n,X,L,dt,P in [D[4],D[9],D[1]]:
   t=dt*profile(a,b,c);v=bounds(build(X,L,t,P),0,t)
   sta.append([float(t.sum()),v.min(1).round(3).tolist(),v.argmin(1).tolist(),float(np.degrees(abs(np.diff(X[:,6:],axis=0))/t[:,None]).max())])
  o[str((a,b,c))]=sta
  Path('P1233.json').write_text(json.dumps(o))
