from pathlib import Path
import traceback,json
def run(s):exec(s,dict(__file__=__file__))
def src(k):return Path(f'P{k}.py').read_text(encoding='utf-8-sig')
try:
 run(src(441).split('res=runbench')[0].replace("'P436_2','P436_2','P439_2'","'P439_3'").replace("P441path","P580path"))
 s=src(512).replace('P441path','P580path',1).replace('1153','577').replace('496','248')
 for i in range(512,518):s=s.replace(str(i),str(i+69))
 run(s)
 run(src(520).replace('P512','P581').replace('P513','P582').replace('P515','P584').replace('P520','P587').replace('521+number','588+number'))
 run(src(526).replace('P512','P581').replace('P526','P593').replace('521,526','588,593'))
 run(src(527).replace('P526','P593').replace('P527','P594').replace('521,526','588,593'))
 for i in [582,584]:
  p=Path('P'+str(i)+('_110' if i==582 else '')+'.json');a=json.loads(p.read_text());a['mm_s']=6/a['sec'];p.write_text(json.dumps(a,indent=1))
 for i in [580,587,593]:Path('P'+str(i)+'err.txt').write_text('done')
except:Path("P580err.txt").write_text(traceback.format_exc())

