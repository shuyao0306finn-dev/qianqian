import json
from pathlib import Path
import cadquery as cq

here = Path(__file__).resolve().parent
mechanical = here.parents[1]
a = cq.Assembly.importStep(str(here.parent / 'V3_屏窗装配复核/整机审核装配.step'))
parts = {part.name: part.shapes[0].located(part.loc) for part in a.children}

def bounds(shape):
    box = shape.BoundingBox()
    return [[getattr(box, axis+edge) for axis in 'xyz'] for edge in ('min', 'max')]

def solid_box(low, high):
    return cq.Workplane('XY').box(*(b-a for a,b in zip(low,high)), centered=(False,False,False)).translate(tuple(low)).val()

board_budget = parts['12_S2_headers_budget']
tray = parts['17_electronics_shelf_strap_slots']
lo, hi = bounds(board_budget)
center = [(a+b)/2 for a,b in zip(lo, hi)]
board_low = [center[0]-34.3/2, center[1]-25.4/2, lo[2]-5]
board_high = [center[0]+34.3/2, center[1]+25.4/2, lo[2]]
tray_top = bounds(tray)[1][2]
volume = solid_box(board_low, board_high).intersect(tray).Volume()

source = json.loads((mechanical/'OLED选型资料/微雪17009模型尺寸核对.json').read_text(encoding='utf-8'))
headers = [item for item in source['parts'] if '/H7_ASM/' in item['name'] and item['size'][0]>10]
assert len(headers) == 7
original_min = [min(item['min'][axis] for item in headers) for axis in range(3)]
original_max = [max(item['max'][axis] for item in headers) for axis in range(3)]
om = [(a+b)/2 for a,b in zip(source['overall']['min'],source['overall']['max'])]
h7_min = [original_min[0]-om[0], -37-original_max[2], original_min[1]-om[1]+61.4]
h7_max = [original_max[0]-om[0], -37-original_min[2], original_max[1]-om[1]+61.4]
result = {
    'reference': 'V3_屏窗装配复核/整机审核装配.step, millimetres',
    'S2_proxy_min_max': [lo,hi], 'tray_top_Z': tray_top,
    'vertical_gap_tray_top_to_proxy_bottom': lo[2]-tray_top,
    'illustration_whole_PCB_projected_5mm_below_proxy_overlap_tray_mm3': round(volume,3),
    'illustration_scope': 'Nominal footprint placement only. Not an actual seven-plug sweep or actual PCB Z datum.',
    'H7_actual_in_plane_pin_direction_in_V3': '+X outward pin tip, female socket inserts along -X',
    'H7_fitted_male_pins_min_max': [h7_min,h7_max],
    'H7_deepest_pin_to_S2_budget_Y_gap': lo[1]-h7_max[1],
    'unverified': 'No actual female plugs, cable bends, USB cable head, or finger access dimensions.'
}
(here/'布局读回.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False),flush=True)
