"""Convert the completed Scheme A STEP to layered Rhino 7 B-reps."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import cadquery as cq

import rhinoinside

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
rhinoinside.load(r"D:\Rhino犀牛7.9\System")
import Rhino
from System.Drawing import Color


HERE = Path(__file__).resolve().parent
source = HERE / "方案A_上橙下黑四足_审核装配.step"
destination = HERE / "方案A_分层机械审核_Rhino7.3dm"
groups = {
    "01 橙色上壳": (246,107,19),
    "02 黑色底腹": (29,32,35),
    "03 内框托盘与电池承托": (79,90,101),
    "04 OLED 与双板": (37,121,99),
    "05 已购供电件与喇叭": (189,98,51),
    "06 四腿承力与参考关节": (61,68,77),
    "07 前钳外甲与标准小腿": (246,107,19),
}


def grouped(name):
    if "upper_orange" in name:
        return "01 橙色上壳"
    if "belly_black" in name:
        return "02 黑色底腹"
    if any(word in name for word in ("internal_chassis","tray","support_forks")):
        return "03 内框托盘与电池承托"
    if any(word in name for word in ("OLED17009","S2_service","S3_service")):
        return "04 OLED 与双板"
    if any(word in name for word in ("battery_67","regulator","speaker","XF_C506","JWMW21")):
        return "05 已购供电件与喇叭"
    if "front_claw" in name or "standard_shin" in name:
        return "07 前钳外甲与标准小腿"
    if any(word in name for word in ("MG90S","thigh","load_carrier","horn_mount")):
        return "06 四腿承力与参考关节"
    return None


doc = Rhino.RhinoDoc.CreateHeadless(None)
doc.ModelUnitSystem = Rhino.UnitSystem.Millimeters
doc.ModelAbsoluteTolerance = .01
indices = {}
for title, color in groups.items():
    layer = Rhino.DocObjects.Layer()
    layer.Name = title
    layer.Color = Color.FromArgb(*color)
    indices[title] = doc.Layers.Add(layer)
source_parts = {node.name: node.shapes[0].located(node.loc)
                for node in cq.Assembly.importStep(str(source)).children}
assert all(grouped(name) for name in source_parts)
with TemporaryDirectory(dir=HERE) as temporary:
    for idx, group in enumerate(groups):
        shapes = [solid for name, solid in source_parts.items() if grouped(name) == group]
        path = Path(temporary)/f"group_{idx}.step"
        cq.exporters.export(cq.Compound.makeCompound(shapes),str(path))
        existing = {obj.Id for obj in doc.Objects}
        if not doc.Import(str(path)):
            raise RuntimeError("Rhino failed to import "+group)
        added = [obj for obj in doc.Objects if obj.Id not in existing]
        assert added, group
        for obj in added:
            attrs = obj.Attributes.Duplicate()
            attrs.LayerIndex = indices[group]
            attrs.ColorSource = Rhino.DocObjects.ObjectColorSource.ColorFromLayer
            doc.Objects.ModifyAttributes(obj.Id,attrs,True)
doc.Strings.SetString("机械状态","协作62方案A，候选装配，未放行整机打印")
opts = Rhino.FileIO.FileWriteOptions()
opts.FileVersion = 7
if not doc.Write3dmFile(str(destination),opts):
    raise RuntimeError("Rhino failed to write")
readback = Rhino.FileIO.File3dm.Read(str(destination))
breps = [obj.Geometry for obj in readback.Objects if isinstance(obj.Geometry,Rhino.Geometry.Brep)]
counts = {}
for obj in readback.Objects:
    layer = readback.Layers[obj.Attributes.LayerIndex]
    counts[layer.Name] = counts.get(layer.Name,0)+1
report={"Rhino":str(Rhino.RhinoApp.Version),"units":str(readback.Settings.ModelUnitSystem),
        "objects":readback.Objects.Count,"layers_with_objects":counts,"breps":len(breps),
        "closed_breps":sum(brep.IsSolid for brep in breps),
        "invalid_breps":sum(not brep.IsValid for brep in breps),
        "size_bytes":destination.stat().st_size}
assert all(counts.get(group,0)>0 for group in groups) and report["invalid_breps"]==0, report
(HERE/"Rhino7回读.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(report,flush=True)
readback.Dispose()
doc.Dispose()
