"""Screen a split electronics tray and bound small Sesame reference hip motions."""
from itertools import product
import json
from math import hypot, radians, sin
from pathlib import Path

import cadquery as cq

from 网格核查 import aabb, box, digest


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "V3_屏窗装配复核/整机审核装配.step"
assembly = cq.Assembly.importStep(str(SOURCE))
parts = {child.name: child.shapes[0].located(child.loc) for child in assembly.children}
fixed = {name: shape for name, shape in parts.items()
         if name.startswith(("01_", "02_", "03_", "04_", "06_", "08_", "11_", "12_", "13_"))}
tray_name = next(name for name in parts if name.startswith("17_"))
tray = parts[tray_name]


def intersection_volume(first, second):
    low_a, high_a = aabb(first)
    low_b, high_b = aabb(second)
    if any(min(a, b) <= max(c, d) for a, b, c, d in zip(high_a, high_b, low_a, low_b)):
        return 0.0
    return abs(first.intersect(second).Volume())


trials, candidates = [], []
poses_under_old_tray = list(product((-7, 0, 7), (-5, 2, 9), (36, 39)))
center_lift_poses = [(0, 2, z) for z in (39.5, 40, 40.5, 41, 41.5, 42)]
for x, y, z in poses_under_old_tray + center_lift_poses:
    # Extra 0.8 mm around the body is a layout allowance for a thin interface, not wall thickness.
    keepout = box((x - 34.3, y - 19.3, z - .8), (x + 34.3, y + 19.3, z + 22.8))
    clashes = {name: round(volume, 6) for name, shape in fixed.items()
               if (volume := intersection_volume(keepout, shape)) > .0001}
    tray_clash = intersection_volume(keepout, tray)
    record = {"center_XY_body_bottom_Z_mm": [x, y, z],
              "other_static_clashes_mm3": clashes,
              "existing_tray_overlap_mm3": round(tray_clash, 6)}
    trials.append(record)
    if not clashes:
        candidates.append((record, keepout))

power_evidence = {"test_box_mm": [68.6, 38.6, 23.6], "test_count": len(trials),
                  "clear_except_tray_count": len(candidates), "poses": trials}
if candidates:
    choice, keepout = min(candidates, key=lambda candidate: (
        candidate[0]["existing_tray_overlap_mm3"], abs(candidate[0]["center_XY_body_bottom_Z_mm"][0])
    ))
    cut_tray = tray.cut(keepout)
    assert cut_tray.isValid() and intersection_volume(cut_tray, keepout) < .0001
    power_evidence["split_trial"] = {
        "pose": choice, "tray_pieces_after_cut": len(cut_tray.Solids()),
        "remaining_tray_volume_mm3": cut_tray.Volume(), "source_tray_volume_mm3": tray.Volume(),
        "boundary": "Only screened placement and slotting. No fasteners, electronics support, extraction or tail routing.",
    }
    trial_assembly = cq.Assembly(name="battery_clearance_and_tray_aperture_REVIEW")
    trial_assembly.add(keepout, name="allowance_box", color=cq.Color(.72, .50, .29))
    trial_assembly.add(cut_tray, name="existing_tray_minus_battery_reserve", color=cq.Color(.27, .42, .58))
    trial_path = HERE / "电池与托盘开口_仅布局候选.step"
    trial_assembly.export(str(trial_path))
    assert len(cq.Assembly.importStep(str(trial_path)).children)==2
    power_evidence["split_trial"]["file_sha256"] = digest(trial_path)

report = {"source_SHA256": digest(SOURCE), "power_screening": power_evidence}
output = HERE / "并行空间检查.json"
output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Power: {len(candidates)} of {len(trials)} placements clear other static geometry.", flush=True)

# An exact CAD distance can rule out collisions over a nearby continuous angle range.
# Between samples, all moving points stay within 2*r*sin(half_angle/2) of the nearer pose.
# Any part of an obstacle outside the padded clip is at least the padding distance
# from every sampled pose. Clipping can reduce calculation time without overstating clearance.
axes = {
    "FL": (-57.4, -24.497), "FR": (57.4, -24.497),
    "RL": (-57.4, 23.903), "RR": (57.4, 23.903),
}
obstacles = {name: shape for name, shape in fixed.items() if name.startswith(("01_", "02_", "03_", "04_"))}
angle_samples = (-5, -2.5, 0, 2.5, 5)
ranges = []
for name, moving in parts.items():
    if not name.startswith(("05_", "07_")):
        continue
    low, high = aabb(moving)
    group = ("F" if low[1] + high[1] < 0 else "R") + ("L" if low[0] + high[0] < 0 else "R")
    x, y = axes[group]
    radius = max(hypot(u - x, v - y) for u, v in product((low[0], high[0]), (low[1], high[1])))
    poses = [moving.rotate((x, y, 0), (x, y, 1), a) for a in angle_samples]
    bounds = [aabb(pose) for pose in poses]
    padding = 3
    clip = box(
        [min(pair[0][i] for pair in bounds) - padding for i in range(3)],
        [max(pair[1][i] for pair in bounds) + padding for i in range(3)],
    )
    for fixed_name, obstacle in obstacles.items():
        clipped = obstacle.intersect(clip)
        distances = [min(padding, pose.distance(clipped)) for pose in poses] if clipped.Solids() else [
            padding for _ in poses
        ]
        for index, (start, end) in enumerate(zip(angle_samples, angle_samples[1:])):
            drift = 2 * radius * sin(radians(end - start) / 4)
            minimum_end_distance = min(distances[index:index + 2])
            lower_bound = minimum_end_distance - drift
            ranges.append({"leg": group, "moving": name, "obstacle": fixed_name,
                           "angle_deg": [start, end], "endpoint_gap_lower_bound_mm": minimum_end_distance,
                           "maximum_motion_from_nearest_endpoint_mm": drift,
                           "guaranteed_gap_lower_bound_mm": lower_bound,
                           "clear_in_reference_CAD": lower_bound > .01})
    print(f"Reference leg checked: {name}", flush=True)

report["reference_intervals"] = {
    "angle_samples_deg": angle_samples, "ranges_checked": len(ranges),
    "certified_clear_in_reference_model": sum(entry["clear_in_reference_CAD"] for entry in ranges),
    "not_certified": sum(not entry["clear_in_reference_CAD"] for entry in ranges),
    "entries": ranges,
    "boundary": "SG90-based Sesame reference axes; only isolated hip motion vs four fixed solids. "
                "True MG90S/knee axes, actual leg pair coordination, loads and cables are not modeled.",
}
output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("Reference pose distance screen complete.", flush=True)
