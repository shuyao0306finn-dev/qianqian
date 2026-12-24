from pathlib import Path
import json
z=json.loads(Path("P1081zones.json").read_text())
for i,p in [(0,[-5.5,13,75]),(4,[22.25,35,65]),(5,[-19.25,-10,80.25]),(8,[23,23,71.5]),(13,[-17.25,-24,78.75])]:z[i][:3]=p
Path("P1144zones.json").write_text(json.dumps(z))
src=Path('P1125.py').read_text(encoding='utf-8-sig').replace('P1081zones','P1144zones')
exec(src.split('def evaluate')[0])
mass=src[src.index("Path('P1125mass"):src.index('for side,a')]
exec(mass.replace('P1125mass','P1144mass'))
fn=Path('P1126.py').read_text(encoding='utf-8-sig')
exec(fn[fn.index('def evaluate('):fn.index('exec(src[src.index')].replace('P1126.json','P1144.json').replace('(3,6)','(6,)'))
exec(src[src.index('for side,a'):src.index('for f in sorted')])
for v in [1,1.22,1.5,2,3]:
 for f in sorted(Path.cwd().glob('P1124_*.npz')):
  d=np.load(f);evaluate(str(v)+'_'+f.stem,d['X'],d['L'],d['dt']/v,d['P'])

