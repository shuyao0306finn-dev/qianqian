"""Assembly-based COM intervals, support distances and mechanical demand."""
import json
from itertools import combinations
from math import hypot
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

from 机构 import CANDIDATES,LEGS,HIP,KNEE_Z,YAW,body_rotation,leg_pose,neutral_feet

HERE=Path(__file__).resolve().parent
GRAVITY=9.80665
ACCEL_HORIZ=.12
LOAD_FACTOR=1.3
# Planning allowances, not measurements: compare to these before claiming transfer.
CONTACT_POSITION_ALLOWANCE_MM=1.6
PAD_AND_ASSEMBLY_ALLOWANCE_MM=.7
MASS_SOURCES="已归档约115g电池与约14g舵机；CAD塑料按有效密度区间，其余零件为台账工程上/下界"


def load(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))


def vector_world(frame,key,spec,points):
    if key=="body":
        return points
    leg,kind=key.split("_")
    yaw,pitch=frame["angles_deg"][leg]
    hip,knee,_,thigh,shin=leg_pose(spec,leg,yaw,pitch)
    thigh0=leg_pose(spec,leg,0,0)[3]
    knee0=leg_pose(spec,leg,0,0)[1]
    if kind=="yaw":
        return (points-hip)@(thigh@thigh0.T).T+hip
    return (points-knee0)@(shin@thigh0.T).T+knee


def normalized_mass_positions(ledger):
    groups={}
    for name, row in ledger.items():
        if row["virtual_service_volume"]:
            continue
        groups.setdefault(row["motion_group"],[]).append((row["mass_bounds_g"],row["center_XYZ_mm"]))
    return {name:(np.array([w for w,_ in entries]),np.array([p for _,p in entries]))
            for name,entries in groups.items()}


def transformed_centers(groups,frame,spec):
    state=np.array(frame["body_XYZ_RPY"])
    rot=body_rotation(state)
    points,weights=[],[]
    for name,(w,p) in groups.items():
        points.extend(vector_world(frame,name,spec,p)@rot.T+state[:3])
        weights.extend(w)
    return np.array(points),np.array(weights)


def mass_ratio_min(values,bounds):
    lo,hi=float(min(values)),float(max(values))
    for _ in range(28):
        mid=(lo+hi)/2
        v=values-mid
        signed=np.sum(v*np.where(v>=0,bounds[:,0],bounds[:,1]))
        if signed>0:
            lo=mid
        else:
            hi=mid
    return lo


def mass_ratio_max(values,bounds):
    return -mass_ratio_min(-values,bounds)


def polygon_edges(points):
    hull=ConvexHull(points)
    ordered=points[hull.vertices]
    tang=np.roll(ordered,-1,axis=0)-ordered
    normals=np.c_[-tang[:,1],tang[:,0]]/np.linalg.norm(tang,axis=1)[:,None]
    return normals,np.einsum("ij,ij->i",ordered,normals)


def force_share_bounds(feet,center,points,weights):
    count=len(feet)
    answer=np.zeros(count)
    feasible=False
    for m in combinations(range(count),3):
        a=np.vstack((feet[list(m)].T,np.ones(3)))
        inv=np.linalg.inv(a)
        nominal=inv@np.r_[center[:2],1]
        if min(nominal)>=-1e-7:
            feasible=True
        per_part=np.c_[points[:,:2],np.ones(len(points))]@inv.T
        possible=np.array([mass_ratio_max(line,weights) for line in per_part.T])
        if np.any(possible<0):
            continue
        for i,f in zip(m,possible):
            answer[i]=max(answer[i],min(1,float(f)))
    return answer,feasible


