from pathlib import Path
p=Path(r'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py')
s=p.read_text(encoding='utf8')
s=s.replace("mod.solver='EXACT'\n", "mod.solver='EXACT'\n    mod.use_self=True\n    mod.use_hole_tolerant=True\n",1)
s=s.replace("result={'T_carrier_lift", "result={'boolean_configuration':{'solver':'EXACT','use_self':True,'use_hole_tolerant':True},'T_carrier_lift")
assert 'mod.use_self=True' in s
p.write_text(s,encoding='utf8')
