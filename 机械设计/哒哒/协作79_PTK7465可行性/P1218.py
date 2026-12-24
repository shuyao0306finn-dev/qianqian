from P1217 import *
import P1217 as mod
exec(s.replace('60000*','8500*').replace('40.,1.','25.,.7').replace('90*accmat','550*accmat').replace('5.12','5.18').replace('dx*scale*.85','dx*scale*.48'))
if __name__=='__main__':
 out={}
 for amp,step in [(0,1.12),(.25,1.12),(.4,1.22),(.22,1.0)]:
  for tag in ['1047_0','1047_4','1047_1']:
   d=np.load('P1197_'+tag+'.npz');X=d['X'][:313];L=d['L'][:313];dt=d['dt'][:312]
   x=optim(X,L,dt,step,12)
   t,G=score(x,L,dt)
   name=f'{tag}_{amp}_{step}'
   out[name]=[drift(x,L),t.min(),int(t.argmin()),np.degrees(abs(x[:,8:10])).max(),x[-1,1]-x[0,1]]
   Path('P1218.json').write_text(json.dumps(out))
   np.savez('P1218_'+name+'.npz',X=x,L=L,dt=dt,P=G)
