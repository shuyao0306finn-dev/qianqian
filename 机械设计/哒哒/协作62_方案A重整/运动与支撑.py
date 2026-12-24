"""Use the reviewed CAD to screen low-range motions and support geometry."""
from hashlib import sha256
from functools import lru_cache
from itertools import product
from math import cos, hypot, radians, sin, sqrt
import json
from pathlib import Path

import cadquery as cq
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box


HERE = Path(__file__).resolve().parent
cad = HERE / "方案A_上橙下黑四足_审核装配.step"
parts = {node.name: node.shapes[0].located(node.loc)
         for node in cq.Assembly.importStep(str(cad)).children}
placements = {
    "FR": (81.44599,-52.53608,-45), "FL": (-81.32319,-52.65887,-135),
    "RR": (81.66792,51.72096,45), "RL": (-81.66792,51.72096,135),
}
hip_pivots = {"FR":(57.4,-24.497,0),"FL":(-57.4,-24.497,0),
              "RR":(57.4,23.903,0),"RL":(-57.4,23.903,0)}


@lru_cache(maxsize=4096)
def aabb(s):
    bounds = Bnd_Box()
    BRepBndLib.AddOptimal_s(s.wrapped, bounds, False, False)
    b = bounds.Get()
    return b[:3], b[3:]


def box(low, high):
    return cq.Workplane("XY").box(*(b-a for a,b in zip(low,high)),
                                  centered=(False,False,False)).translate(low).val()


def vec(point):
    return cq.Vector(*point)


def rotate_about(s, pivot, axis, angle):
    p = vec(pivot)
    return s.rotate(p,p+vec(axis),angle) if angle else s


def point_rotate(point, pivot, axis, angle):
    r, direction = vec(point)-vec(pivot), vec(axis)
    a = radians(angle)
    return (vec(pivot)+r*cos(a)+direction.cross(r)*sin(a)+direction*(direction.dot(r)*(1-cos(a)))).toTuple()


def bounding_radius(shape, point):
    low, high = aabb(shape)
    return max(sqrt(sum((a-b)**2 for a,b in zip(corner,point)))
               for corner in product(*zip(low,high)))


def bounds_gap(first, second):
    lo,hi = aabb(first)
    slo,shi = aabb(second)
    return sqrt(sum(max(c-b,a-d,0)**2 for a,b,c,d in zip(lo,hi,slo,shi)))


def hip_axes(corner):
    x,y,angle = placements[corner]
    rad = radians(angle)
    return hip_pivots[corner], (x,y,47.15), (-sin(rad),cos(rad),0)


def foot_pad(corner):
    x,y,angle = placements[corner]
    a = radians(angle)
    side = 22 if corner in ("FR","RL") else -22
    return (x+9*cos(a)-side*sin(a),y+9*sin(a)+side*cos(a),0.)


def contacts_for_pose(corner, hip_angle, knee_angle):
    hip, knee, knee_axis = hip_axes(corner)
    pad = point_rotate(foot_pad(corner),knee,knee_axis,knee_angle)
    return point_rotate(pad,hip,(0,0,1),hip_angle)


def lower_parts(corner):
    return {name:shape for name,shape in parts.items() if name.startswith(corner) and
            ("carrier" in name or "shin" in name or "claw" in name or "horn_mount" in name)}


def swept_group(corner, shape, hip_angle, knee_angle):
    hip, knee, knee_axis = hip_axes(corner)
    return rotate_about(rotate_about(shape,knee,knee_axis,knee_angle),hip,(0,0,1),hip_angle)


def section_obstacle(shape, bounds_list, pad):
    low = [min(pair[0][i] for pair in bounds_list)-pad for i in range(3)]
    high = [max(pair[1][i] for pair in bounds_list)+pad for i in range(3)]
    clip = box(low,high)
    return clip.intersect(shape)


