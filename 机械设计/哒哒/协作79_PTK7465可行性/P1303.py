from pathlib import Path
exec(Path('P1293.py').read_text(encoding='utf-8-sig').split('pts=np.mgrid')[0])
out={}
for name,b,l,u in objs:
 if name.startswith('P1302'):
  out[name]=[k for k,t,_,_ in objs if k!=name and b.overlap(t)]
for c,d in [([-23,-13,83],[10.9,4.1,19.9]),([8,-6,80],[4.2,4.2,27]),([8,-23,80],[4.2,4.2,27])]:
 b,v=box(c,np.array(d))
 out[str(c)]=[k for k,t,_,_ in objs if b.overlap(t)]
Path('P1303.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
