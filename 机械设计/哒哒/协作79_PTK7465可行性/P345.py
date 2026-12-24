from pathlib import Path
import json
d=Path(__file__).parent
g=json.loads(next(d.glob('P317*.json')).read_text(encoding='utf8'))
next(t for t in g['parts']if t['name']=='P289_1').update({"name": "P340_Arc", "volume_mm3": 5672.388222020446, "center_mm": [-79.10993032751514, -39.36498725779618, 37.02854253210754], "bbox_mm": [[-108.26042938232422, -50.403690338134766], [-66.48957824707031, -3.3500051498413086], [14.342643737792969, 71.29571533203125]]})
g['scope']='P343'
(d/'P345_同版质量轴线足面输入.json').write_text(json.dumps(g),encoding='utf8')
for k in [318,319,341]:
 t=next(d.glob(f'P{k}*.py')).read_text(encoding='utf-8-sig').replace('P316 current','P343 current')
 for j,w in [(317,345),(318,346),(319,347),(341,348)]:t=t.replace(f'P{j}',f'P{w}')
 f=next(d.glob(f'P{k}*.py'));fn=d/f.name.replace(f'P{k}',f'P{dict(zip([318,319,341],[346,347,348]))[k]}')
 fn.write_text(t,encoding='utf8')
 if k!=319:exec(compile(t,str(fn),'exec'),{'__file__':str(fn)})
exec(next(d.glob('P347*.py')).read_text(encoding='utf8'))
raw=json.loads((d/'P348.json').read_text(encoding='utf8'))
results=[]
for f,mat in json.loads(next(d.glob('P344*.json')).read_text(encoding='utf8')):
 i=int(f>=221);ix=(f-1)%220
 segment=raw[i];x=np.array((segment['tilt']+[r['pose']for r in segment['wave'][1:]])[ix-1])if ix else np.zeros(14)
 ms=mats(x);z=[];solez=[];res=[]
 for j,M in enumerate(mat):
  M=np.array(M)
  pts=full[j]@M[:3,:3].T+M[:3,3]
  z.append(pts[:,2].min());solez.append((soles[j]@M[2,:3]+M[2,3]).min())
  res.append(abs(pts-fk(full[j],j,x,ms)).max())
 results.append(dict(frame=f,minimum_z_mm=min(z),max_delta_mm=max(res),claw_min=z[i],sole_min=solez[i],swing=32<=ix<=68))
writeout={'min_z':min(t['minimum_z_mm']for t in results),'difference':max(t['max_delta_mm']for t in results),'claw':min(t['claw_min']for t in results if t['swing']),'sole':min(t['sole_min']for t in results if t['swing']),'mass':ledger['nominal_mass_g'],'wave':[],'frames':results}
for s in raw:
 w=s['wave'];writeout['wave'].append({**{k:min(t[k]for t in w)for k in ['nominal','full','conditional']},**{k:max(abs(v) for t in w for v in t[k]) for k in ['forces_N','knee_Nm','hip_bending_Nm']}})
(d/'P350.json').write_text(json.dumps(writeout,indent=2),encoding='utf8')

