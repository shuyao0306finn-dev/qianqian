"""Run in Blender 4.2. Build an editable v5.3 engineering candidate."""
import bpy
import bmesh
import hashlib
import json
import math
import struct
from tempfile import TemporaryDirectory
from collections import Counter
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SRC=ROOT/"Antigravity协作/外观方案/Blender外观/小螃蟹_Sesame真实结构可打印母版_v5.3.blend"
OUT=HERE/"小螃蟹_v5.3_整机与八轴工程审核.blend"
DATA=json.loads((HERE/"安装接口中间数据.json").read_text(encoding="utf-8"))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source_sha=digest(SRC)
bpy.ops.wm.open_mainfile(filepath=str(SRC),load_ui=False,use_scripts=False)
scene=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
scene.unit_settings.system="METRIC"
scene.unit_settings.scale_length=.001
scene.unit_settings.length_unit="MILLIMETERS"


def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c


baseline=collection("00 原母版参考｜隐藏｜不参与质量或检查")
original={o.name:o for o in list(scene.objects)}
for o in original.values():
    for c in list(o.users_collection):
        c.objects.unlink(o)
    baseline.objects.link(o)
baseline.hide_viewport=True
baseline.hide_render=True
skins=collection("01 v5.3 外壳、面罩及脚部外甲")
hardware=collection("02 安装件｜实名尺寸、估值与固定见台账")
rigs=collection("03 八轴｜绿色箭头为候选舵轴")
services=collection("04 服务、工具和线弯包络｜默认隐藏")
tools=collection("05 布尔工具｜默认隐藏")
stage=collection("06 审核相机")
parts={}
mass={}
checks={}
original_name={"upper":"02_UpperShell_Orange","belly":"01_LowerBelly_Black"}
orange=(.93,.28,.036,1)
black=(.10,.105,.115,1)
gray=(.26,.28,.31,1)


def obj_mesh(name,verts,faces,c,color):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    o=bpy.data.objects.new(name,mesh)
    c.objects.link(o)
    o.color=color
    return o


def duplicate(original_obj,name,c,color):
    o=original_obj.copy()
    o.data=original_obj.data.copy()
    o.name=name
    c.objects.link(o)
    o.color=color
    return o


def clean(o,weld=.00018):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    if weld:
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=weld)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00002)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def make_box(name,low,high,c=tools,color=(.22,.42,.72,1)):
    x,y,z=map(float,low)
    X,Y,Z=map(float,high)
    verts=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    return obj_mesh(name,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c,color)


def bnd(o):
    points=[o.matrix_world@v.co for v in o.data.vertices]
    return [[min(v[i] for v in points) for i in range(3)],[max(v[i] for v in points) for i in range(3)]]


def bm_world(o):
    dg=bpy.context.evaluated_depsgraph_get()
    eval_o=o.evaluated_get(dg)
    m=eval_o.to_mesh()
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.transform(eval_o.matrix_world)
    eval_o.to_mesh_clear()
    return bm


def volume(o):
    b=bm_world(o)
    v=abs(b.calc_volume(signed=True))
    b.free()
    return v


def exact(a,b):
    probe=duplicate(a,"Intersection working copy",tools,black)
    try:
        mod=probe.modifiers.new("Check","BOOLEAN")
        mod.operation="INTERSECT"; mod.solver="EXACT"; mod.object=b
        return volume(probe)
    finally:
        bpy.data.objects.remove(probe,do_unlink=True)


def apply(o,m):
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=m.name)


def cut(o,tool,keep=False):
    m=o.modifiers.new(tool.name,"BOOLEAN")
    m.operation="DIFFERENCE";m.solver="EXACT";m.object=tool
    if not keep:
        apply(o,m)


def shape_cylinder(name,center,axis,r,length,c=hardware,color=gray):
    axis=Vector(axis).normalized()
    q=Vector((0,0,1)).rotation_difference(axis)
    center=Vector(center)
    verts=[]
    for z in (0,length):
        for i in range(48):
            a=math.tau*i/48
            verts.append(center+q@Vector((r*math.cos(a),r*math.sin(a),z)))
    faces=[tuple(reversed(range(48))),tuple(range(48,96))]
    faces.extend((i,(i+1)%48,(i+1)%48+48,i+48) for i in range(48))
    return obj_mesh(name,verts,faces,c,color)


