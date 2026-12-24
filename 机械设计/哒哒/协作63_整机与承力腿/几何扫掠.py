"""Sweep bounds from remote assembly geometry, then exact witness checks."""
from collections import defaultdict
from itertools import combinations
from math import radians, sin
import json
from pathlib import Path

import cadquery as cq
import numpy as np

from 机构 import LEGS,HIP,YAW,leg_pose,body_rotation
from 装配 import box,bounds,overlap,read,text_hash

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"方案A全零件_审核装配.step"


def json_read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))


def points(shape):
    b=bounds(shape)
    return np.array([(x,y,z) for x in (b[0],b[3]) for y in (b[1],b[4]) for z in (b[2],b[5])])


def pose_transform(spec,key,frame,vertices):
    if key=="body":
        return vertices
    leg,kind=key.split("_")
    q=frame["angles_deg"][leg]
    h,k,_,t,s=leg_pose(spec,leg,*q)
    _,k0,_,t0,_=leg_pose(spec,leg,0,0)
    if kind=="yaw":
        return (vertices-h)@(t@t0.T).T+h
    return (vertices-k0)@(s@t0.T).T+k


def pose_shape(spec,key,frame,shape):
    if key=="body":
        return shape
    leg,kind=key.split("_")
    yaw,pitch=frame["angles_deg"][leg]
    h,k,_,t,_=leg_pose(spec,leg,0,0)
    h,k=cq.Vector(*h),cq.Vector(*k)
    if kind=="pitch":
        shape=shape.rotate(k,k+cq.Vector(*t[:,1]),pitch)
    return shape.rotate(h,h+cq.Vector(0,0,1),yaw)


def world_pose(shape,body_state):
    tx,ty,tz,roll,pitch,yaw=body_state
    for angle,axis in [(roll,(1,0,0)),(pitch,(0,1,0)),(yaw,(0,0,1))]:
        if angle:
            shape=shape.rotate((0,0,0),axis,angle)
    return shape.translate((tx,ty,tz))


def aabb_distance(a,b):
    low_a,high_a=a.min(axis=0),a.max(axis=0)
    low_b,high_b=b.min(axis=0),b.max(axis=0)
    return float(np.linalg.norm(np.maximum(np.maximum(low_a-high_b,low_b-high_a),0)))


def drift_envelope(spec,key,first,second,reference):
    if key=="body":
        return 0.
    leg,label=key.split("_")
    a,b=first["angles_deg"][leg],second["angles_deg"][leg]
    delta=[abs(radians(b[i]-a[i])) for i in range(2)]
    h,k,_,_,_=leg_pose(spec,leg,0,0)
    r_yaw=np.max(np.linalg.norm(reference-h,axis=1))
    r_pitch=np.max(np.linalg.norm(reference-k,axis=1)) if label=="pitch" else 0.
    if label=="pitch":
        # The knee can rotate before the yaw rotation, so use a radial bound independent of pitch.
        r_yaw=r_pitch+np.linalg.norm(k-h)
    return float(2*r_yaw*sin(delta[0]/4)+2*r_pitch*sin(delta[1]/4))


def exact_interference(shape,other):
    b=bounds(shape)
    scope=box((b[0]-1.1,b[1]-1.1,b[2]-1.1),(b[3]+1.1,b[4]+1.1,b[5]+1.1))
    near=other.intersect(scope)
    if not near.Solids():
        return {"volume_mm3":0.,"distance_truncated_at_1mm":1.}
    distance=min(1.,shape.distance(near))
    hit=overlap(shape,near) if distance<.001 else 0.
    return {"volume_mm3":hit,"distance_truncated_at_1mm":distance}


