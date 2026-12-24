from pathlib import Path
import numpy as np
exec(Path("P850.py").read_text(encoding="utf-8-sig").replace('P801.json','P880.json').replace("X=d['X']","X=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X'][:313]").replace('P850.json','P1076.json').replace('for i,a in enumerate(mov):','for i,a in enumerate(mov):\n  if a.name not in ("P316_Rear_2","P316_Rear_3"):continue').replace('for b in fixed+mov[:i]:','for b in [D["P300_Joined"]]:'))
