from pathlib import Path
s=Path('P1161.py').read_text(encoding='utf-8-sig').replace('P1159geo','P1173geo').replace('P1161','P1174')
exec(s)

