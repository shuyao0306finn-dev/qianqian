from pathlib import Path
import sys
m=int(sys.argv[1])
s=Path("P599.py").read_text(encoding="utf-8-sig").replace("b=600","b=680").split("exec(s)")[0]
exec(s)
s=s.replace("110","75").replace("\n run(s)","\n run(s.replace('lift=3.3','lift=4.6').replace('110','75'))")
for i in [520,527]:s=s.replace(f"run(src({i})",f"run(src({i}).replace('110','75')")
exec(s)