def demand(spec,frame,groups):
    points,weights=transformed_centers(groups,frame,spec)
    masses=np.mean(weights,axis=1)
    center=masses@points/masses.sum()
    corners=np.array([frame["feet_contact_XYZ"][leg] for leg in frame["stance"]])
    normals,offsets=polygon_edges(corners[:,:2])
    values=points[:,:2]@normals.T-offsets
    nominal=center[:2]@normals.T-offsets
    interval=np.array([mass_ratio_min(v,weights) for v in values.T])
    dynamic=center[2]*ACCEL_HORIZ/GRAVITY
    budget=CONTACT_POSITION_ALLOWANCE_MM+PAD_AND_ASSEMBLY_ALLOWANCE_MM+dynamic
    shares,feasible=force_share_bounds(corners[:,:2],center,points,weights)
    body=np.array(frame["body_XYZ_RPY"])
    rot=body_rotation(body)
    moment={}
    total_high=np.sum(weights[:,1])*.001
    for leg,contact,fraction in zip(frame["stance"],corners,shares):
        yaw,pitch=frame["angles_deg"][leg]
        hip,knee,_,thigh,shin=leg_pose(spec,leg,yaw,pitch)
        hip_w=rot@hip+body[:3]
        knee_w=rot@knee+body[:3]
        axis_hip=rot[:,2]
        axis_knee=rot@thigh[:,1]
        normal_n=total_high*GRAVITY*fraction*LOAD_FACTOR
        # Conservatively put all prescribed horizontal inertia on this one supporting foot.
        traction_n=total_high*ACCEL_HORIZ
        def joint(point,axis):
            lever=(contact-point)*.001
            g=abs(np.dot(axis,np.cross(lever,[0,0,normal_n])))
            perp=np.cross(axis,lever)[:2]
            return float(g+traction_n*np.linalg.norm(perp)), float(np.linalg.norm(lever)*normal_n)
        hip_t,hip_full=joint(hip_w,axis_hip)
        knee_t,knee_full=joint(knee_w,axis_knee)
        moment[leg]={"conservative_vertical_reaction_N":normal_n,
                     "drive_HIP_Nm":hip_t,"drive_KNEE_Nm":knee_t,
                     "resultant_HIP_mount_bending_Nm_upper":hip_full,
                     "resultant_KNEE_mount_bending_Nm_upper":knee_full}
    return {"phase":frame["phase"],"swing":frame.get("swing"),"CoM_XYZ_mm":center.tolist(),
            "CoM_axis_intervals_mm":[[mass_ratio_min(col,weights),mass_ratio_max(col,weights)]
                                    for col in points.T],
            "minimum_nominal_point_margin_mm":float(min(nominal)),
            "minimum_mass_interval_point_margin_mm":float(min(interval)),
            "reserved_contact_plus_dynamic_mm":float(budget),
            "residual_robust_margin_mm":float(min(interval)-budget),
            "nominal_unilateral_equilibrium":feasible,
            "joint_demand_upper":moment}