def obstacle_check(poses, obstacle, margin):
    if all(bounds_gap(shape,obstacle) >= margin for shape in poses):
        return [margin for _ in poses], []
    clipped=section_obstacle(obstacle,[aabb(shape) for shape in poses],margin)
    if not clipped.Solids():
        return [margin for _ in poses], []
    distances, hits = [], []
    for idx, pose in enumerate(poses):
        if (gap:=bounds_gap(pose,clipped))>=margin:
            distances.append(margin)
            continue
        distance=min(margin,pose.distance(clipped))
        distances.append(distance)
        if distance < 1e-5:
            intersection=abs(pose.intersect(clipped).Volume())
            if intersection>.002:
                hits.append([idx,round(intersection,5)])
    return distances,hits


def minimum_segment_gap(distances,radius_hip,radius_knee,samples):
    end_point_drift=[]
    for (h,k),(next_h,next_k) in zip(samples,samples[1:]):
        end_point_drift.append(2*radius_hip*sin(abs(radians(next_h-h))/4)
                               +2*radius_knee*sin(abs(radians(next_k-k))/4))
    return min(min(d,e)-gap for d,e,gap in zip(distances,distances[1:],end_point_drift))


def run_path(corner, goal, samples):
    hip, knee, knee_axis = hip_axes(corner)
    control = [(i*goal[0]/samples,i*goal[1]/samples) for i in range(samples+1)]
    lower = lower_parts(corner)
    moving = {**lower, f"{corner}_thigh_Sesame_reference":parts[f"{corner}_thigh_Sesame_reference"],
              f"{corner}_knee_MG90S_envelope":parts[f"{corner}_knee_MG90S_envelope"]}
    checks, min_z, max_z, fronts = [], [], [], []
    path_motion_bounds = []
    obstacles = {name:shape for name,shape in parts.items() if name in
                 ("upper_orange","belly_black","internal_chassis","battery_67x37x22",
                  "removable_tray","OLED17009") or (name[:2] in placements and not name.startswith(corner))}
    # Root and distal wire keep-outs, provisional boxes. Proximal reserve is fixed to the chassis.
    wire_x = hip[0]*.86
    obstacles["candidate_root_harness"] = box((wire_x-2.5,hip[1]-7,40),(wire_x+2.5,hip[1]+7,52))
    for name, solid in moving.items():
        is_lower = name in lower
        use_control = control if is_lower else [(h,0) for h,_ in control]
        shapes = [swept_group(corner,solid,h,k) for h,k in use_control]
        first = [aabb(shape) for shape in shapes]
        min_z.extend(pair[0][2] for pair in first)
        max_z.extend(pair[1][2] for pair in first)
        fronts.extend(pair[0][1] for pair in first)
        end_radius = bounding_radius(solid,knee) if is_lower else 0
        hip_radius = bounding_radius(solid,hip) + 2*end_radius*sin(abs(radians(goal[1]))/2)
        step_h = abs(goal[0])/samples
        step_k = abs(goal[1])/samples if is_lower else 0
        path_motion_bounds.append(2*hip_radius*sin(radians(step_h)/4) +
                                  2*end_radius*sin(radians(step_k)/4))
        for other, obstacle in obstacles.items():
            distances, hits = obstacle_check(shapes,obstacle,3)
            proof = minimum_segment_gap(distances,hip_radius,end_radius,use_control)
            if proof < .05 or hits:
                checks.append({"moving":name,"obstacle":other,"continuous_gap_lower_bound_mm":proof,
                               "minimum_sample_gap_mm":min(distances),"sample_overlap_mm3":hits})

        if is_lower and "horn_mount" not in name:
            joint_keepout = cq.Solid.makeCylinder(9.5,70,vec(knee)-vec(knee_axis)*35,vec(knee_axis))
            upper_leg = parts[f"{corner}_thigh_Sesame_reference"].cut(joint_keepout)
            joint_probe_shapes = [rotate_about(solid,knee,knee_axis,k) for _,k in control]
            distances,hits = obstacle_check(joint_probe_shapes,upper_leg,3)
            proof = minimum_segment_gap(distances,0,end_radius,[(0,k) for _,k in control])
            if proof < .05 or hits:
                checks.append({"moving":name,"obstacle":"same_leg_thigh_outside_R9p5_joint",
                               "continuous_gap_lower_bound_mm":proof,
                               "minimum_sample_gap_mm":min(distances),"sample_overlap_mm3":hits})

    pads = [contacts_for_pose(corner,*angles) for angles in control]
    padding=max(path_motion_bounds)
    return {"leg":corner,"modeled_goal_hip_knee_deg":goal,"segments":samples,
            "sampled_moving_highest_Z_mm":max(max_z),
            "sampled_moving_lowest_Z_mm":min(min_z),"sampled_frontmost_Y_mm":min(fronts),
            "whole_model_highest_Z_upper_bound_mm":max(aabb(parts["upper_orange"])[1][2],max(max_z)+padding),
            "whole_model_frontmost_Y_lower_bound_mm":min(min(fronts)-padding,min(
                aabb(part)[0][1] for name,part in parts.items() if not name.startswith(corner))),
            "foot_pad_start_XYZ_mm":pads[0],"foot_pad_end_XYZ_mm":pads[-1],
            "minimum_sampled_foot_Z_mm":min(p[2] for p in pads),
            "pairs_below_0p05mm_lower_bound_or_collision":checks}


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def signed_polygon_margin(polygon, point):
    orientation = 1 if cross(polygon[0],polygon[1],polygon[2])>0 else -1
    return min(orientation*cross(a,b,point)/hypot(b[0]-a[0],b[1]-a[1])
               for a,b in zip(polygon,polygon[1:]+polygon[:1]))


