import bpy,json,hashlib
from pathlib import Path
d=Path.cwd()/'机械设计/哒哒/协作71_局部接口与固定'
def snap():
 out={}
 for o in bpy.data.objects:
  rec={'matrix':[list(r)for r in o.matrix_world],'parent':o.parent.name if o.parent else None,'hidden':o.hide_get(),'render_hidden':o.hide_render}
  if o.type=='MESH':rec['mesh']=hashlib.sha256(json.dumps({'v':[list(v.co)for v in o.data.vertices],'p':[list(p.vertices)for p in o.data.polygons]}).encode()).hexdigest()
  out[o.name]=rec
 return out
a=snap();sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(d/'过程15_边夹让位与壳内柱连通.blend'),load_ui=False)
b=snap()
r={'current_sha':sha,'checkpoint_sha':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'only_current':list(a.keys()-b.keys()),'only_checkpoint':list(b.keys()-a.keys()),'different':{n:{k:[a[n].get(k),b[n].get(k)]for k in a[n].keys()|b[n].keys()if a[n].get(k)!=b[n].get(k)}for n in a.keys()&b.keys()if a[n]!=b[n]}}
(d/'跨日模型身份核对.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8');print(r)
