"""Contact-constrained endpoint search, not a deployed gait or global impossibility proof."""
from pathlib import Path
import json, math
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize, brentq

folder = Path(__file__).resolve().parent
geo = json.loads((folder/'P264_同版质量轴线足面输入.json').read_text(encoding='utf8'))
ledger = json.loads((folder/'P265_当前装配质量与静载结果.json').read_text(encoding='utf8'))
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
