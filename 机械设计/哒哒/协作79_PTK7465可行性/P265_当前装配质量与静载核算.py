"""Current CAD bookkeeping and necessary static conditions; never a physical pass."""
from pathlib import Path
import json, itertools
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation

folder = Path(__file__).resolve().parent
geo = json.loads((folder / 'P264_同版质量轴线足面输入.json').read_text(encoding='utf8'))
old = {r['name']: r for r in json.loads((folder / 'P34_同版移重质量输入.json').read_text(encoding='utf8'))['mass_records']}
rows = []
for p in geo['parts']:
    n = p['name']
    if p['kind'] == 'PTK_complete_motor':
        mass, why = [12., 13.], 'vendor12g / retained13g design budget; not weighed'
    elif p['kind'] == 'hardware':
        if n not in old:
            raise ValueError('Unbudgeted hardware ' + n)
        mass, why = old[n]['mass'], 'retained P34 hardware mass interval; not weighed'
    else:
        if n in ['P233_LowerBelly_Current', 'S71_UpperShell_InternalSeat_CandidateA', '03_Upper_Deck_Tray_Printable']:
            density = np.array([.0005, .00124])
            why = 'retained body effective density0.5..1.24g/cm3; no current slicing mass'
        else:
            density = np.array([.00124 * .9, .00124 * 1.1])
            why = 'small printed structural/skin volume x PLA1.24g/cm3 with +/-10% design budget; not sliced'
        mass = (density * p['volume_mm3']).tolist()
    center = np.array(p['center_mm'])
    # Printed density is taken uniform in this scenario, not a measured infill distribution.
    corners = list(itertools.product(*p['bbox_mm'])) if p['kind'] != 'printed' else [center.tolist()]
    rows.append({'name': n, 'mass_g': mass, 'center_mm': center.tolist(), 'cg_candidates_mm': corners,
                 'group': p['group'], 'basis': why})
for i, ax in enumerate(geo['axes']):
    rows.append({'name': f'Unresolved_knee_OEM_horn_and_fasteners_{i}', 'mass_g': [1., 3.5],
                 'center_mm': ax['knee_mm'], 'cg_candidates_mm': [ax['knee_mm']], 'group': f'knee_{i}',
                 'basis': 'retained provisional mounting budget; OEM dimensions not measured'})
    rows.append({'name': f'Unresolved_hip_OEM_horn_and_fasteners_{i}', 'mass_g': [1., 3.5],
                 'center_mm': ax['hip_mm'], 'cg_candidates_mm': [ax['hip_mm']], 'group': f'hip_{i}',
                 'basis': 'explicit previously missing hip mounting budget; not a BOM'})
rows.extend([
    {'name': 'Unrouted_complete_harness_budget', 'mass_g': [5., 30.], 'center_mm': [0, 0, 45],
     'cg_candidates_mm': list(itertools.product([-45, 45], [-30, 30], [30, 60])), 'group': 'body',
     'basis': 'explicit design sensitivity only; lengths/routing/real weight not finalized'},
    {'name': 'Other_fixed_screws_and_small_parts_budget', 'mass_g': [2., 8.], 'center_mm': [0, 0, 40],
     'cg_candidates_mm': list(itertools.product([-40, 40], [-30, 30], [28, 60])), 'group': 'body',
     'basis': 'explicit estimate includes visible F71/E71 screws, excludes eight horn budgets; not weighed'}])
lo, hi = np.array([r['mass_g'] for r in rows]).T / 1000
nom = (lo + hi) / 2
centers = np.array([r['center_mm'] for r in rows])
kp = np.array([a['knee_mm'] for a in geo['axes']])
ka = np.array([a['knee_axis'] for a in geo['axes']])
hp = np.array([a['hip_mm'] for a in geo['axes']])
soles = []
for f in geo['feet']:
    ps = np.array(f['sole_vertices_mm'])
    soles.append(ps[ConvexHull(ps[:, :2]).vertices])

def ratio_max(a):
    ratio = a @ nom / nom.sum()
    for _ in range(100):
        w = np.where(a > ratio, hi, lo)
        new = a @ w / w.sum()
        if abs(new-ratio) < 1e-10:
            break
        ratio = new
    return float(new)

def support(omit=None, cc=centers):
    ps = np.vstack([p for i, p in enumerate(soles) if i != omit])
    eq = ConvexHull(ps[:, :2]).equations
    cg = nom @ cc / nom.sum()
    margins = -eq[:, :2] @ cg[:2] - eq[:, 2]
    worst = []
    for e in eq:
        projections = []
        for r, c, original in zip(rows, cc, centers):
            corners = np.array(r['cg_candidates_mm']) + c - original
            projections.append(np.max(corners[:, :2] @ e[:2]))
        worst.append(-ratio_max(np.array(projections)) - e[2])
    return {'nominal_cg_mm': cg.tolist(), 'nominal_margin_mm': float(min(margins)),
            'interval_margin_mm': float(min(worst))}

