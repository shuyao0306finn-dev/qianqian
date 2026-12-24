from pathlib import Path
root=Path.cwd();folder=root/'机械设计/哒哒/协作72_真实线束与后腿'
base=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(base,'own_boolean_helper','exec'))
folder=root/'机械设计/哒哒/协作72_真实线束与后腿'
import csv
scene=bpy.context.scene;scene.frame_set(1)
wires=[o for o in objects if o.name.startswith('WIRE72_')]
fixed=[o for o in objects if o.type=='MESH' and not o.hide_get() and not o.hide_render and o.name!='StudioFloor' and not o.name.startswith(('WIRE72','Visual','AUDIT72','ENV72','HW_01b'))]
stats={};boxes={o.name:bounds(o)for o in fixed};rows=[];clashes=[];minima=[];exact=0
for w in wires:
 r=json.loads(w['route_data']);row=dict(r)
 row['mesh_object']=w.name
 bm=world_bmesh(w);row['nonmanifold_edges']=sum(not e.is_manifold for e in bm.edges);row['degenerate_faces']=sum(f.calc_area()<1e-10 for f in bm.faces);bm.free()
 lo,hi=bounds(w);pairhits=[]
 for o in fixed:
  a,b=boxes[o.name]
  if any(min(hi[i],b[i])-max(lo[i],a[i])<=1e-5 for i in range(3)):continue
  v=intersection(w,o);exact+=1
  if v>.01:pairhits.append({'fixed':o.name,'volume_mm3':round(v,5)})
 row['solid_collisions']=pairhits
 if pairhits:clashes.append({'wire':w.name,'hits':pairhits})
 # Nearest sampled centerline to selected fixed surfaces; not a continuous route certificate.
 for n in ['S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','01_LowerBelly_Black']:
  bm=world_bmesh(objects[n]);tree=BVHTree.FromBMesh(bm);bm.free();best=1e9;where=None
  for p in r['sampled_centerline_mm']:
   hit=tree.find_nearest(Vector(p))
   if hit[3] is not None and hit[3]<best:best=hit[3];where=p
  minima.append({'wire':r['id'],'target':n,'sampled_surface_distance_minus_radius_mm':best-r['od_mm']/2,'at':where,'scope':'sampled distance only; positive values do not exclude centers inside solid material'})
 row['factory_excess_not_stored_mm']=max(0,r.get('available_lead_nominal_mm',0)-r['route_length_mm']) if 'available_lead_nominal_mm'in r else None
 if r['id']in ['T01','T02']:
  a=Vector(r['sampled_centerline_mm'][0]);b=Vector(r['sampled_centerline_mm'][-1]);a.z+=30
  row['necessary_T_lift30_straight_mm']=(a-b).length
  row['route_length_minus_lift30_straight_mm']=r['route_length_mm']-(a-b).length
 if r['id']in ['P01','P02']:
  a=Vector(r['sampled_centerline_mm'][0]);b=Vector(r['sampled_centerline_mm'][-1])
  if r['id']=='P01':b.z+=30
  else:a.z+=30
  row['necessary_lid_lift30_straight_mm']=(a-b).length
  row['route_length_minus_lid_lift30_straight_mm']=r['route_length_mm']-(a-b).length
 rows.append(row);print('WIRE',r['id'],'hits',len(pairhits),flush=True)
res={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'First thick routing failure audit. Only 7 purchased3135 OD bounds are source-backed; all physical pin endpoints, other OD and all bend limits unregistered. Routes include collisions, omit real housing/splice/heatshrink detail and storage of factory lead remainder. No assembly, movement or wiring approval.','count':len(rows),'exact_tests':exact,'wire_fixed_collisions':clashes,'sampled_clearance':minima,'routes':rows,'unclosed_required_items':['factory battery-to-T and DC-tail leads not modeled in this first50','actual H7/S2/servo/H4 pin/exit registration and complete housings','source-backed T and UL1015 factory insulated diameters','full uncut factory lead storage or approved proposed cut lengths','joint moving-harness feasible path; all 8 real mechanisms not established','continuous cover/T/battery extraction cable shape and force']}
(folder/'过程18_线束首次诊断.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
fields=['id','net','grade','od_mm','route_length_mm','generated_min_radius_mm','physical_endpoints_registered','bend_radius_verified','factory_excess_not_stored_mm']
with (folder/'线束清单_首次候选.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
 for r in rows:writer.writerow({k:r.get(k)for k in fields})
print('SUMMARY',len(rows),len(clashes),'exact',exact,flush=True)
# Separate OEM maximum bounding envelope diagnostic at unchanged support datum.
h=objects['ENV72_XFC506_53_Max_45p5x14p25x20'];envelope=[]
for n in ['C71_Fuse_RearKeeper','01_LowerBelly_Black','03_Upper_Deck_Tray_Printable','E08_NKK_switch_body','E16_DFR0753_motor','E16_DFR0753_logic']:
 v=intersection(h,objects[n]);envelope.append({'other':n,'intersection_mm3':v})
(folder/'保险座新外廓复核.json').write_text(json.dumps({'model_sha256':res['model_sha256'],'scope':'Conservative datasheet maximum box, not exact manufacturer solid or functional retention pass','tests':envelope,'old_front_lip_to_new_holder_side_y_gap_mm':23.875-20.75,'old_rear_lip_to_new_holder_side_y_gap_mm':40.2-38.125},ensure_ascii=False,indent=2),encoding='utf8')
