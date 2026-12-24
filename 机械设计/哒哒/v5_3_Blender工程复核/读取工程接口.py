"""Tessellate archived true-size parts for the Blender engineering scene."""
import json
import sys
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
CAD=HERE.parent/"协作63_整机与承力腿"
sys.path.insert(0,str(CAD))
from 装配 import read

source=CAD/"方案A全零件_审核装配.step"
fit=json.loads((CAD/"装配回读与静态碰撞.json").read_text(encoding="utf-8"))
digest=sha256(source.read_bytes()).hexdigest()
assert digest==fit["files"][source.name]["sha256"]
ledger=json.loads((CAD/"零件台账_compact.json").read_text(encoding="utf-8"))["parts"]
assembly=read(source)
service=read(CAD/"内部布局与维修区.step")
axes=json.loads((CAD/"八轴与装卸检查.json").read_text(encoding="utf-8"))["axes"]
records={}
for name,entry in ledger.items():
    if name.startswith(("B01_","B02_")):
        continue
    part=(service if entry["virtual_service_volume"] else assembly)[name]
    # Mesh in world millimetres. Blender retains the recording of the CAD source.
    v,f=part.tessellate(.095,.14)
    records[name]={"verts":[[round(k,6) for k in vert.toTuple()] for vert in v],
                   "faces":f, "properties":entry}
def read_json(name):
    return json.loads((CAD/name).read_text(encoding="utf-8"))
(HERE/"安装接口中间数据.json").write_text(json.dumps({"source_sha256":digest,"axes":axes,
    "parts":records,"motion":read_json("运动轨迹_compact.json"),
    "comparison":read_json("腿足尺寸定量比较.json")}, ensure_ascii=False,separators=(",",":")),encoding="utf-8")
print(len(records),digest,flush=True)
