import numpy as np
a=np.load('P1047_v_1.npz');b=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')
with open('P1123.txt','w')as f:
 for j in range(0,312,8):print(j,a['L'][j],np.degrees(a['X'][j,8:10]).round(2),np.degrees(b['X'][j,8:10]).round(2),file=f)
