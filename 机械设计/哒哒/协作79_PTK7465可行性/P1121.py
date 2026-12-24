from pathlib import Path
exec(Path('P1111.py').read_text(encoding='utf-8-sig').split("def evaluate")[0])
report={}
for n in (1046,1047):
 for i in range(5):
  d=np.load(f'P{n}_v_{i}.npz')
  X,L,P=d['X'],d['L'],d['P'];dt=np.tile(d['dt'],3)
  C=np.array([fk(x)[0]for x in X])
  E=d['E']
  report[f'{n}_{i}']=[summarize(margins(C,E,X,dt,s,[2]))for s in (0,.25,.5,1)]
  Path('P1121.json').write_text(json.dumps(report))
