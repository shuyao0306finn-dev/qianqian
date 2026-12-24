"""Read only the finished candidate STEP and document maintenance/interchange interfaces."""
from hashlib import sha256
import json
from pathlib import Path

import cadquery as cq


HERE = Path(__file__).resolve().parent


def opened(name):
    path = HERE/name
    return {node.name:node.shapes[0].located(node.loc)
            for node in cq.Assembly.importStep(str(path)).children}


def box(lo,hi):
    return cq.Workplane("XY").box(*(b-a for a,b in zip(lo,hi)),
                                 centered=(False,False,False)).translate(lo).val()


def intersect(first,second):
    a,b=first.BoundingBox(),second.BoundingBox()
    if any(min(getattr(a,axis+"max"),getattr(b,axis+"max")) <=
           max(getattr(a,axis+"min"),getattr(b,axis+"min"))+1e-6 for axis in "xyz"):
        return 0.
    return abs(first.intersect(second).Volume())


def scan(moving, fixed):
    return {n:round(v,6) for n,p in fixed.items() if (v:=intersect(moving,p))>.003}


assembly=opened("方案A_上橙下黑四足_审核装配.step")
references=opened("内框电源与维护_布局装配.step")
extraction=assembly["battery_67x37x22"]
# For pure translation of a rectangular prism, the union over the full travel is another exact prism.
b=extraction.BoundingBox()
lift_distance=31
path=box((b.xmin,b.ymin,b.zmin),(b.xmax,b.ymax,b.zmax+lift_distance))
fixed_names=("belly_black","internal_chassis","battery_support_forks","XF_C506_53","speaker")
fixed={n:assembly[n] for n in fixed_names}
fixed.update({n:p for n,p in assembly.items() if "_hip_" in n})
removals={n:assembly[n] for n in ("upper_orange","removable_tray","S2_service","S3_service",
                                  "regulator_L_38x30x17","regulator_R_38x30x17")}
service_path={"travel_mm":lift_distance,"swept_battery_body_XYZ_mm":[
    [b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax+lift_distance]],
    "fixed_solid_intrusions_mm3":scan(path,fixed),
    "must_remove_or_unplug_mm3":scan(path,removals),
    "wire_box_removed_or_moved_mm3":scan(path,{n:p for n,p in references.items()
                                              if n in ("battery_tail_T_and_DC","switch_wires")})}
service_path["speaker_to_bottom_vent_service_occupancy_mm3"]=scan(
    references["below_speaker_air_route"],{n:assembly[n] for n in ("belly_black","internal_chassis")})
service_path["battery_support_fork_embed_by_component_mm3"]=[
    round(intersect(piece,assembly["internal_chassis"]),6) for piece in assembly["battery_support_forks"].Solids()]
grille = []
for x in (-6,0,6):
    for y in (-31,-26,-21):
        bore = cq.Solid.makeCylinder(.8,9,cq.Vector(x,y,30.5))
        blocked = scan(bore,{n:assembly[n] for n in ("belly_black","internal_chassis")})
        grille.append({"xy_mm":[x,y],"minimum_test_bore_D_mm":1.6,"blocking_volume_mm3":blocked})
service_path["grille_bore_readback"]=grille
tray=assembly["removable_tray"]
service_path["board_support_footprint_estimate_mm2"]={}
for name in ("S2_service","S3_service","regulator_L_38x30x17","regulator_R_38x30x17"):
    bounds=assembly[name].BoundingBox()
    near_top=box((bounds.xmin,bounds.ymin,62.7),(bounds.xmax,bounds.ymax,62.8))
    service_path["board_support_footprint_estimate_mm2"][name]={
        "support_polygon_area_mm2":intersect(tray,near_top)/.1,
        "service_box_footprint_mm2":bounds.xlen*bounds.ylen}

claw=opened("前钳_共接口小腿.step")
standard=opened("标准_共接口小腿.step")
shared={}
for name in ("common_carrier","horn_mount_candidate"):
    first,second=claw[name],standard[name]
    same=abs(first.Volume()+second.Volume()-2*first.intersect(second).Volume())
    assert same<.0005
    shared[name]={"volume_delta_symmetric_mm3":same,"volume_mm3":first.Volume()}
for name,part in zip(("claw","standard"),(claw,standard)):
    skin=part[name+"_shell"]
    assert skin.isValid() and len(skin.Solids())==1
    bottom_faces=[f for f in skin.Faces() if f.geomType()=="PLANE" and f.BoundingBox().zlen<.00005
                  and abs(f.Center().z)<1e-5]
    carrierground=[f for f in part["common_carrier"].Faces() if f.geomType()=="PLANE" and
                   f.BoundingBox().zlen<.00005 and abs(f.Center().z)<1e-5]
    shared[name]={"external_armor_ground_area_mm2":sum(f.Area() for f in bottom_faces),
                  "central_load_pad_ground_area_mm2":sum(f.Area() for f in carrierground),
                  "skin_vs_carrier_overlap_mm3":intersect(skin,part["common_carrier"]),
                  "skin_vs_mount_overlap_mm3":intersect(skin,part["horn_mount_candidate"])}

report={"source_SHA256":sha256((HERE/"方案A_上橙下黑四足_审核装配.step").read_bytes()).hexdigest(),
        "battery_and_service":service_path,"interchange":shared,
        "scope":"CAD body clearance after power-off and disconnect. Actual connector/wire, printed grip, screws, "
                "loaded friction, and horn fit require physical specimens."}
(HERE/"维护与换装检查.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
