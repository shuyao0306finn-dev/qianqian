"""Open the saved Blender module, audit the actual objects, and render the test poses."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from math import sin,radians
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
MODEL=HERE/"小螃蟹_v5.3_整机与八轴工程审核.blend"
ROOT=HERE.parents[2]
SRC=ROOT/"Antigravity协作/外观方案/Blender外观/小螃蟹_Sesame真实结构可打印母版_v5.3.blend"
bpy.ops.wm.open_mainfile(filepath=str(MODEL),load_ui=False,use_scripts=False)
scene=bpy.context.scene
manifest=json.loads(bpy.data.texts["v65台账和证据.json"].as_string())
motion=json.loads((HERE/"安装接口中间数据.json").read_text(encoding="utf-8"))["motion"]
manifest["original_unchanged"]=sha256(SRC.read_bytes()).hexdigest()==manifest["source_hash"]
assert manifest["original_unchanged"]
sequences={"stand":[motion["neutral"]],"walk":[motion["neutral"]]+[
    row for phase in motion["crawl"] for row in phase["frames"]],
    "wave_FL":[motion["neutral"]]+motion["wave"]["FL"]["frames"],
    "wave_FR":[motion["neutral"]]+motion["wave"]["FR"]["frames"]}
parts={n:bpy.data.objects[r["object"]] for n,r in manifest["mass_and_identity"].items()}
weights=np.array([r["range_g"] for r in manifest["mass_and_identity"].values()])
centers=[Vector(r["center_mesh_local_mm"]) for r in manifest["mass_and_identity"].values()]
source_groups={n:r["group"] for n,r in manifest["mass_and_identity"].items()}
rig={leg:tuple(bpy.data.objects[leg+suffix] for suffix in (
    "_HIP_about_local_Z","_KNEE_about_local_Y","_sole_datum")) for leg in manifest["axes"]}
base=bpy.data.objects["BODY CAD frame X右 Y后 Z上"]


def exact_snapshot(o):
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world)
    pts=np.array([v.co[:] for v in bm.verts])
    tree=BVHTree.FromBMesh(bm,epsilon=0)
    bm.free()
    return pts.min(axis=0),pts.max(axis=0),tree


def vertices(o):
    xyz=np.array([v.co[:] for v in o.data.vertices],dtype=np.float64)
    if len(xyz)==0:
        raise ValueError(o.name+" empty geometry")
    return xyz


def transform(o,pts):
    matrix=np.array(o.matrix_world)
    return pts@matrix[:3,:3].T+matrix[:3,3]


def shortest_interval(values,weights_):
    lo,hi=np.min(values),np.max(values)
    for _ in range(32):
        mid=(hi+lo)/2
        dist=values-mid
        if sum(dist*np.where(dist>=0,weights_[:,0],weights_[:,1]))>0:
            lo=mid
        else:
            hi=mid
    return float(lo)


def polygon_distances(points,list_feet):
    starts=np.array(list_feet)
    tang=np.roll(starts,-1,axis=0)-starts
    normal=np.c_[-tang[:,1],tang[:,0]]/np.linalg.norm(tang,axis=1)[:,None]
    orientation=sum(np.cross(np.r_[a,0],np.r_[b,0])[2] for a,b in zip(starts,np.roll(starts,-1,axis=0)))
    if orientation<0:
        normal*=-1
    return points@normal.T-np.einsum("ij,ij->i",starts,normal)


def load_moment(feet,body,points,mean_center):
    if len(feet)!=3:
        return {}
    A=np.vstack((np.array([p[:2] for p in feet.values()]).T,np.ones(3)))
    inv=np.linalg.inv(A)
    possible=np.c_[points[:,:2],np.ones(len(points))]@inv.T
    out={}
    for i,(leg,p) in enumerate(feet.items()):
        portion=np.clip(-shortest_interval(-possible[:,i],weights),0,1)
        normal_N=weights[:,1].sum()*.001*9.80665*1.3*portion
        axes=rig[leg][:2]
        drive=[]
        for joint,local_axis in zip(axes,[Vector((0,0,1)),Vector((0,1,0))]):
            world_axis=joint.matrix_world.to_3x3()@local_axis
            lever=(Vector(p)-joint.matrix_world.translation)*.001
            gravity=abs(world_axis.dot(lever.cross(Vector((0,0,normal_N)))))
            tangential=world_axis.cross(lever)
            drive.append(gravity+weights[:,1].sum()*.001*.12*tangential.xy.length)
        out[leg]={"vertical_reaction_N":float(normal_N),"hip_Nm":drive[0],"knee_Nm":drive[1]}
    return out


v_local={n:vertices(o) for n,o in parts.items()}
leg_names={l:[n for n in parts if source_groups[n].startswith(l+"_")] for l in rig}
fixed_names=["upper","belly","B03_internal_frame"]+[
    l+"_servo_main_bundle" for l in rig]
test_pairs=[]
for l, names in leg_names.items():
    test_pairs.extend((n,b) for n in names for b in fixed_names
                      if b.startswith(("upper","belly","B03")) or b.startswith(l))
for a,b in combinations(leg_names,2):
    test_pairs.extend((n,m) for n in leg_names[a] for m in leg_names[b])


def intersects(a,b):
    return all(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])>.00015)


def distance_boxes(a,b):
    return float(np.linalg.norm(np.maximum(0,np.maximum(a[0]-b[1],b[0]-a[1]))))


def volume_intersection(a,b):
    coll=bpy.context.scene.collection
    probe=a.copy();probe.data=a.data.copy()
    coll.objects.link(probe)
    probe.matrix_world=a.matrix_world.copy()
    probe.parent=None
    probe.matrix_world=a.matrix_world.copy()
    mod=probe.modifiers.new("independent exact volume","BOOLEAN")
    mod.operation="INTERSECT";mod.solver="EXACT";mod.object=b
    dg=bpy.context.evaluated_depsgraph_get()
    eval_o=probe.evaluated_get(dg)
    mesh=eval_o.to_mesh()
    bm=bmesh.new();bm.from_mesh(mesh);bm.transform(eval_o.matrix_world)
    result={"volume_mm3":abs(bm.calc_volume(signed=True)),"faces":len(bm.faces),
            "boundary_or_nonmanifold_edges":sum(not e.is_manifold for e in bm.edges)}
    bm.free();eval_o.to_mesh_clear();bpy.data.objects.remove(probe,do_unlink=True)
    return result


def sample_pairs(bounds,limit=28):
    possible=[(a,b) for a,b in test_pairs if intersects(bounds[a],bounds[b])]
    trees={}
    hits=[]
    for a,b in possible:
        for n in (a,b):
            if n not in trees:
                trees[n]=exact_snapshot(parts[n])[2]
        count=len(trees[a].overlap(trees[b]))
        if count:
            hits.append({"a":a,"b":b,"triangle_pairs":count})
    hits.sort(key=lambda item:(not item["b"] in ("upper","belly"),-item["triangle_pairs"]))
    return hits[:limit],len(hits)


summaries={}
frame_reports={}
for action, rows in sequences.items():
    first=manifest["motion_starts"][action]
    scan={0,len(rows)-1}
    if action!="stand":
        scan.update(range(4,len(rows),8))
        scan.add(max(range(len(rows)),key=lambda i: max(p[2] for p in rows[i]["feet_contact_XYZ"].values())))
    records=[]; safety=[]; intervals=[]
    prev_frame=None;prev_boxes=None
    for idx,row in enumerate(rows):
        frame=first+2*idx
        scene.frame_set(frame)
        pts={n:transform(o,v_local[n]) for n,o in parts.items()}
        bounds={n:(v.min(axis=0),v.max(axis=0)) for n,v in pts.items()}
        points=np.array([(parts[n].matrix_world@p)[:] for n,p in zip(parts,centers)])
        center=(points.T@weights.mean(axis=1))/weights.mean(axis=1).sum()
        feet={leg:row["feet_contact_XYZ"][leg] for leg in ("FL","FR","RR","RL") if leg in row["stance"]}
        planar=[p[:2] for p in feet.values()]
        choices=polygon_distances(points[:,:2],planar)
        mass_margin=min(shortest_interval(c,weights) for c in choices.T)
        nominal=min(polygon_distances(center[None,:2],planar)[0])
        reserve=2.3+center[2]*.12/9.80665
        heights={n:[float(b[0][2]),float(b[1][2])] for n,b in bounds.items()}
        ground=min(heights[n][0] for n in heights if n[:2] in rig)
        axes_error=[]
        fixed_lengths=[]
        for leg,(h,k,pad) in rig.items():
            nominal_leg=manifest["axes"][leg]
            nominal_axis=(Vector(nominal_leg["hip_point_XYZ_mm"])-Vector(nominal_leg["knee_point_XYZ_mm"])).length
            axes_error.append(abs((k.matrix_world.translation-h.matrix_world.translation).length-nominal_axis))
            fixed_lengths.append(float(nominal_axis))
        r={"frame":frame,"phase":row["phase"],"support":feet,
           "angles_deg":row["angles_deg"],"CoM_mm":center.tolist(),
           "max_fixed_link_length_error_mm":max(axes_error),
           "body_height_mm":max(hi for lo,hi in heights.values()),
           "belly_clearance_mm":heights["belly"][0],"lowest_leg_mm":ground,
           "nominal_margin_mm":float(nominal),"interval_mass_margin_mm":mass_margin,
           "remaining_support_margin_mm":float(mass_margin-reserve),"planned_reserve_mm":float(reserve),
           "load_demand":load_moment(feet,base,points,center)}
        records.append(r)
        if prev_boxes is not None:
            # Bounding proof in the world frame. The mesh rotates in the keyed
            # body+hip+knee hierarchy. Endpoint and joint chord bounds are added.
            body_prev=prev_frame["body_XYZ_RPY"]
            body_now=row["body_XYZ_RPY"]
            almost=.5*np.linalg.norm(np.array(body_now[:3])-body_prev[:3])
            almost+=sum(2*225*sin(abs(radians(x-y))/4) for x,y in zip(body_now[3:],body_prev[3:]))
            drift={}
            for lk in rig:
                aa=prev_frame["angles_deg"][lk];bb=row["angles_deg"][lk]
                drift[lk+"_yaw"]=2*125*sin(abs(radians(aa[0]-bb[0]))/4)
                drift[lk+"_pitch"]=drift[lk+"_yaw"]+2*100*sin(abs(radians(aa[1]-bb[1]))/4)
            unresolved=0
            for n,k in test_pairs:
                pad=2*almost+drift.get(source_groups[n],0)+drift.get(source_groups[k],0)
                bound=min(distance_boxes(prev_boxes[n],prev_boxes[k]),distance_boxes(bounds[n],bounds[k]))-pad
                unresolved+=bound<=0
            intervals.append({"end_frame":frame,"pairs":len(test_pairs),"unresolved":unresolved})
        if idx in scan:
            hits,count=sample_pairs(bounds)
            safety.append({"frame":frame,"possible_surface_pairs":count,"top_samples":hits})
        prev_frame,prev_boxes=row,bounds
    compare=[r for r in records if len(r["support"])==3] or records
    loads=[d for r in compare for d in r["load_demand"].values()]
    findings={"motion_frames":len(rows),"worst_robust_support_mm":min(r["remaining_support_margin_mm"] for r in compare),
              "max_height_mm":max(r["body_height_mm"] for r in records),
              "min_belly_mm":min(r["belly_clearance_mm"] for r in records),
              "min_leg_mm":min(r["lowest_leg_mm"] for r in records),
              "max_link_error_mm":max(r["max_fixed_link_length_error_mm"] for r in records),
              "max_knee_Nm":max([d["knee_Nm"] for d in loads]+[0.]),
              "max_hip_Nm":max([d["hip_Nm"] for d in loads]+[0.]),
              "candidate_interval_pairs":sum(i["pairs"] for i in intervals),
              "unresolved_continuous_pair_intervals":sum(i["unresolved"] for i in intervals)}
    exact_samples=[]
    for s in [e for e in safety if e["possible_surface_pairs"]][:3]:
        scene.frame_set(s["frame"])
        for pair in s["top_samples"][:3]:
            a,b=pair["a"],pair["b"]
            exact_samples.append({"frame":s["frame"],"a":a,"b":b,
                                  **volume_intersection(parts[a],parts[b])})
    frame_reports[action]={"frames":records,"surface_samples":safety,"intervals":intervals,
                           "exact_samples":exact_samples}
    summaries[action]=findings
    print(action,findings,flush=True)

scene.frame_set(1)
static_checks={}
case_pairs=[
    ("Face_74p8_black_translucent_1mm","upper"),("E01_OLED17009","upper"),
    ("E01_OLED17009","belly"),("E02_battery_2S","belly"),("E02_battery_2S","B04_removable_tray"),
    ("E03_S2_PCB","upper"),("E05_S3_PCB","upper"),("E07_speaker","belly"),
    ("E08_NKK_switch_body","upper"),("E10_fuse_holder","belly"),
    ("B03_internal_frame","upper"),("B03_internal_frame","belly"),
]
for l in rig:
    case_pairs.extend((l+"_HIP_01_housing",shell) for shell in ("upper","belly"))
    case_pairs.append((l+"_KNEE_01_housing",l+"_femur_load_beam"))
for a,b in case_pairs:
    static_checks[a+" / "+b]=volume_intersection(parts[a],parts[b])
services=bpy.data.collections["04 服务、工具和线弯包络｜默认隐藏"]
services.hide_viewport=False
bpy.context.view_layer.update()
moving_battery=bpy.data.objects["S05_battery_vertical_lift"]
service={"battery_after_lid_tray_disconnect_31mm":{n:volume_intersection(moving_battery,parts[n])
         for n in ("belly","B03_internal_frame","E10_fuse_holder","E08_NKK_switch_body")},
         "H7_with_lid_held":{n:volume_intersection(bpy.data.objects["S01_H7_straight_unplug"],parts[n])
         for n in ("upper","belly","B03_internal_frame","E01_OLED17009")}}
sound=[]
for x in (-6,0,6):
    for y in (-31,-26,-21):
        obstructed={}
        for n in ("belly","B03_internal_frame"):
            o=parts[n]
            invert=o.matrix_world.inverted()
            origin=invert@Vector((x,y,23))
            direction=invert.to_3x3()@Vector((0,0,1))
            hit,location,_,_=o.ray_cast(origin,direction,distance=16.2)
            if hit:
                obstructed[n]=list(o.matrix_world@location)
        sound.append({"center_XY":[x,y],"blocked_by":obstructed})
service["speaker_nine_vertical_centerline_probes"]=sound
services.hide_viewport=True
pack={"blender":bpy.app.version_string,"blend_sha256":sha256(MODEL.read_bytes()).hexdigest(),
      "source_unchanged":manifest["original_unchanged"],"solid_objects":len(parts),
      "eight_joints":len(rig)*2,"mass_total_interval_g":weights.sum(axis=0).tolist(),
      "knee_housing_count":sum(n.endswith("_KNEE_01_housing") for n in parts),
      "original_interference_and_reliefs":manifest["mount_exact"],
      "crawl_known_event_relief":manifest["known_crawl_clearances"],
      "static_body_and_installation_EXACT":static_checks,"maintenance_probes":service,
      "stand_shell_top_mm":float(transform(parts["upper"],v_local["upper"])[:,2].max()),
      "summary":summaries,"details":frame_reports,
      "scope":"在位物料尺寸有实测与代理两类；支撑和舵轴计算是候选。"
              "BVH是表面候选，未清的连续区间和有限体积抽查留待审批；无实机或打印放行。"}
(HERE/"Blender逐项读回与动作.json").write_text(json.dumps(pack,ensure_ascii=False,indent=2,
    default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist()),encoding="utf-8")
(HERE/"零件质量与安装台账.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")

# Still pictures use the same evaluated scene and same articulated parts.
scene.render.engine="BLENDER_WORKBENCH"
scene.display.shading.light="STUDIO"; scene.display.shading.color_type="OBJECT"
scene.display.shading.show_shadows=True; scene.display.shading.show_cavity=True
scene.display.shading.background_type="WORLD"
scene.world.color=(.79,.82,.86)
scene.render.resolution_x=1260;scene.render.resolution_y=900;scene.render.resolution_percentage=100
camera=bpy.data.objects.new("临时审核视角",bpy.data.cameras.new("临时审核视角"))
scene.collection.objects.link(camera)
camera.data.type="ORTHO";camera.data.ortho_scale=310
camera.location=(200,-300,205)
camera.rotation_euler=(Vector((0,-6,47))-camera.location).to_track_quat("-Z","Y").to_euler()
scene.camera=camera
def render(name,frame):
    scene.frame_set(frame)
    scene.render.filepath=str(HERE/name)
    bpy.ops.render.render(write_still=True)
render("整机站姿.png",1)
peak=max(range(len(sequences["wave_FR"])),key=lambda i:sequences["wave_FR"][i]["feet_contact_XYZ"]["FR"][2])
render("单前钳候选.png",manifest["motion_starts"]["wave_FR"]+2*peak)
parts["upper"].hide_render=True
camera.location=(185,-205,252)
camera.rotation_euler=(Vector((0,0,47))-camera.location).to_track_quat("-Z","Y").to_euler()
render("开盖布局.png",1)
parts["upper"].hide_render=False
scene.frame_set(1)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,63,52))
cutter=bpy.context.object
cutter.name="剖面视图裁切体"
cutter.scale=(190,122,135)
cutter.hide_render=True
for n,o in parts.items():
    o.hide_render=not(n in ("upper","belly") or n.startswith(("B0","E0","E1","W0")))
    if not o.hide_render:
        clip=o.modifiers.new("剖面预览限定","BOOLEAN")
        clip.operation="INTERSECT";clip.solver="EXACT";clip.object=cutter
camera.location=(160,-235,175)
camera.rotation_euler=(Vector((0,11,53))-camera.location).to_track_quat("-Z","Y").to_euler()
camera.data.ortho_scale=222
render("内部剖面.png",1)
