from pathlib import Path
exec(Path('P925.py').read_text(encoding='utf-8-sig').split("move('lid'")[0].replace('P925.json','P927.json'))
for i in [5,10,15,18,20,23]:
 move(str(i),pick('C71_T'),(0,i,0),.1,(0,0,.10))
 if not out[str(i)]:move(str(i)+'lift',pick('C71_T'),(0,0,30),.1,(0,i,.1))
Path('P927.json').write_text(json.dumps(out))
