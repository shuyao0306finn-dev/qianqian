"""Check fitted boxes against visible meshes in their local coordinates."""
import bpy,json,itertools
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
here=Path(__file__).parent
boxes=np.array(json.loads((here/'试排82.json').read_text()))
scene=bpy.context.scene
scene.frame_set(1)
body=scene.objects['P20_BodyPose']
initial=body.matrix_world.copy()
frames=json.loads((Path(bpy.data.filepath).parent/'P1050time.json').read_text())['frames']
faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
sign=np.array(list(itertools.product([-1,1],repeat=3)))
trees={}
for o in scene.objects:
    if o.type=='MESH' and o.visible_get() and o.name!='StudioFloor':
        trees[o]=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
def check(o,rects,change):
    mat=np.array(o.matrix_world.inverted()@change)
    bb=np.array(o.bound_box)
    centers=rects[:,:3]@mat[:3,:3].T+mat[:3,3]
    half=(rects[:,3:]/2)@abs(mat[:3,:3]).T
    relevant=np.where(((centers+half>=bb.min(0))&(centers-half<=bb.max(0))).all(1))[0]
    for i in relevant:
        corners=centers[i]+(sign*rects[i,3:]/2)@mat[:3,:3].T
        if trees[o].overlap(BVHTree.FromPolygons(corners,faces)):
            yield int(i)
hits={}
lift=boxes.copy()
lift[:,2]+=25
lift[:,5]+=50
for o in trees:
    for i in check(o,boxes,initial@initial.inverted()):
        hits.setdefault('static',[]).append((i,o.name))
    if not o.name.startswith(('S71_','E08','E09','E17','E18','Visual')):
        for i in check(o,lift,initial@initial.inverted()):
            hits.setdefault('lift',[]).append((i,o.name))
moving=[o for o in trees if o.parent!=body]
for idx,f in enumerate(frames):
    scene.frame_set(int(f),subframe=f-int(f))
    change=body.matrix_world@initial.inverted()
    for o in moving:
        for i in check(o,boxes,change):
            hits.setdefault('walk',{}).setdefault(str((i,o.name)),[]).append(idx)
print(str(hits)[:900])
print(len(trees),len(moving),len(frames))
here.joinpath('82干涉.json').write_text(json.dumps(dict(objects=len(trees),moving=len(moving),frames=len(frames),hits=hits)))
assert len(boxes)==17 and not hits
scene.frame_set(1)
layer=bpy.data.collections.new("N82_P1050_仅占位")
labels=['6V']+[kind+'_'+joint for kind in ['Loop','JR'] for joint in ['K1','K0','K2','K3','H1','H0','H2','H3']]
for i,(label,box) in enumerate(zip(labels,boxes)):
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata((sign*box[3:]/2).tolist(),[],faces)
    obj=bpy.data.objects.new('N82_'+label,mesh)
    obj.location=box[:3]
    obj.color=(.85,.2,.06,1) if not i else ((.05,.7,.7,1) if i<=8 else (.95,.65,.12,1))
    obj.show_name=True
    obj.display_type='WIRE'
    obj.hide_render=True
    layer.objects.link(obj)
preview=bpy.data.scenes.new('P1050_第一帧坐标_占位层')
preview.unit_settings.system='METRIC'
preview.unit_settings.scale_length=.001
preview.collection.children.link(layer)
bpy.data.libraries.write(str(here/'82占位层.blend'),{preview},compress=True,fake_user=True)
