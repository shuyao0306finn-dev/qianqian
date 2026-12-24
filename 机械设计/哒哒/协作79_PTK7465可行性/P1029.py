from pathlib import Path
exec(Path('P1024.py').read_text(encoding='utf-8-sig').split('r={}')[0])
with open('P1029.txt','w') as f:
 for i,r in enumerate(rows):
  if (owner==i).sum()>1:print(r['name'],sum(owner==i),np.ptp(corners[owner==i],0),file=f)
 for k in range(0,313,8):
  print(k,L[k],np.round(np.degrees(X[k,3:6]),2),np.round(X[k,:3],2),file=f)
 print(np.degrees(np.max(abs(X[:,6:]),0)),file=f)
