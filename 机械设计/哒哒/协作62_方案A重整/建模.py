"""Scheme A CAD in the unchanged project coordinates, dimensions in millimetres."""
from collections import defaultdict
from hashlib import sha256
from math import cos, radians, sin
import json
from pathlib import Path

import cadquery as cq
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box


OUT = Path(__file__).resolve().parent
ROLE = OUT.parent
SOURCE = ROLE / "V3_屏窗装配复核/整机审核装配.step"
REFERENCE = ROLE / "首印结果与第二批_20261204"
STANDING_KNEE_Z = 47.15
WAIST = 44
MAX_Z = 91.99
ORANGE = (.96, .42, .075)
BLACK = (.10, .11, .13)
STRUCTURE = (.25, .29, .34)
POWER = (.78, .44, .19)
BOARD = (.10, .35, .30)
SERVICE = (.47, .63, .77)


def box(lo, hi):
    return cq.Workplane("XY").box(*(b - a for a, b in zip(lo, hi)),
                                 centered=(False, False, False)).translate(lo).val()


def block(x, y, z, w, d, h):
    return box((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h))


def bounds(s):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(s.wrapped, b, False, False)
    return b.Get()


def intersection(a, b):
    ab, bb = bounds(a), bounds(b)
    if any(min(ab[i+3], bb[i+3]) <= max(ab[i], bb[i]) + 1e-6 for i in range(3)):
        return 0.
    return abs(a.intersect(b).Volume())


def inspect_shape(s, name):
    assert s.isValid() and s.Solids(), name
    return {"solid_count": len(s.Solids()), "bounds_mm": [round(value, 5) for value in bounds(s)],
            "volume_mm3": round(s.Volume(), 5)}


def loft_ellipses(rows):
    wires = [cq.Workplane("XY", origin=(0, y, z)).ellipse(rx, ry).val() for z, y, rx, ry in rows]
    return cq.Solid.makeLoft(wires)


def round_extrusion(length, width, radius, plane):
    return cq.Workplane(plane).sketch().rect(length, width).vertices().fillet(radius).finalize()


def tube_y(x, z, front, back, radius):
    return cq.Solid.makeCylinder(radius, back - front, cq.Vector(x, front, z), cq.Vector(0, 1, 0))


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def read_assembly(path):
    return {node.name: node.shapes[0].located(node.loc)
            for node in cq.Assembly.importStep(str(path)).children}


def export_assembly(path, items):
    assembly = cq.Assembly(name=path.stem)
    for name, (solid, color) in items.items():
        assembly.add(solid, name=name, color=cq.Color(*color))
    assembly.export(str(path))
    readback = read_assembly(path)
    assert set(readback) == set(items)
    for name, part in readback.items():
        inspect_shape(part, name)
        assert max(abs(a - b) for a, b in zip(bounds(part), bounds(items[name][0]))) < .004, name
    return {"components": len(readback), "SHA256": fingerprint(path)}


baseline = read_assembly(SOURCE)
oled = baseline["08_OLED17009_exact"]
def upper_form(sections, peak):
    # A smooth loft with polar spacing keeps a shallow crown; the top limit is cut in world Z.
    return loft_ellipses(sections).intersect(box((-100,-100,37),(100,100,peak))).clean()


top_outer = upper_form([(WAIST,4,75,56),(52,4,77,60.5),(63,4,77.7,61.7),
                        (72,4,74.8,60.7),(80,4,65,53.3),(86.3,4,49,39.5),
                        (89.4,4,30.5,24.8),(91.15,4,12.5,10.2),(91.5,4,2,1.7)],91.4)
top_inner = upper_form([(WAIST-1,4,72.4,53.5),(52,4,74.7,58),(63,4,75.4,59.4),
                        (72,4,72.5,58.1),(79,4,62.2,50),(84.1,4,46.9,36.8),
                        (87.5,4,28,22.6),(88.85,4,11,9),(89.2,4,2,1.7)],89)
