from pathlib import Path
folder=Path(__file__).resolve().parent
source=(folder/'P95_原始二进制网格检查.py').read_text(encoding='utf8').replace("glob('P94_NOT_FOR_PRINT_*.stl')","glob('P97_NOT_FOR_PRINT_*.stl')").replace('P95_原始二进制网格检查结果.json','P98_转角修复原始网格检查结果.json')
exec(compile(source,'own_P95_raw_STL_reader','exec'))
