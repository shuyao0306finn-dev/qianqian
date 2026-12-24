from pathlib import Path
import numpy as np
v=np.load('P1149_3.npz')['speed'];u=np.arange(len(v))%312
for k,w,f in [(135,20,.55),(175,15,.76),(278,17,.88),(217,16,.85)]:
 v*=1-(1-f)*np.maximum(0,1-((u-k)/w)**2)**3
np.savez("P1184.npz",speed=v)
exec(Path('P1174.py').read_text(encoding='utf-8-sig').replace('P1174','P1184').replace('exec(s)',"""exec(s.replace('P1149_3.npz','P1184.npz'))"""))
