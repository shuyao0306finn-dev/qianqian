import numpy as np
from pathlib import Path
d=np.load('P1234.npz');t=np.r_[0,d['dt'].cumsum()]
f=open('P1241.txt','w')
for g in sorted(Path.cwd().glob('P1226_P1220_*.npz')):
 X=np.load(g)['X'];print(g.stem,(X[-1]-X[624]).round(5),file=f)
for i in [0,8,26,68,84,90,95,96,105,120,135,142,148,151,167,171,221,227,258,286,289,312]:print(i,round(t[i],3),file=f)
