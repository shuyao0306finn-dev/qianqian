from collections import Counter, defaultdict
from hashlib import sha256

import json
from pathlib import Path
import struct
import shutil

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def box(lo, hi):
    return cq.Workplane('XY').box(*(b-a for a,b in zip(lo,hi)),centered=(False,False,False)).translate(lo).val()

def aabb(shape):
    b = shape.BoundingBox()
    return [[getattr(b, axis+s) for axis in 'xyz'] for s in ('min','max')]

def volume_delta(first, second):
    return abs(first.Volume()+second.Volume()-2*first.intersect(second).Volume())

def vector_delta(a,b):
    return tuple(x-y for x,y in zip(a,b))

def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def read_stl(path):
    data = path.read_bytes()
    if len(data)>=84 and 84+50*struct.unpack_from('<I',data,80)[0]==len(data):
        return [tuple(tuple(row[i:i+3]) for i in (3,6,9)) for row in struct.iter_unpack('<12fH',data[84:])]
    vertices = [tuple(map(float,row.split()[1:])) for row in data.decode('ascii').splitlines() if row.lstrip().startswith('vertex ')]
    assert len(vertices)%3==0 and vertices
    return [tuple(vertices[i:i+3]) for i in range(0,len(vertices),3)]

def mesh_check(path, cad):
    faces = read_stl(path)
    edges, oriented, shells = Counter(), Counter(), defaultdict(set)
    vertices = set()
    signed_volume = 0.0
    degenerate = 0
    for triangle in faces:
        a,b,c = triangle
        local_normal = cross(vector_delta(b,a),vector_delta(c,a))
        degenerate += dot(local_normal,local_normal)<1e-18
        signed_volume += dot(a,cross(b,c))/6
        t = tuple(tuple(round(x,5) for x in p) for p in triangle)
        vertices.update(t)
        for one,two in zip(t,t[1:]+t[:1]):
            edge = tuple(sorted((one,two)))
            edges[edge] += 1
            oriented[edge] += 1 if one==edge[0] else -1
            shells[one].add(two)
            shells[two].add(one)
    pending = set(vertices)
    components = 0
    while pending:
        stack=[pending.pop()]
        components += 1
        while stack:
            group = shells[stack.pop()] & pending
            pending.difference_update(group)
            stack.extend(group)
    mesh_bounds = [[fn(v[i] for v in vertices) for i in range(3)] for fn in (min,max)]
    step_bounds = aabb(cad)
    bbox_difference = max(abs(x-y) for a,b in zip(mesh_bounds,step_bounds) for x,y in zip(a,b))
    error = abs(signed_volume-cad.Volume())/cad.Volume()*100
    contact_area = sum(abs(cross(vector_delta(b,a),vector_delta(c,a))[2])/2 for a,b,c in faces if max(abs(p[2]) for p in (a,b,c))<1e-5)
    check = dict(triangles=len(faces),degenerate_facets=degenerate,edge_incidence_not_two=sum(n!=2 for n in edges.values()),inconsistent_edge_winding=sum(n!=0 for n in oriented.values()),connected_components=components,signed_volume_mm3=signed_volume,volume_difference_pct=error,bounds_mm=mesh_bounds,bounds_max_difference_mm=bbox_difference,bed_contact_mesh_area_mm2=contact_area)
    assert not (degenerate or check['edge_incidence_not_two'] or check['inconsistent_edge_winding']) and components==1, check
    assert signed_volume>0 and bbox_difference<.04 and error<.35 and abs(mesh_bounds[0][2])<1e-5 and contact_area>0
    return check


