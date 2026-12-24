"""Blender 4.2 background read-only check of P1050, dimensions in mm."""
import bpy, json, hashlib
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out = {'sha': hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()}
service = next(s for s in bpy.data.scenes if s.name.startswith('P988'))
bpy.context.window.scene = service
records = {}
for frame in range(1,217):
    service.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    for ob in service.objects:
        if not ob.name.startswith('P275_'):
            continue
        ev = ob.evaluated_get(graph)
        a = np.empty(3*len(ev.data.vertices),np.float32)
        ev.data.vertices.foreach_get('co',a)
        t = np.array(ev.matrix_world)
        c = a.reshape(-1,32,3).astype(float).mean(1)@t[:3,:3].T + t[:3,3]
        u = np.diff(c,axis=0)
        lens = np.linalg.norm(u,axis=1)
        k = 2*np.linalg.norm(np.cross(u[:-1],u[1:]),axis=1)/(lens[:-1]*lens[1:]*np.linalg.norm(u[1:]+u[:-1],axis=1))
        radius = 1/np.maximum(k,1e-9)
        records.setdefault(ob.name,[]).append([lens.sum(),lens[0],lens[-1],radius.min(),radius.argmin()+1,radius[15:78].min(),lens[:15].sum(),lens[79:].sum()])
        if frame == 1:
            out[ob.name+'_cg'] = np.average((c[1:]+c[:-1])/2,axis=0,weights=lens).tolist()
for name,rows in records.items():
    a = np.array(rows)
    out[name] = dict(min=a.min(0).tolist(),max=a.max(0).tolist(),worst=int(a[:,3].argmin()+1),flex=int(a[:,5].argmin()+1))
print(out,flush=True)
scene=next(s for s in bpy.data.scenes if s.name.startswith('P1050'))
bpy.context.window.scene=scene
scene.frame_set(1)
origin=np.array([-53,-44,28])
shape=(106,92,61)
grid=np.zeros(shape,bool)
trees={}
for ob in scene.objects:
    if ob.type!='MESH' or not ob.visible_get() or ob.name.startswith(('Studio','Visual')):
        continue
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs=[ev.matrix_world@v.co for v in ev.data.vertices]
    tree=BVHTree.FromPolygons(vs,[p.vertices[:] for p in ev.data.polygons])
    trees[ob.name]=tree
    lo=np.maximum(0,np.floor(np.min(vs,0)-origin).astype(int))
    hi=np.minimum(shape,np.ceil(np.max(vs,0)-origin).astype(int))
    for i in range(lo[0],hi[0]):
        for j in range(lo[1],hi[1]):
            z=0
            hits=[]
            for _ in range(80):
                p=tree.ray_cast((i+origin[0]+.501,j+origin[1]+.503,z),(0,0,1),110)[0]
                if p is None:break
                hits.append(p.z-origin[2])
                z=p.z+.0001
            for a,b in zip(hits[::2],hits[1::2]):
                grid[i,j,max(0,int(a)):max(0,int(np.ceil(b)))]=True
            for h in hits:
                if 0<=h<shape[2]:grid[i,j,int(h)]=True

def fit(dims,occupied):
    s=occupied.astype(np.int32)
    for axis,n in enumerate(dims):
        s=s.swapaxes(0,axis)
        v=np.zeros((len(s)+1,*s.shape[1:]),np.int32)
        np.cumsum(s,axis=0,out=v[1:])
        s=(v[n:]-v[:-n]).swapaxes(0,axis)
    return np.argwhere(s==0)+origin+np.array(dims)/2

def conflicts(center,dims,bank):
    c=np.array(center)
    h=np.array(dims)/2
    v=[c+h*np.array(x) for x in __import__('itertools').product([-1,1],repeat=3)]
    box=BVHTree.FromPolygons(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    return [k for k,t in bank.items() if box.overlap(t)]

for dims in [(25,25,13),(25,13,25),(13,25,25),(25,25,11),(22,20,11),(22,11,20),(30,12,7),(24,10,6)]:
    pts=fit(dims,grid)
    kept=[]
    for p in sorted(pts,key=lambda p:np.linalg.norm(p-[0,0,55])):
        if all(np.linalg.norm(p-q)>15 for q in kept) and not conflicts(p,dims,trees):
            kept.append(p)
        if len(kept)>=10:break
    out[str(dims)]=[len(pts),np.array(kept).tolist()]
    print(dims,out[str(dims)],flush=True)
np.save(Path(__file__).with_name('空间.npy'),grid)
print([k for k in trees if k.startswith('E')])
Path(__file__).with_name('82几何.json').write_text(json.dumps(out,indent=2))