def add_mass(n,o,lo,hi,source,group="body",center=None):
    # Initial matrices are identity for mesh data; local coordinates remain fixed under the rig.
    if center is None:
        bm=bm_world(o)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        box=bnd(o)
        origin=Vector([(a+b)/2 for a,b in zip(*box)])
        signed=0.
        moment=Vector((0,0,0))
        for face in bm.faces:
            a,b,c=(v.co-origin for v in face.verts)
            weight=a.dot(b.cross(c))/6
            moment+=(a+b+c)*(.25*weight)
            signed+=weight
        center=list(origin+moment/signed) if abs(signed)>.001 else list(origin)
        bm.free()
    mass[n]={"object":o.name,"range_g":[lo,hi],"center_mesh_local_mm":center,"source":source,"group":group}


body_shells={}
for key,n in original_name.items():
    body_shells[key]=duplicate(original[n],n+"__v65",skins,orange if key=="upper" else black)
    clean(body_shells[key],0.)
mount_checks=[]
for leg in ("FL","FR"):
    old=next(o for name,o in original.items() if "MG90S_Hip_"+("FR" if leg=="FL" else "FL")+"_" in name)
    lo,hi=bnd(old)
    o=make_box(leg+"_原样机预算复测",lo,hi)
    before={n:exact(s,o) for n,s in body_shells.items()}
    tool=make_box(leg+"_原前髋让位_保持舵机1比1",[x-.65 for x in lo],[x+.65 for x in hi])
    for s in body_shells.values():
        cut(s,tool)
    after={n:exact(s,o) for n,s in body_shells.items()}
    mount_checks.append({"leg":leg,"original_vs_shell_mm3":before,"post_original_relief_mm3":after})

part_data=DATA["parts"]
delta_screen=Vector((0,-8.8,-3.51))
for n,record in part_data.items():
    meta=record["properties"]
    # Cosmetic v5.3 parts replace the previous orange skins. All structural parts stay 1:1.
    if n.endswith(("_claw_armor","_standard_armor")):
        continue
    options=("E01_OLED","B08_OLED","W01_H7","W02_H7","S01_H7")
    delta=delta_screen if n.startswith(options) else Vector((0,0,0))
    delta_switch=Vector((24,7,5.1))
    if n.startswith(("E08_NKK","E09_NKK","S06_switch")):
        delta=delta_switch
    verts=[Vector(v)+delta for v in record["verts"]]
    if n.startswith("W02_H7"):
        lo,hi=meta["bounds_mm"][:3],meta["bounds_mm"][3:]
        # Keep S2 end at its pre-existing position. Blend the H7-side displacement.
        verts=[Vector(v)+delta*max(0,min(1,(v[0]-13)/21)) for v in record["verts"]]
    if n.startswith(("W06_fuse_to_NKK","W07_NKK_to_distribution")):
        verts=[Vector(v)+delta_switch*max(0,min(1,(-13-v[0])/12))*max(0,min(1,(v[1]-30)/8))
               for v in record["verts"]]
    color=(.13,.42,.30,1) if n.startswith(("E03","E05","E15","E16")) else (
          (.64,.24,.19,1) if n.startswith(("W","E02","E12","E13")) else gray)
    if n.startswith("E01") or "housing" in n or "rocker" in n:
        color=black
    o=obj_mesh(n,verts,record["faces"],services if meta["virtual_service_volume"] else hardware,color)
    clean(o)
    parts[n]=o
    o["来源"]=meta["source_confidence"]
    o["固定/服务"]=meta["installation_and_service"]
    o["运动组"]=meta["motion_group"]
    if not meta["virtual_service_volume"]:
        center=Vector(meta["center_XYZ_mm"])+(delta*.5 if n.startswith("W02_H7") else delta)
        add_mass(n,o,*meta["mass_bounds_g"],meta["source_confidence"],meta["motion_group"],list(center))

