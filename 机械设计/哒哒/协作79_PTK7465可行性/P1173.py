from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
base=D['P300_Joined']
for i in [0,1]:
 x,y,z=hp[i];b=bmesh.new()
 bmesh.ops.create_cone(b,cap_ends=True,segments=64,radius1=2.65,radius2=4.05,depth=2.73,matrix=Matrix.Translation((x,y,26.585)))
 union(base,b)
print(assess(base))
print([k for k,v in ts.items()if tree(base).overlap(v) and not ts['P300_Joined'].overlap(v)][:20])
s.name='P1173 | 前髋补强与调速自验'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1173_前髋补强与调速自验.blend'),compress=True)
exec(Path('P1172.py').read_text(encoding='utf-8-sig').replace('P1172','P1173'))
exec(Path('P1152.py').read_text(encoding='utf-8-sig').split('obs2=')[0].replace('P1152','P1173'))
