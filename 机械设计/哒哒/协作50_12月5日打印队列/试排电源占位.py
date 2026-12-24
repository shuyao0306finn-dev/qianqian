from itertools import combinations,product
from pathlib import Path
import json
import cadquery as cq

folder=Path(__file__).resolve().parent
source=folder.parent/'V3_屏窗装配复核/整机审核装配.step'
assy=cq.Assembly.importStep(str(source)); parts={s.name:s.shapes[0].located(s.loc) for s in assy.children}

def box(w,d,h,x,y,z):
    return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()

def vol(a,b):
    if not a.Solids() or not b.Solids():return 0
    p,q=a.BoundingBox(),b.BoundingBox()
    if any(getattr(p,i+'max')<=getattr(q,i+'min') or getattr(q,i+'max')<=getattr(p,i+'min') for i in 'xyz'):return 0
    return abs(a.intersect(b).Volume())

known={k:v for k,v in parts.items() if k.startswith(('01_','02_','03_','04_','06_','08_','11_','12_','13_','17_'))}
known['03_screen_shell']=known['03_screen_shell'].intersect(box(125,100,57,0,0,32))

batteries=[]
for y,z in product([-11,-8,-5,-2,1],[35.5,37,38]):
    volume=box(67,37,22,0,y,z)
    clashes={name:round(v,5) for name,part in known.items() if (v:=vol(volume,part))>.01}
    batteries.append((volume,{'center_bottom':[0,y,z],'overlaps_mm3':clashes}))

regulators=[]
for (w,d), x,y,z in product([(38,30),(30,38)],[-20,-15,15,20],[16,19,22],[40,43,46]):
    volume=box(w,d,17,x,y,z)
    clashes={name:round(v,5) for name,part in known.items() if (v:=vol(volume,part))>.01}
    if not clashes:regulators.append((volume,{'center_bottom':[x,y,z],'size':[w,d,17]}))

complete=[]
for battery,brief in batteries:
    if brief['overlaps_mm3']:continue
    clear=[(r,desc) for r,desc in regulators if vol(battery,r)<.01]
    for (one,d1),(two,d2) in combinations(clear,2):
        if d1['center_bottom'][0]*d2['center_bottom'][0]<0 and vol(one,two)<.01:
            complete.append((battery,brief,one,d1,two,d2))
report={'battery_tests':[b for _,b in batteries],'regulator_single_candidates':len(regulators),'pair_configurations':len(complete),
        'scope':'Only closed component envelopes against checked CAD in current neutral. Leads, strains, clearances and extraction omitted.'}
if complete:
    b,brief,a,d1,c,d2=min(complete,key=lambda row:abs(row[1]['center_bottom'][1])+sum(abs(item['center_bottom'][0]) for item in (row[3],row[5])))
    report['selected_basic_example']={'battery':brief,'regulator_1':d1,'regulator_2':d2}
    result=cq.Assembly(name='POWER_BASIC_SCREENING')
    for name,s in [('battery',b),('regulator_1',a),('regulator_2',c)]:result.add(s,name=name)
    result.export(str(folder/'电源候选试排_仅静态包络.step'))
(folder/'电源候选筛查.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('battery geometries clear:',sum(not r['overlaps_mm3'] for _,r in batteries),'max candidates',len(complete),'single modules',len(regulators), report.get('selected_basic_example'),flush=True)
