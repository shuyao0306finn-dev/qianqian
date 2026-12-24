from pathlib import Path
exec(Path('P1273.py').read_text(encoding='utf-8-sig').split('  p=[]')[0]+'  break')
out=[]
for shape in [[16,16,9],[16,9,16],[9,16,16],[14,14,8],[12,12,7],[16,5,4]]:
 p=[]
 for c in itertools.product(range(-40,41,2),range(-26,31,2),range(68,84,2)):
  t=[*c,*shape]
  if any(np.max(abs(np.array(c)-v[:3])-(np.array(shape)+v[3:])/2)<.5 for v in [a,[-24.5,-7,81,10,6,4],[26,-7,81,5,6,4]]):continue
  if fit(t):p.append(t)
 out.append([shape,len(p),sorted(p,key=lambda v:np.linalg.norm(np.array(v[:3])-[-29,-7,81]))[:4]])
Path('P1274.json').write_text(json.dumps(out))
