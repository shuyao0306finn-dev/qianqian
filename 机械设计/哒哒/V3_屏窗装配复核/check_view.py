from pathlib import Path
import itertools,json,math
import cadquery as cq
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Pnt,gp_Dir,gp_Lin

folder=Path(__file__).parent
assembly=cq.Assembly.importStep(str(folder/'屏窗局部装配.step'))
front=next(p for p in assembly.children if p.name=='03_screen_shell')
shape=front.shapes[0].located(front.loc)
checker=IntCurvesFace_ShapeIntersector()
checker.Load(shape.wrapped,1e-7)
center_x=-.02241846
center_z=67.09826709
pane_y=-39.40000066
# Manufacturer SSD1305 reference size with unconfirmed registration on the project module.
half_width,half_height=55.02/2,13.1/2
points=[]
tangent=math.tan(math.radians(30))
for tx,tz in itertools.product([-tangent,0,tangent],repeat=2):
    blocked=[]
    for x,z in itertools.product([-half_width,0,half_width],[-half_height,0,half_height]):
        line=gp_Lin(gp_Pnt(x+center_x,pane_y,z+center_z),gp_Dir(tx,-1,tz))
        checker.Perform(line,1e-5,22)
        if not checker.IsDone():raise RuntimeError('Ray intersection did not finish')
        if checker.NbPnt():blocked.append([x,z])
    points.append({'horizontal_deg':round(math.degrees(math.atan(tx))),'vertical_deg':round(math.degrees(math.atan(tz))),'points_checked':9,'blocked':blocked})
result={'active_area_used_mm':[55.02,13.1],'actual_device_registration_confirmed':False,'model_center_XZ':[center_x,center_z],'tested_plane_Y':pane_y,'rays':points,'blocked_count':sum(len(p['blocked']) for p in points)}
(folder/'斜视光路检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(result['blocked_count'],'of',sum(p['points_checked'] for p in points),'rays',flush=True)

