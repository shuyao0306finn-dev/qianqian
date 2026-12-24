import numpy as np
from pathlib import Path
z=np.load('P1322.npy')
Path('P1322a.txt').write_text(str([(i,round(float(z[i]),3)) for i in range(312) if z[i]!=1][::4]))
