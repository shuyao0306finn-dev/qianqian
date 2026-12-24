from pathlib import Path
import csv,numpy as np
rows=[]
for f in [1375,1381,1385]:
 for row in csv.DictReader(open(f'P{f}.csv')):
  n=int(row['case']);k=int(row['k'])
  if f==1381 and n in [1,3,6,8]:continue
  A=np.load('P%d_%d.npz'%({1375:1374,1381:1380,1385:1384}[f],n));B=np.load('P1384_%d.npz'%n)
  for j in ['X','L','dt','P']:
   assert np.allclose(A[j][k-1:k+2],B[j][k-1:k+2],atol=1e-9,rtol=0),(n,k,j)
  rows.append(row)
with open('P1387.csv','w',newline='')as file:
 w=csv.DictWriter(file,rows[0]);w.writeheader();w.writerows(rows)
Path('P1387.txt').write_text(str([len(rows),min(float(r['margin'])for r in rows),sum(int(r['bad'])for r in rows)]))
