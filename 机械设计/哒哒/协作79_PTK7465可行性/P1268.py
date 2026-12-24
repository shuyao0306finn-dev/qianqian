from pathlib import Path
exec(Path('P1263.py').read_text(encoding='utf-8-sig').split('out=[]')[0].replace('>65','>54'))
res={}
skip=['A82_卷线示意_4','A82_卷线示意_5','wire5','wire6']
for d0 in [[43,17,7],[17,43,7],[30,16,6],[16,30,6],[30,6,16],[6,30,16],[16,6,30],[6,16,30]]:
 d=np.array(d0)
 board=43 in d0
 options=[]
 seq=itertools.product(range(-9,10),range(-13,19),np.arange(79,83.1,.5)) if board else itertools.product(range(-43,44,3),range(-31,36,3),range(64,83,2))
 for c in seq:
  if c[2]-d[2]/2<54:continue
  if any(k not in skip for k in check(c,d+(2 if board else .4))):continue
  options.append(list(map(float,c))+d0)
 res[str(d0)]=options
 Path("P1268.json").write_text(json.dumps(res))
 print(d0,len(options),flush=True)
