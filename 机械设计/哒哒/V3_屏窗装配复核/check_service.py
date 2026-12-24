from pathlib import Path
import json,math
import cadquery as cq

folder=Path(__file__).parent
assembly=cq.Assembly.importStep(str(folder/'整机审核装配.step'))
parts={child.name:child.shapes[0].located(child.loc) for child in assembly.children}
screen=parts['08_OLED17009_exact']
body=parts['03_screen_shell']
board,glass,header=sorted(screen.Solids(),key=lambda part:part.Volume(),reverse=True)[:3]

def block(x0,y0,z0,x1,y1,z1):
    return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=(False,False,False)).translate((x0,y0,z0)).val()

def volume(a,b):
    aa,bb=a.BoundingBox(),b.BoundingBox()
    if any(getattr(aa,axis+'max')<=getattr(bb,axis+'min') or getattr(bb,axis+'max')<=getattr(aa,axis+'min') for axis in 'xyz'):
        return 0.0
    return abs(a.intersect(b).Volume())

report=json.loads((folder/'检查记录.json').read_text(encoding='utf-8'))
axes=report['dimensions_mm']['mount_axes_XZ']
screw_checks=[]
for i,(x,z) in enumerate(axes,1):
    bolt=parts[f'19_M2_screw_{i}']
    sample=body.intersect(block(x-3,-42,z-3,x+3,-34,z+3))
    land=cq.Solid.makeCylinder(2.45,.02,cq.Vector(x,-37.02,z),cq.Vector(0,1,0))
    contact_slice=sample.intersect(land).Volume()/.02
    threaded_zone=block(x-1.01,-39.401,z-1.01,x+1.01,-37,z+1.01)
    screw_checks.append({'hole':i,'nominal_thread_overlap_mm3':volume(bolt,sample),'outside_thread_zone_overlap_mm3':volume(bolt.cut(threaded_zone),sample),'seat_area_estimate_mm2':contact_slice,'glass_to_seat_zone_min_mm':glass.distance(sample)})

b=screen.BoundingBox();hb=header.BoundingBox()
front=body.intersect(block(-42,-43,43,42,-25,93))
# Conservative envelope includes all OLED solids. The one-sided margin prevents the sweep from including the front wall just ahead of the glass.
neighbors={name:(front if name.startswith('03_') else p) for name,p in parts.items() if name.startswith(('01_','02_','03_','05_','06_','07_','11_','12_','13_','14_','15_','16_','17_'))}
def hits(shape):
    return {name:round(v,6) for name,part in neighbors.items() if (v:=volume(shape,part))>.005}
paths=[]
for travel in [7,10,13,16,20]:
    slide=block(b.xmin-.12,b.ymin,b.zmin-.12,b.xmax+.12,b.ymax+travel+.12,b.zmax+.12)
    lift=block(b.xmin-.12,b.ymin+travel-.12,b.zmin-.12,b.xmax+.12,b.ymax+travel+.12,94)
    paths.append({'rearward_mm':travel,'slide_blockers':hits(slide),'lift_blockers':hits(lift)})
# Connector body allowance is explicitly hypothetical and exits toward +Y.
lead=block(hb.xmin-.5,hb.ymax,hb.zmin-.5,hb.xmax+.5,hb.ymax+4,hb.zmax+.5)
wire_hits=hits(lead)
# Inspect the initial unseating at 0.5 mm intervals, then check a conservative continuous envelope.
short_slide=[]
for delta in [0,.5,1,1.5,2,2.5,3]:
    short_slide.append({'rearward_mm':delta,'local_wall_overlap_mm3':volume(front,screen.translate((0,delta,0)))})
long_slide=block(b.xmin-.12,b.ymin+3,b.zmin-.12,b.xmax+.12,b.ymax+13+.12,b.zmax+.12)
long_lift=block(b.xmin-.12,b.ymin+13-.12,b.zmin-.12,b.xmax+.12,b.ymax+13+.12,94)
active_service_removals=('11_','12_','13_','14_','17_')
remaining_slide={k:v for k,v in hits(long_slide).items() if not k.startswith(active_service_removals)}
remaining_lift={k:v for k,v in hits(long_lift).items() if not k.startswith(active_service_removals)}
installed={key:volume(screen,part) for key,part in neighbors.items() if not key.startswith('03_')}
report['reread_service']={'fasteners':screw_checks,'first_3mm_sampled':short_slide,'remaining_3_to_13mm_slide_blockers':remaining_slide,'remaining_13mm_shift_then_lift_blockers':remaining_lift,'installed_OLED_overlap_with_neighbors_mm3':installed,'withdrawal_AABB':paths,'connector_4mm_exit_budget_hits':wire_hits,'removable_during_service':['04 lid','19 screws remove','14 battery','17 tray + 11/12/13 electronics only if path requires']}
(folder/'检查记录.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report['reread_service'],indent=2),flush=True)


