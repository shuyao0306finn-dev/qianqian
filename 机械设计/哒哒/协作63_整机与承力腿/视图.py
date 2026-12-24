"""Orthographic, cutaway, exploded, and joint candidate views from the approved input CAD."""
import json
from pathlib import Path
import sys

import cadquery as cq

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from render_geometry import render
from 装配 import read
from 几何扫掠 import pose_shape,world_pose

model=read(HERE/"方案A全零件_审核装配.step")
fit=json.loads((HERE/"装配回读与静态碰撞.json").read_text(encoding="utf-8"))
pick=fit["selected_for_CAD"]
trace=json.loads((HERE/f"运动轨迹_{pick}.json").read_text(encoding="utf-8"))
ledger=json.loads((HERE/f"零件台账_{pick}.json").read_text(encoding="utf-8"))["parts"]


def is_outside(name):
    return name.startswith(("B01","B02","E01")) or name[:2] in ("FL","FR","RL","RR")


def color(name):
    if name.startswith("B01") or name.endswith("_armor"):
        return (.98,.43,.09)
    if name.startswith(("B02","E01")) or any(key in name for key in ("housing","heel_rocker","split_ears")):
        return (.105,.118,.14)
    if "screw" in name or "fasteners" in name or "shaft" in name:
        return (.58,.60,.63)
    if name.startswith(("W","E13")) or name.endswith(("08_servo_exit","servo_main_bundle")):
        return (.56,.20,.22)
    if name.startswith(("E03","E05","E15","E16")):
        return (.13,.46,.40)
    if name.startswith(("E02","E11","E12")):
        return (.76,.45,.22)
    return (.24,.28,.32)


def objects(parts):
    return [(part,color(n),1) for n,part in parts.items()]


outside={n:p for n,p in model.items() if is_outside(n) and not n.endswith("servo_main_bundle")}
image_size=(1320,880)
for filename,view,target,scale in (
    ("整机站立","iso",(0,0,42),101),("正视","front",(0,0,46),85),
    ("右侧视","side",(0,0,46),77),("俯视","top",(0,0,46),93),
):
    render(objects(outside),HERE/f"{filename}.png",view,focus=target,scale=scale,size=image_size)
render(objects({n:part.rotate((0,0,0),(1,0,0),180) for n,part in outside.items()}),
       HERE/"底视.png","top",focus=(0,0,-46),scale=93,size=image_size)

cutplane=cq.Workplane("XY").box(270,140,160).translate((0,72,58)).val()
deck={}
for n,part in model.items():
    if n[:2] in ("FL","FR","RL","RR"):
        continue
    clipped=part.intersect(cutplane)
    if clipped.Solids() and clipped.Volume()>.01:
        deck[n]=clipped
render(objects(deck),HERE/"内框与电源剖面.png","iso",focus=(0,16,57),scale=78,size=image_size)

exploded={}
for name,part in model.items():
    if name.startswith("B01"):
        offset=(0,0,90)
    elif name.startswith(("B04","B07","E03","E04","E05","E06","E15","E16","W08","W09","W10")):
        offset=(0,0,56)
    elif name.startswith(("E01","B08","W01","W02")):
        offset=(0,-24,60)
    elif name.startswith(("B02",)):
        offset=(0,0,-26)
    elif name[:2] in ("FL","FR","RL","RR"):
        offset=(0,0,-3)
    else:
        offset=(0,0,12)
    exploded[name]=part.translate(offset)
render(objects(exploded),HERE/"装配拆解视图.png","iso",focus=(0,-9,77),scale=119,size=(1440,1020))

wave=max((frame for frame in trace["wave"]["FR"]["frames"] if frame["swing"]=="FR"),
         key=lambda frame:frame["feet_contact_XYZ"]["FR"][2])
posed={}
for n,part in outside.items():
    local=pose_shape(trace["candidate"],ledger[n]["motion_group"],wave,part)
    posed[n]=world_pose(local,wave["body_XYZ_RPY"])
render(objects(posed),HERE/"单前钳候选姿态.png","iso",focus=(0,0,45),scale=102,size=image_size)

for label,n in (("前钳承力拆解","FR"),("后足承力拆解","RR")):
    local={name:part for name,part in model.items() if name.startswith(n+"_")}
    exploded={}
    for name,part in local.items():
        out=(0,0,0)
        if name.endswith("_armor"):
            out=(21,-20,0)
        if "HIP_" in name and ("housing" in name or "split_ears" in name or "shaft" in name):
            out=(-14,0,17)
        if "KNEE_" in name and ("horn" in name or "center_screw" in name):
            out=(9,10,5)
        exploded[name]=part.translate(out)
    render(objects(exploded),HERE/f"{label}.png","iso",focus=((61 if n=="FR" else 74),(-43 if n=="FR" else 41),35),
           scale=59,size=(1000,800))
