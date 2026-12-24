from pathlib import Path
src=Path("P1147.py").read_text(encoding='utf-8-sig')
exec(src.split("r['after']")[0].replace('40.2),(11,6.9,16.48)','39.15),(11,7.1,17.85)'))
def trim(o):
 b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.000025)
 left=set(b.verts);cc=[]
 while left:
  st=[left.pop()];c=[]
  while st:
   w=st.pop();c.append(w)
   for e in w.link_edges:
    v=e.other_vert(w)
    if v in left:left.remove(v);st.append(v)
  cc.append(c)
 for cut in sorted(cc,key=len,reverse=True)[1:]:
  p=np.array([list(o.matrix_world@v.co)for v in cut])
  print('loose',o.name,len(cut),p.min(0),p.max(0))
  if len(cut)<500:bmesh.ops.delete(b,geom=cut,context='VERTS')
 b.to_mesh(o.data);o.data.update();b.free()
for sig in [-1,1]:
 union(base,box((sig*49,42.25,50),(13.8,14.25,12.4)),'DIFFERENCE')
trim(base)
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];r[n+'_pre']=assess(o)
 for j,e in ([(i,-1),(1,1)] if i==2 else [(i,-1)]):
  x,y=slot(j,e)
  union(o,cyl((x,y,85),2.3,57),'DIFFERENCE')
 trim(o)
 r[n+'_post']=assess(o)
 print(n,r[n+'_pre'][0]['vol'],r[n+'_post'][0]['vol'],len(r[n+'_post'][1]))
exec("r['after']"+src.split("r['after']",1)[1].replace("put('P1147',r)","put('P1150',r)"))
