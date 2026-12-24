from pathlib import Path
exec(Path('P915.py').read_text(encoding='utf-8-sig').split("move('motor'")[0].replace('P915','P979'))
m=pick('E16_DFR0753_motor','P275','E15')
for o in m:print(o.name,str(dict(o.items()))[:290])
move('combined',m,(0,0,55),.1)
drop('F71_Battery','C71_Battery')
move('nobar',m,(0,0,55),.1)
Path('P979.json').write_text(json.dumps(out))
