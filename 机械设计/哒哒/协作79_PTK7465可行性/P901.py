from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
from mathutils import Matrix
base={o:geo(o)for o in obs};bb={o:box(o)for o in obs};out={}
def pick(*prefix):return [o for o in obs if o.name.startswith(prefix)]
removed=set()
def move(label,parts,delta,step=0.5,pre=(0,0,0),ignore=()):
 hits={};n=math.ceil(Vector(delta).length/step)
 for o in parts:
  moving=bmesh.new();moving.from_mesh(o.data);moving.transform(o.matrix_world)
  old=Vector()
  for k in range(1,n+1):
   offset=Vector(pre)+Vector(delta)*k/n;t=None
   for j in obs:
    if j in parts or j in removed or j in ignore:continue
    if any(min(v[1]+offset[i],w[1])<=max(v[0]+offset[i],w[0])+.00005 for i,(v,w)in enumerate(zip(bb[o],bb[j]))):continue
    key=o.name+' / '+j.name
    if key in hits:continue
    if t is None:
     moving.transform(Matrix.Translation(offset-old));old=offset;t=BVHTree.FromBMesh(moving)
    if t.overlap(base[j]):hits[key]=list(offset)
  moving.free()
 out[label]=hits
 Path('P901.json').write_text(json.dumps(out))
upper=pick('S71','E08','E09','E17','E18')
move('lid',upper,(0,0,45),1)
removed.update(upper)
removed.update(pick('F71_Fuse','C71_Fuse'))
move('fuse',pick('E10','E11'),(0,0,40))
removed.update(pick('E10','E11'))
for name in ('S2','S3'):
 removed.update(pick('C71_'+name,'F71_'+name))
 parts=pick('E03','E04')if name=='S2' else pick('E05','E06')
 move(name+'slide',parts,(-.75,0,0),.15)
 move(name+'lift',parts,(0,0,35),.5,(-.75,0,0))
 removed.update(parts)
move('tray',pick('P278'),(0,0,36),.5)
removed.update(pick('P278','F71_Battery'))
move('bar',pick('C71_Battery'),(0,0,.2),.05)
move('barSlide',pick('C71_Battery'),(2.2,0,0),.05,(0,0,.2))
removed.update(pick('C71_Battery'))
move('Tlift',pick('P279','E12','E13','C71_T','F71_T'),(0,0,17),.25)
move('speaker',pick('E07'),(0,0,-.1),.1,ignore=pick('C71_Speaker'))
grid=[]
for x in range(-17,18):
 for y in range(-46,-21):
  if not base[D['P300_Joined']].ray_cast(Vector((x,y,30.88)),Vector((0,0,-1)),30)[0]:grid.append([x,y])
out['speakerOpenGrid']=grid
Path('P901.json').write_text(json.dumps(out))
