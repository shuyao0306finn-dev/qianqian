"""Parametric trial mount for one servo. The horn and servo contact faces are proxies."""
import hashlib
import json
from pathlib import Path

import cadquery as cq


OUT = Path(__file__).resolve().parent
EAR_BOTTOM = 19.93 - 2.63
EAR_TOP = 19.93
EAR_EXTENT = 32.39 / 2
SLOT_LENGTH = 23.12
SLOT_WIDTH = 12.67
RETAINER_GAP = 0.15
FRAME_BOTTOM = EAR_BOTTOM - 4


def box(lo, hi):
    return cq.Workplane("XY").box(
        *(b - a for a, b in zip(lo, hi)), centered=(False, False, False)
    ).translate(lo).val()


def cylinder(radius, height, x, y, z):
    return cq.Solid.makeCylinder(radius, height, cq.Vector(x, y, z))


def overlap(first, second):
    return abs(first.intersect(second).Volume())


def axis_bounds(shape, axis):
    bounds = shape.BoundingBox()
    return [round(getattr(bounds, axis + suffix), 5) for suffix in ("min", "max")]


slot = box((-SLOT_LENGTH / 2, -SLOT_WIDTH / 2, FRAME_BOTTOM - 1),
           (SLOT_LENGTH / 2, SLOT_WIDTH / 2, EAR_BOTTOM + 1))
seat = box((-24, -11, FRAME_BOTTOM), (24, 11, EAR_BOTTOM)).cut(slot)
body_reference = box((-11.36, -6.135, 0), (11.36, 6.135, EAR_TOP))
caps, ears, fastener_sites, checks = [], [], [], []
for sign in (-1, 1):
    ledge = sorted((sign * 12.8, sign * 24))
    foot = sorted((sign * 17.8, sign * 24))
    ear = sorted((sign * 11.36, sign * EAR_EXTENT))
    ears.append(box((ear[0], -6.135, EAR_BOTTOM), (ear[1], 6.135, EAR_TOP)))
    cap_top = EAR_TOP + RETAINER_GAP + 3
    cap = box((ledge[0], -10, EAR_TOP + RETAINER_GAP), (ledge[1], 10, cap_top))
    cap = cap.fuse(box((foot[0], -10, EAR_BOTTOM), (foot[1], 10, cap_top))).clean()
    for y in (-6, 6):
        x = sign * 20.5
        screw = cylinder(1.65, cap_top - FRAME_BOTTOM + 2, x, y, FRAME_BOTTOM - 1)
        cap = cap.cut(screw)
        seat = seat.cut(screw)
        fastener_sites.append([x, y])
        driver = cylinder(4, 12, x, y, cap_top)
        wrench_below = cylinder(3.5, 5, x, y, FRAME_BOTTOM - 5)
        checks.append({"hardware_xy_mm": [x, y],
                       "driver_above_vs_body_overlap_mm3": overlap(driver, body_reference),
                       "nut_tool_below_vs_body_overlap_mm3": overlap(wrench_below, body_reference)})
    caps.append(cap)

for part in (seat, *caps):
    assert part.isValid() and len(part.Solids()) == 1
assert overlap(seat, body_reference) < 1e-6
assert all(overlap(cap, body_reference) < 1e-6 for cap in caps)
assert all(overlap(cap, ear) < 1e-6 for cap, ear in zip(caps, ears))
assert all(overlap(seat, ear) < 1e-6 for ear in ears)
assert all(check["driver_above_vs_body_overlap_mm3"] == 0
           and check["nut_tool_below_vs_body_overlap_mm3"] == 0 for check in checks)

# Downward harness passage stays in the open volume below the seat.
cable_reserve = box((10, -3, 0), (24, 3, 12))
assert overlap(cable_reserve, seat) == 0
assert all(overlap(cable_reserve, cap) == 0 for cap in caps)

# Sesame reference only. Leave the shaft and stock horn fully above the retaining parts.
# Full horn length is a conservative upper bound on any end radius about its own axis.
sesame_axis = (5.15, 0)
horn_keepout = cylinder(21.53, 5.15, *sesame_axis, 31.75)
assert overlap(horn_keepout, seat) == 0
assert all(overlap(horn_keepout, cap) == 0 for cap in caps)

assembly = cq.Assembly(name="one_MG90S_review")
for name, part, color in (
    ("G02_seat", seat, (0.16, 0.40, 0.64, 1)),
    ("negative_X_removable_keeper", caps[0], (0.18, 0.53, 0.72, 1)),
    ("positive_X_removable_keeper", caps[1], (0.18, 0.53, 0.72, 1)),
    ("servo_body_reference", body_reference, (0.23, 0.23, 0.25, 1)),
    ("ear_extent_negative_proxy", ears[0], (0.34, 0.34, 0.38, 1)),
    ("ear_extent_positive_proxy", ears[1], (0.34, 0.34, 0.38, 1)),
    ("under_seat_cable_reserve", cable_reserve, (0.84, 0.72, 0.29, 0.35)),
    ("upper_stock_horn_reserve_at_Sesame_reference_axis", horn_keepout, (0.56, 0.38, 0.63, 0.25)),
):
    assembly.add(part, name=name, color=cq.Color(*color))
target = OUT / "单MG90S_G02耳座与舵盘避让_布局候选.step"
assembly.export(str(target))
reopened = cq.Assembly.importStep(str(target))
assert len(reopened.children) == 8 and all(
    child.shapes[0].isValid() for child in reopened.children
)

result = {
    "units": "mm",
    "frame_axes": {"X": axis_bounds(seat, "x"), "Y": axis_bounds(seat, "y"),
                   "Z": axis_bounds(seat, "z")},
    "G02_slot_XY_mm": [SLOT_LENGTH, SLOT_WIDTH],
    "body_datum_Z_mm": 0,
    "ear_bottom_derived_from_19p93_minus_2p63_mm": round(EAR_BOTTOM, 2),
    "keeper_axial_free_play_nominal_mm": RETAINER_GAP,
    "keeper_hole_diameter_mm": 3.3,
    "keeper_hole_xy_mm": fastener_sites,
    "hardware_clearance_samples": checks,
    "cable_reserve_XYZ_mm": [[10, -3, 0], [24, 3, 12]],
    "horn_reserve_reference_axis_only_XY_mm": list(sesame_axis),
    "horn_reserve_nominal_z_mm": [31.75, 36.9],
    "unverified": ["true shaft offset and horn seating height", "actual ear shoulder and open-slot dimensions",
                   "connector feed and bend", "real fastener engagement, preload and fatigue",
                   "enclosure/tool access", "motion and physical assembly"],
    "file": target.name,
    "SHA256": hashlib.sha256(target.read_bytes()).hexdigest(),
    "review_only": True,
}
(OUT / "单MG90S_布局核查.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print("Verified assembly read-back, G02 opening, detachable keepers, and nominal reserve blocks.")
