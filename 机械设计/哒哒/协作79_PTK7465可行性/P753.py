from pathlib import Path
import json,numpy as np
d=json.loads(Path('P751.json').read_text());out=[]
for k,m in d.items():
 p=np.array(m['vertices']);out.append(f"{k} {m['parent']} {m['visible']} {m['render']} {len(p)} {p.min(0).round(1)} {p.max(0).round(1)}")
Path('P753.txt').write_text('\n'.join(out))
