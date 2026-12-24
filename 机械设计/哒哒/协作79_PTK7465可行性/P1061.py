import bpy,json,numpy as np
from pathlib import Path
def rd(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
s=bpy.context.scene;s.frame_set(1)
a=rd('P998');m=rd('P999');xx=np.array(rd('P1045')['X'])
obs={};ww={}
for o in s.objects:
 if o.type!='MESH':continue
 p=np.array([list(o.matrix_world@v.co)for v in o.data.vertices])
 if o.name.startswith('P275'):ww[o.name]=p.reshape(-1,32,3).mean(1).tolist()
 if o.name.startswith(('HW_11','P20_PTK','P156','P191','P289','P340','P316','P300','S71','P278','E0','E1','P170')):
  o.data.calc_loop_triangles()
  obs[o.name]=dict(p=p.tolist(),t=[list(t.vertices)for t in o.data.loop_triangles])
d=dict(model=Path(bpy.data.filepath).name,units='mm g rad; +Z up, -Y front. Hip +Z, knee local rotated by hip. Design axes, actual stops unknown.',axes=a['axes'],feet=a['feet'],mass=m,wire=ww,walk_only_envelope_rad=np.array([xx[:,6:].min(0),xx[:,6:].max(0)]).T.tolist(),physical_stops=None,source='P998 / P999 / P1045 / P1050. PTK drawing proxy, 18AWG upper OD 2.9. No real servo registration. P1046_v and P1047_v for cases. P1055 for CG.')
Path('P1061.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
np.savez_compressed('P1061geo.npz',**{n+'_'+k:np.array(v)for n,r in obs.items()for k,v in r.items()})
Path('P1061.txt').write_text(str(a['axes'])+'\n'+str([(k,len(v['p']))for k,v in obs.items()if k.startswith(('HW','P20'))])+'\n'+str([(k,v[0],v[-1])for k,v in ww.items()]))
