from pathlib import Path
import traceback
try:
 src=Path('P462.py').read_text(encoding='utf-8-sig').split('   def worst')[0].replace('[1.25,2,2.75]','[2]').replace('[.2,.35,.5,.65,.85]','[.85]')
 exec(src.split("try:",1)[1].replace(chr(10)+' exec(',chr(10)+'exec(').lstrip()+"""
   feet=np.array(read('P463feet'))[:,:,:2];Q=(feet*N[:,:,None]).sum(1)/N.sum(1)[:,None]
   edges=[]
   for j in range(4):
    pp=np.delete(feet,j,axis=1);w=np.roll(pp,-1,axis=1)-pp;u=Q[:,None,:]-pp
    edges.append((abs(w[:,:,0]*u[:,:,1]-w[:,:,1]*u[:,:,0])/np.linalg.norm(w,axis=2)).min(1))
   edges=np.stack(edges,1)
   def check(tol,eps):
    lo=10;gapmin=100;peak=0;added=set();jump=0;early=0;err=0;maxrate=0
    for signs in itertools.product([-1,1],repeat=4):
     K=2*(1+tol*np.array(signs));_,R=evaluate(off,K,eps)
     for q in range(2):
      F=R[q];b=F-N;ang=off+(T+b*J)/K+(1-2*q)*np.sign(a)*np.radians(eps)
      g=z+J*ang
      omit=F.argmin(1);air=F.min(1)<1e-7
      gap=np.where(air,(V*g).sum(1)/V[t,omit],0)*1000
      assert gap.min()>-1e-6
      de=np.zeros_like(F);de[t,omit]=gap/1000
      err=max(err,mx(np.sum((g-de)*V,1)))
      gapmin=min(gapmin,float(de[ii,jj].min()*1000))
      lo=min(lo,float(edges[t[air],omit[air]].min()))
      added.update(t[air&~swing].tolist())
      peak=max(peak,mx(F));jump=max(jump,mx(np.diff(F,axis=0)))
      maxrate=max(maxrate,mx(np.degrees(ang)))
      if not tol and not eps:save('P465trace',dict(force=F.tolist(),gap=gap.tolist(),offset=np.degrees(off).tolist(),angle_change=np.degrees(ang).tolist()))
    return dict(tol=tol,eps=eps,edge=lo,gap=gapmin,extra=len(added),peak=peak,jump_bound=jump,residual=err,angle=maxrate)
   save('P465',[check(*case) for case in [(0,0),(.05,.1),(.1,.2),(.2,.2),(.25,.25)]])
solve(105)
\"\"\")
""")
 Path('P465err.txt').write_text('done')
except:Path('P465err.txt').write_text(traceback.format_exc())



