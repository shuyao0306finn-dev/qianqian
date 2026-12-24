from pathlib import Path
s=Path('P1144.py').read_text(encoding='utf-8-sig').replace('P1144mass','P1161mass').replace('P1144.json','P1161.json')
s=s.replace('exec(src.split',"""src=src.replace('P1110mesh','P1159geo').replace('("P316","P289")','("P316","P289","P300","P340")').replace('row.update(mass_g=[.001116*v,.001364*v],center_mm=p)','row.update(mass_g=([.0005*v,.00124*v] if n.startswith("P300") else [.001116*v,.001364*v]),center_mm=p)')
exec(src.split""")
s=s.replace('for v in [1,1.22,1.5,2,3]:',"for v in [1]:").replace("d['dt']/v","d['dt']/np.load('P1149_3.npz')['speed']")
exec(s)
fn=Path('P1127.py').read_text(encoding='utf-8-sig')
exec(fn[fn.index('def evaluate('):fn.index('exec(src[src.index')].replace('P1127.json','P1161load.json'))
out={}
exec(s[s.index("exec(src[src.index('for side"):])
