from pathlib import Path
exec(Path('P1270.py').read_text(encoding='utf-8-sig').split('res={')[0])
sets=json.loads(Path('P1271.json').read_text())
for _,a,m,n in sets:
 def fit(t):
  return good(t) and all(np.max(abs(np.array(t[:3])-v[:3])-(np.array(t[3:])+v[3:])/2)>=.5 for v in (m,n))
 print(a,[[r,fit([a[0]+r*(21.5+q/2),*a[1:3],q,6,4])]for r in [-1,1]for q in [5,10]],flush=True)
 if a[0]==2:
  p=[]
  for c in itertools.product(range(-39,40,2),range(-26,31,2),range(70,83,2)):
   t=[*c,16,16,9]
   if np.max(abs(np.array(c)-a[:3])-(np.array(t[3:])+a[3:])/2)>=1 and fit(t):p.append(t)
  print('ring',len(p),p[:3],flush=True)
