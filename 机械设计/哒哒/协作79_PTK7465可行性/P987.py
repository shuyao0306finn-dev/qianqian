from pathlib import Path
exec(Path("P986.py").read_text(encoding="utf-8-sig").split("r={};peak=")[0].replace('P986','P987'))
belly=D['P300_Joined'];out={}
for a in [0,.25,.5,1,2,3,4,5,6,8,10,12,15,20,25,35,45,55,60,65,70]:
 vs,q,b=flex(a);apply(vs);v=[]
 for o in [mot]+lines:
  for j in [belly,e,pick('E02')[0],mot,block,lines[1]]:
   if o==j:continue
   if any(max(x[0],y[0])-min(x[1],y[1])>3 for x,y in zip(bb[o],bb[j])):continue
   dd=3;best=None
   for p in vs[o]:
    t=base[j].find_nearest(Vector(p),dd)[3]
    if t!=None:dd=t;best=list(p)
   if best:v.append((o.name,j.name,round(dd,4),best))
 out[a]=v
 print(a,[(r[0][-3:],r[1][-5:],r[2])for r in v if r[2]<.65])
Path('P987diag.json').write_text(json.dumps(out))