# A pure geometry counterpart to the supplier OLED location in v5.3. Keep a 58 mm
# M2-pattern and a 3.2 mm pilot at the measured PCB datum, open at the board side.
for i,x in enumerate((-29.02242,28.97762),1):
    z=49.64827+delta_screen.z
    post=shape_cylinder(f"F{i}_OLED柱_Φ4p9",(x,-53.1,z),(0,1,0),2.45,7.3)
    bore=shape_cylinder(f"F{i}_OLED导孔_Φ1p6",(x,-49.0,z),(0,1,0),.8,3.35,tools)
    cut(post,bore)
    parts[post.name]=post
    add_mass(post.name,post,volume(post)*.00075,volume(post)*.00124,"P2/58mm，柱后沿至PCB；上壳连接与实际攻牙待验")

# Regenerate the cosmetic inset in the actual world XZ screen plane.
def rounded_panel(name,half_x,half_z,radius,front,depth,c):
    planar=[]
    for x,z,start in ((half_x-radius,half_z-radius,0),(-half_x+radius,half_z-radius,90),
                      (-half_x+radius,-half_z+radius,180),(half_x-radius,-half_z+radius,270)):
        for k in range(13):
            angle=math.radians(start+90*k/12)
            planar.append((x+radius*math.cos(angle),60.2+z+radius*math.sin(angle)))
    points=[(x,y,z) for y in (front,front+depth) for x,z in planar]
    n=len(planar)
    faces=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
    faces.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
    o=obj_mesh(name,points,faces,c,(.025,.025,.03,1))
    clean(o)
    return o


mask=rounded_panel("Face_74p8_black_translucent_1mm",37.4,11,4,-54.2,1,skins)
clean(mask)
parts[mask.name]=mask
add_mass(mask.name,mask,1.4,2.3,"1mm黑透亚克力设计需求未购；透光与胶层待原样")
mask_relief=rounded_panel("1mm面罩净槽工具",37.55,11.15,4.15,-54.38,1.38,tools)
mlo,mhi=bnd(mask_relief)
mcenter=Vector([(a+b)/2 for a,b in zip(mlo,mhi)])
cut(body_shells["upper"],mask_relief)
for side in (-1,1):
    z=mcenter.z+side*10.0
    tape=make_box("面罩胶层候选_"+str(side),(-34,mhi[1]+.06,z-.63),(34,mhi[1]+.23,z+.63),skins,black)
    parts[tape.name]=tape
    add_mass(tape.name,tape,.04,.18,"0.17mm胶层厚度预算；需确认粘接面和有效发光区")

for leg,H in DATA["axes"].items():
    sense=1 if leg.endswith("R") else -1
    y=H["hip_point_XYZ_mm"][1]
    lo=(41 if sense>0 else -100,y-20,32.7)
    hi=(100 if sense>0 else -41,y+20,80.4)
    port=make_box(leg+"_机构空间开口_R5",lo,hi)
    bevel=port.modifiers.new("Port radius","BEVEL")
    bevel.width=5.;bevel.segments=6
    apply(port,bevel)
    for o in body_shells.values():
        cut(o,port)
    root_parts=[name for name in parts if name.startswith(leg+"_HIP_") and
                any(token in name for token in ("housing","split_ears","G02_mount","servo_exit"))]
    for n in root_parts:
        part=parts[n]
        for key,s in body_shells.items():
            if exact(s,part)>.008:
                a,b=bnd(part)
                t=make_box(n+"_"+key+"_局部配合余量",[x-.6 for x in a],[x+.6 for x in b])
                cut(s,t)
    for row in mount_checks:
        if row["leg"]==leg:
            row["v65_measured_dimensional_proxy_vs_shell_mm3"]={
                key:exact(o,parts[leg+"_HIP_01_housing"]) for key,o in body_shells.items()}

# Audited rear femur witness in the crawl. Use the released geometry and the
# measured intersection location, preserving a 5 mm side web wherever possible.
flat_walk=[DATA["motion"]["neutral"]]+[row for episode in DATA["motion"]["crawl"] for row in episode["frames"]]
rear_witness=flat_walk[(124-20)//2]
dynamic_cuts=[]
for leg in ("RR","RL"):
    h=Vector(DATA["axes"][leg]["hip_point_XYZ_mm"])
    angle=rear_witness["angles_deg"]["RR"][0]*(1 if leg=="RR" else -1)
    matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(angle),4,"Z")@Matrix.Translation(-h)
    leg_probe=duplicate(parts[leg+"_femur_load_beam"],leg+"_爬行局部复测",tools,gray)
    leg_probe.matrix_world=matrix
    shell=body_shells["upper"]
    overlap_before=exact(shell,leg_probe)
    if overlap_before>.0005:
        sample=duplicate(leg_probe,leg+"_求交定位",tools,gray)
        mod=sample.modifiers.new("Contact localization","BOOLEAN")
        mod.operation="INTERSECT";mod.solver="EXACT";mod.object=shell
        apply(sample,mod)
        lo,hi=bnd(sample)
        relief=make_box(leg+"_后根扫掠局部让位",[a-.65 for a in lo],[a+.65 for a in hi])
        cut(shell,relief)
    dynamic_cuts.append({"leg":leg,"hip_deg":angle,"before_mm3":overlap_before,
                         "after_mm3":exact(shell,leg_probe)})

