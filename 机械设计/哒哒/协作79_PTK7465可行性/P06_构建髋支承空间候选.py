"""Blender background fallback after dedicated MCP window closed.
Own P05 copy only. Design proposal; no false completed horn/chassis attachment.
"""
import bpy,bmesh,math,json,hashlib
from pathlib import Path
from mathutils import Vector
folder=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='P05_Working_LoadTransfer.blend'
col=bpy.data.collections.new('P06_髋独立支承提案_未采购未装配验收');bpy.context.scene.collection.children.link(col)
h=Vector((58.4,-24.45,67.25))
def link(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);return o
def ring(n,z,ro,ri,thick):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=ro,depth=thick,location=(h.x,h.y,h.z+z));o=link(bpy.context.object);o.name=n
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=ri,depth=thick+2,location=(h.x,h.y,h.z+z));c=bpy.context.object;bpy.context.view_layer.objects.active=o
 m=o.modifiers.new('Hollow','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.use_self=True;m.object=c;bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(c,do_unlink=True);return o
for i,z in enumerate([5.5,10.5]):
 o=ring('P06_Bearing688AZZ1_Envelope_'+str(i),z,8,4,5)
 o['source']='NSK688AZZ1 catalog8x16x5,4.02g,Cr1770N,C0r710N. Annulus envelope only, not OEM bearing CAD, not purchased.'
housing=ring('P06_FixedBearingHousing_PROPOSAL',8,10.5,8.05,10)
housing['design']='Proposed16.1 seat. Fit/retention/chassis fastening NOT validated.'
rotor=ring('P06_RotorHollowJournal_PROPOSAL',8,3.975,2.8,10)
rotor['design']='7.95OD/5.6 tool access; paired bearing centers5mm apart. Bore fit, journal strength and actual axial adjustment NOT validated.'
ring('P06_JournalShoulder_PROPOSAL',2.5,5,2.8,1)
bpy.ops.mesh.primitive_cube_add(size=1,location=(h.x,h.y,h.z+1));plate=link(bpy.context.object);plate.name='P06_DrivePlate_OEMHornInterface_OPEN';plate.dimensions=(25.5,14,2);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=2.8,depth=6,location=(h.x,h.y,h.z+1));c=bpy.context.object;bpy.context.view_layer.objects.active=plate
m=plate.modifiers.new('OEMCenterScrewToolAccess','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.use_self=True;m.object=c;bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(c,do_unlink=True)
plate['open']='OEM horn/positive clamp not built or verified. Do not call completed torque connection; actual MG horn shape/coupling/axial adjustment remain unknown.'
col['load_path']='Intent: thigh -> journal -> paired bearing -> chassis, MG90S drive torque. Chassis/rotor-to-thigh/OEM horn joints OPEN, no validated load bypass.'
col['BOM']='New bearing/fastener PROPOSAL ONLY.8 bearings/4hips add32.16g before holders; no procurement. NSK rating not transferable to unnamed low-cost bearing.'
out={'design_only':True,'parts':[],'bearing_source':'https://www.nsk.com/am-en/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/extra-small-ball-bearings-and-miniature-ball-bearings-metric-series/688azz1-esm-md.html'}
for o in col.objects:
 bm=bmesh.new();bm.from_mesh(o.data);out['parts'].append({'name':o.name,'volume_mm3':abs(bm.calc_volume()),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges)});bm.free()
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'P06_髋支承空间提案_非闭合机构.blend'))
out['model_sha256']=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
(folder/'P06_支承候选几何.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
bpy.context.scene.render.filepath=str(folder/'P06_髋支承内部位置.png');bpy.ops.render.render(write_still=True)
print(json.dumps(out,ensure_ascii=False),flush=True)
