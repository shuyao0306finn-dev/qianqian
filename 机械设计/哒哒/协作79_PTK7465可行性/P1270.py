from pathlib import Path
exec(Path('P1268.py').read_text(encoding='utf-8-sig').split('for d0 in')[0])
def good(t):
 c=np.array(t[:3]);d=np.array(t[3:])
 r=.5 if 43 not in d else 1
 a=c-d/2-r;h=c+d/2+r
 if any(k not in skip for k in check(c,d+2*r)):return False
 for name,b,l,u in objs:
  if name in skip or (a>=u).any() or (h<=l).any():continue
  if name.startswith('E'):return False
  for direction in [(0,0,1),(1,.013,.02),(.03,1,.01)]:
   pos=Vector(c);v=Vector(direction);n=0
   for j in range(30):
    p=b.ray_cast(pos,v)[0]
    if p is None:break
    n+=1;pos=p+.001*v
   if n%2:return False
 return True
res={k:[t for t in a if good(t)]for k,a in json.loads(Path('P1268.json').read_text()).items()}
Path('P1270.json').write_text(json.dumps(res))
exec(Path('P1269.py').read_text(encoding='utf-8-sig').replace('P1268','P1270').replace('P1269','P1271'))
