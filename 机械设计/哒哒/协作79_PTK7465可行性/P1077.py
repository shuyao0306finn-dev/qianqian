from pathlib import Path
import numpy as np
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace('P801','P880').split('hits={}')[0])
X=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X']
for n,rr in json.loads(Path('P1076.json').read_text())['hits'].items():
 a=D[n.split('/')[0]];k=max(rr,key=lambda x:x[1])[0]
 for j,o in enumerate(hs+ks):o.rotation_quaternion=qs[j]@Quaternion((0,0,1),X[k,j+6])
 bpy.context.view_layer.update()
 b=D['P300_Joined'];t=tree(a);v=cache[b]
 pts=np.array([list(a.matrix_world@a.data.vertices[i].co)for j,_ in t.overlap(v)for i in a.data.polygons[j].vertices])
 print(n,k,pts.min(0),pts.max(0))

