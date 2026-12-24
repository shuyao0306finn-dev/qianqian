from pathlib import Path
import numpy as np
src=Path('P850.py').read_text(encoding='utf-8-sig').replace('P801.json','P880.json').replace('P850.json','P1032.json').replace("X=d['X']","X=np.load('P1031_1.3.npz')['X'];u=np.linspace(0,1,len(X));X-=(3*u**2-2*u**3)[:,None]*(X[-1]-d['X'][312])").replace("(a.parent==b.parent and not (a.name==\"P340_Arc\" or b.name==\"P340_Arc\"))","a.parent==b.parent")
exec(src)
