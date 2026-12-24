"""Fit eight separate tail envelopes and one optional 6 V regulator."""
import numpy as np
import itertools,json
from pathlib import Path
here=Path(__file__).parent
origin=np.array([-53,-44,28])
grid=np.load(here/'空间.npy')
import bpy
from mathutils.bvhtree import BVHTree
surfaces={}
for ob in bpy.context.scene.objects:
    if ob.type=='MESH' and ob.visible_get() and ob.name!='StudioFloor':
        surfaces[ob.name]=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
def choose(rows,target):
    order=np.argsort(np.sum((rows[:,:3]-target)**2,axis=1))
    for j in order:
        p=rows[j]
        v=[p[:3]+np.array(x)*(p[3:]/2+.15) for x in itertools.product([-1,1],repeat=3)]
        shell=next(tree for name,tree in surfaces.items() if name.startswith('S71_'))
        if any(shell.ray_cast(a,(0,0,1),60)[0] is None for a in v[1::2]):continue
        b=BVHTree.FromPolygons(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
        if any(t.overlap(b) for t in surfaces.values()):continue
        for a in v:
            if a[2]>p[2]:a[2]+=50
        sweep=BVHTree.FromPolygons(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
        if not any(t.overlap(sweep) for name,t in surfaces.items() if not name.startswith(('S71_','E08','E09','E17','E18','Visual'))):return p
def candidates(dims):
    result=[]
    for size in sorted(set(itertools.permutations(dims))):
        s=grid.astype(np.int32)
        for axis,n in enumerate(size):
            s=s.swapaxes(0,axis)
            v=np.zeros((len(s)+1,*s.shape[1:]),np.int32)
            np.cumsum(s,axis=0,out=v[1:])
            s=(v[n:]-v[:-n]).swapaxes(0,axis)
        p=np.argwhere(s==0)+origin+np.array(size)/2
        result.append(np.column_stack([p,np.tile(size,(len(p),1))]))
    return np.vstack(result)
def free(rows,box):
    return np.any(abs(rows[:,:3]-box[:3]) >= (rows[:,3:]+box[3:])/2+.5,axis=1)
def pack(rows,box):
    available=rows[free(rows,box)]
    parts=[box]
    for y in [-27,24,-10,12]:
        for x in [-33,33]:
            if not len(available):return parts
            eligible=available[(available[:,0]*x>0)&(available[:,1]*y>0)]
            if x<0 and y>0:
                eligible=eligible[eligible[:,0]-eligible[:,3]/2>=-41]
                if y==12:eligible=available[(available[:,0]<0)&(available[:,0]-available[:,3]/2>=-41)]
            p=choose(eligible,[x-12,y+12,60])
            if p is None:return parts
            parts.append(p)
            available=available[free(available,p)]
    return parts
regulator=choose(candidates((25,25,13)),[-30,25,65])
for size in [(35,17,6),(30,16,6),(30,15,5),(28,14,5)]:
    rows=candidates(size)
    parts=pack(rows,regulator)
    print(size,len(rows),len(parts),np.array(parts).tolist())
    if len(parts)==9:break
assert len(parts)==9
ends=candidates((23,10,6))
for box in parts:
    ends=ends[free(ends,box)]
for tail in parts[1:9]:
    plug=choose(ends,tail[:3])
    parts.append(plug)
    ends=ends[free(ends,plug)]
here.joinpath('试排82.json').write_text(json.dumps(np.array(parts).tolist(),indent=1))