supports = {name:foot_pad(name) for name in placements}
fixed_mass = {"battery_67x37x22":115}
budget_mass = {"OLED17009":12,"S2_service":7,"S3_service":24,"speaker":10,
               "XF_C506_53":8,"JWMW21RA1A":12,
               "regulator_L_38x30x17":9,"regulator_R_38x30x17":9}
mass_entries=[]
for name,part in parts.items():
    center = part.Center().toTuple()
    if name in fixed_mass:
        grams,label=fixed_mass[name],"archived selection estimate"
    elif name in budget_mass:
        grams,label=budget_mass[name],"placeholder scenario, not weighed"
    elif "MG90S_envelope" in name:
        grams,label=13.5,"placeholder scenario per servo, not weighed"
    else:
        grams,label=part.Volume()*.00124,"fully solid volume at assumed 1.24g/cm3"
    mass_entries.append({"name":name,"grams":grams,"basis":label,"center_mm":center})
mass=sum(row["grams"] for row in mass_entries)
center=[sum(row["grams"]*row["center_mm"][i] for row in mass_entries)/mass for i in range(3)]
pad_order=["FL","FR","RR","RL"]
support = {"pads_XYZ_mm":supports,"mass_terms":mass_entries,"modeled_total_g":mass,
           "illustrative_center_of_mass_mm":center,
           "four_foot_support_margin_mm":signed_polygon_margin([supports[p][:2] for p in pad_order],center),
           "three_foot_support":{}}
for omitted in ("FL","FR"):
    triangle = [supports[p][:2] for p in pad_order if p!=omitted]
    margin = signed_polygon_margin(triangle,center)
    support["three_foot_support"][omitted]={"triangle_XY_mm":triangle,"illustrative_signed_margin_mm":margin,
                                          "minimum_projected_shift_for_5mm_margin_mm":max(0,5-margin)}
report = {"source_SHA256":sha256(cad.read_bytes()).hexdigest(),"support":support,
          "standing":{p:{"carrier_ground_Z_mm":aabb(parts[p+"_load_carrier"])[0][2],
                         "pad_nominal_XYZ_mm":supports[p]} for p in placements},
          "scope":"Reference CAD only. Wet/dry surface friction, true MG90S shaft offsets, horn index, "
                  "intermediate flex and wiring, real component masses, simultaneous multi-leg gait and stands are open."}
destination = HERE/"站姿扫掠与三足支撑.json"
destination.write_text(json.dumps(report,indent=2),encoding="utf-8")
report["paths"]=[]
for corner,goal,samples in [("FR",(3,-12),8),("FL",(-3,-12),8),
                            ("FR",(5,-25),12),("FR",(-2,6),6)]:
    print("Screen path",corner,goal,flush=True)
    report["paths"].append(run_path(corner,goal,samples))
    destination.write_text(json.dumps(report,indent=2),encoding="utf-8")
