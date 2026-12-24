from pathlib import Path
exec(Path('P1273.py').read_text(encoding='utf-8-sig').split('  p=[]')[0]+'  break')
out=[]
for shape in [[16,5,4],[16,4,5]]:
 p=[]
 for c in itertools.product(range(-26,-8),range(-35,-28),range(76,82)):
  t=[*c,*shape]
  if any(np.max(abs(np.array(c)-v[:3])-(np.array(shape)+v[3:])/2)<.5 for v in [a,[-24.5,-7,81,10,6,4],[26,-7,81,5,6,4]]):continue
  if fit(t):p.append(t)
 out.append([shape,len(p),sorted(p,key=lambda v:np.linalg.norm(np.array(v[:3])-[-16,-32,79]))[:4]])
Path('P1283.json').write_text(json.dumps(out))

