"""Identify each reference knee shaft line from concentric SG90 CAD cylinders."""
import json
from collections import defaultdict
from pathlib import Path

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

from 网格核查 import digest


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "V3_屏窗装配复核/整机审核装配.step"
assembly = cq.Assembly.importStep(str(SOURCE))
result = {}
target_radii = {0.8, 2.5, 6.1}
for node in assembly.children:
    if not node.name.startswith("07_knee_SG90_REFERENCE"):
        continue
    part = node.shapes[0].located(node.loc)
    center = part.BoundingBox().center
    quadrant = ("F" if center.y < 0 else "R") + ("L" if center.x < 0 else "R")
    groups = defaultdict(dict)
    for face in part.Faces():
        if face.geomType() != "CYLINDER":
            continue
        cylinder = BRepAdaptor_Surface(face.wrapped).Cylinder()
        radius = round(cylinder.Radius(), 3)
        if radius not in target_radii:
            continue
        d = cylinder.Axis().Direction()
        direction = [d.X(), d.Y(), d.Z()]
        if direction[1] < 0:
            direction = [-value for value in direction]
        origin = cylinder.Location()
        point = [origin.X(), origin.Y(), origin.Z()]
        axial_coordinate = sum(p * d for p, d in zip(point, direction))
        anchor = tuple(round(p - axial_coordinate * d, 4) for p, d in zip(point, direction))
        groups[anchor, tuple(round(value, 8) for value in direction)][radius] = point
    shaft_groups = [(direction, evidence) for (_, direction), evidence in groups.items()
                    if set(evidence) == target_radii]
    assert len(shaft_groups) == 1
    direction, evidence = shaft_groups[0]
    result[quadrant] = {
        "source_part": node.name,
        "shaft_line_point_XYZ_mm": [round(value, 5) for value in evidence[2.5]],
        "shaft_line_direction": direction,
        "concentric_cylinder_radii_mm": sorted(evidence),
    }
assert set(result) == {"FL", "FR", "RL", "RR"}
report = {"source_SHA256": digest(SOURCE), "reference_knee_axes": result,
          "scope": "SG90 CAD axis lines only. Direction sign gives a consistent coordinate representation. "
                   "MG90S shaft origin, horn indexing, positive PWM direction and actual knee range need separate evidence."}
(HERE / "Sesame参考膝轴核对.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
