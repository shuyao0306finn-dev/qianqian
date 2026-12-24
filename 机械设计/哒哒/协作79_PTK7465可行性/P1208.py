from pathlib import Path
src=Path('P1206.py').read_text(encoding='utf-8-sig').replace('P1206','P1208').replace('后架退让与增重移重','后架间隙与增重复测')
src=src.replace("exec(src)",'''exec(src.replace("  union(o,b,'DIFFERENCE')","  b.normal_update()\\n  for v in b.verts:v.co+=v.normal*(.13 if n.startswith('S71') else .023)\\n  union(o,b,'DIFFERENCE')").replace('-6.35','-5.86').replace('-5.95','-5.73'))''')
exec(src)
