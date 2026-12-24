from pathlib import Path
src=Path("P1160.py").read_text(encoding="utf-8-sig").replace('P1160','P1171').replace('exec(src)',"""src=src.replace('if a.parent==b.parent','if not any(o.name.startswith(("TestPin","A82_Tie")) for o in (a,b)) or a.parent==b.parent')
exec(src)""")
exec(src)
