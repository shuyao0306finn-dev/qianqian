from pathlib import Path
exec(Path("P1018.py").read_text(encoding="utf-8-sig").split("results={}")[0].split(" def minout")[0]+"""
 a=m
 for _ in range(5):
  w=np.where(V-F*a[:,:,None]>0,lo,hi)
  a=(V*w).sum(2)/(F*w).sum(2)
 return a
""")
from scipy.optimize import linprog
r={}
for dt in [1,4,10000]:
 scores=[];norm=[];info=[]
 for tag in [1014,1015]:
  for i in range(5):
   d=dict(np.load('P%d_v_%d.npz'%(tag,i))); d['dt']*=dt
   a=robust(d)
   for j in range(4):
    k=np.where(d['L']==j)[0]
    k=k[np.argmin(a[k].min(1))]
    e=d['E'][k,a[k].argmin(),:2]
    scores.append(a[k].min());norm.append(e);info.append([float(scores[-1]),tag,i,int(k),j,e.tolist()])
 z=linprog([0,0,-1],A_ub=np.column_stack([norm,np.ones(len(norm))]),b_ub=scores,bounds=[(-3,3),(-3,3),(-10,10)])
 r[dt]=dict(opt=z.x.tolist(),minima=[min(row for row in info if row[4]==j) for j in range(4)])
put('P1024',r)
