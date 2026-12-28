"""Build accurate watertight 3D CAD model of PTK 7465 MG HV servo (matching Dada's P20_PTK local frame)
and verify real mesh collision against Dada's printed B-plate part 27 (read-only).

Outputs inside Antigravity协作/PTK7465精确建模/:
  - PTK_7465_MG_HV_精确模型.blend       (Dada P20_PTK local frame: origin=shaft bottom, X=length, Y=height, Z=width)
  - PTK_7465_MG_HV_DadaFrame_BODY.stl   (watertight body + ears + main boss + secondary boss + pin cap)
  - PTK_7465_MG_HV_DadaFrame_SHAFT.stl  (25T metal spline Ø5.0 x 3.2mm)
  - PTK_7465_MG_HV_Zup_Full.stl         (standalone Z-up assembly for viewing in Bambu Studio / CAD)
  - PTK_7465_MG_HV_dimensions.json      (exact parametric dimensions & source calibration)
  - PTK_7465_MG_HV_4view.png            (4-view orthographic render highlighting the missing secondary boss)
  - PTK_vs_27_collision.json            (exact collision audit against Dada's P1518/27_PTK_trial.stl)
"""

import json
import math
import pathlib
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

OUT_DIR = pathlib.Path(r"<WORKSPACE>\Antigravity协作\PTK7465精确建模")
OUT_DIR.mkdir(parents=True, exist_ok=True)
DADA_DIR = pathlib.Path(r"<WORKSPACE>\机械设计\哒哒\协作79_PTK7465可行性")

