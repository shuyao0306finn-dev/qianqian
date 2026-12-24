from pathlib import Path
exec(Path('P925.py').read_text(encoding='utf-8-sig').split("move('lid'")[0].replace('P925.json','P930.json'))
for n,d,p in [('start',(0,0,.1),(0,0,0)),('slide',(0,5,0),(0,0,.1)),('lift1',(0,0,5.9),(0,5,.1)),('slide2',(3,0,0),(0,5,6)),('lift2',(0,0,30),(3,5,6))]:
 move(n,pick('C71_T'),d,.05,p)
Path('P930.json').write_text(json.dumps(out))
