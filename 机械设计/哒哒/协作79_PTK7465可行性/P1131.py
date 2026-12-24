from pathlib import Path
p=Path("P1107.py").read_text(encoding="utf-8-sig").replace("P1107","P1131").replace("180,801,1521","591,933,1653").replace("frame_end=1028","frame_end=1094")
exec(p)
