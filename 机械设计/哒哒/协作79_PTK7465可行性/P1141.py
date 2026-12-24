from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
print(hp)
for n in ['P289_0','P340_Arc','P289_5','P289_6','P300_Joined']:
 o=D[n];p=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);print(n,len(p),p.min(0),p.max(0))
 if n=='P289_0':
  for z in range(16,74,2):
   u=p[abs(p[:,2]-z)<1,:2]-hp[0,:2]
   if len(u):print(z,len(u),u.min(0).round(2),u.max(0).round(2))
for o in obs:
 if o.parent==D['P20_Hip_0']:print(o.name)
