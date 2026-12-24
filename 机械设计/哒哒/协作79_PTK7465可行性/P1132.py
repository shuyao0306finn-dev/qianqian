from pathlib import Path
exec(Path("P1119.py").read_text(encoding="utf-8-sig").replace('frames=rd("P1050time")','X=np.load("P1124_1047_1.npz")["X"]\nframes=rd("P1130time")').replace('675+720','807+720').replace('2056','2188').replace('P1119','P1132').replace('P1114','P1131'))
