from pathlib import Path
exec(Path('P754.py').read_text(encoding='utf-8-sig').split("if __name__")[0].replace('P751.json','P990.json'))
def split(a):
 link={}
 for i,row in enumerate(a):
  for p in row:link.setdefault(tuple(p.round(6)),[]).append(i)
 unseen=set(range(len(a)))
 while unseen:
  cur=[unseen.pop()];found=[]
  while cur:
   i=cur.pop();found.append(i)
   for p in a[i]:
    for j in link[tuple(p.round(6))]:
     if j in unseen:unseen.remove(j);cur.append(j)
  yield a[found]
out=[]
for name in d:
 t=mesh(name);out.append(name)
 for y in np.arange(-20.01,-41,-1):
  a=cut(t,np.array([0,1,0]),y)[:,:,[0,2]]
  out.append(str(round(y))+' '+' '.join(str(p.min(0).round(1))+'..'+str(p.max(0).round(1))for row in split(a) if len(p:=row[:,0])>2))
Path('P991.txt').write_text('\n'.join(out))
