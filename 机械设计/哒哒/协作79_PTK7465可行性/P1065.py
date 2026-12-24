from pathlib import Path
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace("P801.json","P880.json").replace("X=d['X']","X=[x for r in json.loads(Path('P348.json').read_text()) for x in (r['tilt']+[u['pose']for u in r['wave']])]").replace('P850.json','P1065.json').replace('(a.parent==b.parent and not (a.name=="P340_Arc" or b.name=="P340_Arc"))','a.parent==b.parent'))
