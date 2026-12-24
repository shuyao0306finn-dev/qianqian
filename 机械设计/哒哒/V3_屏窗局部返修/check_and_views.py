from pathlib import Path
import json,sys
import cadquery as cq
H=Path(__file__).parent;sys.path.insert(0,str(H.parents[1]));from render_geometry import render,ORANGE,BLACK
local=[]
for f in H.glob('*.step'):
 if f.name.startswith(('03','04','08','09')):local.append((cq.importers.importStep(str(f)).val(),ORANGE if f.name.startswith(('03','04')) else BLACK,1))
for angle,label in [(-30,'左斜视'),(30,'右斜视')]:render([(s.rotate((0,0,0),(0,0,1),angle),c,o) for s,c,o in local],H/(label+'.png'),'front',focus=(0,-25,63),scale=55)
s=cq.importers.importStep(str(H/'V3_屏窗返修装配.step')).val()
r=json.loads((H/'检查记录.json').read_text());r['assembly_reread']={'valid':s.isValid(),'solids':len(s.Solids())};r['invalid_parts']=sum(not v['valid'] for v in r['parts'].values());(H/'检查记录.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
svg='''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="620"><rect width="1000" height="620" fill="#fff"/><g font-family="Microsoft YaHei" fill="#222"><text x="30" y="40" font-size="24">屏幕坐标基准（正投影，mm）</text><rect x="170" y="130" width="652" height="308" fill="#539775"/><rect x="186" y="132" width="620" height="285" fill="#344451"/><rect x="209" y="180" width="574" height="160" fill="#111" stroke="#e9a537" stroke-width="4"/><path d="M180 260H820 M496 110V450" stroke="#edab30" stroke-dasharray="6 6"/><text x="35" y="490" font-size="18">绿：PCB边界　灰：玻璃外缘　黑：候选开口57.4×16（非发光面）</text><text x="35" y="525" font-size="18">窗口/玻璃参考面同中心：X=-0.0224，Z=67.0983；像素区位置未知</text><text x="35" y="560" font-size="18">前平面Y=-42；玻璃前Y=-41.4；接头Y=-37.4..-33.3986（机内）</text><text x="35" y="595" font-size="18">示意只区分基准；精确尺寸与限制见审核交接.md，不作为制造图。</text></g></svg>'''
(H/'模块坐标示意.svg').write_text(svg,encoding='utf-8');print(r['assembly_reread'],r['invalid_parts'])
