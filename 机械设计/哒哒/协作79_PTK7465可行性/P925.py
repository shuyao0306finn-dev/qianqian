from pathlib import Path
exec(Path('P901.py').read_text(encoding='utf-8-sig').split('upper=pick')[0].replace('P901.json','P925.json'))
def drop(*p):removed.update(pick(*p))
def probe(name):
 for o in pick('F71_'+name):
  if 'Head' not in o.name:continue
  x,y=[sum(t)/2 for t in bb[o][:2]];z=bb[o][2][1]
  h={}
  for a in obs:
   if a in removed or a==o:continue
   for r in [0,.5,1,1.5,1.75,2]:
    for j in range(32):
     u=math.pi*j/16
     d=base[a].ray_cast(Vector((x+r*math.cos(u),y+r*math.sin(u),z+.001)),Vector((0,0,1)),65)[3]
     if d!=None:h[a.name]=min(h.get(a.name,[10,100]),[r,round(d,3)])
  out['tool'+o.name]=h
drop('S71','E08','E09','E17','E18')
for n in ['Fuse','S2','S3']:probe(n)
drop('C71_Fuse','F71_Fuse','E10','E11','C71_S2','C71_S3','F71_S2','F71_S3','E03','E04','E05','E06','P278')
drop('F71_Battery','C71_Battery')
t=pick('P279','E12','E13','C71_T','F71_T')
move('lift',t,(0,0,17),.1)
move('shift',t,(5,0,0),.1,(0,0,17))
for a in t:
 a.matrix_world=Matrix.Translation((5,0,17))@a.matrix_world
bpy.context.view_layer.update()
for a in t:base[a]=geo(a);bb[a]=box(a)
probe('T')
drop('F71_T')
move('lid',pick('C71_T'),(0,0,30),.1)
Path('P925.json').write_text(json.dumps(out))
