import sys;sys.stdout=open('P456.txt','w')
import numpy as np,json
for i in (441,451,454):
 x=np.degrees(np.array(json.load(open(f'P{i}path.json'))['X'])[:,10:])
 print(i,*[round(abs(np.diff(x,n,axis=0)).max()*90**n,2) for n in range(1,4)])
 r=json.load(open(f'P{i}.json'));print(r['margin'],max(r['Nm']),r['min_N'],r['allowed_mm'])
for i in (446,449,453):
 print(i,[round(q['min_swing'],5) for q in json.load(open(f'P{i}.json'))])

