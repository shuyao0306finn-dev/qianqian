"""Read-only contact-pressure/gravity LP. No CAD editing or hardware control."""
from pathlib import Path
import json, hashlib
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull

folder = Path(__file__).resolve().parent
source = folder / '可行性裁决_模型输入.json'
data = json.loads(source.read_text(encoding='utf8'))
g = 9.80665
feet = list(data['patches'])

def make_problem(case, robust=False, mass_cap=None):
    contacts = [(f, np.array(p)) for f in case['support'] for p in data['patches'][f]]
    nc = len(contacts)
    masses = []
    bounds = [(0, None)] * nc
    spans = []
    for rec in case['mass_sources']:
        start = nc + len(masses)
        points = rec['corners'] if robust else [rec['nominal_center']]
        for p in points:
            masses.append((rec['name'], np.array(p)))
            bounds.append((0, None) if robust else (sum(rec['mass_range_g'])/2,)*2)
        spans.append((start, nc+len(masses), rec['mass_range_g']))
    n = len(bounds)
    eq = np.zeros((3, n))
    for i, (_, p) in enumerate(contacts):
        eq[:, i] = [1, p[0]/1000, p[1]/1000]
    for i, (_, p) in enumerate(masses, nc):
        eq[:, i] = [-g/1000, -g*p[0]/1e6, -g*p[1]/1e6]
    ub, rhs = [], []
    if robust:
        for a, b, (lo, hi) in spans:
            row = np.zeros(n); row[a:b] = 1
            ub.extend([row, -row]); rhs.extend([hi, -lo])
    if mass_cap is not None:
        row=np.zeros(n); row[nc:]=1; ub.append(row); rhs.append(mass_cap)
    coeff = {}
    for foot, joint in case['joints'].items():
        q, axis = np.array(joint['origin']), np.array(joint['axis'])
        row = np.zeros(n)
        for i, (f, p) in enumerate(contacts):
            if f == foot:
                row[i] = np.dot(axis, np.cross(p-q, [0,0,1]))/1000
        for i, (name, p) in enumerate(masses, nc):
            if name in joint['distal_group']:
                row[i] = -g*np.dot(axis, np.cross(p-q, [0,0,1]))/1e6
        coeff[foot] = row
    return contacts, masses, bounds, eq, np.array(ub).reshape((-1,n)), np.array(rhs), coeff

def solve(case, robust=False, mass_cap=None):
    contacts, masses, bounds, eq, ub, rhs, coeff = make_problem(case, robust, mass_cap)
    n=len(bounds)
    def lp(obj):
        return linprog(obj, A_ub=ub if len(ub) else None, b_ub=rhs if len(rhs) else None,
                       A_eq=eq, b_eq=np.zeros(3), bounds=bounds, method='highs')
    feasible=lp(np.zeros(n))
    out={'feasible':bool(feasible.success),'status':int(feasible.status),'message':feasible.message,
         'scope':'Nonnegative vertical pressure anywhere inside frozen actual contact patches; gravity only. Modeled knee axes, no friction/dynamics/compliance or actual motor limits.'}
    if not feasible.success:
        return out
    residuals=[]
    def audit(result):
        assert result.success, result.message
        residuals.append(float(np.max(np.abs(eq@result.x))))
        if len(ub): assert np.max(ub@result.x-rhs)<1e-6
        assert result.x[:len(contacts)].min()>-1e-7
    audit(feasible)
    out['knee_torque_Nm']={}
    for foot,row in coeff.items():
        lo=lp(row); hi=lp(-row); audit(lo);audit(hi)
        low=float(row@lo.x); high=float(row@hi.x)
        out['knee_torque_Nm'][foot]={'signed_min':low,'signed_max':high,'max_abs':max(abs(low),abs(high))}
    out['reaction_N']={}
    for foot in case['support']:
        row=np.array([float(f==foot) for f,p in contacts]+[0.]*len(masses))
        lo=lp(row);hi=lp(-row);audit(lo);audit(hi)
        out['reaction_N'][foot]=[float(row@lo.x),float(row@hi.x)]
    # Best possible, not guaranteed, common peak |torque| at all modeled knees.
    more=[]
    for row in coeff.values():
        more.extend([np.r_[row,-1],np.r_[-row,-1]])
    both=np.vstack([np.pad(ub,((0,0),(0,1))),np.array(more)])
    result=linprog(np.r_[np.zeros(n),1.],A_ub=both,b_ub=np.r_[rhs,np.zeros(len(more))],
                   A_eq=np.pad(eq,((0,0),(0,1))),b_eq=np.zeros(3),bounds=bounds+[(0,None)],method='highs')
    assert result.success,result.message
    out['best_possible_peak_abs_Nm']=float(result.x[-1])
    out['max_equilibrium_residual']=max(residuals)
    # Archive one pressure/mass witness for the most demanding possible knee.
    key=max(coeff,key=lambda f:out['knee_torque_Nm'][f]['max_abs'])
    row=coeff[key];ext=out['knee_torque_Nm'][key]
    result=lp(row if abs(ext['signed_min'])>abs(ext['signed_max']) else -row)
    out['worst_case_witness']={'joint':key,'signed_torque_Nm':float(row@result.x),
        'total_mass_g':float(result.x[len(contacts):].sum()),
        'center_of_mass_mm':list(sum((p*w for (name,p),w in zip(masses,result.x[len(contacts):])),np.zeros(3))/result.x[len(contacts):].sum()),
        'nonzero_contact_forces':[{'foot':f,'point_mm':p.tolist(),'force_N':float(w)} for (f,p),w in zip(contacts,result.x) if w>1e-8]}
    return out

