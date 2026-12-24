import bpy,json,numpy as np,hashlib
from pathlib import Path
here=Path(__file__).parent
path=Path(bpy.data.filepath)
prefix=path.stem.split('_')[0]
s=bpy.context.scene
s.frame_set(1)
names=['A82_Aux_OPTION']+['A82_'+t+str(j) for t in ['Slack','JR'] for j in range(8)]
def box(o):
    assert o.parent==s.objects['P20_BodyPose']
    v=np.array([o.matrix_world@p.co for p in o.data.vertices])
    return [*((v.max(0)+v.min(0))/2),*np.ptp(v,axis=0)]
actual=np.array([box(s.objects[n]) for n in names]).round(4)
old=np.array(json.loads((here/'试排82.json').read_text()))
assert np.allclose(actual,json.loads((path.parent/'P1081zones.json').read_text()))
print('changes',np.argwhere(actual!=old),flush=True)
(here/(prefix+'区域.json')).write_text(json.dumps(actual.tolist()))
src=(here/'验82.py').read_text('utf8').split('assert len(boxes)')[0].replace('试排82.json',prefix+'区域.json').replace("o.type=='MESH'", "o.type=='MESH' and o.name not in names").replace('82干涉.json',prefix+'干涉.json')
exec(src)
assert len(frames)==937
for pad in [.25,.5,1]:
    s.frame_set(1)
    wide=boxes.copy()
    wide[:,3:]+=2*pad
    bad=[(i,o.name) for o in trees for i in check(o,wide,initial@initial.inverted())]
    for idx,f in enumerate(frames):
        s.frame_set(int(f),subframe=f-int(f))
        change=body.matrix_world@initial.inverted()
        for o in moving:
            for i in check(o,wide,change):
                if (i,o.name) not in bad:bad.append((i,o.name))
    print(pad,bad,flush=True)
    hits[str(pad)]=bad
(here/(prefix+'扩边.json')).write_text(json.dumps(dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),hits=hits)))
exec((here/'重心82.py').read_text('utf8').replace('试排82.json',prefix+'区域.json').replace('82重心.json',prefix+'电气增量重心.json'))
