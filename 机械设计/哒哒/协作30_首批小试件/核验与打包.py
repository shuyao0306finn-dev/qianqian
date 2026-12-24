from collections import Counter, defaultdict
from hashlib import sha256

import json
from pathlib import Path
import struct
import shutil

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

BASE = Path(__file__).resolve().parent
DADA = BASE.parent
SCREEN = DADA/'V3_屏窗装配复核'
SLOTS = DADA/'M03_宽体重建/局部试件_需打印方复核'
MODELS = BASE/'模型'
MODELS.mkdir(exist_ok=True)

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

def inspect(stem, source_step, source_stl=None, transform=lambda x:x):
    step = MODELS/(stem+'.step')
    stl = MODELS/(stem+'.stl')
    imported = cq.importers.importStep(str(source_step)).val()
    if source_stl:
        shutil.copyfile(source_step,step)
        shutil.copyfile(source_stl,stl)
    else:
        actual = transform(imported)
        cq.exporters.export(actual,str(step))
        ready = cq.importers.importStep(str(step)).val()
        assert volume_delta(actual,ready)<.002
        cq.exporters.export(ready,str(stl),tolerance=.001,angularTolerance=.03)
        raw = stl.read_bytes()
        count = struct.unpack_from('<I',raw,80)[0]
        assert len(raw)==84+count*50
        facets = []
        for offset, triangle in enumerate(read_stl(stl)):
            # OCC emits a facet with repeated vertices at the clipped outer seam.
            if len(set(triangle))==3:
                facets.append(raw[84+offset*50:134+offset*50])
        removed = count-len(facets)
        if removed:
            stl.write_bytes(raw[:80]+struct.pack('<I',len(facets))+b''.join(facets))
    cad = cq.importers.importStep(str(step)).val()
    assert cad.isValid() and len(cad.Solids())==1
    return cad,dict(id=stem,removed_repeated_vertex_facets=0 if source_stl else removed,source_step=str(source_step.relative_to(DADA)),source_step_sha256=digest(source_step),source_stl_sha256=digest(source_stl) if source_stl else None,step_sha256=digest(step),stl_sha256=digest(stl),step_valid=cad.isValid(),step_solids=len(cad.Solids()),step_bounds_mm=aabb(cad),step_volume_mm3=cad.Volume(),mesh=mesh_check(stl,cad))

original = SCREEN/'M2盲孔支座_局部试件STEP.step'
assembly=cq.Assembly.importStep(str(SCREEN/'屏窗局部装配.step'))
shell_entry=next(child for child in assembly.children if child.name=='03_screen_shell')
shell=shell_entry.shapes[0].located(shell_entry.loc)
source_coupon=cq.importers.importStep(str(original)).val()
source_clip=box((20.97762,-45,42.64827),(36.97762,-31,56.64827))
current_delta=volume_delta(shell.intersect(source_clip),source_coupon)
assert current_delta<.002
records=[]
# Assembly +Y translates to print +Z. Y=-42 exterior plane is the bed surface.
m2,m2_data=inspect('O1_OLED_M2支座',original,transform=lambda s:s.rotate((0,0,0),(1,0,0),90).translate((-28.97762,49.64827,42)))
radial={}
planes=[]
for face in m2.Faces():
    adaptor=BRepAdaptor_Surface(face.wrapped)
    if face.geomType()=='CYLINDER':
        cyl=adaptor.Cylinder()
        if abs(cyl.Axis().Direction().Z())>.999 and abs(cyl.Location().X())<.001 and abs(cyl.Location().Y())<.001:
            radial[round(cyl.Radius()*2,3)]=[v[2] for v in aabb(face)]
    if face.geomType()=='PLANE' and abs(adaptor.Plane().Axis().Direction().Z())>.999:
        if abs(face.Center().z-5)<.001 or abs(face.Center().z-1.8)<.001:
            planes.append({'Z_mm':face.Center().z,'area_mm2':face.Area()})
assert abs(radial[1.6][1]-radial[1.6][0]-3.2)<1e-4 and 4.9 in radial
assert len(planes)==2
m2_data.update(assembly_clip_symmetric_difference_mm3=current_delta,mount_cylinders_diameter_to_Z_mm=radial,seat_and_bottom_planes=planes,orientation='Exterior face downward. PCB seat upward. Hole is blind, opens +Z.',thread_not_modeled=True)
records.append(m2_data)
for gap in (.2,.3,.4):
    source = SLOTS/f'主体通槽_每侧间隙_{gap}mm'
    name=f'G{int(gap*10):02d}_MG90S_每侧{gap}mm'
    cad, record = inspect(name,Path(str(source)+'.step'), Path(str(source)+'.stl'))
    width,length = [12.27+2*gap,22.72+2*gap]
    inside_faces=[]
    for f in cad.Faces():
        b = f.BoundingBox()
        if abs(b.zlen-4)<1e-5 and abs(f.Center().x)<9 and abs(f.Center().y)<18:
            inside_faces.append(f)
    assert len(inside_faces)==4
    inner_bounds=aabb(cq.Compound.makeCompound(inside_faces))
    slot_actual=[inner_bounds[1][i]-inner_bounds[0][i] for i in range(2)]
    assert all(abs(x-y)<1e-5 for x,y in zip(slot_actual,(width,length)))
    assert record['source_step_sha256']==record['step_sha256'] and record['source_stl_sha256']==record['stl_sha256']
    record.update(nominal_photo_body_mm=[12.27,22.72],gap_each_side_mm=gap,slot_cad_readback_mm=slot_actual,orientation='Flat Z=0 on bed. Opening passes along Z.')
    records.append(record)
(BASE/'数字检查.json').write_text(json.dumps(dict(units='mm',stl_has_no_units_field=True,records=records),ensure_ascii=False,indent=2),encoding='utf-8')
for record in records:
    print(record['id'],record['mesh'],flush=True)




