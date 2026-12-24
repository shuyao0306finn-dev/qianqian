import json
from pathlib import Path
root=Path(__file__).parent
src=(root/'P382.py').read_text(encoding='utf-8-sig')
adjust="""
idx=next(j for j,r in enumerate(rows)if 'UpperShell' in r['name'])
lo[idx],hi[idx]=np.array([.0005,.00124])*69493.79408
nom=(lo+hi)/2
cg0[idx]=[-.000605,4.1423173,73.1993027]
corners[owner==idx]=cg0[idx]
ledger['current_nominal_cg_mm']=(nom@cg0/nom.sum()).tolist()
"""
exec(src[:src.index('d=json.loads(r')]+adjust+src[src.index('d=json.loads(r'):].replace('P381.json','P385_input.json').replace('P382.json','P385.json'))
walk=json.loads((root/'P367_32_-3_0.25.json').read_text())
ws=[]
for q in walk['path']:
 x=np.array(q['x']);ids=[j for j in range(4)if j!=q['leg']]
 p=coords(x,sole(x,full))[ids];eq=ConvexHull(p[:,:2]).equations
 ws.append(cgcheck(x,eq))
save('P385_summary.json',dict(mass=nom.sum(),cg=ledger['current_nominal_cg_mm'],walk={k:min(v[k] for v in ws)for k in ws[0]},clips=report))