def analyze(name,spec):
    ledger=load(f"零件台账_{name}.json")["parts"]
    path=load(f"运动轨迹_{name}.json")
    mass_bounds=np.sum([p["mass_bounds_g"] for p in ledger.values()],axis=0).tolist()
    groups=normalized_mass_positions(ledger)
    sessions={"stand":[path["neutral"]],
              "crawl":[f for phase in path["crawl"] for f in phase["frames"]],
              "left_wave":path["wave"]["FL"]["frames"],"right_wave":path["wave"]["FR"]["frames"]}
    details={}
    summary={}
    total_high=mass_bounds[1]*.001
    for name_here, frames in sessions.items():
        results=[demand(spec,frame,groups) for frame in frames]
        details[name_here]=results
        main=[result for result,frame in zip(results,frames) if len(frame["stance"])==3] or results
        torque=[one for p in main for one in p["joint_demand_upper"].values()]
        summary[name_here]={
            "frame_count":len(frames),
            "minimum_nominal_mm":min(p["minimum_nominal_point_margin_mm"] for p in main),
            "minimum_mass_interval_mm":min(p["minimum_mass_interval_point_margin_mm"] for p in main),
            "minimum_after_reserves_mm":min(p["residual_robust_margin_mm"] for p in main),
            "frames_without_nominal_static_equilibrium":sum(not p["nominal_unilateral_equilibrium"] for p in main),
            "maximum_drive_knee_Nm":max(p["drive_KNEE_Nm"] for p in torque),
            "maximum_drive_hip_Nm":max(p["drive_HIP_Nm"] for p in torque),
            "maximum_hip_mount_bending_Nm":max(p["resultant_HIP_mount_bending_Nm_upper"] for p in torque),
            "maximum_knee_mount_bending_Nm":max(p["resultant_KNEE_mount_bending_Nm_upper"] for p in torque),
            "maximum_ground_reaction_N":max(p["conservative_vertical_reaction_N"] for p in torque),
            "maximum_height_residual_mm":max(f["stance_height_residual_mm"] for f in frames),
            "max_single_increment_slip_residual_mm":max(max(f["stance_slip_residual_mm"].values()) for f in frames),
            "maximum_swing_clearance_mm":max([f["feet_contact_XYZ"][f["swing"]][2]
                                             for f in frames if f["swing"]]+[0.]),
            "lowest_swing_contact_Z_mm":min([f["feet_contact_XYZ"][f["swing"]][2]
                                             for f in frames if f["swing"]]+[0.]),
            "maximum_body_envelope_Z_mm":max(f["envelope_high_Z_mm"] for f in frames),
        }
    neutral=neutral_feet(spec)
    wire_reserve=1.6
    pad_radius=spec["pad_diameter_mm"]/2
    arm_section_W,arm_section_H=11.2,8.
    nominal_span=hypot(spec["thigh_plan_mm"],HIP["FR"][2]-KNEE_Z)
    max_moment=max(s["maximum_hip_mount_bending_Nm"] for s in summary.values())
    stress=6*1000*max_moment/(arm_section_W*arm_section_H**2)
    gforce=max(s["maximum_ground_reaction_N"] for s in summary.values())
    I=arm_section_W*arm_section_H**3/12
    straight_beam_tip_deflection=gforce*nominal_span**3/(3*1000*I)
    metrics={"mass_interval_g":mass_bounds,"source":MASS_SOURCES,"candidate":spec,
             "axis_to_axis_mm":nominal_span,"knee_to_sole_mm":hypot(spec["foot_outward_mm"],KNEE_Z),
             "left_right_span_mm":neutral["FR"][0]-neutral["FL"][0],
             "front_back_span_mm":neutral["RR"][1]-neutral["FR"][1],
             "pad_neutral_contact_area_mm2":float(np.pi*pad_radius**2),
             "net_model_body_displacement_mm":path["end_body_XYZ_RPY"][:3],
             "all_phase":summary,
             "beam_screen":{"assumed_uniform_rect_section_mm":[arm_section_W,arm_section_H],
                            "beam_max_nominal_stress_MPa":stress,
                            "beam_deflection_estimate_mm_E1GPa":straight_beam_tip_deflection,
                            "single_full_robot_GRF_with_1p3_factor_N":total_high*GRAVITY*LOAD_FACTOR,
                            "scope":"Equivalent gross-section beam only. Hole/ear root, interlayer fatigue, screw strength and side-load rating remain open."},
             "stall_reference_Nm_at_4p8V_catalog_only":.19613,
             "clearance_reservation_mm":wire_reserve}
    (HERE/f"质量支撑扭矩_{name}.json").write_text(
        json.dumps({"summary":metrics,"frame_detail":details},indent=2),encoding="utf-8")
    print(name,"mass",mass_bounds,"three leg",[(k,round(v["minimum_after_reserves_mm"],3),
          round(v["maximum_drive_knee_Nm"],4)) for k,v in summary.items()],flush=True)
    return metrics


if __name__=="__main__":
    comparison={name:analyze(name,spec) for name,spec in CANDIDATES.items()}
    (HERE/"腿足尺寸定量比较.json").write_text(json.dumps(comparison,indent=2),encoding="utf-8")
