from pathlib import Path
exec(Path('P895.py').read_text(encoding='utf-8-sig').replace('P895all.json','P995all.json').replace('P895.json','P995.json').replace("exec(s)","exec(s.replace('cache=trees.copy()', 'cache=trees.copy()').replace('for a,b,name in pairs:',\"for a,b,name in pairs:\\n  if 'P340_Arc' not in name and 'P289_0' not in name:continue\"))"))
s.frame_set(1)
exec(Path('P896.py').read_text(encoding='utf-8-sig').replace('P893.json','P995all.json').replace('P896.json','P995vol.json').replace('for key in r[\'hits\']:',"for key in r['hits']:\n if 'P340' not in key and 'P289_0' not in key:continue"))
