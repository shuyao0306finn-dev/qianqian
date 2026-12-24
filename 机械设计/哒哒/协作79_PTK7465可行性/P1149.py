from pathlib import Path
exec(Path('P1144.py').read_text(encoding='utf-8-sig').split("exec(src[src.index('for side")[0].replace("exec(fn[","model=fn[").replace("replace('(3,6)','(6,)'))","replace('(3,6)','(6,)')"))
from scipy.ndimage import gaussian_filter1d,minimum_filter1d
ds=[(f.stem,dict(np.load(f)))for f in sorted(Path.cwd().glob('P1124_*.npz'))]
exec(model.replace('summarize(t)','t.min(1)').split(';Path(')[0])
for n,d in ds:evaluate(n,d['X'],d['L'],d['dt'],d['P'])
def mini():return np.min([np.minimum.reduce(list(u.values()))for u in out.values()],axis=0)
base=mini()
# initial schedule shaped by the smallest margin across three cycles
m=np.minimum.reduce(base[:-1].reshape(3,-1))
dt=ds[0][1]['dt']
v=1+np.clip((minimum_filter1d(m,13,mode='wrap')-.55)/2,0,1.6)
v=gaussian_filter1d(v,4,mode='wrap')
v=np.tile(v,3)
def check(v):
 for n,d in ds:evaluate(n,d['X'],d['L'],d['dt']/v,d['P'])
 res=mini()
 return [float((dt/v).sum()),float(res.min()),int(res.argmin()),float(v.max())],res
reports=[]
for step in range(7):
 rr,h=check(v)
 reports.append(rr)
 Path("P1149.json").write_text(json.dumps(reports))
 np.savez('P1149_'+str(step)+'.npz',speed=v,margin=h)
 if h.min()>=.40:break
 bad=minimum_filter1d(np.minimum.reduce(h[:-1].reshape(3,-1)),11,mode='wrap')<.405
 v*=1-.22*np.tile(gaussian_filter1d(bad.astype(float),3,mode='wrap'),3)
 v=np.maximum(.86,v)