def main():
    settings=json_read("装配回读与静态碰撞.json")
    name=settings["selected_for_CAD"]
    trace=json_read(f"运动轨迹_{name}.json")
    spec=trace["candidate"]
    ledger=json_read(f"零件台账_{name}.json")["parts"]
    parts=read(SOURCE)
    # Crossleg skin, servo body, screws and shin are all included in group envelopes.
    groups=defaultdict(list)
    for n,shape in parts.items():
        g=ledger[n]["motion_group"]
        if g!="body":
            groups[g].append((n,shape))
    group_solid={n:cq.Compound.makeCompound([p for _,p in rows]) for n,rows in groups.items()}
    group_points={n:np.vstack([points(p) for _,p in rows]) for n,rows in groups.items()}
    obstacles={n:parts[n] for n in ("B01_upper_orange","B02_belly_black","B03_internal_frame")}
    obstacles.update({leg+"_servo_main_bundle":parts[leg+"_servo_main_bundle"] for leg in LEGS})
    # Use one side of a shell for each leg. Material on the opposite side cannot be
    # closer than the separation from the X=0 half plane.
    side_bounds={sign:box((-110 if sign=="L" else 0,-85,17),(0 if sign=="L" else 110,85,100))
                 for sign in ("L","R")}
    side_shapes={}
    for letter,slice_ in side_bounds.items():
        for name_fixed,shape in obstacles.items():
            if name_fixed.startswith("B"):
                side_shapes[(letter,name_fixed)]=shape.intersect(slice_)
    fixed_points={n:points(p) for n,p in obstacles.items()}
    for (_,n),shape in side_shapes.items():
        assert shape.Solids(),n
    candidates=[]
    for g in groups:
        for f in obstacles:
            if f.endswith("_servo_main_bundle") and f[:2]!=g[:2]:
                continue
            candidates.append((g,f))
    candidates.extend((g,f) for g,f in combinations(groups,2) if g[:2]!=f[:2])
    sequences={
        "crawl":[trace["neutral"]]+[f for episode in trace["crawl"] for f in episode["frames"]],
        **{f"wave_{side}":[trace["neutral"]]+episode["frames"] for side,episode in trace["wave"].items()}
    }
    findings={}
    top=parts["B01_upper_orange"]
    top_vertices=np.array([v.toTuple() for v in top.tessellate(.18,.13)[0]])
    belly_vertices=np.array([v.toTuple() for v in parts["B02_belly_black"].tessellate(.18,.13)[0]])
    for action,frames in sequences.items():
        group_pos=[{g:pose_transform(spec,g,row,v) for g,v in group_points.items()} for row in frames]
        uncertain=0
        all_intervals=0
        worst=[]
        for g,f in candidates:
            shapes=[pos[g] for pos in group_pos]
            if f in group_pos[0]:
                targets=[pos[f] for pos in group_pos]
                fix=None
            else:
                fix=side_shapes.get((g[1],f),obstacles.get(f))
                targets=[points(fix) if f.startswith("B") else fixed_points[f]]*len(frames)
            gaps=[aabb_distance(a,b) for a,b in zip(shapes,targets)]
            proofs=[]
            for i in range(len(frames)-1):
                q=drift_envelope(spec,g,frames[i],frames[i+1],group_points[g])
                if f in group_points:
                    q+=drift_envelope(spec,f,frames[i],frames[i+1],group_points[f])
                proofs.append(min(gaps[i],gaps[i+1])-q)
            missed=[i for i,p in enumerate(proofs) if p<=0]
            all_intervals+=len(proofs)
            uncertain+=len(missed)
            if missed:
                worst.append((min(proofs),g,f,missed,fix))
        # Exact geometry at the largest-motion sample and standing in each near pair.
        # The continuous record keeps unresolved intervals; sampled zeros alone never close them.
        witness=[]
        priority = sorted(worst,key=lambda row:(
            0 if row[2] == "B01_upper_orange" else 1,
            0 if row[1].endswith("_yaw") else 1,
            row[0],
        ))
        for proof,g,f,missed,fix in priority[:7]:
            check_frames=sorted({0,missed[len(missed)//2]})
            for index in check_frames:
                first=pose_shape(spec,g,frames[index],group_solid[g])
                second=pose_shape(spec,f,frames[index],group_solid[f]) if fix is None else fix
                v=exact_interference(first,second)
                witness.append({"frame":index,"moving":g,"obstacle":f,
                                "bbox_minimum_interval_lower_bound_mm":proof,**v})
        top_sampled=max(float(np.max(top_vertices@body_rotation(frame["body_XYZ_RPY"])[2]+
                                    frame["body_XYZ_RPY"][2])) for frame in frames)
        belly_clearance=min(float(np.min(belly_vertices@body_rotation(frame["body_XYZ_RPY"])[2]+
                                         frame["body_XYZ_RPY"][2])) for frame in frames)
        lowest_swing_other=0.
        low_swing=[]
        for idx,frame in enumerate(frames):
            s=frame.get("swing")
            if not s:
                continue
            for n in (s+"_shin_load_beam",s+"_standard_armor",s+"_claw_armor"):
                if n not in parts:
                    continue
                local=pose_shape(spec,ledger[n]["motion_group"],frame,parts[n])
                real=world_pose(local,frame["body_XYZ_RPY"])
                z=bounds(real)[2]
                lowest_swing_other=min(z,lowest_swing_other)
                if z<-.05:
                    low_swing.append([idx,n,z])
        findings[action]={
            "frames":len(frames),"pair_intervals_screened":all_intervals,
            "conservative_interval_separations":all_intervals-uncertain,
            "inconclusive_pair_intervals":uncertain,
            "exact_samples":witness,"minimum_swing_non_pad_Z_mm":lowest_swing_other,
            "penetrating_non_pad_samples":low_swing,"sampled_shell_high_Z_from_mesh_mm":top_sampled,
            "sampled_belly_clearance_given_ground_Z0_mm":belly_clearance,
            "body_envelope_height_screen_max_mm":max(f["envelope_high_Z_mm"] for f in frames),
            "body_envelope_height_bound_note":"Candidate bounds at solved frames; connecting motions need retained height/ground check.",
        }
        print(action,all_intervals,uncertain,"exact overlaps",sum(r["volume_mm3"]>.01 for r in witness),flush=True)
        (HERE/"扫掠区间与精确碰撞.json").write_text(json.dumps(
            {"source_SHA256":text_hash(SOURCE),"cases":findings,"scope":"Reference dimensional model. "
             "Same-leg internal bearing engagement, cable deformation and verified continuous contacts remain open."},
            indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