# The switch moves as a 1:1 assembly into the existing rear panel. Relieve the
# material only at the approved 25 × 15.4 mm saddle. The lower sound path is 9
# independent bores into the archived speaker footprint.
rear_switch_cut=make_box("JWMW21RA1A_25x15p4",(-12.5,50.3,51.56),(12.5,72.,66.96))
cut(body_shells["upper"],rear_switch_cut)
sound_holes=[]
for x in (-6,0,6):
    for y in (-31,-26,-21):
        hole=shape_cylinder("底腹直通声孔_"+str(x)+"_"+str(y),(x,y,23),(0,0,1),1.45,16.,tools)
        cut(body_shells["belly"],hole)
        sound_holes.append(hole)

# Keep the same source silhouette on the two sides; one transform, no different
# raised-leg parts. Only the decorative rear shell is downsized for the new core.
def cladding(leg):
    is_front=leg[0]=="F"
    n="05a_FrontClaw_Left_Planted_Orange" if is_front else "06b_RearLeg_Left_Teardrop_Orange"
    visual=original[n]
    reference=part_data[leg+("_claw_armor" if is_front else "_standard_armor")]["properties"]["center_XYZ_mm"]
    factor=.77 if is_front else .68
    coords=[visual.matrix_world@v.co for v in visual.data.vertices]
    mx=(min(v.x for v in coords)+max(v.x for v in coords))/2
    my=(min(v.y for v in coords)+max(v.y for v in coords))/2
    flip=1 if leg[1]=="R" else -1
    verts=[(reference[0]+flip*factor*(v.x-mx),reference[1]+factor*(v.y-my),4.1+factor*v.z) for v in coords]
    faces=[tuple(poly.vertices) if flip==1 else tuple(reversed(poly.vertices)) for poly in visual.data.polygons]
    name=leg+"_v53_cladding"
    o=obj_mesh(name,verts,faces,skins,orange)
    clean(o)
    return o


def remesh_skin(o,size=.48):
    m=o.modifiers.new("Reconstruct cosmetic surface","REMESH")
    m.mode="VOXEL";m.voxel_size=size
    apply(o,m)
    clean(o)


for right,left in (("FR","FL"),("RR","RL")):
    right_shell=cladding(right)
    remesh_skin(right_shell)
    if right=="FR":
        # Two watertight decorative surfaces. Cut an inboard access port so that
        # the cavity can be inspected and the fixed arm fit remains independent.
        inner=duplicate(right_shell,"前钳减重内腔工具",tools,gray)
        lo,hi=bnd(inner)
        mid=Vector([(a+b)/2 for a,b in zip(lo,hi)])
        for v in inner.data.vertices:
            v.co=mid+(v.co-mid)*.92
        inner.data.update()
        cut(right_shell,inner)
        core=parts[right+"_shin_load_beam"]
        low,high=bnd(core)
        entrance=make_box("前钳内腔开口",(
            max(lo[0]-1,low[0]-.7),max(lo[1]-1,low[1]-.45),max(lo[2]+1,low[2]+6)),
            (min(hi[0]+1,high[0]+.7),max(lo[1]+2,min(hi[1]-1,high[1]+.45)),min(hi[2]-1,high[2]+.45)))
        cut(right_shell,entrance)
    cut(right_shell,parts[right+"_shin_load_beam"])
    clean(right_shell)
    remesh_skin(right_shell,.34 if right=="FR" else .4)
    if volume(right_shell)<500:
        raise RuntimeError("Cosmetic skin unexpectedly removed: "+right)
    left_shell=obj_mesh(left+"_v53_cladding",
        [(-v.co.x,v.co.y,v.co.z) for v in right_shell.data.vertices],
        [tuple(reversed(f.vertices)) for f in right_shell.data.polygons],skins,orange)
    clean(left_shell)
    for leg,o in ((right,right_shell),(left,left_shell)):
        parts[o.name]=o
        o["运动组"]=leg+"_pitch"
        v=volume(o)
        add_mass(o.name,o,v*.00092,v*.00124,"源v5.3外甲重整并镜像；前甲空心，CAD未称重",leg+"_pitch")


