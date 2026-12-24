from pathlib import Path
import bpy,json,hashlib
root=Path.cwd();folder=root/'机械设计/哒哒/协作71_局部接口与固定'
source=(folder/'渲染71_过程15.py').read_text(encoding='utf8')
base=source.split("render('过程15_整机外观'")[0].replace('scene.cycles.samples=12','scene.cycles.samples=8')
records=[]
for file,label in [('过程12_OLED螺钉与双板可拆边夹.blend','过程12_双板边夹_修前'),('过程13_电池横梁与双稳压托座.blend','过程13_下层固定_修前')]:
 bpy.ops.wm.open_mainfile(filepath=str(folder/file),load_ui=False)
 exec(compile(base,'own_render_base','exec'))
 objects['S71_UpperShell_LocalSeat_CandidateB'].hide_render=True
 for n in ['Visual_OLED_Screen_Glass','Visual_OLED_Eyes_Preview']:objects[n].hide_render=True
 if file.startswith('过程13'):
  for o in objects:
   if o.name in ['03_Upper_Deck_Tray_Printable','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','C71_S2_RemovableRail','C71_S3_RemovableRail','E15_distribution_piece'] or o.name.startswith(('F71_S2','F71_S3')):o.hide_render=True
 render(label,(170,-220,265),(0,0,42),205)
 records.append({'image':label+'.png','source':file,'sha256':hashlib.sha256((folder/file).read_bytes()).hexdigest(),'status':'Historical candidate only, not latest cleared geometry'})
(folder/'过程12_13视图身份.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
