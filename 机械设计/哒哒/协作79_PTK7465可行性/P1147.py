from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
exec('def union'+Path('P1094.py').read_text(encoding='utf-8-sig').split('def union')[1].split('for i in range(4)')[0])
exec(Path('P530.py').read_text(encoding='utf-8-sig').split('out={}')[0])
def assess(o):
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);a=measure(b);left=set(b.verts);p=[]
 while left:
  st=[left.pop()];c=[]
  while st:
   w=st.pop();c.append(tuple(w.co))
   for e in w.link_edges:
    v=e.other_vert(w)
    if v in left:left.remove(v);st.append(v)
  p.append([len(c),np.mean(c,0).round(2).tolist()])
 b.free();return [a,sorted(p,reverse=True)]
base=D['P300_Joined'];r={'before':assess(base)}
for i,(x,y,z) in enumerate(hp):
 sig=np.sign(x)
 union(base,cyl((x,y,34),5.05,4.08),'DIFFERENCE')
 if i<2:union(base,box((x+sig*8,y,34.1),(10,6.9,4.26)),'DIFFERENCE')
 else:
  union(base,box((x-sig*8.6,y,40.2),(11,6.9,16.48)),'DIFFERENCE')
r['after']=assess(base)
tr=tree(base)
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];vv={}
 for j in range(1,111):
  b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation((0,0,j*.25))@o.matrix_world)
  v=BVHTree.FromBMesh(b).overlap(tr);b.faces.ensure_lookup_table()
  if v:
   p=np.array([tuple(w.co) for a,c in v for w in b.faces[a].verts]);vv[j]=[p.min(0).round(2).tolist(),p.max(0).round(2).tolist()]
  b.free()
 r[n]=vv
 print(i,len(vv),list(vv.items())[::12])
print(r['before'][0],r['after'][0],len(r['before'][1]),len(r['after'][1]))
put('P1147',r)
