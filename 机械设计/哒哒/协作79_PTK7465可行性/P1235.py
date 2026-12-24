import math,json,itertools
from pathlib import Path
cases=[]
for H,K,L in [(1,1.6,.5),(1,2.5,.5),(2,4,.5)]:
 for rail,eta,vlo in [(5,.8,4.95),(6,.85,5.76)]:
  power=5*(H+L)/.8+rail*K/eta
  I=(6.4-math.sqrt(6.4**2-.4*power))/.2
  vin=6.4-.10*I
  for shared in ([0,.03] if rail==5 else [0]):
   for frac in [.25,.4]:
    drop=shared*H+.03*K+.15*K*frac
    cases.append(dict(H=H,K=K,L=L,rail=rail,shared=shared,hottest_fraction=frac,required_input_A=I,Vin=vin,input_screen=I<=4 and vin>=6,drop=drop,end=round(vlo-drop,6),required_board_5Vmin=5+drop,required_board_4V8min=4.8+drop,margin_if_4V8=vlo-drop-4.8,margin_if_5V=vlo-drop-5))
assert all(c['margin_if_5V']<0 for c in cases if c['rail']==5)
assert abs(cases[0]['end']-4.842)<1e-6
Path('P1235.json').write_text(json.dumps(cases,indent=1))
