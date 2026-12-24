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
  for h in (range(5) if t==0 else range(4,-1,-1) if t==32 else [4]):
   lift=3.3*math.sin(h*math.pi/8)**2*math.cos(min(12,t,32-t)*math.pi/24)**2
   q=x.copy();q[10+i]+=math.radians(sign*lift)
   if lift>1e-7:changed.append(len(XX))
   XX.append(q);LL.append(i if h else -1);tags.append('move' if 0<t<32 else ('guard' if h else 'support'))
 if not matched:XX.append(x);LL.append(-1);tags.append('support')
assert len(XX)==1121 and tags.count('move')==496
Path('P505.json').write_text(json.dumps(dict(X=XX,leg=LL,tag=tags,hp=d['hp'],kp=d['kp'],changed=changed)))
def read(n):return Path('P'+str(n)+'.py').read_text(encoding='utf-8-sig')
def run(s):exec(s,dict(__file__=__file__))
s=read(460).replace('P460','P506').replace('P441path','P505').replace("json.loads(Path('P458changes.json').read_text())","d").replace('90,105,120,135,150','110,')
run(s)
run(read(484).replace('P460','P506').replace('P484','P507').replace('105','110'))
run(read(485).replace('P460','P506').replace('484','507').replace('P485','P508').replace('105','110'))
for suf,mask in [('509',"np.array(read('P505')['tag'])=='move'"),('510',"L>=0")]:
 run(read(487).replace('P460','P506').replace('P485','P508').replace('P487','P'+suf).replace('105','110').replace('(L>=0) & ~np.isin(np.arange(len(L))%248,[108,216])',mask))

