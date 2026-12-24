from pathlib import Path
import bpy,bmesh,json
folder=Path(__file__).resolve().parent
helper=(folder.parent/'协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0];exec(compile(helper,'own71','exec'));folder=Path(__file__).resolve().parent
objects=bpy.data.objects;out=[]
def bbox(o):
 pts=[o.matrix_world@v.co for v in o.data.vertices];return [[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)]
for a in [o for o in list(objects)if o.name.startswith(('P16_U_','P18_Rotor_','P18_Fixed_'))]:
 aa=bbox(a)
 for n in ['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','HW_11_MG90S_Hip_FL_PosX']:
  b=objects[n];bb=bbox(b)
  if any(min(aa[i][1],bb[i][1])-max(aa[i][0],bb[i][0])<=.00001 for i in range(3)):continue
  v=intersection(a,b)
  if v>.001:
   r={'part':a.name,'fixed':n,'mm3':v,'part_bounds':aa};out.append(r);print(r,flush=True)
(folder/'P19d_逐段干涉.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
