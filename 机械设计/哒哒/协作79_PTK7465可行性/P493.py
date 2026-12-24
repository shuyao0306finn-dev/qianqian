from pathlib import Path
exec(Path('P438.py').read_text(encoding='utf-8-sig').split("D=json.loads")[0])
d=json.loads(Path('P441path.json').read_text())
r=dict(path=[dict(x=x,leg=l) for x,l in zip(d['X'][1:],d['leg'][1:])])
changes=[]
for j,q in enumerate(r['path'],1):
 i=q['leg']
 if i<0:continue
 f=(j%248)-[184,76,32,140][i];h=min(f,32-f)
 if 0<h<10:
  q['x'][10+i]+=np.radians([0,1.12,1.44,1.54,1.41,1.13,.78,.43,.18,.04][h]*(1 if i in [0,3]else -1))
  changes.append(j)
save('P493changes.json',dict(X=d['X'],changed=changes))
out=[]
for step,ff,mode in [(0,0,.5),(0,0,0),(0,0,1),(.1,0,.5),(.2,0,.5),(.5,0,.5)]:
 gaps=[];mn=999;peak=0;az=np.zeros(8)
 prev=np.zeros(14);mx=0;ground=0;ends=[];phase=[];err=0
 for cycle in range(1):
  for k,q in enumerate(r['path']):
   if (k+1)%248 in (64,172):q=dict(x=q['x'],leg=2 if (k+1)%248==64 else 3)
   ids=[i for i in range(4) if i!=q['leg']]
   x=prev.copy();dst=np.array(q['x'][6:])
   diff=dst-az
   cmd=dst+np.sign(diff)*np.radians(ff/2)
   az=dst;peak=max(peak,float(np.max(abs(np.degrees(cmd[2:4])))))
   x[6:]=np.clip(prev[6:],cmd-np.radians(step/2),cmd+np.radians(step/2))
   for it in range(20):
    mat=sole(prev*(1-mode)+x*mode,full)
    P=coords(x,mat)[ids];old=coords(prev,mat)[ids]
    A=coords(x,sole(x,full))[ids]
    # first solve ground roll pitch and height, then planar twist
    v=np.linalg.lstsq(np.stack([np.ones(len(ids)),A[:,1]-x[1],x[0]-A[:,0]],axis=1),-A[:,2],rcond=None)[0]
    T=P-x[:3];R=old[:,:2]-P[:,:2]-T[:,2:3]*[v[2],-v[1]]
    J=np.zeros((len(ids),2,3));J[:,:,:2]=np.eye(2);J[:,:,2]=T[:,[1,0]]*[-1,1]
    w=np.linalg.lstsq(J.reshape(-1,3),R.ravel(),rcond=None)[0]
    x[:3]+=np.r_[w[:2],v[0]]
    x[3:6]=(Rotation.from_rotvec(np.r_[v[1:],w[2]])*Rotation.from_rotvec(x[3:6])).as_rotvec()
    if max(abs(np.r_[v,w]))<1e-9:break
   mx=max(mx,np.linalg.norm((coords(x,mat)[ids]-old)[:,:2],axis=1).max())
   ground=max(ground,abs(coords(x,sole(x,full))[ids,2]).max())
   err=max(err,np.linalg.norm(x[:3]-np.array(q['x'][:3])+[0,cycle*3,0]))
   pp=coords(x,sole(x,full));eq=ConvexHull(pp[ids,:2]).equations
   cg=nom@mass_centers(x,mats(x))[0]/nom.sum()
   mn=min(mn,float(min(-eq[:,:2]@cg[:2]-eq[:,2])))
   if q['leg']>=0 and (k+1)%248 not in [64,108,172,216]:gaps.append(pp[q['leg'],2])
   prev=x
 out.append(dict(width=step,mode=mode,min_swing=min(gaps),end=x[:6].tolist(),ground=ground,fit=mx,margin=mn,err=err))
 save('P493.json',out)





