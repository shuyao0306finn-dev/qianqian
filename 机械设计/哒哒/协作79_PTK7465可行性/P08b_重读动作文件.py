from pathlib import Path
import bpy,json,hashlib
folder=Path(__file__).resolve().parent
reference=json.loads((folder/'P08_完整条件挥钳结果.json').read_text(encoding='utf8'))
skin=bpy.data.objects['PTK79_ClawRootReprofile_SkinCandidate'];rows=[]
for cycle in range(3):
 for i,p in enumerate(reference['poses']):
  frame=1+i+60*cycle;bpy.context.scene.frame_set(frame);bpy.context.view_layer.update()
  ev=skin.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
  z=min((ev.matrix_world@v.co).z for v in mesh.vertices);ev.to_mesh_clear()
  rows.append({'frame':frame,'actual_claw_min_z_mm':z,'expected_z_mm':p['minimum_all_claw_z_mm'],'error_mm':z-p['minimum_all_claw_z_mm']})
error=max(abs(r['error_mm'])for r in rows)
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Reopened saved Blender file;183 keyframe evaluations with duplicate cycle boundaries. Geometry reproducibility only, not mechanics/power/contact/heat verification.','maximum_keyframe_height_error_mm':error,'passed_geometry_reproduction':error<.001,'rows':rows}
(folder/'P08b_重读动作文件结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('REOPENED_KEYFRAMES_MAX_ERROR_MM',error,flush=True)
assert error<.001