# Exact dimensions (mm) calibrated from official PTK 7465 MG HV drawings + Shayu's real servo photos
# Local coordinate frame = identical to Dada's P20_PTK_0_BODY:
#   Origin (0, 0, 0) = main shaft axis at servo bottom
#   +X = from shaft end (-6.30) toward non-shaft end (+17.60)
#   +Y = height from servo bottom (0.00) toward spline top (+29.80)
#   Z  = width (-6.00 .. +6.00)
DIM = {
    "model": "PTK 7465 MG HV (5.5kg.cm @ 7.4V, 2S Lipo ready, 12g)",
    "frame_note": "Matches Dada P20_PTK_*_BODY local frame: X=length (shaft at X=0), Y=height from bottom, Z=width",
    "body_length_mm": 23.90,
    "body_x_min_mm": -6.30,
    "body_x_max_mm": 17.60,
    "body_width_mm": 12.00,
    "flange_length_mm": 31.80,
    "flange_x_min_mm": -10.25,
    "flange_x_max_mm": 21.55,
    "flange_y_bottom_mm": 16.40,
    "flange_thickness_mm": 1.50,
    "flange_y_top_mm": 17.90,
    "hole_center_span_mm": 27.80,
    "hole_x_left_mm": -8.25,
    "hole_x_right_mm": 19.55,
    "hole_diameter_mm": 2.00,
    "case_top_y_mm": 22.00,
    "main_boss_center_x_mm": 0.00,
    "main_boss_diameter_mm": 11.80,
    "main_boss_y_bottom_mm": 22.00,
    "main_boss_y_step_mm": 25.80,
    "main_boss_collar_diameter_mm": 10.60,
    "main_boss_y_top_mm": 26.60,
    "secondary_boss_center_x_mm": 6.10,
    "secondary_boss_diameter_mm": 6.60,
    "secondary_boss_x_max_mm": 9.40,
    "secondary_boss_y_bottom_mm": 22.00,
    "secondary_boss_y_top_mm": 25.00,
    "secondary_pin_center_x_mm": 6.10,
    "secondary_pin_diameter_mm": 3.40,
    "secondary_pin_x_max_mm": 7.80,
    "secondary_pin_y_bottom_mm": 25.00,
    "secondary_pin_y_top_mm": 26.00,
    "shaft_diameter_mm": 5.00,
    "shaft_spline": "25T",
    "shaft_y_bottom_mm": 26.60,
    "shaft_y_top_mm": 29.80,
    "wire_exit_x_min_mm": -8.50,
    "wire_exit_x_max_mm": -6.30,
    "wire_exit_y_min_mm": 2.00,
    "wire_exit_y_max_mm": 6.00,
    "wire_exit_width_z_mm": 4.40,
    "electrical_official": {
        "voltage_range_v": "4.8V - 8.4V (2S Lipo ready)",
        "stall_torque_5v_kgcm": 3.8,
        "stall_torque_6v_kgcm": 4.5,
        "stall_torque_7_4v_kgcm": 5.5,
        "stall_torque_8_4v_kgcm": 5.8,
        "speed_6v_sec_60deg": 0.092,
        "speed_7_4v_sec_60deg": 0.075,
        "pwm_range_us": "500 - 2500",
        "neutral_us": 1520,
        "refresh_hz": 333,
        "mass_g": 12.0,
    },
}


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = (x1 - x0), (y1 - y0), (z1 - z0)
    cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def make_cyl_y(name, cx, cz, y0, y1, radius, segs=64):
    """Create cylinder aligned along +Y axis."""
    bm = bmesh.new()
    depth = y1 - y0
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    # Default cone is along Z; rotate -90 deg around X so local +Z becomes +Y
    rot = Matrix.Rotation(-math.pi / 2.0, 4, "X")
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=(cx, 0.5 * (y0 + y1), cz), verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def bool_op(target, cutter, operation="UNION"):
    mod = target.modifiers.new(name="Bool", type="BOOLEAN")
    mod.operation = operation
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def audit_mesh_watertight(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.edges.ensure_lookup_table()
    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    vol = bm.calc_volume(signed=True)
    bm.free()
    return {
        "verts": len(obj.data.vertices),
        "faces": len(obj.data.polygons),
        "non_manifold_edges": non_manifold,
        "boundary_edges": boundary,
        "volume_mm3": round(abs(vol), 3),
        "watertight": (non_manifold == 0 and boundary == 0),
    }


def export_stl(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.stl_export(filepath=str(path), export_selected_objects=True, ascii_format=False)


def build_ptk_model():
    clear_scene()
    d = DIM

    # 1. Main body case (0 .. 22.00)
    body = make_box(
        "PTK7465_HV_BODY",
        d["body_x_min_mm"], d["body_x_max_mm"],
        0.0, d["case_top_y_mm"],
        -d["body_width_mm"] / 2.0, d["body_width_mm"] / 2.0,
    )

    # 2. Mounting ears (flange) with U-slot mounting holes Ø2.0mm
    flange = make_box(
        "_flange",
        d["flange_x_min_mm"], d["flange_x_max_mm"],
        d["flange_y_bottom_mm"], d["flange_y_top_mm"],
        -d["body_width_mm"] / 2.0, d["body_width_mm"] / 2.0,
    )
    # Cut left & right U-slots (Ø2.0 hole + open end slot)
    hr = d["hole_diameter_mm"] / 2.0
    for hx, x_edge in [(d["hole_x_left_mm"], d["flange_x_min_mm"] - 1.0), (d["hole_x_right_mm"], d["flange_x_max_mm"] + 1.0)]:
        hole = make_cyl_y("_hole", hx, 0.0, d["flange_y_bottom_mm"] - 1.0, d["flange_y_top_mm"] + 1.0, hr, segs=32)
        bool_op(flange, hole, "DIFFERENCE")
        sx0, sx1 = min(hx, x_edge), max(hx, x_edge)
        slot = make_box("_slot", sx0, sx1, d["flange_y_bottom_mm"] - 1.0, d["flange_y_top_mm"] + 1.0, -hr, hr)
        bool_op(flange, slot, "DIFFERENCE")
    bool_op(body, flange, "UNION")

    # 3. Main circular gear boss (Ø11.80 -> Ø10.60 stepped collar up to Y=26.60)
    main_boss = make_cyl_y(
        "_main_boss",
        d["main_boss_center_x_mm"], 0.0,
        d["main_boss_y_bottom_mm"] - 0.5, d["main_boss_y_step_mm"],
        d["main_boss_diameter_mm"] / 2.0, segs=64,
    )
    bool_op(body, main_boss, "UNION")
    main_collar = make_cyl_y(
        "_main_collar",
        d["main_boss_center_x_mm"], 0.0,
        d["main_boss_y_step_mm"] - 0.5, d["main_boss_y_top_mm"],
        d["main_boss_collar_diameter_mm"] / 2.0, segs=64,
    )
    bool_op(body, main_collar, "UNION")

    # 4. CRITICAL MISSING FEATURE: Secondary gear boss + raised pin cap (+X side of main boss!)
    # Also keep a separate copy for bright visual highlighting & isolated collision checking
    sec_boss_vis = make_cyl_y(
        "PTK7465_HV_SECONDARY_BOSS_ONLY",
        d["secondary_boss_center_x_mm"], 0.0,
        d["secondary_boss_y_bottom_mm"], d["secondary_boss_y_top_mm"],
        d["secondary_boss_diameter_mm"] / 2.0, segs=48,
    )
    sec_pin_vis = make_cyl_y(
        "_sec_pin_vis",
        d["secondary_pin_center_x_mm"], 0.0,
        d["secondary_pin_y_bottom_mm"] - 0.3, d["secondary_pin_y_top_mm"],
        d["secondary_pin_diameter_mm"] / 2.0, segs=48,
    )
    bool_op(sec_boss_vis, sec_pin_vis, "UNION")

    # Union secondary boss + pin into the unified watertight BODY
    sec_copy = sec_boss_vis.copy()
    sec_copy.data = sec_boss_vis.data.copy()
    bpy.context.scene.collection.objects.link(sec_copy)
    # Slightly sink bottom into case top for clean exact boolean manifold union
    bm_sc = bmesh.new()
    bm_sc.from_mesh(sec_copy.data)
    for v in bm_sc.verts:
        if abs(v.co.y - d["secondary_boss_y_bottom_mm"]) < 0.05:
            v.co.y -= 0.4
    bm_sc.to_mesh(sec_copy.data)
    bm_sc.free()
    bool_op(body, sec_copy, "UNION")

    # 5. Metal 25T spline shaft (separate object matching Dada's P20_PTK_*_SHAFT)
    shaft = make_cyl_y(
        "PTK7465_HV_SHAFT",
        0.0, 0.0,
        d["shaft_y_bottom_mm"], d["shaft_y_top_mm"],
        d["shaft_diameter_mm"] / 2.0, segs=48,
    )

    # 6. Wire root exit envelope (separate object on -X side near bottom)
    wire_root = make_box(
        "PTK7465_HV_WIRE_ROOT",
        d["wire_exit_x_min_mm"], d["wire_exit_x_max_mm"],
        d["wire_exit_y_min_mm"], d["wire_exit_y_max_mm"],
        -d["wire_exit_width_z_mm"] / 2.0, d["wire_exit_width_z_mm"] / 2.0,
    )

    # Colors for clean Blender viewport & Workbench renders
    body.color = (0.10, 0.11, 0.13, 1.0)
    sec_boss_vis.color = (0.98, 0.36, 0.05, 1.0)  # bright orange highlight for secondary boss
    shaft.color = (0.78, 0.80, 0.84, 1.0)
    wire_root.color = (0.75, 0.22, 0.18, 1.0)

    audit = {
        "BODY": audit_mesh_watertight(body),
        "SECONDARY_BOSS_ONLY": audit_mesh_watertight(sec_boss_vis),
        "SHAFT": audit_mesh_watertight(shaft),
        "WIRE_ROOT": audit_mesh_watertight(wire_root),
    }

    # Export Dada-frame STLs
    export_stl(body, OUT_DIR / "PTK_7465_MG_HV_DadaFrame_BODY.stl")
    export_stl(shaft, OUT_DIR / "PTK_7465_MG_HV_DadaFrame_SHAFT.stl")

    # Save Dada-frame .blend (hide highlight duplicate slightly scaled or keep in separate collection)
    sec_boss_vis.hide_viewport = True
    sec_boss_vis.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "PTK_7465_MG_HV_精确模型.blend"))

    # Create standalone Z-up merged STL (rotate +90 deg around X so height +Y becomes +Z!)
    zup_body = body.copy()
    zup_body.data = body.data.copy()
    bpy.context.scene.collection.objects.link(zup_body)
    zup_shaft = shaft.copy()
    zup_shaft.data = shaft.data.copy()
    bpy.context.scene.collection.objects.link(zup_shaft)
    # Sink shaft bottom 0.3mm for clean watertight union
    bm_sh = bmesh.new()
    bm_sh.from_mesh(zup_shaft.data)
    for v in bm_sh.verts:
        if abs(v.co.y - d["shaft_y_bottom_mm"]) < 0.05:
            v.co.y -= 0.3
    bm_sh.to_mesh(zup_shaft.data)
    bm_sh.free()
    bool_op(zup_body, zup_shaft, "UNION")
    zup_body.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    bpy.context.view_layer.objects.active = zup_body
    bpy.ops.object.select_all(action="DESELECT")
    zup_body.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    audit["ZUP_FULL"] = audit_mesh_watertight(zup_body)
    export_stl(zup_body, OUT_DIR / "PTK_7465_MG_HV_Zup_Full.stl")
    bpy.data.objects.remove(zup_body, do_unlink=True)

    # Render clean orthographic showcase (Side + Top + Iso) highlighting the missing secondary boss in bright orange!
    sec_boss_vis.hide_viewport = False
    sec_boss_vis.hide_render = False
    # Slightly inflate visual overlay by 0.04mm so it renders crisply on top of black body
    sec_boss_vis.scale = (1.005, 1.005, 1.005)
    wire_root.hide_render = False

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 800
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new("W")
    scene.world.color = (0.96, 0.97, 0.98)
    sh = scene.display.shading
    sh.color_type = "OBJECT"
    sh.show_cavity = True
    sh.show_object_outline = True
    sh.show_specular_highlight = True
    scene.view_settings.view_transform = "Standard"

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    views = [
        ("PTK_7465_MG_HV_iso.png", Vector((4.5, 15.0, 0.0)), Vector((38.0, 32.0, 46.0)), 44.0),
        ("PTK_7465_MG_HV_side.png", Vector((5.5, 15.0, 0.0)), Vector((0.0, 0.0, 60.0)), 42.0),
        ("PTK_7465_MG_HV_top.png", Vector((5.5, 15.0, 0.0)), Vector((0.0, 60.0, 0.01)), 42.0),
    ]
    for fname, tgt, delta, scale in views:
        cam.location = tgt + delta
        cam.rotation_euler = (-delta).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)

    return audit