bottom_outer = loft_ellipses([(30.7, 4, 48, 33), (33, 4, 56, 40), (37, 4, 65, 48), (WAIST, 4, 75, 56)])
bottom_inner = loft_ellipses([(33, 4, 46, 30.8), (35, 4, 55, 38.3), (38.5, 4, 63, 45), (WAIST+1, 4, 73.7, 55)])
external_front_plane = box((-100,-42,20),(100,100,105))
internal_front_plane = box((-100,-39.9,20),(100,100,105))
top = top_outer.intersect(external_front_plane).cut(top_inner.intersect(internal_front_plane))
bottom = bottom_outer.intersect(external_front_plane).cut(bottom_inner.intersect(internal_front_plane))

# OLED plane and two old M2 bosses remain in the same coordinates as P2.
screen_center = (-.02241846, 67.09826709)
window_profiles = []
for y, width, height in [(-43,61.5,20.1),(-42,60.2,18.8),(-39.9,57.4,16),(-38,57.4,16)]:
    plane = cq.Plane(origin=(screen_center[0],y,screen_center[1]), xDir=(1,0,0), normal=(0,-1,0))
    profile = round_extrusion(width,height,2.3,plane).extrude(.2).val()
    window_profiles.append(min(profile.Faces(), key=lambda face: abs(face.Center().y-y)).outerWire())
top = top.cut(cq.Solid.makeLoft(window_profiles, True))
for x in (-29.02242,28.97762):
    top = top.fuse(tube_y(x,49.64827,-40.35,-37,2.45)).cut(tube_y(x,49.64827,-40.2,-36.9,.8))

# Four parting-line portals with rounded roofs/floors for the reference thigh roots.
outlet_tools = {}
for side, sign in [("L",-1),("R",1)]:
    for end, y in [("F",-23),("R",22.0)]:
        plane = cq.Plane(origin=(sign*49,y,53.8), xDir=(0,1,0), normal=(sign,0,0))
        cutter = round_extrusion(36,39,6,plane).extrude(46).val()
        outlet_tools[end+side]=cutter
        top = top.cut(cutter)
        bottom = bottom.cut(cutter)

# A rear lower-edge saddle gives access to the purchased switch; curved wall/clip fit is a CAD estimate.
switch_z = 54
switch_panel = box((-41,56,switch_z-9.5),(-7,58.4,switch_z+9.5))
switch_slot = box((-36.5,50.5,switch_z-7.7),(-11.5,69,switch_z+7.7))
top = top.fuse(switch_panel).cut(switch_slot)

# S3 USB and S2 USB remain accessible after lifting the upper cover; no connector opening is frozen.
# Rear upper cross-vent and underside loudspeaker grilles are outside the leg portals.
vent_holes = []
for x in (18,24,30,36,42,48):
    cutter = tube_y(x,62,48,72,1.45)
    vent_holes.append(cutter)
    top = top.cut(cutter)
sound_holes = []
for dx in (-6,0,6):
    for dy in (-5,0,5):
        hole = cq.Solid.makeCylinder(1.45, 14, cq.Vector(dx,-26+dy,28))
        sound_holes.append(hole)
        bottom = bottom.cut(hole)
intake_holes = []
for x in (19,25,31,37):
    for y in (-9,-3,3):
        hole = cq.Solid.makeCylinder(1.2,9,cq.Vector(x,y,28))
        intake_holes.append(hole)
        bottom = bottom.cut(hole)
top, bottom = top.clean(), bottom.clean()

# Component envelopes. Battery dimensions and two regulator service sizes are already archived.
# Power plug / fuse / switch volume is laid out separately so overlaps remain visible to review.
battery = block(0,4,40,67,37,22)
bat_keep = block(0,4,39.2,68.6,38.6,23.6)
regulators = {"regulator_L_38x30x17": block(-34,-6.7,62.8,30,38,17),
              "regulator_R_38x30x17": block(34,-6.7,62.8,30,38,17)}
s3 = block(0,26.65,62.8,63.1,28,18.6)
s2 = block(0,-18,62.8,34.4,26.4,12)
speaker = block(0,-27.1,39.4,35,25,6.2)
fuse = block(15,34,41.5,45,22.5,18.5)
switch = block(-24,47.3,46.5,24.6,17,15)
wiring = {"battery_tail_T_and_DC": block(-18,28,43,18,10,14),
          "switch_wires": block(-22,36,45,17,10,14),
          "below_speaker_air_route": block(0,-26,34.4,24,20,5),
          "H7_connector_test_box": box((28,-37.13,54.7),(47,-31.13,74.5)),
          "s3_USB_cable_entry_basis": block(0,35,81.4,26,18,12),
          "s2_USB_cable_entry_basis": block(0,-18,74.8,20,16,18)}

