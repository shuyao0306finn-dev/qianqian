from pathlib import Path
exec(Path('P899.py').read_text(encoding='utf-8-sig').split('points=')[0].replace('P899geo','P914geo'))
for y in (43.9,44.1,44.5,45,45.5,46,46.5,47):
 print(y,[(x,cast(x,y).get('P300_Joined')) for x in [0,2.3,4,7,10,12]])
