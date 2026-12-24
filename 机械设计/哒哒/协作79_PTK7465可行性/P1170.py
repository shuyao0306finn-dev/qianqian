from pathlib import Path
s=Path('P1161.py').read_text(encoding='utf-8-sig').replace('P1159geo','P1169geo').replace('P1161','P1170')
exec(s)
