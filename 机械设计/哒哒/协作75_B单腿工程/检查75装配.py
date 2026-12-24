from pathlib import Path
root=Path.cwd()
base=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(base,'own_geometry_helpers','exec'))
folder=root/'机械设计/哒哒/协作75_B单腿工程'
scene.frame_set(1) if 'scene' in globals() else bpy.context.scene.frame_set(1)
names=['B75_Savox_OEM_BODY','B75_EarCradle_28p4pitch_M2proposed','B75_ClawSkin_1p2_working','A67_P_UpperLink']
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'objects':[],'intersections':[],'scope':'Static candidate, no final horn/outer bearing/hip or movement approval'}
for n in names:
 bm=world_bmesh(objects[n]);v=abs(bm.calc_volume());out['objects'].append({'name':n,'volume_mm3':v,'solid_PLA_mass_g':v*.00124,'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges)});bm.free()
 print('MESH',out['objects'][-1],flush=True)
for a,b in [(names[0],names[1]),(names[0],names[2]),(names[0],names[3]),(names[1],names[2]),(names[1],names[3])]:
 v=intersection(objects[a],objects[b]);out['intersections'].append({'a':a,'b':b,'volume_mm3':v});print('PAIR',a,b,v,flush=True)
(folder/'过程22_静态接口检查.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
