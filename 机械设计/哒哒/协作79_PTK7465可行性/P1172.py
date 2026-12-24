from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
r={}
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 x,y,z=hp[i];tr=ts['P300_Joined'];q=[]
 for a in np.arange(0,360,5):
  u=x+1.56*math.cos(math.radians(a));v=y+1.56*math.sin(math.radians(a))
  b=tr.ray_cast((u,v,20),(0,0,1),10)[0];c=tr.ray_cast((u,v,28.23),(0,0,-1),6)[0]
  if b and c:q.append(c.z-b.z)
 print(i,len(q),min(q),max(q))
 r[i]=[q,{}]
 for k in [10,13]:
  o=D[f'TestPin_{i}_{k}'];p=np.mean([list(o.matrix_world@v.co)for v in o.data.vertices],0)
  rod=cyl((*p[:2],91),1.45,39.5)
  r[i][1][k]=[hits(rod),hits(cyl(p,.79,4.3))]
 print(r[i][1])
put('P1172',r)
exec(Path('P1166.py').read_text(encoding='utf-8-sig').replace('P1166','P1172frames'))
