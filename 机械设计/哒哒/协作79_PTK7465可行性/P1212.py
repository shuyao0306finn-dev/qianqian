from pathlib import Path
s=Path('P1183.py').read_text(encoding='utf-8-sig')
r={}
for m0 in [136,882]:
 exec(s.split('Path("P1183.json")')[0].replace('P1124_1047_1','P1197_1047_4').replace('m=759','m='+str(m0)))
 r[m0]=out
Path('P1212.json').write_text(json.dumps(r))
