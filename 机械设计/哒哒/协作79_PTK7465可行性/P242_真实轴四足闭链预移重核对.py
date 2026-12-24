"""Contact-constrained endpoint search, not a deployed gait or global impossibility proof."""
from pathlib import Path
import json, math
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize, brentq

folder = Path(__file__).resolve().parent
geo = json.loads((folder/'P238_同版质量轴线足面输入.json').read_text(encoding='utf8'))
ledger = json.loads((folder/'P240_当前装配质量与静载结果.json').read_text(encoding='utf8'))
rows = ledger['rows']
lo, hi = np.array([r['mass_g'] for r in rows]).T
nom = (lo+hi)/2
cg0 = np.array([r['center_mm'] for r in rows])
groups = [r['group'] for r in rows]
corners = np.vstack([r['cg_candidates_mm'] for r in rows])
owner = np.concatenate([np.full(len(r['cg_candidates_mm']), j) for j,r in enumerate(rows)])
starts = np.r_[0,np.cumsum([len(r['cg_candidates_mm']) for r in rows])[:-1]]
hp = np.array([a['hip_mm'] for a in geo['axes']])
kp = np.array([a['knee_mm'] for a in geo['axes']])
ka = np.array([a['knee_axis'] for a in geo['axes']])
full = [np.array(f['full_convex_hull_vertices_mm']) for f in geo['feet']]
soles = []
for f in geo['feet']:
    p = np.array(f['sole_vertices_mm']);soles.append(p[ConvexHull(p[:,:2]).vertices])

def rz(a):
    c,s=np.cos(a),np.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def mats(x):
    return Rotation.from_rotvec(x[3:6]).as_matrix(), [rz(x[6+i]) for i in range(4)], [Rotation.from_rotvec(ka[i]*x[10+i]).as_matrix() for i in range(4)]

def fk(p,i,x,ms):
    B,H,K=ms
    return (((p-kp[i])@K[i].T+kp[i]-hp[i])@H[i].T+hp[i])@B.T+x[:3]

def moved(p,group,x,ms):
    B,H,K=ms
    if group.startswith('knee_'):return fk(p,int(group[-1]),x,ms)
    if group.startswith('hip_'):
        i=int(group[-1]);return ((p-hp[i])@H[i].T+hp[i])@B.T+x[:3]
    return p@B.T+x[:3]

def mass_centers(x,ms):
    cc=np.empty_like(cg0);cs=np.empty_like(corners)
    for group in sorted(set(groups)):
        ids=[j for j,g in enumerate(groups) if g==group]
        idx=np.isin(owner,ids)
        cc[ids]=moved(cg0[ids],group,x,ms)
        cs[idx]=moved(corners[idx],group,x,ms)
    return cc,cs

def margins(x,eq,robust):
    ms=mats(x);cc,cs=mass_centers(x,ms)
    if not robust:return -eq[:,:2]@(nom@cc[:,:2]/nom.sum())-eq[:,2]
    out=[]
    for e in eq:
        a=np.maximum.reduceat(cs[:,:2]@e[:2],starts)
        ratio=a@nom/nom.sum()
        for repeat in range(80):
            w=np.where(a>ratio,hi,lo);new=a@w/w.sum()
            if abs(new-ratio)<1e-9:break
            ratio=new
        out.append(-new-e[2])
    return np.array(out)

bounds=[(-35,35),(-35,35),(-20,20)]+[(-math.radians(18),math.radians(18))]*3+[(-math.radians(15),math.radians(15))]*2+[(-math.radians(5),math.radians(5))]*2+[(-math.radians(65),math.radians(65))]*2+[(-math.radians(35),math.radians(35))]*2
result={'scope':'Current native FK, all four material contact points fixed and full convex foot meshes checked against floor. Endpoint necessary conditions only, no dynamic/strength/harness/collision or continuous path pass. Nominal and full hardware-bbox CG uncertainty kept separate. Local search failure does NOT prove global infeasibility.', 'attempts':[], 'whole_claw_20mm_angles':[]}
for i in [0,1]:
    sign=1 if i==0 else -1
    def height(deg):
        return float(((full[i]-kp[i])@Rotation.from_rotvec(ka[i]*np.radians(deg*sign)).as_matrix().T+kp[i])[:,2].min())
    samples=[[a,height(a)] for a in [0,48.2773304,55,60,65,70,75,80,90]]
    root=None
    for a,b in zip(samples,samples[1:]):
        if a[1]<20<=b[1]:root=float(brentq(lambda v:height(v)-20,a[0],b[0]));break
    result['whole_claw_20mm_angles'].append({'leg':i,'samples':samples,'required_knee_lift_deg':root,'not_collision_checked':True})
    print(json.dumps(result['whole_claw_20mm_angles'][-1]),flush=True)

for omit in [0,1,2,3]:
  allps=np.vstack([p for i,p in enumerate(soles) if i!=omit]);eqfull=ConvexHull(allps[:,:2]).equations
  baseline=np.array(ledger['current_nominal_cg_mm']);nearest=eqfull[np.argmax(eqfull[:,:2]@baseline[:2]+eqfull[:,2])];desired=-nearest[:2]
  for robust in [False,True]:
    for mode in ['sole_center','edge_toward_shift','edge_opposite_shift']:
      contacts=np.array([p.mean(0) if mode=='sole_center' else p[np.argmax(p[:,:2]@(desired if mode=='edge_toward_shift' else -desired))] for p in soles])
      eq=ConvexHull(np.delete(contacts,omit,axis=0)[:,:2]).equations
      def closure(x):
          ms=mats(x);return np.concatenate([fk(contacts[i][None,:],i,x,ms)[0]-contacts[i] for i in range(4)])
      def ground(x):
          ms=mats(x);return np.array([fk(full[i],i,x,ms)[:,2].min() for i in range(4)])
      target=5 if omit<2 else 3
      x=np.zeros(14)
      if robust:x[:2]=desired*8;x[3]=np.radians(-desired[1]*6);x[4]=np.radians(desired[0]*6)
      constraints=[{'type':'eq','fun':lambda v:closure(v)/50}, {'type':'ineq','fun':lambda v:ground(v)+.002}, {'type':'ineq','fun':lambda v:margins(v,eq,robust)-target}]
      res=minimize(lambda v:float(np.sum((v[:3]/20)**2)+np.sum((v[3:]/.4)**2)),x,method='SLSQP',bounds=bounds,constraints=constraints,options={'maxiter':100,'ftol':1e-8})
      v=res.x;c=float(abs(closure(v)).max());g=float(ground(v).min());margin=float(margins(v,eq,robust).min())
      row={'omit':omit,'robust_mass_cg':robust,'contact_mode':mode,'solver_success':bool(res.success),'message':str(res.message),'pose14_mm_radians':v.tolist(),'fixed_contact_points_mm':contacts.tolist(),'closure_mm':c,'whole_foot_min_z_mm':g,'support_margin_mm':margin,'target_margin_mm':target,'endpoint_necessary_pass':bool(c<.005 and g>=-.0021 and margin>=target-.001)}
      result['attempts'].append(row);print(json.dumps(row),flush=True)
      (folder/'P242_真实轴预移重端点搜索结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
      if row['endpoint_necessary_pass']:break
(folder/'P242_真实轴预移重端点搜索结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
