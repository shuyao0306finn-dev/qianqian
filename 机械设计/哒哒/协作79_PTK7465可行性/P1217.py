from P1216 import *
s=Path('P1216.py').read_text(encoding='utf-8-sig')
s=s[s.index('def optim'):s.index('if __name__')].replace('300*','60000*').replace('m,10.,.3','m,40.,1.').replace('500.,0','5000.,0')
s=s.replace("for r in range(limit):",'''S=np.zeros_like(x)
 def ramp(a,b):
  h=np.clip((I-a)/(b-a),0,1);return h*h*h*(10+h*(-15+6*h))
 def band(a,b,c,d):return ramp(a,b)-ramp(c,d)
 S[:,0]=amp*(band(47,93,134,164)-band(186,230,281,310))
 W=np.zeros_like(S);W[:,0]=1.3;W[[0,-1]]=0
 for r in range(limit):''')
s=s.replace('dx=spsolve','''for jj in (8,9):
   W[:,jj]=np.where(np.abs(x[:,jj])>np.deg2rad(5.12),40,0)
   S[:,jj]=(np.clip(x[:,jj],-np.deg2rad(5.12),np.deg2rad(5.12))-pref[:,jj])/scale[jj]
  F+=diags(W.ravel())
  g+=(W*((x-pref)/scale-S)).ravel()
  dx=spsolve''')
exec(s)
if __name__=='__main__':
 out={}
 for amp in [0,1.6]:
  for step in [1.5,2,1]:
   for tag in ['1047_0','1047_4']:
    d=np.load('P1197_'+tag+'.npz');X=d['X'][:313];L=d['L'][:313];dt=d['dt'][:312]
    x=optim(X,L,dt,step,12)
    t,G=score(x,L,dt)
    name=f'{tag}_{amp}_{step}'
    out[name]=[drift(x,L),t.min(),int(t.argmin()),np.degrees(abs(x[:,8:10])).max(),x[-1,1]-x[0,1]]
    Path('P1217.json').write_text(json.dumps(out))
    np.savez('P1217_'+name+'.npz',X=x,L=L,dt=dt,P=G)

