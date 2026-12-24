"""Own dedicated candidate only. Robust Boolean unavailable in MCP safe-mode RNA setter.
Never touches source model/user window. Save new stage only after topology/volume checks.
"""
import bpy,bmesh,json
from pathlib import Path
folder=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='过程30_钳甲承力芯一体候选.blend'
skin=bpy.data.objects['B75_ClawSkin_1p2_working'];core=bpy.data.objects['B75_LoadCore_EarCradle_Ribs']
failed=bpy.data.objects['B75_ClawLoadPart_OnePiece_WORKING'];failed.name='B75_FAILED30_UnionLostCore';failed.hide_set(True);failed.hide_render=True
new=skin.copy();new.data=skin.data.copy();new.name='B75_ClawLoadPart_OnePiece_WORKING';bpy.data.collections['75_B单腿_厂家接口候选'].objects.link(new);new.hide_set(False);new.hide_render=False
bpy.context.view_layer.objects.active=new
mod=new.modifiers.new('RobustExactCoreUnion','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.use_self=True;mod.use_hole_tolerant=True;mod.object=core
bpy.ops.object.modifier_apply(modifier=mod.name)
bm=bmesh.new();bm.from_mesh(new.data);bm.transform(new.matrix_world)
todo=set(bm.verts);sizes=[]
while todo:
 stack=[todo.pop()];count=0
 while stack:
  v=stack.pop();count+=1
  for e in v.link_edges:
   w=e.other_vert(v)
   if w in todo:todo.remove(w);stack.append(w)
 sizes.append(count)
out={'volume_mm3':abs(bm.calc_volume()),'solid_PLA_mass_g':abs(bm.calc_volume())*.00124,'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'components':sizes,'min_z_mm':min(v.co.z for v in bm.verts)}
bm.free();print(json.dumps(out),flush=True)
assert out['volume_mm3']>8000 and out['volume_mm3']<11000,out
assert out['nonmanifold_edges']==0 and len(sizes)==1,out
new['scope']='Robust exact union, one connected skin/core; topology only. Fit, wall self-intersection, strength/horn/hip path NOT accepted.'
skin.hide_set(True);skin.hide_render=True;core.hide_set(True);core.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'过程31_一体承力钳精确求并.blend'))
(folder/'过程31_一体件拓扑.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