for key,o in body_shells.items():
    clean(o,0.)
    # Commit one consistent tessellation before STL export; the exporter
    # otherwise retessellates adjacent, narrowly clipped n-gons independently.
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method="BEAUTY",ngon_method="BEAUTY")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    parts[key]=o
    v=volume(o)
    add_mass(key,o,v*.00065,v*.00124,"实际修整后网格体积×PLA有效密度范围，未切片")


def empty(n,location,parent=None):
    o=bpy.data.objects.new(n,None)
    rigs.objects.link(o)
    o.empty_display_type="ARROWS";o.empty_display_size=8
    o.parent=parent
    o.location=location
    return o


base=empty("BODY CAD frame X右 Y后 Z上",(0,0,0))
zero={}
hip={}
knee={}
center_pad={}
for leg,row in DATA["axes"].items():
    p=Vector(row["hip_point_XYZ_mm"])
    q=Vector(row["knee_point_XYZ_mm"])
    pad=Vector(row["standing_foot_center_XYZ_mm"])
    theta=math.atan2(q.y-p.y,q.x-p.x)
    zero[leg]=theta
    H=empty(leg+"_HIP_about_local_Z",p,base)
    H.rotation_euler.z=theta
    local=Matrix.Rotation(-theta,3,"Z")@(q-p)
    K=empty(leg+"_KNEE_about_local_Y",local,H)
    hip[leg]=H;knee[leg]=K
    center_pad[leg]=empty(leg+"_sole_datum",Matrix.Rotation(-theta,3,"Z")@(pad-q),K)
    H["机械校准"]="G02实体与名义舵轴；样机长偏±1.5mm、窄偏±0.5mm，舵盘坐深待测"
    K["轴向"]="局部Y，角度为CAD试算，未映射到PWM"
bpy.context.view_layer.update()
for n,o in parts.items():
    if o in services.objects.values():
        continue
    group=mass.get(n,{}).get("group","body")
    parent=base if group=="body" else (hip if group.endswith("_yaw") else knee)[group[:2]]
    original_matrix=o.matrix_world.copy()
    o.parent=parent
    o.matrix_parent_inverse=parent.matrix_world.inverted()
    o.matrix_basis=original_matrix
bpy.context.view_layer.update()


def reset(row):
    pose=row["body_XYZ_RPY"]
    base.location=pose[:3]
    base.rotation_euler=[math.radians(a) for a in pose[3:]]
    for leg,(h,k) in row["angles_deg"].items():
        hip[leg].rotation_euler.z=zero[leg]+math.radians(h)
        knee[leg].rotation_euler.y=math.radians(k)
    bpy.context.view_layer.update()


def bounds_scan(o):
    b=bm_world(o)
    verts=[v.co.copy() for v in b.verts]
    bounds=[[min(p[i] for p in verts) for i in range(3)],
            [max(p[i] for p in verts) for i in range(3)]]
    tree=BVHTree.FromBMesh(b)
    b.free()
    return bounds,tree


