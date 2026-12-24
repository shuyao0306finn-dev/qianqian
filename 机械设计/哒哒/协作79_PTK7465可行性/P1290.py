from pathlib import Path
exec(Path('P1268.py').read_text(encoding='utf-8-sig').split('for d0 in')[0])
out={}
for name,b,l,u in objs:
 if name.startswith('P1289'):
  out[name]=[k for k,t,_,_ in objs if k!=name and b.overlap(t)]
Path('P1290.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
