from pathlib import Path
src=Path('P1221.py').read_text(encoding='utf-8-sig').split('out={}')[0].replace("P1221","P1227")
exec(src)
from P1216 import contact
def rerun():
 for f in sorted(Path.cwd().glob("P1226_P1220*.npz")):
  d=np.load(f);yield f.stem,d['X'],d['L'],d['dt'],contact(d['X'])[0]
out={}
for args in rerun():evaluate(*args)