# Inner chassis uses two long rails and end bridges, without the outline of the old black frame.
# There is no duplicate fixed ear bracket on top of the G02 slots.
frame = block(0,4,37.7,102,73,3.6).cut(block(0,3,36,77,61,8))
for y in (-8,16):
    frame = frame.fuse(block(0,y,35.2,84,6,4.8))
for x in (-43,43):
    for y in (-19.35,18.75):
        extension = block(x/abs(x)*51.5,y,41,17,21,14.3)
        # Keep a vertical 12.67 × 23.12 mm mounted servo passage at the unchanged reference XY.
        seat = block(x/abs(x)*52.5,y,51.3,23.2,37,4).cut(
            block(x/abs(x)*57.4,y,50.5,12.67,23.12,6))
        extension = extension.cut(block(x/abs(x)*57.4,y,38,13.3,24,18))
        frame = frame.fuse(extension).fuse(seat)
speaker_core = block(0,-26,32,24,20,8)
frame = frame.cut(bat_keep).cut(bottom).cut(top).cut(speaker).cut(speaker_core).clean()
frame_solids = sorted(frame.Solids(), key=lambda shape: -shape.Volume())
assert sum(s.Volume() for s in frame_solids[1:]) < .01 * frame_solids[0].Volume()
frame = frame_solids[0]
tray = block(0,4,61.2,102,69,1.6).cut(bat_keep)
tray = tray.cut(block(-29,-15,61,23,22,5)).cut(block(33,-24,61,30,19,5)).clean()
battery_forks = [block(x,4,37.3,8,37,2.7) for x in (-20,20)]
for x in (-22,22):
    battery_forks.append(block(x,23.5,37.3,10,2,4.2))
battery_rest = cq.Compound.makeCompound(battery_forks)

# Both alternative small legs use this carrier; a separate orange shell isolates the cosmetic skin.
# Nominal pad and mounting face are shared, while actual horn spline and hole centres are kept open.
def xz_profile(points, y):
    return cq.Workplane("XZ", origin=(0,y,0)).polyline(points).close().val()


def xz_prism(points, front, back):
    return cq.Solid.extrudeLinear(xz_profile(points,front),[],cq.Vector(0,back-front,0))


carrier_outline = [(4,0),(14,0),(14,3),(10,9),(7,29),(8,44),(6,50),(-5,50),
                   (-8,46),(-6,39),(-3,24),(1,8),(4,4)]
carrier = xz_prism(carrier_outline,-3.2,3.2)
for x, z in ((3.5,34.5),(6.5,18)):
    carrier=carrier.cut(tube_y(x,z,-4,4,1.1))
# These are outer-shape attachment holes. Horn screws use a different, still unfrozen insert.
horn_base = tube_y(0,STANDING_KNEE_Z,-6.3,-3.2,7.3)
horn_mock = tube_y(0,STANDING_KNEE_Z,-8.3,-6.4,6.7)
claw_outline = [(3.5,0),(15.5,0),(23,1.2),(33,5),(42,12),(45,18),(44,22),
                (40,23.4),(36,21.9),(28,18.5),(21.5,18.2),(19.8,21.8),(22,26),
                (28,30.5),(35,34),(36.2,38),(33.7,41),(28.2,42.5),(21.2,42),
                (13.3,39.5),(6.2,35),(.5,31),(-5,24),(-7,17),(-5,10),(-.5,3)]
standard_outline = [(4,0),(14,0),(15,1.4),(15,6),(12,12),(10,24),(9,34),(7,39),
                    (0,40),(-5,36),(-6,28),(-4,20),(-2,12),(1,4)]


def rounded_outline(points, y):
    outline = xz_profile(points, y)
    face = cq.Face.makeFromWires(outline)
    flat = [vertex for vertex in face.Vertices() if vertex.Z > .05]
    # Rounding the polyline vertices keeps the two pincer tips and mouth fixed in the same piece.
    return face.fillet2D(1.65,flat).outerWire()


def outer_armor(points, half_depth):
    outline = rounded_outline(points, -half_depth)
    armor = cq.Solid.extrudeLinear(outline,[],cq.Vector(0,2*half_depth,0))
    side_edges = [edge for edge in armor.Edges() if abs(abs(edge.Center().y)-half_depth)<.0001]
    armor = armor.fillet(1.25,side_edges)
    return armor


