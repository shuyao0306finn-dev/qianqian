from pathlib import Path
root=Path.cwd()
base=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(base,'own_geometry_helpers','exec'))
folder=Path(__file__).resolve().parent
bpy.context.scene.frame_set(1)
body='PTK79_BODY_DrawingRebuild_23p9_12_26p6';cradle='PTK79_EarCradle_27p8_M1p6_PROPOSAL'
pairs=[(body,n)for n in ['PTK79_ClawRootReprofile_SkinCandidate','A67_P_UpperLink','01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable',cradle]]
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'EXACT Boolean of seller-drawing approximation, single provisional knee location only. Shape uncertainty means neither overlap nor zero proves actual PTK fit. No real horn/screw/assembly/line path acceptance.','pairs':[]}
for a,b in pairs:
 v=intersection(objects[a],objects[b]);r={'a':a,'b':b,'intersection_mm3':v};out['pairs'].append(r);print(r,flush=True)
protected=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','E01_OLED17009']
def ident(n):
 o=bpy.data.objects[n];return hashlib.sha256(repr(([tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[tuple(r)for r in o.matrix_world])).encode()).hexdigest()
current={n:ident(n)for n in protected}
bpy.ops.wm.open_mainfile(filepath=str(root/'机械设计/哒哒/协作75_B单腿工程/过程32_分体接口候选_未闭合.blend'))
out['protected_geometry_matrix_equal_to75']={n:current[n]==ident(n)for n in protected}
assert all(out['protected_geometry_matrix_equal_to75'].values())
(folder/'P04_局部装入诊断.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
