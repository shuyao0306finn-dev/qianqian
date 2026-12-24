from pathlib import Path
exec(Path('P441.py').read_text(encoding='utf-8-sig').split("XX=")[0])
out={}
for case in [521,522,523,524,525]:
 d=json.loads(Path(f'P526_{case}.json').read_text());X=np.array(d['X']);L=d['leg']
 r=json.loads(Path(f'P527_{case}.json').read_text())
 for k in {r['stat'][0],r['dyn'][0]}:
  x=X[k];p=coords(x,sole(x,full));cx=json.loads(Path('P512.json').read_text());y=np.array(cx['X'][k]);q=coords(y,sole(y,full))
  out[f'{case}_{k}']=dict(omit=L[k],original=cx['leg'][k],p=p.round(2).tolist(),delta=(p-q).round(2).tolist())
save('P531.json',out)
