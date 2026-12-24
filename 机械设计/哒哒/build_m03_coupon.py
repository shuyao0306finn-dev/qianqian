from pathlib import Path
import json
import cadquery as cq
out=Path(__file__).parent/'M03_宽体重建/局部试件_需打印方复核';out.mkdir(exist_ok=True)
a=[]
for gap in [.2,.3,.4]:
 outer=cq.Workplane('XY').box(20,38,4,centered=(True,True,False)).val()
 hole=cq.Workplane('XY').box(12.27+2*gap,22.72+2*gap,6,centered=(True,True,False)).translate((0,0,-1)).val()
 s=outer.cut(hole);name='主体通槽_每侧间隙_'+str(gap)+'mm'
 cq.exporters.export(s,str(out/(name+'.step')));cq.exporters.export(s,str(out/(name+'.stl')),tolerance=.05,angularTolerance=.1)
 r=cq.importers.importStep(str(out/(name+'.step'))).val();a.append({'gap_each_side_mm':gap,'slot_mm':[12.27+2*gap,22.72+2*gap],'valid':r.isValid(),'solids':len(r.Solids())})
(out/'试件说明.md').write_text('# 主体通槽局部试件\n\n仅供打印方确认材料/喷嘴/切片后试打，不是整机件或舵机固定完成件。单位mm；外形20×38×4，三档每侧间隙分别0.2/0.3/0.4，实测原尺寸12.27×22.72独立记录。以平面朝平台打印，先核切片尺寸；打印后断电由舵机底部轻插，不强压、不靠齿轴施力，不装舵盘。耳外跨度32.39仅参考，槽未模拟开口固定孔；本件只检查主体穿槽间隙，不检查耳高/孔位/承力。记录是否可轻插、拔出、晃动与尺寸偏差，三档均不合时修正参数；不以一次试件通过放行整机。STL没有单位字段，导入必须选择毫米。\n',encoding='utf-8')
(out/'重读.json').write_text(json.dumps(a,indent=2),encoding='utf-8');print(a)
