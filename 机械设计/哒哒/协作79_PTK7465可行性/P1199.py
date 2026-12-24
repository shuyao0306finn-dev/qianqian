from pathlib import Path
src=Path('P1130.py').read_text(encoding='utf-8-sig').replace('P1130','P1199').replace('P1124','P1197').replace('807+i','693+i').replace('2187','2073').replace('分段移重与双侧挥钳','电气增重与移重复测').replace('135,175,281,759','95,137,262,759')
exec(src)
print(frames[[137,262,759,-1]])
