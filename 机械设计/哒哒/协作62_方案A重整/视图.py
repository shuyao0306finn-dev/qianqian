"""Render orthographic mechanical review views and a cut through the power stack."""
from pathlib import Path
import sys

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from render_geometry import render


def opened(name):
    return {node.name: node.shapes[0].located(node.loc)
            for node in cq.Assembly.importStep(str(HERE / name)).children}


def color(name):
    if name == "upper_orange" or name.endswith(("front_claw", "standard_shin")):
        return (.99,.40,.075)
    if name.startswith("regulator") or name.startswith(("S2", "S3")):
        return (.13,.54,.42)
    if name.startswith(("battery_67", "XF_")):
        return (.78,.39,.24)
    if "tray" in name or "chassis" in name or "thigh" in name:
        return (.27,.32,.36)
    return (.10,.12,.15)


assembly = opened("方案A_上橙下黑四足_审核装配.step")
keep = {name:part for name,part in assembly.items()
        if name in ("upper_orange","belly_black","OLED17009","internal_chassis",
                    "battery_support_forks","removable_tray") or name[:2] in ("FL","FR","RL","RR")}
items = [(part,color(name),1) for name,part in keep.items()]
for name, projection, focus, scale in (
    ("正视","front",(0,0,45),94),
    ("右侧视","side",(0,-8,45),83),
    ("俯视","top",(0,-5,45),111),
    ("整机等轴","iso",(0,-6,45),100),
):
    render(items,HERE/f"{name}.png",projection,focus=focus,scale=scale,size=(1320,880))
underside = [(part.rotate((0,0,0),(1,0,0),180),col,opacity) for part,col,opacity in items]
render(underside,HERE/"底视.png","top",focus=(0,5,-45),scale=105,size=(1320,880))

# True cut at Y=6 through the stacked parts. Offset hero rail rotations are omitted in this section.
rear_half = cq.Workplane("XY").box(240,120,140).translate((0,66,60)).val()
inside = opened("内框电源与维护_布局装配.step")
cut_parts = []
for name,part in inside.items():
    if name.endswith("basis") or name in ("below_speaker_air_route","H7_connector_test_box"):
        continue
    cut = part.intersect(rear_half)
    if cut.Solids() and cut.Volume()>.01:
        cut_parts.append((cut,color(name),.3 if "wires" in name or "tail" in name else 1))
render(cut_parts,HERE/"Y6内部布局剖面.png","iso",focus=(0,6,61),scale=71,size=(1320,880))

detail = opened("前钳_共接口小腿.step")
render([(part,(.99,.40,.075) if "claw" in name else (.18,.21,.25),1)
        for name,part in detail.items()],HERE/"前钳与承力芯.png","front",
       focus=(16,0,24),scale=32,size=(1020,780))