def armor_shell(points, half_depth):
    armor = outer_armor(points, half_depth)
    outline = rounded_outline(points, -half_depth)
    inset_candidates = outline.offset2D(-1.4)
    inset = min(inset_candidates, key=lambda wire: cq.Face.makeFromWires(wire).Area())
    assert cq.Face.makeFromWires(inset).Area() < cq.Face.makeFromWires(outline).Area()
    # Open back for assembly. Clearance is cut from the skin, retaining a shallow front pocket.
    inside = cq.Solid.extrudeLinear(inset.translate((0,1.55,0)),[],cq.Vector(0,2*half_depth,0))
    shell = armor.cut(inside)
    clearance = carrier.fuse(horn_base).fuse(horn_mock)
    for delta in ((0,0,0),(.22,0,0),(-.22,0,0),(0,.22,0),(0,-.22,0)):
        shell = shell.cut(clearance.translate(delta))
    for x,z in ((3.5,34.5),(6.5,18)):
        shell = shell.cut(tube_y(x,z,-half_depth-1,half_depth+1,1.15))
    return shell.clean()


claw = armor_shell(claw_outline, 6.2)
standard = armor_shell(standard_outline, 6)
layout = {
    "FR": (81.44599,-52.53608,-45, "05_leg_reference_26"),
    "FL": (-81.32319,-52.65887,-135,"05_leg_reference_30"),
    "RR": (81.66792,51.72096,45,"05_leg_reference_12"),
    "RL": (-81.66792,51.72096,135,"05_leg_reference_8"),
}


def place(s, corner):
    x,y,angle,_ = layout[corner]
    return s.rotate((0,0,0),(0,0,1),angle).translate((x,y,0))


def knee_servo():
    # Rotate the 12.27 × 22.72 mm body around the stock Sesame horizontal axis.
    # The neutral shaft sign comes from the reference SG90; MG90S seating is still provisional.
    body = box((-6.135,-15,STANDING_KNEE_Z-22.72), (6.135,9.22,STANDING_KNEE_Z))
    head = tube_y(0,STANDING_KNEE_Z,-9,10.8,6.08)
    output_end = tube_y(0,STANDING_KNEE_Z,10,16.75,2.5)
    return body.fuse(head).fuse(output_end).clean()


def knee_is_positive(corner):
    return corner in ("FR","RL")


def place_shin(s, corner):
    # The outside of the reversible knee geometry switches with the mirrored reference shaft side.
    return place(s.translate((0,22,0)) if knee_is_positive(corner)
                 else s.mirror("XZ").translate((0,-22,0)),corner)


external = {"upper_orange": (top,ORANGE), "belly_black": (bottom,BLACK)}
chassis = {"internal_chassis": (frame,STRUCTURE), "removable_tray":(tray,STRUCTURE),
           "battery_support_forks":(battery_rest,STRUCTURE)}
hardware = {"OLED17009":(oled,(.055,.08,.085)), "S2_service":(s2,BOARD),"S3_service":(s3,BOARD),
            "speaker":(speaker,BLACK), "battery_67x37x22":(battery,POWER),
            "XF_C506_53":(fuse,(.77,.25,.28)),"JWMW21RA1A":(switch,BLACK),
            **{name:(shape,BOARD) for name,shape in regulators.items()}}
leg_groups = defaultdict(dict)
for corner, (_,_,_,thigh) in layout.items():
    hip_suffix = f"{57.4 if corner[1]=='R' else -57.4}_{-19.35 if corner[0]=='F' else 18.75}"
    leg_groups[corner] = {
        f"{corner}_hip_MG90S_envelope":(baseline[f"06_MG90S_hip_envelope_{hip_suffix}"],BLACK),
        f"{corner}_knee_MG90S_envelope":(place(knee_servo() if knee_is_positive(corner)
                                             else knee_servo().mirror("XZ"),corner),BLACK),
        f"{corner}_thigh_Sesame_reference":(baseline[thigh],STRUCTURE),
        f"{corner}_load_carrier":(place_shin(carrier,corner),BLACK),
        f"{corner}_horn_mount_concept":(place_shin(horn_base,corner),BLACK),
        f"{corner}_front_claw" if corner.startswith("F") else f"{corner}_standard_shin":
            (place_shin(claw if corner.startswith("F") else standard,corner),ORANGE),
    }
