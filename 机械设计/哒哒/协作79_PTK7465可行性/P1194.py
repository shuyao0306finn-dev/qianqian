from P1192 import *
def profiles(X,b):
 u=np.arange(len(X))%312
 def ramp(start,end):
  t=np.clip((u-start)/(end-start),0,1)
  return t*t*t*(10+t*(-15+6*t))
 def band(a,b,c,d):return ramp(a,b)-ramp(c,d)
 a,c,e=b
 v=np.c_[0*u,-a*band(2,24,48,71)-c*band(95,118,138,154)-.048*band(65,93,105,130)+e*band(225,252,278,306)+.04*band(187,220,245,264),0*u]
 return v,1+.45*band(7,23,33,55)+.45*band(131,144,161,177)
def runone(tag,b):
 d=np.load('P1124_'+tag+'.npz');X=d['X'];P=d['P'];L=d['L'];dt=d['dt']/np.load('P1184.npz')['speed']
 extra,slow=profiles(X,b);q=change(X,P,extra);dt=dt*slow[:-1];t,G=score(q,L,dt);m=np.minimum.reduce(t[:-1].reshape(3,-1))
 return [[round(float(m[k:k+78].min()),3),int(m[k:k+78].argmin()+k)]for k in range(0,312,78)]+[np.degrees(abs(q[:,8:10])).max(0).round(3).tolist(),round(float(abs(G[:,:,2][np.arange(4)[None,:]!=L[:,None]]).max()),3),dt.sum()],dict(X=q,L=L,dt=dt,P=G)
if __name__=='__main__':
 r={}
 for b in [(.11,.19,.14),(.08,.235,.18)]:
  for tag in ['1047_1','1047_3','1046_0']:
   r[str(b)+tag]=runone(tag,b)[0]
   Path('P1194.json').write_text(json.dumps(r))
