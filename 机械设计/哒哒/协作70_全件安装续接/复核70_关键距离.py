import bpy, bmesh, json, math, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
root=Path.cwd()
folder=root/'机械设计/哒哒/协作67_前腿机构收口'
objects=bpy.context.scene.objects
def coords(obj):
    return [obj.matrix_world@v.co for v in obj.data.vertices]
def pretty(values):
    return [round(float(v),6) for v in values]
def average(values):
    return sum(values,Vector())/len(values)
def world_bmesh(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=ev.to_mesh()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(ev.matrix_world)
    ev.to_mesh_clear()
    return bm
def bounds(obj):
    pts=coords(obj)
    return [[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
def intersection(a,b):
    probe=a.copy()
    bpy.context.scene.collection.objects.link(probe)
    mod=probe.modifiers.new('Transient measurement','BOOLEAN')
    mod.operation='INTERSECT'
    mod.solver='EXACT'
    mod.object=b
    bm=world_bmesh(probe)
    volume=bm.calc_volume(signed=False)
    bm.free()
    bpy.data.objects.remove(probe,do_unlink=True)
    return volume
import numpy as np
def exact_distance(a,b):
    left,right=world_bmesh(a),world_bmesh(b)
    try:
        lt,rt=BVHTree.FromBMesh(left),BVHTree.FromBMesh(right)
        if lt.overlap(rt):
            volume=intersection(a,b)
            if volume>1e-6: return 0.,volume
        best=float('inf')
        for points,tree in ((left,rt),(right,lt)):
            for v in points.verts:
                entry=tree.find_nearest(v.co)
                if entry[3] is not None: best=min(best,entry[3])
        edges=np.array([[tuple(v.co) for v in e.verts] for e in right.edges])
        if len(edges):
            low=np.min(edges,axis=1)
            high=np.max(edges,axis=1)
            for edge in left.edges:
                p,q=(np.array(v.co) for v in edge.verts)
                lo,hi=np.minimum(p,q)-best,np.maximum(p,q)+best
                valid=np.flatnonzero(np.all((low<=hi)&(high>=lo),axis=1))
                if not len(valid): continue
                x,y=edges[valid,0],edges[valid,1]
                u=q-p;v=y-x;w=p-x
                aa=u@u;bb=v@u;cc=np.sum(v*v,axis=1)
                dd=w@u;ee=np.sum(v*w,axis=1)
                det=aa*cc-bb*bb
                with np.errstate(divide='ignore',invalid='ignore'):
                    s=(bb*ee-cc*dd)/det
                    t=(aa*ee-bb*dd)/det
                accept=(det>1e-20)&(s>=0)&(s<=1)&(t>=0)&(t<=1)
                if np.any(accept):
                    value=np.linalg.norm(w[accept]+s[accept,None]*u-t[accept,None]*v[accept],axis=1)
                    best=min(best,float(np.min(value)))
        return best,0.
    finally:
        left.free();right.free()

folder=root/'机械设计/哒哒/协作70_全件安装续接'
pairs=[
('E01_OLED17009','01_LowerBelly_Black'),('E01_OLED17009','02_UpperShell_Orange'),
('E02_battery_2S','03_Upper_Deck_Tray_Printable'),('E02_battery_2S','E10_fuse_holder.002'),
('E16_DFR0753_motor','01_LowerBelly_Black'),('E16_DFR0753_logic','01_LowerBelly_Black'),
('E16_DFR0753_motor','E10_fuse_holder.002'),('E16_DFR0753_logic','E10_fuse_holder.002'),
('E03_S2_PCB','E05_S3_PCB'),('E07_speaker','E02_battery_2S'),
('E09_NKK_terminal_sleeves','03_Upper_Deck_Tray_Printable'),
('E05_S3_PCB','E09_NKK_terminal_sleeves'),
('E14_battery_DC_tail_socket','HW_11_MG90S_Hip_FL_PosX')]
rows=[]
for a,b in pairs:
 d,v=exact_distance(objects[a],objects[b]);rows.append({'a':a,'b':b,'distance_mm':d,'intersection_mm3':v});print(a,b,round(d,6),flush=True)
(folder/'过程08_关键距离.json').write_text(json.dumps({'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Frame1 mesh distances. Component estimates remain estimates, no tolerance or manufacturing pass.','pairs':rows},ensure_ascii=False,indent=2),encoding='utf8')

