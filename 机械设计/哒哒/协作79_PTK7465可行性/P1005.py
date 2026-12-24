from pathlib import Path
exec(Path('P1003.py').read_text(encoding='utf-8-sig').split('out={}')[0])
def forces(R,T,tol,err):
 tag=np.array(rd('P861')['tag']);active=tag=='move';t=np.arange(len(L))
 z=np.where(L[:,None]==np.arange(4),np.maximum(0,g),0)
 low=np.max(np.where(v>0,-R/v,-np.inf),1);high=np.min(np.where(v<0,-R/v,np.inf),1)
 worst=1e6;contacts=np.zeros(len(L),bool);late=contacts.copy();peak=0
 for ss in product([-1,1],repeat=4):
  K=2*(1+tol*np.array(ss));h=np.sum((j*v)**2/K,1)
  for ee in product([-1,1],repeat=4):
   ang=-T/2+T/K+np.radians(err*np.array(ee))
   u=np.sum(v*(z+j*ang),1)
   lam=np.clip(-u/h,low,high)
   R1=R+lam[:,None]*v
   omit=R1.argmin(1)
   gap=np.where((omit==L)&(R1.min(1)<1e-7),(u+h*lam)/v[t,omit],0)*1000
   val=gap[active].min();contacts|=(R1[t,L]>.001)&active;late|=(R1[t,L]>.001)&(tag=='guard')
   peak=max(peak,float(R1[t,L][active].max()))
   da=ang+j*(R1-R)/K
   if val<worst:
    worst=val;choice=(R1,da,ss,ee)
   if ss==(1,1,-1,1) and ee==(1,1,-1,-1):opp=(R1,da,ss,ee)
 return dict(worst=worst,bad=int(contacts.sum()),guards=int(late.sum()),peak=peak),choice,opp
def calc(dt):
 met,R,T=metrics(dt)
 traces=[];results=[]
 for tol,err in [(0,0),(.2,.1),(.2,.2)]:
  a,b,c=forces(R,T[:,4:],tol,err);results.append(a)
  traces+=[b]if tol==0 else [b,c]
 return met,results,traces
if __name__=='__main__':
 out={}
 for n in ['base','1.8_0_4140','1.8_0_3000']:
  dt=np.ones(312)/80 if n=='base' else np.array(rd('P1004')[n]['dt'])
  met,res,tr=calc(dt)
  out[n]=dict(met=met,res=res,signs=[[x[2],x[3]]for x in tr])
  np.savez_compressed('P1005_'+n+'.npz',dt=dt,force=np.array([x[0]for x in tr]),da=np.array([x[1]for x in tr]))
 put('P1005',out)