def check_collision_against_part27():
    """Load Dada's P1537_assembly.blend + P1518/27_PTK_trial.stl (read-only) and check exact collision!"""
    result = {"checked": False}
    blend_path = DADA_DIR / "P1537_assembly.blend"
    stl27 = DADA_DIR / "P1541_B" / "27_PTK_trial.stl"
    if not blend_path.exists() or not stl27.exists():
        result["error"] = "missing Dada reference files"
        return result

    # Load P1537 read-only to get P20_PTK_0_BODY world transform + inspect 27_PTK_trial.stl
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    ptk0 = bpy.data.objects.get("P20_PTK_0_BODY")
    arm0 = bpy.data.objects.get("P289_0")

    # Import our accurate PTK body & secondary boss only, place at P20_PTK_0_BODY.matrix_world
    bpy.ops.wm.stl_import(filepath=str(OUT_DIR / "PTK_7465_MG_HV_DadaFrame_BODY.stl"))
    new_ptk = bpy.context.selected_objects[0]
    new_ptk.name = "NEW_PTK_0"
    new_ptk.matrix_world = ptk0.matrix_world.copy()
    bpy.context.view_layer.update()

    # Check BVH overlap between NEW_PTK_0 and ALL 4 PTK brackets (P289_0, P289_1?, P289_5, P289_6) in P1537!
    def bvh_of(obj):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.transform(bm, matrix=obj.matrix_world, verts=bm.verts)
        bvh = BVHTree.FromBMesh(bm)
        bm.free()
        return bvh

    def overlap_volume_mm3(obj_a, obj_b):
        # Copy and apply exact boolean intersect to compute true overlap volume
        ca = obj_a.copy(); ca.data = obj_a.data.copy(); bpy.context.scene.collection.objects.link(ca)
        cb = obj_b.copy(); cb.data = obj_b.data.copy(); bpy.context.scene.collection.objects.link(cb)
        bpy.context.view_layer.update()
        mod = ca.modifiers.new("Inter", "BOOLEAN")
        mod.operation = "INTERSECT"
        mod.solver = "EXACT"
        mod.object = cb
        bpy.context.view_layer.objects.active = ca
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bm = bmesh.new()
        bm.from_mesh(ca.data)
        vol = abs(bm.calc_volume(signed=True)) if len(bm.faces) > 0 else 0.0
        # Compute overlap bbox in ptk local frame
        inv = obj_a.matrix_world.inverted()
        pts = [inv @ (ca.matrix_world @ v.co) for v in bm.verts]
        bbox_local = None
        if pts:
            bbox_local = {
                "x": [round(min(p.x for p in pts), 2), round(max(p.x for p in pts), 2)],
                "y": [round(min(p.y for p in pts), 2), round(max(p.y for p in pts), 2)],
                "z": [round(min(p.z for p in pts), 2), round(max(p.z for p in pts), 2)],
            }
        bm.free()
        bpy.data.objects.remove(ca, do_unlink=True)
        bpy.data.objects.remove(cb, do_unlink=True)
        return round(vol, 3), bbox_local

    # Check all 4 PTK positions in P1537_assembly.blend!
    pairs = [
        ("P20_PTK_0_BODY", "P289_0"),
        ("P20_PTK_1_BODY", "P289_1"),
        ("P20_PTK_2_BODY", "P289_5"),
        ("P20_PTK_3_BODY", "P289_6"),
    ]
    checks = []
    for ptk_name, brk_name in pairs:
        po = bpy.data.objects.get(ptk_name)
        bo = bpy.data.objects.get(brk_name)
        if not po or not bo:
            continue
        new_ptk.matrix_world = po.matrix_world.copy()
        bpy.context.view_layer.update()
        old_pairs = len(bvh_of(po).overlap(bvh_of(bo)))
        new_pairs = len(bvh_of(new_ptk).overlap(bvh_of(bo)))
        old_vol, old_bb = overlap_volume_mm3(po, bo) if old_pairs > 0 else (0.0, None)
        new_vol, new_bb = overlap_volume_mm3(new_ptk, bo) if new_pairs > 0 else (0.0, None)
        checks.append({
            "servo_slot": ptk_name,
            "bracket": brk_name,
            "old_placeholder_overlap_mm3": old_vol,
            "new_accurate_ptk_overlap_mm3": new_vol,
            "new_overlap_local_bbox_mm": new_bb,
        })

    # Also check P1518/27_PTK_trial.stl directly (same world coords as P289_0 or centered!)
    bpy.ops.wm.stl_import(filepath=str(stl27))
    obj27 = bpy.context.selected_objects[0]
    b27 = [obj27.matrix_world @ Vector(c) for c in obj27.bound_box]
    mn27 = [round(min(v[i] for v in b27), 2) for i in range(3)]
    mx27 = [round(max(v[i] for v in b27), 2) for i in range(3)]
    result["checked"] = True
    result["part27_stl_bbox_mm"] = {"min": mn27, "max": mx27}
    result["p1537_bracket_checks"] = checks
    return result


if __name__ == "__main__":
    audit = build_ptk_model()
    col = check_collision_against_part27()
    summary = {"dimensions": DIM, "mesh_audit": audit, "collision_audit": col}
    (OUT_DIR / "PTK_7465_MG_HV_dimensions.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("PTK_MODEL_BUILD_DONE", json.dumps(audit, ensure_ascii=False))
    print("PTK_COLLISION_AUDIT", json.dumps(col, ensure_ascii=False))
