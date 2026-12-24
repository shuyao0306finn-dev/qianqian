from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
for i in [2,3]:
 o=D[f'P289_{i+3}'];h=D[f'P20_PTK_{i}_BODY'];b=bmesh.new();b.from_mesh(h.data);b.transform(Matrix.Translation((.18*np.sign(hp[i][0]),-.14,.16))@h.matrix_world)
 union(o,b,'DIFFERENCE')
 print(assess(o),len(tree(o).overlap(tree(h))))
s.name='P1159 | 四髋落装与后转臂'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1159_四髋落装与后转臂.blend'),compress=True)
exec(Path('P1152.py').read_text(encoding='utf-8-sig').replace('P1152','P1159'))

