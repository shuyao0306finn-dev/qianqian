from pathlib import Path
import sys,json,hashlib
import cadquery as cq
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from render_geometry import render,BLACK,ORANGE
OUT=Path(__file__).parent/'M02_结构修订';OUT.mkdir(exist_ok=True)
SRC=ROOT/'双板整机_V2_结构布局未定稿'
def box(w,d,h,x,y,z):return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
def bounds(s):
 b=s.BoundingBox();return {'min':[b.xmin,b.ymin,b.zmin],'max':[b.xmax,b.ymax,b.zmax],'size':[b.xlen,b.ylen,b.zlen]}
parts=[]
for p in sorted(SRC.glob('*.step')):
 if not p.name[:2].isdigit() or p.name.startswith('09'):continue
 parts.append([p.stem,cq.importers.importStep(str(p)).val(),BLACK if p.name[:2] in ['01','02','05'] else ORANGE])
p=ROOT/'OLED选型资料/2_23inch_oled_hat_sku17009.stp'
s=cq.importers.importStep(str(p)).val();b=s.BoundingBox()
s=s.translate((-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,0)).rotate((0,0,0),(1,0,0),90).translate((0,-35,72))
parts.append(['09_17009_真实STEP',s,(.1,.2,.3)])
# Clear full module plus provisional assembly clearance; aperture remains deliberately oversize.
for item in parts:
 if item[0].startswith(('03','04')):item[1]=item[1].cut(box(68,22,33,0,-35,55.5))
# Independent transverse load rails and side rails; holes intentionally not frozen.
rails=box(104,7,4,0,-37,38).fuse(box(104,7,4,0,37,38))
for x in [-49,49]:rails=rails.fuse(box(7,74,4,x,0,38))
parts.append(['12_承力闭环横梁_连接孔待测',rails,BLACK])
# Screen carrier: rear-removable lower ledge; no pressure on glass, no guessed hole pattern.
carrier=box(70,3,3,0,-29,54).fuse(box(3,8,33,-35,-31,54)).fuse(box(3,8,33,35,-31,54))
parts.append(['13_屏托架_固定待孔位确认',carrier,BLACK])
# Removable face surround, clearance to module; fasteners not frozen.
face=box(74,2.5,36,0,-39,54).cut(box(68,8,33,0,-39,55.5))
parts.append(['14_可拆前脸_紧固待定',face,ORANGE])
manifest=[];audit={};assy=cq.Assembly(name='Dada_M02_DRAFT')
for n,s,c in parts:
 fp=OUT/(n+'.step');cq.exporters.export(s,str(fp));r=cq.importers.importStep(str(fp)).val()
 audit[n]={'bounds':bounds(r),'valid':r.isValid(),'solids':len(r.Solids()),'volume_mm3':r.Volume()}
 manifest.append({'name':n,'path':str(fp),'color':c});assy.add(s,name=n,color=cq.Color(*c))
assy.export(str(OUT/'M02_装配草案.step'))
hits=[]
for n,a,c in parts:
 if n.startswith('09'):
  for m,b,d in parts:
   if m==n:continue
   v=a.intersect(b).Volume()
   if v>.05:hits.append([n,m,v])
audit['screen_intersections_mm3']=hits
audit['height_max_mm']=max(v['bounds']['max'][2] for v in audit.values() if isinstance(v,dict) and 'bounds' in v)
audit['scope']='Static only; no physical fit or motion validation; mm'
audit['source_oled_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(OUT/'检查记录.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'犀牛分层导入清单.json').write_text(json.dumps([{'id':'M02','name':'哒哒结构草案','status':'DRAFT NOT FOR PRINTING; joints and mounts unverified','groups':manifest}],ensure_ascii=False,indent=2),encoding='utf-8')
render([(s,c,.16 if n.startswith(('03','04')) else 1) for n,s,c in parts],OUT/'内部布局.png',focus=(0,0,52),scale=110)
print(json.dumps({'screen_bounds':bounds(next(s for n,s,c in parts if n.startswith('09'))),'screen_hits':hits,'parts':len(parts)},ensure_ascii=False))