def support_margin(case):
    points=np.array([p[:2] for f in case['support'] for p in data['patches'][f]])
    hull=ConvexHull(points)
    cg=np.array(case['cg_nominal_mm'][:2])
    nominal=[]; interval=[]
    for normal_x,normal_y,offset in hull.equations:
        normal=np.array([normal_x,normal_y])
        nominal.append(float(-(normal@cg+offset)))
        # Exact extremum of weighted mean along this outward normal.
        coeff=np.array([max(normal@np.array(p[:2]) for p in rec['corners']) for rec in case['mass_sources']])
        lo=np.array([r['mass_range_g'][0] for r in case['mass_sources']]);hi=np.array([r['mass_range_g'][1] for r in case['mass_sources']])
        ratio=float(coeff@((lo+hi)/2)/sum((lo+hi)/2))
        for unused in range(100):
            weights=np.where(coeff>ratio,hi,lo)
            new=float(coeff@weights/sum(weights))
            if abs(new-ratio)<1e-12:break
            ratio=new
        interval.append(float(-(new+offset)))
    return {'nominal_min_margin_mm':min(nominal),'mass_position_interval_min_margin_mm':min(interval),
            'meaning':'Positive is inside support hull. Negative nominal proves no gravity-only equilibrium with frozen body/other feet. Interval minimum is worst mass/position realization; not a physically executed step.'}

results=[]
for case in data['cases']:
    row={'id':case['id'],'angle_deg':case['angle_deg'],'nominal':solve(case),'interval':solve(case,True),'support_margin':support_margin(case)}
    results.append(row)
    print(case['id'], 'nominal', row['nominal'].get('best_possible_peak_abs_Nm'),
          'interval_worst',max((v['max_abs'] for v in row['interval'].get('knee_torque_Nm',{}).values()),default=None),flush=True)

sensitivity=[]
for cap in [450,500,550,600,650,700,750,800]:
    c=next(c for c in data['cases'] if c['id']=='front_plus_knee_10')
    r=solve(c,True,cap)
    sensitivity.append({'mass_cap_g':cap,'feasible':r['feasible'],'max_abs_Nm':max((v['max_abs'] for v in r.get('knee_torque_Nm',{}).values()),default=None)})

output={'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'model_sha256':data['model_sha256'],
        'reference_stall_Nm':data['reference_stall_Nm'],'halfstall_screen_Nm':data['halfstall_screen_Nm'],
        'cases':results,'mass_cap_sensitivity_same_geometry':sensitivity,
        'caveat':'Interval worst is an allowed force/mass combination, not necessarily realized pressure. Nominal best is an optimistic lower bound; compliance/control can prevent attaining it. Neither is a test of real actuators. Higher-angle cases are torque-only relaxed poses without collision/servo travel acceptance. Rear release freezes body/other feet; infeasibility does not exclude a pre-shifted different gait.'}
# Independent regression against earlier centroid-only balance: recovers published values.
original=data['patches']
old=json.loads((folder/'舵机承载先决核算.json').read_text(encoding='utf8'))
data['patches']={f:[p] for f,p in old['foot_centroids_mm'].items()}
regression={}
for case in data['cases'][:2]:
    solved=solve(case)
    expected=max(v['abs_torque_Nm'] for v in old['four_feet_optimistic_nominal' if case['id']=='four_stand' else 'single_front_wave_frame40_nominal'].values())
    actual=solved['best_possible_peak_abs_Nm']
    regression[case['id']]={'expected_peak_Nm':expected,'actual_peak_Nm':actual,'difference_Nm':actual-expected}
    assert abs(actual-expected)<1e-6,(actual,expected)
data['patches']=original
output['centroid_regression']=regression
(folder/'可行性裁决_接触反力与力矩.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
print('MASS_CAP',sensitivity,flush=True)
