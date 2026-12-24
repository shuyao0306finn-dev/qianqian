import bpy,bmesh
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(HERE/"小螃蟹_v5.3_整机与八轴工程审核.blend"),load_ui=False,use_scripts=False)
for o in [bpy.data.objects[x] for x in ("01_LowerBelly_Black__v65","02_UpperShell_Orange__v65")]:
    bm=bmesh.new();bm.from_mesh(o.data)
    bm.verts.index_update();bm.faces.index_update()
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    print(o.name,"live",len([e for e in bm.edges if not e.is_manifold]),flush=True)
    table=defaultdict(list)
    for v in bm.verts:
        table[tuple(round(k,5) for k in v.co)].append(v)
    for e in bm.edges:
        if not e.is_manifold:
            print("edge",[(tuple(v.co),v.index) for v in e.verts],len(e.link_faces))
    same=[(p,len(vs)) for p,vs in table.items() if len(vs)>1]
    print("Duplicates",len(same),same[:45],flush=True)
    bm.free()
