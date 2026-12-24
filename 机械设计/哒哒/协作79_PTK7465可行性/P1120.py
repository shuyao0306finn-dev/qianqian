from pathlib import Path
src=Path('P1106.py').read_text(encoding='utf-8-sig')
src=src.replace("P1106","P1120").replace("events={}","qs=[Quaternion(json.loads(Path('P1112.json').read_text())[o.name])for o in hs+ks]\nevents={}").replace(" or not(a in new or b in new or 'P316' in a.name or 'P316' in b.name)","")
src=src[:src.index("for n,xs")]+"""for n,xs in [('base',np.load('P1047_v_1.npz')['X'][:313])]:
"""+src[src.index(" for k,x"):]
exec(src)
