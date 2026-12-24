"""Fixed-trajectory recomputation. Edge convention and acceleration stencil from 提提/协作81/margin.py."""
import numpy as np
import json,itertools
from pathlib import Path
here=Path(__file__).parent
base=next(here.parents[1].glob('机械设计/哒哒/协作79_PTK*'))
rows=json.loads((base/'P999.json').read_text('utf8'))['rows']
mass=np.array([r['mass_g'] for r in rows])
wire=next(i for i,r in enumerate(rows) if r['name'].startswith('Unrouted'))
bat=next(i for i,r in enumerate(rows) if r['name'].startswith('E02'))
boxes=np.array(json.loads((here/'试排82.json').read_text()))
tail=(boxes[1:9,:3]+boxes[9:,:3])/2
pair=np.average([[7.704,10.068,53.027],[12.274,6.919,52.843]],axis=0,weights=[70.079,65.266])
zones=np.vstack([pair,[-3,0,48],[0,0,62],tail])
limits=np.array([[1.6,2.2],[3,8],[2,6]]+[[1,2.5]]*8)
result={}
def bounds(points,weights):
    ans=[]
    for p in points.T:
        a=[]
        for sign in [1,-1]:
            x=p.mean()
            for _ in range(12):
                w=np.where(sign*(p-x)<0,weights[:,1],weights[:,0])
                x=np.average(p,weights=w)
            a.append(x)
        ans.append(a)
    return ans
result['zones']=zones.tolist()
result['wire_cg']=bounds(zones,limits)
result['wire_mass']=limits.sum(0).tolist()
result['support']={}
for num,j in itertools.product([1046,1047],range(5)):
    d=np.load(base/f'P{num}_v_{j}.npz')
    C,E,X=d['C'],d['E'],d['X']
    dt=np.tile(d['dt'],3)
    v=X[:,3:6]
    theta=np.linalg.norm(v,axis=1)[:,None,None]
    K=np.cross(np.eye(3),v[:,None,:])
    R=np.eye(3)+np.sinc(theta/np.pi)*K+.5*np.sinc(theta/(2*np.pi))**2*(K@K)
    def term(p):
        speed=np.diff(p,axis=0)/dt[:,None,None]
        acc=np.diff(np.pad(speed,((1,1),(0,0),(0,0))),axis=0)/np.interp(np.arange(len(p)),np.arange(len(dt))+.5,dt)[:,None,None]
        acc[:,:,2]+=9806.65
        numxy=p[:,:,:2]*acc[:,:,2:]-acc[:,:,:2]*p[:,:,2:]
        f=acc[:,None,:,2]
        return -(E[:,:,:2]@numxy.transpose(0,2,1)+E[:,:,2:]*f),f
    def body(points):
        return X[:,None,:3]+points@R.transpose(0,2,1)
    def score(tag,p,w,battery,offset=(0,0,0)):
        m,f=term(p)
        b,h=term(C[:,bat:bat+1]+np.array(list(itertools.product([-battery,battery],repeat=3)))@R.transpose(0,2,1))
        x=0.
        for _ in range(8):
            weights=np.where(m-x*f<0,w[:,1],w[:,0])
            k=(b-x*h).argmin(-1)[...,None]
            bm=np.take_along_axis(b,k,axis=2)[...,0]
            bf=np.take_along_axis(h,k,axis=2)[...,0]
            bw=np.where(bm-x*bf<0,mass[bat,1],mass[bat,0])
            dist=((weights*m).sum(-1)+bm*bw)/((weights*f).sum(-1)+bf*bw)
            if abs(dist.min()-x)<1e-8:break
            x=dist.min()
        t,e=np.unravel_index(dist.argmin(),dist.shape)
        result['support'].setdefault(tag,[]).append([float(dist.min()),num,j,int(t),int(e),offset])
        if j==0 and num==1046 and '_wire' not in tag:
            all_weights=np.vstack([w,mass[bat]])
            points=np.vstack([p[0],C[0,bat]])
            cg=np.array(bounds(points,all_weights))
            cg+=np.array([-1,1])*battery*mass[bat,1]/(w[:,0].sum()+mass[bat,1])
            result[tag]=[all_weights.sum(0).tolist(),cg.tolist(),np.average(points,axis=0,weights=all_weights.mean(1)).tolist()]
    keep=np.arange(len(rows))!=bat
    score('reference',C[:,keep],mass[keep],0)
    keep[wire]=False
    for add in [0,1]:
        z=np.vstack([zones,boxes[0,:3]]) if add else zones
        weights=np.vstack([limits,[3.8,3.8]]) if add else limits
        p=np.concatenate([C[:,keep],body(z)],axis=1)
        w=np.vstack([mass[keep],weights])
        score('aux' if add else 'current',p,w,1)
        score('aux2' if add else 'current2',p,w,2)
        for delta in [1,3]:
            # Extreme common displacement for the wire group, not the converter.
            for corner in itertools.product([-delta,delta],repeat=3):
                candidate=p.copy()
                candidate[:,keep.sum():keep.sum()+len(zones)]+=(R@np.array(corner))[:,None,:]
                score(('aux' if add else 'current')+'_wire'+str(delta),candidate,w,1,corner)
                if delta==3:
                    score(('aux' if add else 'current')+'_fixed',candidate,w,.5,corner)
for a in result['support'].values():a.sort()
print(result['wire_cg'],result['wire_mass'],{k:v[0] for k,v in result['support'].items()})
here.joinpath('82重心.json').write_text(json.dumps(result,indent=2))
