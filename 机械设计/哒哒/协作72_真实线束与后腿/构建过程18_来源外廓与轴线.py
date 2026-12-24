import bpy,json
from mathutils import Vector
assert bpy.data.filepath.endswith('协作72_真实线束与后腿\\Crab72_Harness.blend')
col=bpy.data.collections.new('72_厂家外廓与轴线诊断_非打印');bpy.context.scene.collection.children.link(col)
def link(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o)
def cube(name,loc,size):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);link(o);return o
o=cube('ENV72_XFC506_53_Max_45p5x14p25x20',(0,31,39.75),(45.5,14.25,20))
o['source']='User XF-C506-53 PDF p1, max bounds, same lower mounting datum29.75; not a detailed OEM solid';o.hide_set(True);o.hide_render=True
o=cube('ENV72_MINI_Fuse_Full_10p9x3p8x16p3',(0,31,38.1),(10.9,3.8,16.3))
o['source']='Littelfuse MINI PDF p1 full blade including7.5mm terminals; seated height position remains conditional';o.hide_set(True);o.hide_render=True
records=json.loads("[{\"side\":\"RR\",\"servo\":\"HW_KneeServo_06a_RearLeg_Right_Teardrop_Orange\",\"arm\":\"04c_Femur_RearRight_Black\",\"archived_shaft_datum\":[-82.00000762939453,39.000003814697266,40.583641052246094],\"archived_shaft_axis\":[0.8609927892684937,-0.34088578820228577,-0.37747621536254883],\"shaft_mesh_center\":[-77.52284240722656,37.22739791870117,38.620765686035156],\"gear_mesh_center\":[-80.3641128540039,38.352317810058594,39.8664436340332],\"shaft_fit_eigenvalues\":[2.8799993726892685,2.880000736452465,3.9999991310605987],\"archived_black_hub_center\":[-79.5,37.5,40.583641052246094],\"archived_black_hub_axis\":[-0.09962164610624313,0.04764506220817566,0.9938841462135315],\"axis_angle_deg\":61.4984403359286,\"hub_center_to_shaft_line_mm\":1.18495585181291,\"case_arm_overlap_mm3\":1002.4152237384212,\"belly_arm_overlap_mm3\":440.14084028354125},{\"side\":\"RL\",\"servo\":\"HW_KneeServo_06b_RearLeg_Left\",\"arm\":\"04d_Femur_RearLeft_Black\",\"archived_shaft_datum\":[82.00000762939453,39.000003814697266,40.583641052246094],\"archived_shaft_axis\":[-0.8609927892684937,-0.34088578820228577,-0.37747621536254883],\"shaft_mesh_center\":[77.52284240722656,37.22739791870117,38.620765686035156],\"gear_mesh_center\":[80.3641128540039,38.352317810058594,39.8664436340332],\"shaft_fit_eigenvalues\":[2.8799993726892685,2.880000736452465,3.9999991310605987],\"archived_black_hub_center\":[79.5,37.5,40.583641052246094],\"archived_black_hub_axis\":[0.09962158650159836,0.04764510691165924,0.9938840270042419],\"axis_angle_deg\":61.49844665079262,\"hub_center_to_shaft_line_mm\":1.18495585181291,\"case_arm_overlap_mm3\":1002.4151306117523,\"belly_arm_overlap_mm3\":440.0509431182382}]")
def mat(name,color):
 m=bpy.data.materials.get(name)
 if m is None:m=bpy.data.materials.new(name)
 m.diffuse_color=(*color,1);m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*color,1)
 return m
red=mat('Audit72_Shaft_Red',(.7,.015,.01));blue=mat('Audit72_Hub_Blue',(.015,.15,.8))
def axisline(name,center,direction,m):
 center=Vector(center);axis=Vector(direction).normalized()
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.22,depth=22,location=center)
 o=bpy.context.object;o.name=name;o.rotation_euler=axis.to_track_quat('Z','Y').to_euler();link(o);o.data.materials.append(m)
 o['status']='Reconstructed archived MODEL axis only, not calibrated real MG90S';o.hide_set(True);o.hide_render=True
for r in records:
 axisline('AUDIT72_'+r['side']+'_SourceShaft',r['archived_shaft_datum'],r['archived_shaft_axis'],red)
 axisline('AUDIT72_'+r['side']+'_OldHub',r['archived_black_hub_center'],r['archived_black_hub_axis'],blue)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
bpy.ops.wm.save_as_mainfile(filepath=r'D:\ProjectFiles\Documents\ChatGPT\小螃蟹之旅\机械设计\哒哒\协作72_真实线束与后腿\过程18_厂家外廓与后腿轴线诊断.blend',copy=True,check_existing=False)
print('OEM_ENVELOPES_AND_MODEL_AXIS_DIAGNOSTICS_SAVED')