leg_parts = {k:v for group in leg_groups.values() for k,v in group.items()}
model = {**external,**chassis,**hardware,**leg_parts}
services = {name: (volume, SERVICE) for name, volume in wiring.items()}


def scan_pairs(first, second):
    result = []
    counted = set()
    for name, (piece, _) in first.items():
        for other, (solid, _) in second.items():
            pair = frozenset((name,other))
            if len(pair)<2 or pair in counted:
                continue
            counted.add(pair)
            volume = intersection(piece,solid)
            if volume > .005:
                result.append({"a":name,"b":other,"overlap_mm3":round(volume,4)})
    return sorted(result,key=lambda item:-item["overlap_mm3"])


stats = {name:inspect_shape(part,name) for name,(part,_) in model.items()}
main_structure = ("upper_orange","belly_black","internal_chassis","removable_tray")
print({name: (stats[name]["solid_count"], stats[name]["bounds_mm"],
              [[round(part.Volume(),2), [round(v,2) for v in bounds(part)]]
               for part in model[name][0].Solids()]) for name in main_structure}, flush=True)
assert all(stats[name]["solid_count"]==1 for name in main_structure)
max_z = max(data["bounds_mm"][5] for data in stats.values())
assert max_z <= MAX_Z
mass_stats = {}
for name, shell in [("claw",claw),("standard",standard)]:
    center = shell.Center()
    mass_stats[name] = {"shell_g_at_1p24gcm3":shell.Volume()*.00124,
                        "carrier_g_at_1p24gcm3":carrier.Volume()*.00124,
                        "horn_mount_proxy_g_at_1p24gcm3":horn_base.Volume()*.00124,
                        "modeled_plastic_subtotal_g":(shell.Volume()+carrier.Volume()+horn_base.Volume())*.00124,
                        "shell_center_local_xyz_mm": center.toTuple(),
                        "shell_center_to_reference_knee_axis_mm": (center.x**2+(center.z-STANDING_KNEE_Z)**2)**.5,
                        "nominal_contact_z_mm":round(bounds(shell)[2],6),
                        "shell_solid_count":len(shell.Solids())}
assert mass_stats["claw"]["shell_g_at_1p24gcm3"]<=10

report = {"source_SHA256": fingerprint(SOURCE),"maximum_Z_mm":max_z,"waist_Z_mm":WAIST,
          "lowest_belly_Z_mm":round(bounds(bottom)[2],4),"portals":list(outlet_tools),
          "same_coordinate_as_V3": True,"reference_candidate_standing_knee_Z_mm":STANDING_KNEE_Z,
          "structural_and_shell_stats":stats,"mass":mass_stats,
          "external_hardware_contacts":scan_pairs(external,hardware),
          "external_chassis_contacts":scan_pairs(external,chassis),
          "external_leg_contacts":scan_pairs(external,leg_parts),
          "chassis_hardware_contacts":scan_pairs(chassis,hardware),
          "hardware_overlap":scan_pairs(hardware,hardware),
          "service_overlaps_shell_chassis_and_hardware":scan_pairs(services,{**external,**chassis,**hardware}),
          "role": "Preproduction review only. Servo axes, actual mass, tool access and collision deficiencies are explicit."}
report_path=OUT/"数字检查.json"
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("Geometry and interference records written", flush=True)
report["exports"] = {
    "assembly":export_assembly(OUT/"方案A_上橙下黑四足_审核装配.step",model),
    "cross_section_source":export_assembly(OUT/"内框电源与维护_布局装配.step",{**external,**chassis,**hardware,**services}),
    "claw":export_assembly(OUT/"前钳_共接口小腿.step",{"claw_shell":(claw,ORANGE),"common_carrier":(carrier,BLACK),
                                                     "horn_mount_candidate":(horn_base,STRUCTURE)}),
    "standard":export_assembly(OUT/"标准_共接口小腿.step",{"standard_shell":(standard,ORANGE),"common_carrier":(carrier,BLACK),
                                                       "horn_mount_candidate":(horn_base,STRUCTURE)}),
}
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("Four STEP assemblies re-opened and checked", flush=True)
