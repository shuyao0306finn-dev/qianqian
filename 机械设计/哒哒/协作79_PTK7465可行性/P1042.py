from pathlib import Path
import numpy as np
src=Path('P850.py').read_text(encoding='utf-8-sig').replace('P801.json','P880.json').replace('P850.json','P1042.json').replace("X=d['X']","X=json.loads(Path('P1038.json').read_text())['X'][140:157]").replace("(a.parent==b.parent and not (a.name==\"P340_Arc\" or b.name==\"P340_Arc\"))","a.parent==b.parent")
exec(src)
