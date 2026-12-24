from pathlib import Path
exec(Path('P1024.py').read_text(encoding='utf-8-sig').split('r={}')[0])
with open('P1028.txt','w',encoding='utf8') as h:
 for j,r in enumerate(rows):
  if abs(C[0,j,1])>18 and nom[j]>4: print(j,r['name'],np.round(C[0,j],1),np.round([lo[j],nom[j],hi[j]],2),file=h)
 for r in rows:
  if r['name'].startswith('P170'):print(r,file=h)
