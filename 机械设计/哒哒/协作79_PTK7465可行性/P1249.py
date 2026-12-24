from pathlib import Path
import numpy as np
plan=np.loadtxt('P1247.csv',delimiter=',',skiprows=1)
for k0 in [380,399]:
 j0,i0=plan[k0,1:3].astype(int)
 d=np.load('P1226_P1220_1047_4_1.npz')
 T=np.r_[0,np.cumsum(np.load('P1234.npz')['dt'])][:i0+1];dur=2*(T[i0]-T[j0])
 T[j0:]=T[j0]+dur*(1-np.sqrt(np.maximum(0,1-2*(T[j0:]-T[j0])/dur)))
 xx=d['X'][:i0+1]
 name='P1249_'+str(k0)
 np.savez(name+'.npz',X=np.vstack([xx,xx[-1],xx[-1]]),dt=np.r_[np.diff(T),.05,.55])
 src=Path('P1238.py').read_text(encoding='utf-8-sig').replace('P1237_380',name).replace('P1238',name).replace('380',str(k0)).replace('450',str(j0)).replace('454',str(i0))
 exec(src)
 print(name,frames[[k0,j0,i0,-1]])
