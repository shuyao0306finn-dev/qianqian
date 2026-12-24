"""Adapt own process08 numerical source without touching historical output."""
from pathlib import Path
root=Path.cwd()
source=(root/'机械设计/哒哒/协作70_全件安装续接/复核70_质量与支撑.py').read_text(encoding='utf-8-sig')
source=source.replace("folder=root/'机械设计/哒哒/协作70_全件安装续接'","folder=root/'机械设计/哒哒/协作71_局部接口与固定'")
source=source.replace("mass=old['mass_sources']","mass=json.loads((root/'机械设计/哒哒/协作70_全件安装续接/过程08_质量与支撑更新.json').read_text(encoding='utf8'))['mass_sources']")
source=source.replace("if not o.name.startswith('E') or", "if o.name not in mass or not o.name.startswith('E') or")
source=source.replace("mass[o.name]['center_XYZ_mm']=[0,47,59.1]","mass[o.name]['center_XYZ_mm']=[0,51.75,59.1]")
inject="""
# Refresh all modified printed masses; retained missing-hardware reserve covers modeled M2s, not added again.
del mass['02_UpperShell_Orange']
printed=['01_LowerBelly_Black','03_Upper_Deck_Tray_Printable','S71_UpperShell_LocalSeat_CandidateB','Carrier71_T_Clean']
printed += [o.name for o in objects if o.name.startswith('C71_') and not o.hide_render and not o.hide_get()]
for n in printed:
 c,v=centroid_volume(objects[n])
 mass[n]={'center_XYZ_mm':pretty(c),'mass_g':[v*.0005,v*.00124],'source':'Process15 actual printable mesh centroid and volume, uniform effective PLA 0.50..1.24 g/cm3 conditional; not sliced or weighed. Nominal screws remain inside retained 6..24g body hardware reserve.'}
"""
assert 'def hull(points):' in source
source=source.replace('def hull(points):',inject+'\ndef hull(points):')
source=source.replace("过程08_质量与支撑更新.json","过程15_质量与支撑更新.json")
# The replacement above must not redirect the INPUT ledger to an as-yet nonexistent process15.
source=source.replace("root/'机械设计/哒哒/协作70_全件安装续接/过程15_质量与支撑更新.json'","root/'机械设计/哒哒/协作70_全件安装续接/过程08_质量与支撑更新.json'")
source=source.replace("'scope':'Current v70 electronics positions","'scope':'Current process15 modified belly/upper/tray/fixings and updated electronics positions. Modelled fasteners remain within the old 6..24g body reserve; no double counting. Current v70 electronics positions")
assert "folder/'过程15_质量与支撑更新.json'" in source
exec(compile(source,'process15_mass_adapted_from_own_process08','exec'))
