"""Check named assembly interfaces and maintenance spaces from exported STEP."""
from math import cos,radians,sin
import json
from pathlib import Path

import cadquery as cq
import numpy as np

from 机构 import LEGS,HIP,YAW,leg_pose
from 装配 import bounds,box,read,text_hash,overlap

OUT=Path(__file__).resolve().parent
SOURCE=OUT/"方案A全零件_审核装配.step"
parts=read(SOURCE)
inside=read(OUT/"内部布局与维修区.step")
config=json.loads((OUT/"装配回读与静态碰撞.json").read_text(encoding="utf-8"))
version=config["selected_for_CAD"]
trace=json.loads((OUT/f"运动轨迹_{version}.json").read_text(encoding="utf-8"))
spec=trace["candidate"]


def near_volume(a,b):
    return round(overlap(parts[a],parts[b]),5)


def volume_against(s,keys):
    r={}
    for key in keys:
        val=overlap(s,parts[key])
        if val>.007:
            r[key]=round(val,5)
    return r


axes={}
contacts={}
for limb in LEGS:
    h,k,foot,thigh,_=leg_pose(spec,limb,0,0)
    axes[limb]={"hip_point_XYZ_mm":h.tolist(),"hip_direction":[0,0,1],
                "knee_point_XYZ_mm":k.tolist(),"knee_direction":thigh[:,1].tolist(),
                "standing_foot_center_XYZ_mm":foot.tolist(),
                "nominal_body_axis_offset_long_short_mm":[5.6,0],
                "allowance_long_short_mm":[1.5,.5],
                "hip_mark_pitch_mark_zero":"CAD站姿零点；实际舵盘零齿、正转及机械限位待确认"}
    a=parts[limb+"_heel_rocker"]
    base_areas=[f.Area() for f in a.Faces() if f.geomType()=="PLANE" and
                abs(f.Center().z)<1e-6 and f.BoundingBox().zlen<.000005]
    contacts[limb]={"G02_seat_vs_servo_HIP_mm3":near_volume(limb+"_HIP_01_housing",limb+"_HIP_04_G02_mount"),
                    "G02_seat_vs_servo_KNEE_mm3":near_volume(limb+"_KNEE_01_housing",limb+"_KNEE_04_G02_mount"),
                    "forebeam_KNEE_seat_minimum_distance_mm":round(
                        parts[limb+"_femur_load_beam"].distance(parts[limb+"_KNEE_04_G02_mount"]),6),
                    "forebeam_vs_KNEE_housing_mm3":near_volume(limb+"_femur_load_beam",limb+"_KNEE_01_housing"),
                    "forebeam_vs_KNEE_seat_mm3":near_volume(limb+"_femur_load_beam",limb+"_KNEE_04_G02_mount"),
                    "shank_vs_horn_mm3":near_volume(limb+"_shin_load_beam",limb+"_KNEE_05_supplied_horn"),
                    "shank_vs_pad_engagement_mm3":near_volume(limb+"_shin_load_beam",limb+"_heel_rocker"),
                    "flat_shoe_Z0_area_mm2":sum(base_areas),"sole_Zmin_mm":bounds(a)[2]}
    point=cq.Vector(*k)
    direction=cq.Vector(*thigh[:,1])
    probes=[]
    moving=[limb+"_shin_load_beam",limb+("_claw_armor" if limb[0]=="F" else "_standard_armor")]
    fixed=[limb+"_femur_load_beam",limb+"_KNEE_01_housing",limb+"_KNEE_04_G02_mount"]
    for angle in (-28,-14,0,18):
        for n in moving:
            shape=parts[n].rotate(point,point+direction,angle)
            probes.append({"angle_deg":angle,"moving":n,"hit_mm3":volume_against(shape,fixed)})
    contacts[limb]["isolated_knee_geometry_samples"]=probes

service={}
check_parts=[n for n in parts if n.startswith(("B01","B02","B03","B04","B05","B07","B09",
                                               "E01","E07","E08","E10","E12","E13","E14","E15","E16"))]
for name,p in inside.items():
    if name.startswith(("S01_","S05_","S06_","S07_","S08_","S09_")):
        service[name]=volume_against(p,check_parts)

report={"source_SHA256":text_hash(SOURCE),"axes":axes,"leg_interface":contacts,
        "service_intersections_mm3":service,
        "meaning":"Nominal superposition check. Seat/pad and fastener bearing interlock entries are kept for review; "
                  "non-zero housing/beam is a packaging defect. CAD axes use measured housing and explicit offset range."}
(OUT/"八轴与装卸检查.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"leg":contacts,"service":service},ensure_ascii=False),flush=True)
