from pathlib import Path
import sys
b0=int(sys.argv[1]);fps=int(sys.argv[2]);g=int(sys.argv[3])
s=Path("P599.py").read_text(encoding="utf-8-sig").replace("b=600","b="+str(b0)).split("exec(s)")[0]
sys.argv[1]='1'
exec(s)
s=s.replace('P596_2_1','P596_2_8').replace("110",str(fps)).replace("=2/a","=2.5/a")
patch=f""".replace('lift=3.3','lift=4.6').replace('110','{fps}').replace('range(6)','range({g+1})').replace('range(5,-1,-1)','range({g},-1,-1)').replace('else [5]','else [{g}]').replace('math.pi/10','math.pi/{2*g}').replace('==289','=={249+8*g}')"""
s=s.replace("\n run(s)","\n run(s"+patch+")")
for j in [520,527]:s=s.replace(f"run(src({j})",f"run(src({j}).replace('110',str({fps}))")
s=s[:s.index(' run(src(520)')]+"""
except:
 Path(f'P{b0}err.txt').write_text(traceback.format_exc());raise
"""
exec(s)
q=Path("P724.py").read_text(encoding='utf-8-sig')
for k in range(739,723,-1):q=q.replace(str(k),str(b0+4+k-724))
for k in [703,702,701]:q=q.replace(str(k),str(k-700+b0))
q=q.replace('_62','_'+str(fps)).replace("'62'",str(fps).__repr__()).replace('62**2',str(fps)+'**2').replace('solve(62)','solve('+str(fps)+')').replace("'2/r'","'2.5/r'")
exec(q)
