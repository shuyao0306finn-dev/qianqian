"""Import exact STEP B-reps into millimetre Rhino 7 documents with named layers."""
from pathlib import Path
import json,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import rhinoinside
rhinoinside.load(r'D:\Rhino犀牛7.9\System')
import Rhino
from System.Drawing import Color

HERE=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'方案草案_V0_不可直接打印'

def main():
    manifest=json.loads((OUT/'犀牛分层导入清单.json').read_text(encoding='utf-8'))
    audit=[]
    for entry in manifest:
        print('Rhino import',entry['id'],flush=True)
        doc=Rhino.RhinoDoc.CreateHeadless(None)
        doc.ModelUnitSystem=Rhino.UnitSystem.Millimeters
        doc.ModelAbsoluteTolerance=.01
        for group in entry['groups']:
            layer=Rhino.DocObjects.Layer();layer.Name=group['name']
            layer.Color=Color.FromArgb(*[round(c*255) for c in group['color']])
            li=doc.Layers.Add(layer)
            before=set(str(o.Id) for o in doc.Objects)
            ok=doc.Import(group['path'])
            if not ok:raise RuntimeError('Rhino STEP import failed: '+group['path'])
            added=[]
            for obj in doc.Objects:
                if str(obj.Id) not in before:
                    attr=obj.Attributes.Duplicate()
                    attr.LayerIndex=li
                    attr.Name=group['name']
                    attr.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer
                    attr.SetUserString('design_status',entry.get('status','V0 placement concept - NOT FOR PRINTING'))
                    doc.Objects.ModifyAttributes(obj.Id,attr,True)
                    added.append(str(obj.Id))
            if group.get('hidden'):
                doc.Layers[li].IsVisible=False
            print(group['name'],len(added),flush=True)
        doc.Strings.SetString('status',entry.get('status','V0 placement concept; not released for printing; no full motion sweep or mounting detail'))
        doc.Strings.SetString('source','Sesame reference STEP and Yahboom supplied core-board STEP; speaker is nominal envelope')
        name=entry['id']+'_'+entry['name']+'_犀牛7草案.3dm'
        p=OUT/name
        opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=7
        if not doc.Write3dmFile(str(p),opts):raise RuntimeError('3dm write failed')
        f=Rhino.FileIO.File3dm.Read(str(p))
        breps=[]
        for obj in f.Objects:
            geo=obj.Geometry
            if isinstance(geo,Rhino.Geometry.Brep):
                breps.append({'valid':bool(geo.IsValid),'solid':bool(geo.IsSolid)})
        record={'id':entry['id'],'path':str(p),'rhino_version':str(Rhino.RhinoApp.Version),'units':str(f.Settings.ModelUnitSystem),
                'objects':f.Objects.Count,'layers':f.Layers.Count,'breps':len(breps),'invalid_breps':sum(not b['valid'] for b in breps),
                'closed_solid_breps':sum(b['solid'] for b in breps),'bytes':p.stat().st_size}
        audit.append(record)
        print(record,flush=True)
        f.Dispose();doc.Dispose()
    (OUT/'犀牛导出核对.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
