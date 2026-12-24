from pathlib import Path
import numpy as np,json
def data(i):return json.loads(Path(f'P{i}.json').read_text())
def save(k,d):Path(f'P{k}.json').write_text(json.dumps(d))
d=data(861);X=np.array(d['X']);n=len(X)-1
XX=np.vstack([X[:1]]+[X[1:]+np.r_[0,-2.5*i,np.zeros(12)]for i in range(3)])
save(880,dict(X=XX.tolist(),hp=d['hp'],kp=d['kp'],leg=d['leg']+d['leg'][1:]*2,tag=d['tag']+d['tag'][1:]*2))
for i,j in enumerate([868,871,872,876,877]):
 t=data(str(j)+'trace')
 for k in ['force','angle_change']:t[k]=t[k]+t[k][1:]*2
 save(str(881+i)+'trace',t)
def go(k,pairs):
 s=Path(f'P{k}.py').read_text(encoding='utf-8-sig')
 for a,b in pairs:s=s.replace(a,b)
 exec(s,dict(__file__=__file__))
go(526,[('P512','P880'),('P526','P886'),('521,526','881,886')])
go(527,[('P526','P886'),('P527','P887'),('521,526','881,886'),('110**2','80**2')])
