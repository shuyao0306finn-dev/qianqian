"""Read the approved-for-review V3 CAD, cut candidate details, and screen new purchased-size reserves."""
import json
from pathlib import Path
import cadquery as cq

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'V3_屏窗装配复核/整机审核装配.step'
assembly = cq.Assembly.importStep(str(SOURCE))
parts = {c.name: c.shapes[0].located(c.loc) for c in assembly.children}


def box(lo, hi):
    return cq.Workplane('XY').box(*(b-a for a,b in zip(lo,hi)),centered=(False,False,False)).translate(lo).val()


def overlap(a, b):
    if not a.Solids() or not b.Solids():
        return 0
    aa, bb = a.BoundingBox(), b.BoundingBox()
    if any(getattr(aa,k+'max')<=getattr(bb,k+'min') or getattr(bb,k+'max')<=getattr(aa,k+'min') for k in 'xyz'):
        return 0
    return round(abs(a.intersect(b).Volume()),6)


def dimensions(shape):
    b=shape.BoundingBox()
    return [round(v,3) for v in (b.xlen,b.ylen,b.zlen)]


def save_single(shape, target):
    assert shape.isValid() and len(shape.Solids())==1
    cq.exporters.export(shape,str(target))
    result=cq.importers.importStep(str(target)).val()
    assert result.isValid() and len(result.Solids())==1
    return {'bbox_mm':dimensions(result),'valid':True,'solids':1}


front = parts['03_screen_shell']
face = front.intersect(box((-39,-45,44),(39,-29,81)))
h7_wall = front.intersect(box((24,-40,53),(52,-27,75)))
report = {
    'P2_screen_crop':save_single(face,HERE/'候选P2_屏窗双支座局部_待审核.step'),
    'P3_H7_wall_crop':save_single(h7_wall,HERE/'候选P3_H7侧壁局部_待审核.step'),
    'screen_material_trial':'O1 outcomes remain independent. Existing powered display photos do not certify window clearance.'}
# New purchased-size battery and both conservative regulator envelopes. These boxes exclude leads and fasteners.
old_battery_name = '14_battery_UNSELECTED'
base = {key:parts[key] for key in parts if key.startswith(('01_','02_','03_','04_','17_','08_'))}
# Trim full curved shell to the battery/board area to keep the fit screen local and explicit.
base['03_screen_shell'] = base['03_screen_shell'].intersect(box((-52,-44,33),(52,44,67)))
old = parts[old_battery_name].BoundingBox()
center_x=(old.xmin+old.xmax)/2
center_y=(old.ymin+old.ymax)/2
battery = box((center_x-33.5,center_y-18.5,old.zmin),(center_x+33.5,center_y+18.5,old.zmin+22))
power = {'battery_tested_pose_old_center_bottom_mm':[center_x,center_y,old.zmin],
         'battery_size_mm':[67,37,22], 'battery_old_pose_overlaps_mm3':{key:overlap(battery,shape) for key,shape in base.items()},
         'regulator_size_conservative_mm':[38,30,17],'regulators_per_trial':[]}
review = cq.Assembly(name='POWER_RESERVES_REVIEW_ONLY')
review.add(battery,name='new_battery_at_old_datum_collisions_expected',color=cq.Color(.63,.4,.3))
for i,key in enumerate([k for k in parts if k.startswith(('15_','16_'))],1):
    b=parts[key].BoundingBox()
    x,y=(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2
    module=box((x-19,y-15,b.zmin),(x+19,y+15,b.zmin+17))
    hits={n:overlap(module,s) for n,s in base.items()}
    hits['new_battery_test_pose']=overlap(module,battery)
    power['regulators_per_trial'].append({'center_XY_bottom_Z_mm':[x,y,b.zmin],'overlaps_mm3':hits})
    review.add(module,name=f'regulator_budget_{i}',color=cq.Color(.25,.5,.64))
review_path=HERE/'电源采购尺寸_原位重叠诊断_待调整.step'
review.export(str(review_path))
assert cq.importers.importStep(str(review_path)).val().isValid()
report['power_old_pose_probe'] = power
(HERE/'候选件核查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(report,flush=True)
