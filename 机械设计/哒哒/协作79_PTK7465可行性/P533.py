from pathlib import Path
exec(Path('P441.py').read_text(encoding='utf-8-sig').split("XX=")[0])
from collections import Counter
for j in [521,523,524]:
 d=json.loads(Path(f'P526_{j}.json').read_text());X=np.array(d['X']);L=d['leg']
 a=np.array([sole(x,full) for x in X]);out=[]
 for i in range(4):
  sel=np.array([l!=i and l>=0 for l in L])
  p=a[sel,i];out.append(dict(points=Counter(str(q)for q in p.round(3)).most_common(5),min=p.min(0).tolist(),max=p.max(0).tolist()))
 save(f'P533_{j}.json',out)
