from pathlib import Path
src=next(Path.cwd().glob('P346*.py')).read_text(encoding='utf-8-sig')
src=src.replace('P345_同版质量轴线足面输入.json','P998.json').replace('P346_当前装配质量与静载结果.json','P999.json').replace('P343 current actual','P994 nominal')
exec(src.split('print(json.dumps')[0])
