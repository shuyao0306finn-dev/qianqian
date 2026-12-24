from pathlib import Path
import json,numpy as np
def read(n):return Path(f'P{n}.py').read_text(encoding='utf-8-sig')
def run(n,changes):
 s=read(n)
 for a,b in changes:s=s.replace(a,b)
 exec(s,dict(__file__=__file__))
r=json.loads(Path("P703trace.json").read_text())
raw=json.loads(Path("P702_62.json").read_text())
for k in range(14):
 t=k/13;w=t*t*t*(10-15*t+6*t*t)
 for i in [k,-1-k]:
  r['normals'][i]=((1-w)*np.array(raw['normals'][i])+w*np.array(r['normals'][i])).tolist()
Path('P724trace.json').write_text(json.dumps(r))
run(485,[('P460','P702'),('484','724'),('P485','P725'),('105','62'),('15/r','2/r')])
for m in range(2):
 h=[('P512','P701'),('P513','P702'),('P515','P725'),('P520',f'P{726+m}'),('521+number',f'{728+5*m}+number'),('solve(110)','solve(62)')]
 if m:h.extend([('if g<worst:', 'if ss==(1,1,-1,1) and ee==(1,1,-1,-1):')])
 run(520,h)
run(526,[('P512','P701'),('P526','P738'),('521,526','728,738')])
run(527,[('P526','P738'),('P527','P739'),('521,526','728,738'),('110**2','62**2')])
