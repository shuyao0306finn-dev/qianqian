from pathlib import Path
import sys
m=int(sys.argv[1])
s=Path('P580.py').read_text(encoding='utf-8-sig').replace("'P439_3'","'P596_2_"+str(m)+"'").replace(".replace(\"P441path\"",".replace(\"'P440_1',\",\"\").replace(\"P441path\"").replace("'577'","'289'").replace("'248'","'124'").replace("=6/a","=2/a")
b=600+20*(m-1)
for i in range(594,579,-1):s=s.replace(str(i),str(b+i-580))
s=s.replace('i+69','i+'+str(b-511))
exec(s)
