from pathlib import Path
import sys
i=int(sys.argv[1])
s=Path("P599.py").read_text(encoding="utf-8-sig").replace("b=600","b=780").split("exec(s)")[0]
sys.argv=['P752.py','1',str(i)]
exec(s)
i=int(sys.argv[-1])
s=s.replace('P596_2_1','P596_2_8').replace("110",str(i)).replace("\n run(s)","\n run(s.replace('lift=3.3','lift=4.6').replace('110',str("+str(i)+")))")
for j in [520,527]:s=s.replace(f"run(src({j})",f"run(src({j}).replace('110',str({i}))")
s=s.replace("=2/a","=2.5/a")
exec(s)


