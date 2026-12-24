import bpy
import bmesh
import json
import os
from mathutils import Vector

# ==============================================================================
# 小螃蟹 3D 演示台一键热换模导出脚本（Blender 4.2）
# 用法：未来哒哒完成终版 .blend 后，把 BLEND_IN 改为新版 .blend 运行本脚本，
# 即可自动生成新版 .glb + 轻量 webmesh.json，拖进网页演示台一键换模、零代码返工！
# ==============================================================================

BLEND_IN = r"<WORKSPACE>\Antigravity协作\外观方案\Blender外观\小螃蟹_Sesame真实结构可打印母版_v5.3.blend"
DEMO_DIR = r"<WORKSPACE>\Antigravity协作\交互编排与演示"
MOD_DIR  = os.path.join(DEMO_DIR, "models")
os.makedirs(MOD_DIR, exist_ok=True)


def decimate_and_extract(obj, target_ratio, group_tag, color_hex):
    dup = obj.copy()
    dup.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(dup)

    if target_ratio < 0.99 and len(dup.data.polygons) > 350:
        mod = dup.modifiers.new("Dec", 'DECIMATE')
        mod.ratio = target_ratio
        bpy.ops.object.select_all(action='DESELECT')
        dup.select_set(True)
        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.modifier_apply(modifier="Dec")

    bm = bmesh.new()
    bm.from_mesh(dup.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    mw = dup.matrix_world
    verts = []
    for v in bm.verts:
        p = mw @ v.co
        verts.append([round(p.x, 1), round(p.y, 1), round(p.z, 1)])

    tris = []
    for f in bm.faces:
        if len(f.verts) == 3:
            tris.append([f.verts[0].index, f.verts[1].index, f.verts[2].index])

    bm.free()
    bpy.data.objects.remove(dup, do_unlink=True)
    return {"name": obj.name, "group": group_tag, "color": color_hex, "v": verts, "t": tris}


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

    # 1. Export clean exterior GLB (hide internal hardware & floor/lights)
    ext_names = [
        "01_LowerBelly_Black",
        "02_UpperShell_Orange",
        "04a_Femur_FrontRight_Black",
        "04b_Femur_FrontLeft_Black",
        "04c_Femur_RearRight_Black",
        "04d_Femur_RearLeft_Black",
        "05a_FrontClaw_Left_Planted_Orange",
        "05b_FrontClaw_Right_Waving_Orange",
        "06a_RearLeg_Right_Teardrop_Orange",
        "06b_RearLeg_Left_Teardrop_Orange",
        "Visual_OLED_Screen_Glass",
    ]
    bpy.ops.object.select_all(action='DESELECT')
    for n in ext_names:
        o = bpy.data.objects.get(n)
        if o:
            o.select_set(True)
    glb_path = os.path.join(MOD_DIR, "little_crab_v5.3_exterior.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
    )

    # 2. Export ultra-lightweight grouped JSON mesh (~180KB) for 100% offline WebGL/Canvas3D demo + hot-swap!
    specs = [
        ("01_LowerBelly_Black",               0.20, "body",   "#25282c"),
        ("02_UpperShell_Orange",              0.16, "body",   "#f26b21"),
        ("Visual_OLED_Screen_Glass",          0.50, "screen", "#0b0c10"),
        ("04a_Femur_FrontRight_Black",        0.22, "arm_r",  "#23262a"),
        ("05b_FrontClaw_Right_Waving_Orange", 0.05, "arm_r",  "#f4722b"),
        ("04b_Femur_FrontLeft_Black",         0.22, "arm_l",  "#23262a"),
        ("05a_FrontClaw_Left_Planted_Orange", 0.05, "arm_l",  "#f4722b"),
        ("04c_Femur_RearRight_Black",         0.25, "rear",   "#23262a"),
        ("04d_Femur_RearLeft_Black",          0.25, "rear",   "#23262a"),
        ("06a_RearLeg_Right_Teardrop_Orange", 0.25, "rear",   "#f26b21"),
        ("06b_RearLeg_Left_Teardrop_Orange",  0.25, "rear",   "#f26b21"),
    ]
    parts = []
    total_tris = 0
    for name, ratio, grp, col in specs:
        o = bpy.data.objects.get(name)
        if o:
            d = decimate_and_extract(o, ratio, grp, col)
            total_tris += len(d["t"])
            parts.append(d)

    payload = {
        "schema": "little_crab_webmesh_v1",
        "source_blend": os.path.basename(BLEND_IN),
        "pivots_mm": {
            "body_center": [0.0, 2.0, 52.0],
            "arm_r_pivot": [-74.0, -34.0, 44.5],
            "arm_l_pivot": [74.0, -34.0, 44.5],
            "oled_center": [0.0, -56.4, 60.2],
            "oled_size_mm": [58.0, 14.5]
        },
        "total_tris": total_tris,
        "parts": parts,
    }
    json_path = os.path.join(MOD_DIR, "little_crab_v5.3_webmesh.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))

    print("EXPORT_DONE:", json.dumps({
        "glb_kb": round(os.path.getsize(glb_path) / 1024.0, 1),
        "json_kb": round(os.path.getsize(json_path) / 1024.0, 1),
        "total_tris": total_tris,
        "part_count": len(parts),
    }))


if __name__ == "__main__":
    main()