def binary_roundtrip(o):
    """Triangulate the final evaluated geometry and read the binary STL vertex stream."""
    bm=bm_world(o)
    signed=bm.calc_volume(signed=True)
    with TemporaryDirectory() as td:
        path=Path(td)/"check.stl"
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active=o
        o.select_set(True)
        bpy.ops.wm.stl_export(filepath=str(path),export_selected_objects=True,
            use_scene_unit=False,global_scale=1.,forward_axis="Y",up_axis="Z",apply_modifiers=True)
        raw=path.read_bytes()
    count=struct.unpack_from("<I",raw,80)[0]
    edges=Counter(); orient=Counter(); erased=0; positions=set()
    for values in struct.iter_unpack("<12fH",raw[84:]):
        tri=[tuple(round(s,5) for s in values[k:k+3]) for k in (3,6,9)]
        degenerate=len(set(tri))<3 or (Vector(tri[1])-Vector(tri[0])).cross(
                                      Vector(tri[2])-Vector(tri[0])).length<1e-8
        erased+=degenerate
        positions.update(tri)
        for a,b in zip(tri,tri[1:]+tri[:1]):
            key=tuple(sorted((a,b)))
            edges[key]+=1;orient[key]+=1 if a==key[0] else -1
    bm.free()
    return {"triangles":count,"byte_length":len(raw),"degenerate_facets":erased,
            "boundary_edges":sum(n==1 for n in edges.values()),"multi_face_edges":sum(n>2 for n in edges.values()),
            "inconsistent_edge_orientation":sum(n!=0 for n in orient.values()),
            "signed_mm3":signed,"binary_roundtrip_sha256":hashlib.sha256(raw).hexdigest(),
            "method":"Blender 4.2 STL exporter; temporary files only, independent binary read"}


trajectory=DATA["motion"]
def key_at(frame,row):
    reset(row)
    for node,path in [(base,"location"),(base,"rotation_euler")]+[(o,"rotation_euler") for o in
                                                                [*hip.values(),*knee.values()]]:
        node.keyframe_insert(data_path=path,frame=frame,group="机械检查轨迹")


sequences={"stand":[trajectory["neutral"]],"walk":[trajectory["neutral"]]+[
    row for segment in trajectory["crawl"] for row in segment["frames"]],
    "wave_FL":[trajectory["neutral"]]+trajectory["wave"]["FL"]["frames"],
    "wave_FR":[trajectory["neutral"]]+trajectory["wave"]["FR"]["frames"]}
starts={"stand":1,"walk":20,"wave_FL":220,"wave_FR":300}
for marker in list(scene.timeline_markers):
    scene.timeline_markers.remove(marker)
for n,frames in sequences.items():
    scene.timeline_markers.new(n+"｜CAD候选",frame=starts[n])
    for i,row in enumerate(frames):
        key_at(starts[n]+2*i,row)
    scene.timeline_markers.new(n+"｜恢复四足",frame=starts[n]+2*(len(frames)-1))
for node in [base,*hip.values(),*knee.values()]:
    action=node.animation_data.action
    for curve in action.fcurves:
        for k in curve.keyframe_points:
            ends={starts[n]+2*(len(rows)-1) for n,rows in sequences.items()}
            k.interpolation="CONSTANT" if round(k.co.x) in ends else "LINEAR"

scene.frame_start=1
scene.frame_end=350
scene.frame_set(1)
scene["范围"]="工程审核候选，八轴几何/质量/动作可逐项复查；无打印或实机角度许可"
scene["来源"]=source_sha
scene["轴偏置"]="名义已按MG90S实测外形与G02建模，轴真实偏置、花键、坐深、耳槽仍待一条实物试装"
manifest={"source_hash":source_sha,"reference_geometry_hash":DATA["source_sha256"],
          "motion_starts":starts,"mass_and_identity":mass,"mount_exact":mount_checks,"known_crawl_clearances":dynamic_cuts,
          "axes":DATA["axes"],"fixed_dimensions_mm":{"G02":[23.12,12.67],"OLED_holes":58,
          "OLED_M2_pilot":[1.6,3.2],"stock_horn_arm_length":21.53},
          "geometry_scope":"外壳源v5.3，结构接口1:1引用工程Brep；外甲前0.77后0.68，仅装饰形状"}
t=bpy.data.texts.new("v65台账和证据.json")
t.write(json.dumps(manifest,ensure_ascii=False,indent=2))
print("Check STL stream",flush=True)
mesh_records={}
for name,o in parts.items():
    if name in body_shells or name.endswith(("_femur_load_beam","_shin_load_beam","_v53_cladding")) or name.startswith("Face_"):
        mesh_records[name]=binary_roundtrip(o)
(HERE/"最终网格字节回读.json").write_text(json.dumps(mesh_records,ensure_ascii=False,indent=2),encoding="utf-8")
services.hide_viewport=True;services.hide_render=True
tools.hide_viewport=True;tools.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),check_existing=False)
print("Editable engineering scene saved",flush=True)
