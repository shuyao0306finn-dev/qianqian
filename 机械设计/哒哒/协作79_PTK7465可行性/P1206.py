from pathlib import Path
src=Path('P1205.py').read_text(encoding='utf-8-sig').split('lib=bpy')[0].replace('h.animation_data_clear()','act=h.animation_data.action;h.animation_data.action=None').replace('h.rotation_quaternion=q;bpy','h.animation_data.action=act;s.frame_set(1);bpy').replace("put('P1205'","put('P1206'")
exec(src)
s.name='P1206 | 后架退让与增重移重'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1206_后架退让与增重移重.blend'),compress=True)
exec(Path('P1152.py').read_text(encoding='utf-8-sig').split('obs2=')[0].replace('P1152','P1206'))
exec(Path('P1202.py').read_text(encoding='utf-8-sig').replace("P1202","P1206limits"))
