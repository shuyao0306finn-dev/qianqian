from pathlib import Path
import bpy
n=Path(bpy.data.filepath).stem.split('_')[1]
src=Path('P1239.py').read_text(encoding='utf-8-sig').replace('P1237_380','P1249_'+n).replace('P1238time','P1249_'+n+'time').replace('P1239','P1250_'+n)
src=src.replace('229,296,315','229,231,237' if n=='380' else '235,302,310').replace('frame_end=174','frame_end=137' if n=='380' else 'frame_end=173')
exec(src)
