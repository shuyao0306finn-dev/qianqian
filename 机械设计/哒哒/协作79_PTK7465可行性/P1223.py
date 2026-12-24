from pathlib import Path
import bpy
o=bpy.data.objects['A82_Aux_OPTION'];o.hide_render=True;o.hide_set(True)
o['status']='未购，6V备选占位，默认隐藏'
for o in bpy.context.scene.objects:
 if o.name.startswith('P20_PTK_'):o['status']='待换，未到，几何样件占位'
src=Path('P1199.py').read_text(encoding='utf-8-sig').replace('P1199','P1223').replace('电气增重与移重复测','双5V现配与加步距试验').replace('exec(src)',"""exec(src.replace('P1197_1047_1','P1220_1047_1_1').replace('95,137,262,759','95,136,258,882'))""")
exec(src)
print(frames[[136,258,882]])

