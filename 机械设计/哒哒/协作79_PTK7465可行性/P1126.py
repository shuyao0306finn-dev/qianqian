from pathlib import Path
src=Path('P1125.py').read_text(encoding='utf-8-sig')
exec(src.split("def evaluate")[0])
import scipy.spatial.transform
def evaluate(n,X,L,dt,P=None):
 global ids
 C=np.array([fk(x)[0] for x in X])
 if P is None:P=np.array([fk(x)[1]for x in X])
 E=edges(P,L)
 B=Rotation.from_rotvec(X[:,3:6]).as_matrix()
 idx=[ids[0]]+[i for i,r in enumerate(rows)if r['name'].startswith('W')]
 # velocity ramp duration 0.3. Test both endpoints of the affine moment for speed squared in [0,1].
 targets=[0,.2,.5,1]
 report={}
 for wire in (3,6):
  for stage in (0,1,2):
   def coeff(p):
    a=acc(p,dt)*(stage!=2)+[0,0,9806.65]
    if stage:a-=np.gradient(p,np.r_[0,np.cumsum(dt)],axis=0)/.3
    q=p[:,:,:2]*a[:,:,2:]-p[:,:,2:]*a[:,:,:2]
    return -(E[:,:,:2]@q.transpose(0,2,1)+E[:,:,2:]*a[:,None,:,2]),a[:,None,:,2]
   V,F=coeff(C)
   alt=[coeff(C[:,i:i+1]+(corners*(2 if j==0 else wire))@B.transpose(0,2,1))for j,i in enumerate(idx)]
   t=V@nom/(F@nom)
   for _ in range(5):
    g=V-F*t[:,:,None];f=np.broadcast_to(F,g.shape).copy()
    for i,(v,b) in zip(idx,alt):
     z=v-b*t[:,:,None];g[:,:,i]=z.min(2);f[:,:,i]=np.take_along_axis(np.broadcast_to(b,v.shape),z.argmin(2)[:,:,None],2)[:,:,0]
    w=np.where(g<0,hi,lo);den=(w*f).sum(2);assert den.min()>0
    ch=(w*g).sum(2)/den;t+=ch
   assert abs(ch).max()<1e-5
   report[f'{wire}_{stage}']=summarize(t)
 out[n]=report;Path('P1126.json').write_text(json.dumps(out,indent=1))
exec(src[src.index('for side,a'):])

