from pathlib import Path
exec(Path("P1106.py").read_text(encoding="utf-8-sig").replace("P1106","P1115").replace("events={}","qs=[Quaternion(json.loads(Path('P1112.json').read_text())[o.name])for o in hs+ks]\nevents={}").replace(" or not(a in new or b in new or 'P316' in a.name or 'P316' in b.name)",""))
