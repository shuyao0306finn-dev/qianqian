from pathlib import Path
src=Path('P1190.py').read_text(encoding='utf-8-sig').replace("lo,hi=np.array([r['mass_g'] for r in rows]).T","""for key in ['P289_5','P289_6']:
 v,p=read('P1208geo.json')[key];rows[ix[key]].update(center_mm=p,mass_g=[.001116*v,.001364*v])
lo,hi=np.array([r['mass_g'] for r in rows]).T""").replace('P1190mass','P1209mass').replace("if __name__=='__main__':run()","")
exec(src)
s=Path('P1191.py').read_text(encoding='utf-8-sig').split('for wide in')[0].replace('from P1190 import *','').replace('P1191.json','P1209.json')
exec(s)
wide=True
for j,r in enumerate(rows):
 if r['name'].startswith(('HW_11','P20_PTK_')):lo[j]-=2.5
def batch():
 for args in motions():
  if args[0].startswith('wave'):yield args
 for f in sorted(Path.cwd().glob('P1197_*.npz')):
  d=np.load(f);yield f.stem,d['X'],d['L'],d['dt'],d['P']
assert len(list(batch()))==12
out={}
exec(Path('P1127.py').read_text(encoding='utf-8-sig').split('def evaluate(')[1].split('exec(src[src.index')[0].join(['def force(','']).replace('P1127.json','P1209load.json'))
for args in batch():force(*args)
out={}
for args in batch():evaluate(*args)