def statics(omit=None, cc=centers):
    ps = np.vstack([p for i, p in enumerate(soles) if i != omit])
    owner = np.concatenate([np.full(len(p), i) for i, p in enumerate(soles) if i != omit])
    n = len(ps)
    cg = nom @ cc / nom.sum()
    A = np.vstack([np.ones(n), ps[:, 0], ps[:, 1]])
    b = nom.sum() * 9.80665 * np.array([1, cg[0], cg[1]])
    cs, offsets, U, V = [], [], [], []
    for i in range(4):
        c = np.where(owner == i, np.cross(ps-kp[i], [0, 0, 1]) @ ka[i] / 1000, 0)
        offset = -9.80665 * sum(nom[j] * (np.cross(cc[j]-kp[i], [0, 0, 1]) @ ka[i]/1000)
                              for j, r in enumerate(rows) if r['group'] == f'knee_{i}')
        cs.append(c); offsets.append(offset)
        U.extend([np.r_[c, -1], np.r_[-c, -1]]); V.extend([-offset, offset])
    res = linprog(np.r_[np.zeros(n), 1], A_ub=U, b_ub=V,
                  A_eq=np.c_[A, np.zeros(3)], b_eq=b, bounds=[(0, None)]*(n+1), method='highs')
    out = {'success': bool(res.success), 'message': res.message}
    if not res.success:
        return out
    f = res.x[:n]
    out.update(ideal_minimum_max_abs_knee_torque_Nm=float(res.fun),
               knee_torques_Nm=[float(c@f+o) for c, o in zip(cs, offsets)],
               vertical_leg_forces_N=[float(f[owner==i].sum()) for i in range(4)],
               knee_static_ranges_under_any_balanced_vertical_distribution_Nm=[],
               hip_reaction_bending_xy_ranges_Nm=[], balance_residual=float(abs(A@f-b).max()))
    for i in range(4):
        vals = []
        for sign in [1, -1]:
            fit = linprog(cs[i]*sign, A_eq=A, b_eq=b, bounds=[(0, None)]*n, method='highs')
            vals.append(float(cs[i]@fit.x+offsets[i]) if fit.success else None)
        out['knee_static_ranges_under_any_balanced_vertical_distribution_Nm'].append(vals)
        moments = []
        leg_idx = [j for j, r in enumerate(rows) if r['group'] in [f'knee_{i}', f'hip_{i}']]
        for axis in np.eye(3)[:2]:
            c = np.where(owner==i, np.cross(ps-hp[i], [0,0,1])@axis/1000, 0)
            offset = -9.80665*sum(nom[j]*(np.cross(cc[j]-hp[i], [0,0,1])@axis/1000) for j in leg_idx)
            vv = []
            for sign in [1,-1]:
                fit = linprog(c*sign, A_eq=A, b_eq=b, bounds=[(0,None)]*n, method='highs')
                vv.append(float(c@fit.x+offset) if fit.success else None)
            moments.append(vv)
        out['hip_reaction_bending_xy_ranges_Nm'].append(moments)
    return out

result = {'scope': 'P262 current actual assembly mass design intervals and necessary vertical-force statics. No old unrealized upper/lower budgets retained. Separate fixed supports overlap slightly: volume double counting retained conservatively, integrated P239 mesh failed and is NOT adopted. No measured mass, continuous servo torque, material strength, lateral traction, gait control, harness motion or physical validation.',
          'mass_range_g': [float(lo.sum()*1000), float(hi.sum()*1000)],
          'nominal_mass_g': float(nom.sum()*1000), 'rows': rows,
          'current_nominal_cg_mm': (nom@centers/nom.sum()).tolist(),
          'support_and_statics': [], 'wave_initial_only': []}
for omit in [None, 0, 1, 2, 3]:
    result['support_and_statics'].append({'omitted_leg': omit, 'support': support(omit), 'statics': statics(omit)})
for i in [0, 1]:
    R = Rotation.from_rotvec(ka[i]*np.radians(48.2773304*(1 if i==0 else -1))).as_matrix()
    cc = centers.copy()
    for j, r in enumerate(rows):
        if r['group'] == f'knee_{i}':
            cc[j] = R@(cc[j]-kp[i])+kp[i]
    result['wave_initial_only'].append({'lifted_front':i,'knee_deg':48.2773304,
        'whole_claw_minimum_not20mm':True,'support':support(i,cc),'statics':statics(i,cc)})
(folder/'P265_当前装配质量与静载结果.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps({k: v for k,v in result.items() if k!='rows'}, ensure_ascii=False))
