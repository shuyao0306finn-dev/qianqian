from pathlib import Path
exec(Path("P530.py").read_text(encoding="utf-8-sig").split("out={}")[0])
d=json.loads(Path('P512.json').read_text())
out={}
for n in json.loads(Path('P532.json').read_text()):
 o=bpy.data.objects[n];b=bmesh.new();b.from_mesh(o.data);a=measure(b);b.transform(o.matrix_world);w=measure(b)
 out[n]=dict(local=a,world=w,passed=all(not any(m[k] for k in ['short','zero','open','winding','selfhits']) for m in [a,w]))
 b.free()
Path('P576.json').write_text(json.dumps(out))
exec(Path('P519.py').read_text(encoding='utf-8-sig').split('for o in hs+ks+[body]')[0])
exec('err=0;ends=[]'+Path('P519.py').read_text(encoding='utf-8-sig').split('err=0;ends=[]')[1].replace("P519.json","P576axes.json"))
