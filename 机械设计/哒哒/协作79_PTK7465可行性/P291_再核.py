from pathlib import Path
import json,subprocess,sys
d=Path(__file__).parent
g=json.loads(next(d.glob("P264*.json")).read_text(encoding="utf8"))
g["parts"]=[p for p in g["parts"] if not p["name"].startswith(("P133_","P185_","P20_HipModule_"))]
names=['03_Upper_Deck_Tray_Printable','Carrier71_T_Clean','P233_LowerBelly_Current']+['P262_Arc_0','P262_Arc_1','P175_FrontLower_0','P204_RearLower_2','P206_RearLower_3','P218_RearUpper_2','P218_RearUpper_3']
changes=[{"name": "P278_ServiceTray", "volume_mm3": 15731.13528230839, "center_mm": [0.9903157251700232, 5.938185680879054, 55.24949114088588], "bbox_mm": [[-49.39999771118164, 49.39999771118164], [-26.5, 44.5], [51.900001525878906, 63.5]]}, {"name": "P279_TGrip", "volume_mm3": 1302.5224304677708, "center_mm": [-43.52706547386628, -0.2099643899550151, 43.193538117089375], "bbox_mm": [[-48.5, -37.499996185302734], [-19.5, 15.5], [38.29999923706055, 63.20000076293945]]}, {"name": "P288_2", "volume_mm3": 58044.706190467994, "center_mm": [-1.0167685582585178, 1.2893079561085878, 32.33108061538092], "bbox_mm": [[-82.80000305175781, 82.80000305175781], [-55.350799560546875, 61.5], [25.0, 53.5]]}, {"name": "P289_0", "volume_mm3": 5550.92145039473, "center_mm": [83.90977321724121, -37.45666246905418, 38.16363123080203], "bbox_mm": [[51.40632629394531, 108.25653076171875], [-66.49003601074219, -8.449896812438965], [14.346376419067383, 71.2956771850586]]}, {"name": "P289_1", "volume_mm3": 5676.9814174532685, "center_mm": [-79.1192004007052, -39.37313066539134, 37.01243555327481], "bbox_mm": [[-108.26042938232422, -50.403690338134766], [-66.48957824707031, -3.3500051498413086], [14.342643737792969, 71.29571533203125]]}, {"name": "P289_2", "volume_mm3": 7723.91450761945, "center_mm": [90.75479704633202, -71.82562102597849, 19.507815457305483], "bbox_mm": [[61.691707611083984, 117.74720001220703], [-97.64675903320312, -41.668827056884766], [-3.242317689000629e-05, 38.61326217651367]]}, {"name": "P289_3", "volume_mm3": 15606.761619146277, "center_mm": [-62.86909027283069, 66.94792696421138, 34.63141149479404], "bbox_mm": [[-75.28650665283203, -47.29999923706055], [38.29999542236328, 81.46099853515625], [-2.219661109847948e-05, 61.30404281616211]]}, {"name": "P289_4", "volume_mm3": 15606.756410719636, "center_mm": [62.86909250348525, 66.94792691876972, 34.63141248705782], "bbox_mm": [[47.29999923706055, 75.28650665283203], [38.29999542236328, 81.46099853515625], [-2.40521076193545e-05, 61.30404281616211]]}, {"name": "P289_5", "volume_mm3": 3038.5026059205793, "center_mm": [-46.451595657661194, 25.1678452454282, 50.68887440125462], "bbox_mm": [[-64.39999389648438, -30.799999237060547], [0.7499980926513672, 53.19999694824219], [28.299999237060547, 74.0]]}, {"name": "P289_6", "volume_mm3": 3038.502510875873, "center_mm": [46.451595684342934, 25.167844564594233, 50.68887447417184], "bbox_mm": [[30.799999237060547, 64.39999389648438], [0.7499980926513672, 53.19999694824219], [28.299999237060547, 74.0]]}]
for n,b in zip(names,changes):
 p=next(p for p in g['parts'] if p['name']==n)
 p.update(b)
g['scope']='P289, combined belly+rails+sockets, P264 axes and nominal contact polygons retained, wire budget not doubled'
(d/'P291_同版质量轴线足面输入.json').write_text(json.dumps(g),encoding='utf8')
for k in [265,266,267,271]:
 f=next(d.glob(f'P{k}_*.py'))
 t=f.read_text(encoding='utf-8-sig').replace("P262 current","P289 current").replace('P264_', 'P291_').replace('P265_', 'P292_').replace('P266_','P293_').replace('P267_', 'P294_').replace('P271_', 'P295_').replace('P233_LowerBelly_Current','P288_2').replace('03_Upper_Deck_Tray_Printable','P278_ServiceTray').replace('Separate fixed supports overlap slightly: volume double counting retained conservatively, integrated P239 mesh failed and is NOT adopted.', 'P288 integrated volume once at body effective density. No physical weight.')
 name=f.name.replace(f'P{k}_', 'P'+str({265:292,266:293,267:294,271:295}[k])+'_')
 (d/name).write_text(t,encoding='utf8')
 if k!=266:subprocess.run([sys.executable,str(d/name)],check=True,stdout=subprocess.DEVNULL)
a=json.loads(next(d.glob("P292*.json")).read_text(encoding='utf8'))
print(a['nominal_mass_g'],a['current_nominal_cg_mm'],a['mass_range_g'])
r=json.loads(next(d.glob("P295*.json")).read_text(encoding="utf8"))
print([[min(t[k] for t in g)for k in ['nominal','mass_only','position_only','full']]for g in r])
