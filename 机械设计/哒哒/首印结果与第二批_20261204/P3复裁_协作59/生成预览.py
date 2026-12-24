"""Render the print pose, board registration, and wall-section evidence."""
import json
import sys
import tempfile
from pathlib import Path

import cadquery as cq
from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
MECHANICAL = HERE.parents[2]
sys.path.insert(0, str(MECHANICAL))
from render_geometry import render


report = json.loads((HERE / "P3R_数字核查.json").read_text(encoding="utf-8"))["P3"]
digital = report["digital"]
pose = cq.importers.importStep(str(HERE / digital["STEP"])).val()
shell = pose.translate((0, -62, -42)).rotate((0, 0, 0), (1, 0, 0), -90)
assembly = cq.Assembly.importStep(str(HERE.parents[1] / "V3_屏窗装配复核/屏窗局部装配.step"))
screen_node = next(child for child in assembly.children if child.name == "08_OLED17009_exact")
screen = screen_node.shapes[0].located(screen_node.loc)
casing = (0.32, 0.61, 0.79)

image = Image.new("RGB", (1440, 896), "#eaf0f4")
draw = ImageDraw.Draw(image)


def label(x, y, text, size=23, bold=False):
    font_path = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
    draw.text((x, y), text, font=ImageFont.truetype(font_path, size), fill="#172b43")


label(36, 24, "P3R 原厚旁壁与屏板定位", 38, True)
label(38, 80, "协作59复裁 · 交审预览", 23)
bounds = pose.BoundingBox()
with tempfile.TemporaryDirectory(dir=HERE) as temporary:
    panels = [
        (34, "打印朝向", [(pose, casing, 1)], "iso",
         ((bounds.xmin + bounds.xmax) / 2, (bounds.ymin + bounds.ymax) / 2, 5)),
        (732, "断电试放位置", [(shell, casing, 1), (screen, (0.25, 0.29, 0.31), 1)],
         "rear", (5, -35, 62)),
    ]
    for x, title, objects, camera, center in panels:
        draw.rounded_rectangle((x, 135, x + 674, 602), radius=18, fill="white")
        label(x + 18, 151, title, 27, True)
        rendered = Path(temporary) / f"{x}.png"
        render(objects, rendered, view=camera, focus=center, scale=42, size=(638, 345))
        with Image.open(rendered) as view:
            image.paste(view, (x + 18, 200))

dimensions = " × ".join(f"{value:g}" for value in digital["size_print_mm"])
label(53, 557, f"{dimensions} mm，外脸 Z=0 贴板，定位柱朝上", 20)
label(751, 557, "PCB 孔落到短柱，玻璃朝窗，观察 H7 侧出线", 20)
draw.rounded_rectangle((34, 625, 1406, 859), radius=18, fill="white")
px, pz = report["previous_0p1mm_probe_XZ_mm"]
label(53, 641, f"同一位置截线 X={px:.2f} mm，Z={pz:.2f} mm", 25, True)
old = report["probe_old_Y_intervals_mm"][0]
new = report["probe_new_Y_intervals_mm"][0]
for y, caption, segment, color in [
    (704, "原裁切", old, "#c05b41"),
    (756, "P3R", new, "#4282a4"),
]:
    label(54, y - 8, caption, 21)
    start, stop = [260 + (coordinate + 42) * 240 for coordinate in segment]
    draw.line((260, y + 10, 808, y + 10), fill="#dbe1e8", width=2)
    draw.rectangle((start, y, stop, y + 20), fill=color)
    label(840, y - 5, f"沿 Y {segment[1] - segment[0]:.3f} mm", 22)
label(53, 817, "截线与完整前壳一致。实际母头的插入、直拔及线弯留给试件验证。", 20)
image.save(HERE / "P3R_朝向定位与原壁截线.png")
