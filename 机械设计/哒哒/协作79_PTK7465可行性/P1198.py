from P1190 import *
s=Path('P1191.py').read_text(encoding='utf-8-sig').split('for wide in')[0].replace('P1191.json','P1198.json')
exec(s)
wide=True
for j,r in enumerate(rows):
 if r['name'].startswith(('HW_11','P20_PTK_')):lo[j]-=2.5
def batch():
 for f in sorted(Path.cwd().glob('P1197_*.npz')):
  d=np.load(f);yield f.stem,d['X'],d['L'],d['dt'],d['P']
assert len(list(batch()))==10
out={}
exec(fn if False else Path('P1127.py').read_text(encoding='utf-8-sig').split('def evaluate(')[1].split('exec(src[src.index')[0].join(['def force(','']).replace('P1127.json','P1198load.json'))
for args in batch():force(*args)
out={}
for args in batch():evaluate(*args)
