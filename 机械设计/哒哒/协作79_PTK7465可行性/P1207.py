from pathlib import Path
src=Path('P1206.py').read_text(encoding='utf-8-sig').replace('P1206','P1207').replace('后架退让与增重移重','后架偏差复测').replace('exec(src)',"""exec(src.replace('b.transform(w.matrix_world)','b.transform(Matrix.Translation((-.38,-.45,0) if i==3 else (0,.25,0))@w.matrix_world)').replace('-6.35','-5.91').replace('-5.95','-5.75'))""")
exec(src)
