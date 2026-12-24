"""Refine only the four inconclusive reference-body gaps from the first screen."""
import json
from math import radians, sin
from pathlib import Path

import cadquery as cq

from 网格核查 import aabb, box, digest


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "V3_屏窗装配复核/整机审核装配.step"
first_pass = json.loads((HERE / "并行空间检查.json").read_text(encoding="utf-8"))
assert first_pass["source_SHA256"] == digest(SOURCE)
assembly = cq.Assembly.importStep(str(SOURCE))
parts = {child.name: child.shapes[0].located(child.loc) for child in assembly.children}
axes = {"FL": (-57.4, -24.497), "FR": (57.4, -24.497),
        "RL": (-57.4, 23.903), "RR": (57.4, 23.903)}
inconclusive = [entry for entry in first_pass["reference_intervals"]["entries"]
                if not entry["clear_in_reference_CAD"]]
refinements = []
for row in inconclusive:
    begin, end = row["angle_deg"]
    midpoint = (begin + end) / 2
    x, y = axes[row["leg"]]
    moving = parts[row["moving"]].rotate((x, y, 0), (x, y, 1), midpoint)
    low, high = aabb(moving)
    margin = 3
    clipped = parts[row["obstacle"]].intersect(
        box([value - margin for value in low], [value + margin for value in high]))
    midpoint_gap = min(margin, moving.distance(clipped)) if clipped.Solids() else margin
    # Every pose in either half is at most r*sin(delta/4)*2 from a sample.
    # The previous drift divided by 2 is slightly too small because sin is concave.
    old_angle = radians(end - begin) / 4
    new_drift = row["maximum_motion_from_nearest_endpoint_mm"] * sin(old_angle / 2) / sin(old_angle)
    minimum_gap = min(row["endpoint_gap_lower_bound_mm"], midpoint_gap) - new_drift
    refinements.append({"leg": row["leg"], "moving": row["moving"], "obstacle": row["obstacle"],
                        "angle_deg": [begin, end], "midpoint_deg": midpoint,
                        "midpoint_gap_lower_bound_mm": midpoint_gap,
                        "continuous_gap_lower_bound_mm": minimum_gap,
                        "clear_in_reference_CAD": minimum_gap > .01})

result = {"source_SHA256": first_pass["source_SHA256"], "refinements": refinements,
          "scope": "Original isolated hip range only. A reference-model result is not a validated MG90S command range."}
(HERE / "Sesame参考腿近间隙复查.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(refinements, indent=2))
