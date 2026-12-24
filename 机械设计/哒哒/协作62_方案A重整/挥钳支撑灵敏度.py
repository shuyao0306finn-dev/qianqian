"""Project the reference pose's moving mass onto the other three pad centres."""
import json
from itertools import product
from math import cos, hypot, radians, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
source = json.loads((HERE/"站姿扫掠与三足支撑.json").read_text(encoding="utf-8"))
mass_data = source["support"]
points = [(entry["name"],entry["grams"],np.array(entry["center_mm"]))
          for entry in mass_data["mass_terms"]]
mass = mass_data["modeled_total_g"]
centroid = np.array(mass_data["illustrative_center_of_mass_mm"])
axes = {
    "FR": ((57.4,-24.497,0),(81.44599,-52.53608,47.15),-45),
    "FL": ((-57.4,-24.497,0),(-81.32319,-52.65887,47.15),-135),
}


def rotate(point, origin, unit, angle):
    p = point - origin
    a = radians(angle)
    return origin + p*cos(a) + np.cross(unit,p)*sin(a) + unit*np.dot(unit,p)*(1-cos(a))


def margin(p, polygon):
    area = sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(polygon,polygon[1:]+polygon[:1]))
    sign = 1 if area>0 else -1
    return min(sign*((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])) /
               hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(polygon,polygon[1:]+polygon[:1]))


result=[]
for trial in source["paths"]:
    limb = trial["leg"]
    hip, knee, yaw = axes[limb]
    hip, knee = np.array(hip), np.array(knee)
    knee_axis = np.array([-sin(radians(yaw)),cos(radians(yaw)),0])
    hip_axis = np.array([0,0,1])
    triangle = mass_data["three_foot_support"][limb]["triangle_XY_mm"]
    moving = [(name,g,p) for name,g,p in points if name.startswith(limb)
              and "hip_MG90S" not in name]
    samples = []
    for step in range(trial["segments"]+1):
        h,k = (a*step/trial["segments"] for a in trial["modeled_goal_hip_knee_deg"])
        change = np.zeros(3)
        for name, grams, start in moving:
            lower = any(label in name for label in ("carrier","horn_mount","front_claw"))
            knee_pose = rotate(start,knee,knee_axis,k) if lower else start
            end = rotate(knee_pose,hip,hip_axis,h)
            change += grams*(end-start)
        center = centroid + change/mass
        # An illustrative unknown 20 g add-on within the shell footprint. The exercise is
        # sensitivity, not a tolerance bound on components that have not been weighed.
        perturbed = [(mass*center[:2]+20*np.array(xy))/(mass+20)
                     for xy in product((-72,72),(-42,60))]
        samples.append({"fractions":step/trial["segments"],"com_mm":center.tolist(),
                        "nominal_margin_mm":margin(center,triangle),
                        "margin_worst_of_20g_scenarios_mm":min(margin(p,triangle) for p in perturbed)})
    result.append({"leg":limb,"pose_hip_knee_deg":trial["modeled_goal_hip_knee_deg"],
                   "minimum_nominal_sampled_margin_mm":min(s["nominal_margin_mm"] for s in samples),
                   "minimum_perturbed_sampled_margin_mm":min(s["margin_worst_of_20g_scenarios_mm"] for s in samples),
                   "samples":samples})
report={"source_SHA256":source["source_SHA256"],"cases":result,
        "scope":"Sampled quasi-static sensitivity with nominal hard-floor pad centres. "
                "No proof of actual CG, friction, stability, or actuator sufficiency."}
(HERE/"挥钳三足重心灵敏度.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print([(r["leg"],r["pose_hip_knee_deg"],round(r["minimum_nominal_sampled_margin_mm"],3),
        round(r["minimum_perturbed_sampled_margin_mm"],3)) for r in result],flush=True)
