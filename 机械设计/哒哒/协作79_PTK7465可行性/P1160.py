from pathlib import Path
src=Path('P1106.py').read_text(encoding='utf-8-sig').replace("P1106","P1160").replace("events={}","qs=[Quaternion(json.loads(Path('P1112.json').read_text())[o.name])for o in hs+ks]\nevents={}").replace(" or not(a in new or b in new or 'P316' in a.name or 'P316' in b.name)","")
src=src.replace("../../../动作研究/迈迈/协作82/lean_1047_1.npz","P1124_1047_1.npz").replace("[:313]","[:937]")
exec(src)
