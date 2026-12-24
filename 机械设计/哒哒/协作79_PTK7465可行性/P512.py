from pathlib import Path
import json,math
d=json.loads(Path("P441path.json").read_text());XX=[];LL=[];tags=[];changed=[]
for k,x in enumerate(d['X']):
 matched=False
 for j,start in enumerate([32,76,140,184]):
  t=k%248-start
  if not 0<=t<=32:continue
  matched=True
  i=[2,1,3,0][j];sign=[1,-1,-1,1][i]
  for h in (range(6) if t==0 else range(5,-1,-1) if t==32 else [5]):
   lift=3.3*math.sin(h*math.pi/10)**2*math.cos(min(12,t,32-t)*math.pi/24)**2
   q=x.copy();q[10+i]+=math.radians(sign*lift)
   if lift>1e-7:changed.append(len(XX))
   XX.append(q);LL.append(i if h else -1);tags.append('move' if 0<t<32 else ('guard' if h else 'support'))
 if not matched:XX.append(x);LL.append(-1);tags.append('support')
assert len(XX)==1153 and tags.count('move')==496
Path('P512.json').write_text(json.dumps(dict(X=XX,leg=LL,tag=tags,hp=d['hp'],kp=d['kp'],changed=changed)))
def read(n):return Path('P'+str(n)+'.py').read_text(encoding='utf-8-sig')
def run(s):exec(s,dict(__file__=__file__))
s=read(460).replace('P460','P513').replace('P441path','P512').replace("json.loads(Path('P458changes.json').read_text())","d").replace('90,105,120,135,150','110,')
run(s)
run(read(484).replace('P460','P513').replace('P484','P514').replace('105','110'))
run(read(485).replace('P460','P513').replace('484','514').replace('P485','P515').replace('105','110'))
for suf,mask in [('516',"np.array(read('P512')['tag'])=='move'"),('517',"L>=0")]:
 run(read(487).replace('P460','P513').replace('P485','P515').replace('P487','P'+suf).replace('105','110').replace('(L>=0) & ~np.isin(np.arange(len(L))%248,[108,216])',mask))


