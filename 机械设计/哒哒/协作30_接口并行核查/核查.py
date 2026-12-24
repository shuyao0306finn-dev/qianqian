from pathlib import Path
import json
import cadquery as cq
from collections import defaultdict

out=Path(__file__).resolve().parent
source=out.parent/'V3_屏窗装配复核/整机审核装配.step'
assembly=cq.Assembly.importStep(str(source))
parts={item.name:item.shapes[0].located(item.loc) for item in assembly.children}

def bbox(shape):
    b=shape.BoundingBox()
    return [tuple(getattr(b,a+q) for a in 'xyz') for q in ('min','max')]

def box(lo,hi):
    return cq.Workplane('XY').box(*(b-a for a,b in zip(lo,hi)),centered=(False,False,False)).translate(lo).val()

def intersection(a,b):
    if not a.Solids() or not b.Solids():
        return 0
    amin,amax=bbox(a)
    bmin,bmax=bbox(b)
    if any(amax[i]<=bmin[i] or bmax[i]<=amin[i] for i in range(3)):
        return 0
    return round(abs(a.intersect(b).Volume()),5)

S2='12_S2_headers_budget'
TRAY='17_electronics_shelf_strap_slots'
BODY='03_screen_shell'
LID='04_service_lid'
base=parts[S2]
shifted=base.translate((-4,3,0))
tray=parts[TRAY]
# Provisional underside opening, with the support/fastening design intentionally separate from the board envelope.
opening=box((12.8,-29.2,59),(49.2,-.8,66))
tray_open=tray.cut(opening)
under=box((13.8,-28.2,56),(48.2,-1.8,65))
h7_partial=parts[BODY].intersect(box((27,-39,54),(55,-28,75)))
checks=[]
for half,tail in [(1.5,47),(3.0,47),(4.0,47),(4.0,53)]:
    h7=box((28,-34.13-half,54.7),(tail,-34.13+half,74.5))
    checks.append({'assumed_wire_half_width_Y_mm':half,'assumed_end_X_mm':tail,
                   'original_S2_overlap_mm3':intersection(h7,base),'shifted_S2_overlap_mm3':intersection(h7,shifted),
                   'front_shell_overlap_mm3':intersection(h7,h7_partial),'original_tray_overlap_mm3':intersection(h7,tray),
                   'opened_tray_overlap_mm3':intersection(h7,tray_open)})
layout={name:intersection(shifted,parts[name]) for name in (BODY,LID,'11_S3_conservative','13_speaker','08_OLED17009_exact')}
under_fixed = {n:intersection(under,parts[n]) for n in parts if n.startswith(('14_','15_','16_','02_','03_'))}
report={'scope':'Provisional connector reserve only. No actual installed plugs or screw carrier joints.',
        'shift_S2_mm':[-4,3,0],'old_bounds_mm':bbox(base),'new_bounds_mm':bbox(shifted),
        'opened_tray_valid':tray_open.isValid(),'opened_tray_solid_count':len(tray_open.Solids()),
        'lower_reserve_Z_mm':[56,65],'under_board_original_tray_mm3':intersection(under,tray),
        'under_board_open_tray_mm3':intersection(under,tray_open),'shifted_S2_fixed_part_overlap_mm3':layout,
        'H7_box_screening':checks,'under_board_fixed_part_overlap_mm3':under_fixed}
(out/'载板与H7筛查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
model=cq.Assembly(name='S2_TRAY_RESERVE_DRAFT')
for name,shape,color in [('open_tray_cutout_draft',tray_open,(.24,.31,.39)),('S2_shifted_same_Z',shifted,(.33,.46,.75)),('below_board_parameter_reserve',under,(.58,.68,.75)),('H7_right_exit_hypothetical',box((28,-38.13,54.7),(47,-30.13,74.5)),(.85,.64,.25))]:
    model.add(shape,name=name,color=cq.Color(*color))
file=out/'S2托盘开窗与H7包络_仅布局草案.step'
model.export(str(file))
assert cq.importers.importStep(str(file)).val().isValid()
print(report,flush=True)

# Neutral assembly by quadrant using fixed M03 reference hip axis lines and the current V3 reference leg solids.
# ±5° is a small geometric probe with knees locked, never a command or a validated servo range.
axes=[('FL',-57.4,-24.497),('FR',57.4,-24.497),('RL',-57.4,23.903),('RR',57.4,23.903)]
legs=defaultdict(dict)
for name,shape in parts.items():
    if name.startswith(('05_','07_')):
        b=shape.BoundingBox(); x=(b.xmin+b.xmax)/2; y=(b.ymin+b.ymax)/2
        loc=('F' if y<0 else 'R')+('L' if x<0 else 'R')
        legs[loc][name]=shape
assert set(legs)=={'FL','FR','RL','RR'} and all(len(v)==3 for v in legs.values())

hits=[]
coverage=[]
clip_violations=[]
for name,x,y in axes:
    pieces=legs[name]
    body_clip=box((-106 if x<0 else 19,-85 if y<0 else -12,0),(-19 if x<0 else 106,12 if y<0 else 85,94))
    fixed={n:parts[n].intersect(body_clip) for n in (BODY,LID,'02_frame_ear_support_measured','01_internal_bottom_service')}
    for angle in [-5,0,5]:
        for leg_id,leg in pieces.items():
            moving=leg.rotate((x,y,0),(x,y,1),angle) if angle else leg
            moving_min,moving_max=bbox(moving)
            clip_min,clip_max=bbox(body_clip)
            if any(moving_min[i]<clip_min[i]-.001 or moving_max[i]>clip_max[i]+.001 for i in range(3)):
                clip_violations.append({'leg':name,'angle_deg':angle,'part':leg_id,'moving_bounds_mm':[moving_min,moving_max]})
            for wall,obstacle in fixed.items():
                v=intersection(moving,obstacle)
                if v>.05:hits.append({'leg':name,'angle_deg':angle,'moving':leg_id,'fixed':wall,'intersection_volume_mm3':v})
    print(name,len(hits),flush=True)
    coverage.append({'leg':name,'reference_axis_XY_mm':[x,y],'reference_solids':list(pieces)})
results={'scope':'12 existing parts, neutral and ±5° hip only, 144 pairs vs 4 clipped fixed solids. SG90-derived references; no knee motion or service wiring. Values over 0.05 mm3 logged.', 'hips':coverage,'hits':hits,'clip_bbox_violations':clip_violations}
(out/'参考腿根三姿态筛查.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(results,flush=True)


