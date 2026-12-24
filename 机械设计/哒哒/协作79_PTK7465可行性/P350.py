from pathlib import Path
d=Path(__file__).parent
src=(d/'P345.py').read_text(encoding='utf-8-sig')
exec(src[src.index("exec(next(d.glob('P347"):])
