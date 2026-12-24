from pathlib import Path
exec(Path('P1227.py').read_text(encoding='utf-8-sig').split("out={}\nfor args")[0])
exec(fn.replace('P1126.json','P1229.json').replace('(3,6)','(6,)').replace('(0,1,2)','(1,2)').replace('/.3','/.9'))
out={}
for args in rerun():evaluate(*args)
