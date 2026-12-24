from pathlib import Path
import json,copy,hashlib
folder=Path(__file__).resolve().parent
source=(folder.parent/'协作72_真实线束与后腿/求解可行性裁决.py').read_text(encoding='utf8').split('results=[]')[0]
exec(compile(source,'own72_solver_functions','exec'))
original=copy.deepcopy(data)
geometry=json.loads((folder/'现有几何减重输入.json').read_text(encoding='utf8'))
assert geometry['model_sha256']==data['model_sha256']
claws=list(data['patches'])[:2]
areas={r['name']:r['surface_area_mm2'] for r in geometry['records']}
shell_budgets=[]
for t in [.8,1.2,1.6]:
 for name in claws:
  shell=areas[name]*t*.00124
  shell_budgets.append({'name':name,'thickness_mm':t,'skin_approx_g':shell,'with_separate_3_to_5g_load_core_g':[shell+3,shell+5]})
scenarios=[]
for key,thickness,newmass in [('BASE',None,None),('A_1p2',1.2,None),('A_0p8_risk',.8,None),('B_Savox_1p2',1.2,15.8),('B_Hitec_1p2',1.2,21.9)]:
 data=copy.deepcopy(original)
 for case in data['cases']:
  if thickness:
   for r in case['mass_sources']:
    if r['name'] in claws:
     skin=areas[r['name']]*thickness*.00124;r['mass_range_g']=[skin+3,skin+5]
  if newmass:
   for f,j in case['joints'].items():
    servo=j['distal_group'][1]
    r=next(r for r in case['mass_sources'] if r['name']==servo)
    r['mass_range_g']=[newmass,newmass]
    name='EXTRA74_mount_'+f
    case['mass_sources'].append({'name':name,'mass_range_g':[2,5],'nominal_center':j['origin'],'corners':[j['origin']]})
    j['distal_group'].append(name)
 rows=data['cases'][0]['mass_sources']
 lo=sum(r['mass_range_g'][0] for r in rows);hi=sum(r['mass_range_g'][1] for r in rows)
 cases=[]
 for c in data['cases']:
  if c['id'] not in ['four_stand','front_plus_knee_10'] and not c['id'].startswith('rear_release'):continue
  m=sum(sum(r['mass_range_g'])/2 for r in c['mass_sources'])
  c['cg_nominal_mm']=list(sum((np.array(r['nominal_center'])*sum(r['mass_range_g'])/2 for r in c['mass_sources']),np.zeros(3))/m)
  nominal=solve(c);interval=solve(c,True)
  cases.append({'id':c['id'],'nominal':nominal,'interval':interval,'support_margin':support_margin(c)})
 scenarios.append({'id':key,'mass_range_g':[lo,hi],'nominal_g':(lo+hi)/2,'cases':cases,'records':rows})
 print(key,[lo,hi],(lo+hi)/2,'wave_worst',max(v['max_abs'] for v in cases[1]['interval']['knee_torque_Nm'].values()),flush=True)

data=original
categories={}
for r in data['cases'][0]['mass_sources']:
 name=r['name']
 if name in claws:k='front_claws'
 elif name in ['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable']:k='shells_tray'
 elif 'MG90S_Hip_' in name and not name.endswith('_hardware') or name in [j['distal_group'][1] for j in data['cases'][0]['joints'].values()]:k='eight_servos'
 elif name.startswith(('04','06','A67_P_UpperLink')):k='other_legs_links'
 elif name.startswith('E'):k='purchased_electronics_power'
 else:k='fasteners_wire_mounts_reserve'
 value=categories.setdefault(k,[0.,0.]);value[0]+=r['mass_range_g'][0];value[1]+=r['mass_range_g'][1]
out={'model_sha256':data['model_sha256'],'input_sha256':hashlib.sha256((folder/'可行性裁决_模型输入.json').read_bytes()).hexdigest(),'claw_shell_planning':shell_budgets,'baseline_categories_g':categories,'scenarios':scenarios,
 'scope':'Same frozen modeled axes/foot contacts. Thin-shell mass area*t approximation, core3-5g per claw NOT designed/validated. Upgrade case body/horn fit and new centers NOT modeled; current servo center retained solely for mass sensitivity; add extra2-5g per knee beyond baseline fasteners. Not new CAD, real eight-axis closure, dynamics or procurement approval.'}
(folder/'两路线质量与静载敏感性.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('CATEGORIES',categories,flush=True)
