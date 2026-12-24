import bpy, math, json
from mathutils import Vector
assert bpy.data.filepath.endswith('协作72_真实线束与后腿\\Crab72_Harness.blend'), 'Wrong working model'
routes=json.loads("[{\"id\":\"P03\",\"net\":\"POS_SPLIT_TO_MOTOR_VIN\",\"od_mm\":2.9,\"points\":[[-34,-10,66],[-34,20,68],[-34,30,68],[-34,40,56],[-34,40,50],[-36,24,44]],\"grade\":\"3135_18AWG_OD_MAX_2p9\",\"physical_endpoints_registered\":false,\"bend_radius_verified\":false,\"planner_requested_regional_start\":[-34,-9,66],\"planner_requested_regional_end\":[-36,24,44],\"regional_start_offset_mm\":1,\"regional_end_offset_mm\":0,\"status\":\"Regional routing repair; actual pin registration and bending limits remain unverified\"},{\"id\":\"G01\",\"net\":\"GND_SPLIT_TO_MOTOR_VIN_GND\",\"od_mm\":2.9,\"points\":[[-40,-10,66],[-40,32,60],[-38,40,58],[-38,40,50],[-40,30,44]],\"grade\":\"3135_18AWG_OD_MAX_2p9\",\"physical_endpoints_registered\":false,\"bend_radius_verified\":false,\"planner_requested_regional_start\":[-40,-9,66],\"planner_requested_regional_end\":[-39,30,45],\"regional_start_offset_mm\":1,\"regional_end_offset_mm\":1.4142135623730951,\"status\":\"Regional routing repair; actual pin registration and bending limits remain unverified\"}]")
col=bpy.data.collections.get('72_逐条返修_两段待核')
if col is None:
 col=bpy.data.collections.new('72_逐条返修_两段待核');bpy.context.scene.collection.children.link(col)
def mat(name,color):
 m=bpy.data.materials.get(name)
 if m is None:m=bpy.data.materials.new(name)
 m.diffuse_color=(*color,1);m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=.65
 return m
red=mat('Wire72_Pos_Red',(0.5,.015,.01));black=mat('Wire72_GND_Black',(.012,.015,.02));amber=mat('Wire72_Unverified_Amber',(.8,.28,.015));green=mat('Wire72_Signal_Green',(.02,.35,.12))
def rounded(raw,radius=8):
 ps=[Vector(p)for p in raw];out=[ps[0]];radii=[];issues=[]
 for i in range(1,len(ps)-1):
  p=ps[i];u=p-ps[i-1];v=ps[i+1]-p;lu=u.length;lv=v.length
  if min(lu,lv)<.01:issues.append('repeated point');continue
  u.normalize();v.normalize();theta=math.acos(max(-1,min(1,u.dot(v))))
  if theta<.01:out.append(p);continue
  if theta>math.pi-.01:issues.append('reversal');out.append(p);continue
  t=min(radius*math.tan(theta/2),lu*.4,lv*.4);rr=t/math.tan(theta/2);radii.append(rr)
  n=u.cross(v).normalized();a=p-u*t;c=a+n.cross(u)*rr;q=a-c
  for j in range(max(4,math.ceil(rr*theta/.8))+1):
   angle=theta*j/max(4,math.ceil(rr*theta/.8));out.append(c+q*math.cos(angle)+n.cross(q)*math.sin(angle)+n*n.dot(q)*(1-math.cos(angle)))
 out.append(ps[-1]);return out,radii,issues
for r in routes:
 name='REROUTE72_'+r['id']
 old=bpy.data.objects.get(name)
 if old is not None:bpy.data.objects.remove(old,do_unlink=True)
 points,radii,issues=rounded(r['points'])
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r['od_mm']/2;cu.bevel_resolution=2;cu.use_fill_caps=True
 sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for p,v in zip(sp.points,points):p.co=(*v,1)
 o=bpy.data.objects.new(name,cu);col.objects.link(o)
 if r['grade']=='3135_18AWG_OD_MAX_2p9':cu.materials.append(black if 'GND' in r['net']else red)
 else:cu.materials.append(green if r['id'].startswith(('OLED','UART','SPK'))else amber)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 o=bpy.context.object
 r['sampled_centerline_mm']=[list(p)for p in points];r['route_length_mm']=sum((b-a).length for a,b in zip(points,points[1:]));r['generated_min_radius_mm']=min(radii)if radii else None;r['geometry_issues']=issues
 o['route_data']=json.dumps(r,ensure_ascii=False);o['not_printable']='Harness routing candidate, not final installed wire or print part'
for n in ['HW_01b_OLED_H7_BendZone']:bpy.data.objects[n].hide_render=True
bpy.context.scene['72_harness_scope']='Only two repaired regional OD2.9 routes shown. Original first50 drafts failed and are archived hidden. Actual endpoints/bend/strain/motion remain open. Other lead diameters/physical endpoints and all bend limits unverified. Candidate tubes, not assembly acceptance.'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
bpy.ops.wm.save_as_mainfile(filepath=r'D:\ProjectFiles\Documents\ChatGPT\小螃蟹之旅\机械设计\哒哒\协作72_真实线束与后腿\过程20_两段主干绕托盘返修.blend',copy=True,check_existing=False)
print('CANDIDATE_WIRES',len(routes),'source-backed OD',sum(r['grade']=='3135_18AWG_OD_MAX_2p9'for r in routes))
print(json.dumps([{k:r[k]for k in ['id','od_mm','route_length_mm','generated_min_radius_mm','grade']}for r in routes],ensure_ascii=False))
