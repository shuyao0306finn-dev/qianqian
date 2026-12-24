from pathlib import Path
exec(Path('P901.py').read_text(encoding='utf-8-sig').split('upper=pick')[0].replace('P901.json','P915.json'))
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
for n in ['T','Battery','DFR_motor']:probe(n)
drop('F71_DFR_motor')
move('mcap',pick('C71_DFR_motor'),(0,0,16),.1)
drop('C71_DFR_motor')
move('motor',pick('E16_DFR0753_motor'),(0,0,26),.1)
drop('E16_DFR0753_motor')
probe('DFR_logic')
drop('F71_DFR_logic')
move('logiccap',pick('C71_DFR_logic'),(0,0,16),.1)
drop('C71_DFR_logic')
move('logic',pick('E16_DFR0753_logic'),(0,0,36),.1)
Path('P915.json').write_text(json.dumps(out))
