from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
r={}
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 gr=[o for o in obs if o.parent==D[f'P20_Hip_{i}']]
 r[i]=[]
 for j,o in enumerate(gr):
  for u in gr[:j]:
   if ts[o.name].overlap(ts[u.name]):r[i].append([o.name,u.name])
 print(i,r[i])
print('plate')
for j in range(4):
 print(j,[o.name for o in obs if o.name.startswith('A82_') and o.parent==D[f'P20_Hip_{j}']])
put('P1167',r)
