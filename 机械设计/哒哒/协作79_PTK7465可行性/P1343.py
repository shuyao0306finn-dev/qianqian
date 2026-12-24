import json,numpy as np
from pathlib import Path
d=json.loads(Path('P1336.json').read_text())
with open('P1343.txt','w') as f:
 for k in ['trial','jit']:
  v=[v for a,v in d.items() if a.startswith(k)]
  print(k,len(v),np.max([r['totals'] for r in v],0),{s:max(r[s]for r in v)for s in v[0] if s!='totals'},file=f)
with open('P1343.csv','w')as f:
 print('pack_V,HplusL_A,VIN_floor_V,K_A_at_screen',file=f)
 for battery in [6.4,6.8,7.4,8.4]:
  for hl in [1,1.5,2]:
   for floor in [6,6.2]:
    I=min(4,(battery-floor)/.1);p=I*(battery-.1*I)
    print(battery,hl,floor,round(min(3,(p-5*hl/.8)*.85/6),3),sep=',',file=f)
