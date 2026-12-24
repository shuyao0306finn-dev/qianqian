from pathlib import Path
exec(Path('P1152.py').read_text(encoding='utf-8-sig').replace("P1152","P1169"))
exec(Path('P1162.py').read_text(encoding='utf-8-sig').replace("P1162","P1169side").replace("+([ts[f'A82_Bridge{i}']]if i<2 else [])","").replace('range(0,360,15)','[270,180 if i in (0,2)else 0]'))

