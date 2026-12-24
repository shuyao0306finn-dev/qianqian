from pathlib import Path
exec(Path('P1202.py').read_text(encoding='utf-8-sig').replace('P1197_*.npz','P1220_*_1.npz').replace('P1202','P1228'))
print(D['A82_Aux_OPTION'].hide_get(),D['A82_Aux_OPTION'].hide_render)
