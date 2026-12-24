from P1192 import *
def pattern(X,b):
 u=np.arange(len(X))%312
 def ramp(start,end):
  t=np.clip((u-start)/(end-start),0,1)
  return t*t*t*(10+t*(-15+6*t))
 a,c,e=b
 return np.c_[0*u,-a*(ramp(0,23)-ramp(53,80))-c*(ramp(67,95)-ramp(142,171))+e*(ramp(151,181)-ramp(285,312)),0*u]
def test(tag,b):
 d=np.load('P1124_'+tag+'.npz');X=d['X'];P=d['P'];L=d['L'];dt=d['dt']/np.load('P1184.npz')['speed']
 q=change(X,P,pattern(X,b));t,G=score(q,L,dt);m=np.minimum.reduce(t[:-1].reshape(3,-1))
 return [[round(float(m[k:k+78].min()),3),int(m[k:k+78].argmin()+k)]for k in range(0,312,78)]+[np.degrees(abs(q[:,8:10])).max(0).round(3).tolist(),round(float(abs(G[:,:,2][np.arange(4)[None,:]!=L[:,None]]).max()),3)]
if __name__=='__main__':
 r={}
 for b in [(.15,.22,.14),(.27,.32,.24),(.36,.44,.32)]:
  for tag in ['1047_1','1047_3']:
   r[str(b)+tag]=test(tag,b)
   Path('P1193.json').write_text(json.dumps(r))
