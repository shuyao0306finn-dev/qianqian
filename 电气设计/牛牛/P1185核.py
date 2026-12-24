import bpy,json,numpy as np,hashlib
from pathlib import Path
p=Path(bpy.data.filepath); m=p.parent
s=bpy.context.scene;s.frame_set(1)
read=lambda n:json.loads((m/(n+'.json')).read_text('utf8'))
d=np.load(m/'P1124_1047_1.npz');q=d['X'][:,-8:]
dt=d['dt']/np.load(m/'P1184.npz')['speed']
print(s.name,dt.shape,q.shape,q.min(),q.max(),dt.sum())
print([o.name for o in s.objects if o.name.startswith(('E0','A82_','P27')) or 'anten' in o.name.lower()][:65])
print([(v['name'],v['mass_g']) for v in read('P1184mass')['parts'] if any(a in v['name'].lower() for a in ('hip','ptk','servo','mg90','knee'))])
print(str(read('P1144zones'))[:140])
here=Path(__file__).parent
def bounds(o):
 v=np.array([o.matrix_world@x.co for x in o.data.vertices])
 return np.r_[v.min(0),v.max(0)]
names=['A82_Aux_OPTION']+['A82_'+t+str(j) for t in ['Slack','JR'] for j in range(8)]
z=np.array(read('P1144zones'))
assert np.allclose([bounds(s.objects[n]) for n in names],np.c_[z[:,:3]-z[:,3:]/2,z[:,:3]+z[:,3:]/2],atol=.001)
v=np.abs(np.diff(np.degrees(q),axis=0))/dt[:,None]
assert np.allclose(1+60*np.r_[0,np.cumsum(dt)],read('P1185time')['frames'])
a=[x for k,x in read('P1184load').items() if '1124' in k]
assert len(a)==10
r=dict(bounds={o.name:bounds(o).round(3).tolist() for o in s.objects if o.name.startswith(('E03','E04','E05','E06','E15','A82_Aux'))},curves={o.name:[round(x.calc_length(),3) for x in o.data.splines] for o in s.objects if o.type=='CURVE' and o.name.startswith('A82')},maxima={k:max(row[k] for row in a) for k in ['knee_Nm','hip_Nm','hip_bend_Nm']},duration=dt.sum(),rate_deg_s=v.max(0).tolist(),all8_s={str(t):dt[(v>t).all(1)].sum() for t in [.001,.1,1]},zones=z.tolist())
print(r['bounds'],str(r['curves'])[:180],r['maxima'],r['rate_deg_s'],r['all8_s'],flush=True)
for H,K,L in [(1,1.6,.5),(1,2.5,.5),(2,4,.5)]:
 P=5*(H+L)/.8+6*K/.85
 R=.1
 I=(6.4-np.sqrt(6.4**2-4*R*P))/(2*R)
 line=dict(input_A=I,Vin=6.4-I*R,heat=6.4*I-5*(H+L)-6*K,Rmax=(6.4-6)*6/P)
 print(line);r[str((H,K,L))]=line
exec((here/'核82.py').read_text('utf-8-sig').split('print(out')[0])
r['service']=out
(here/'P1185电气.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),'utf8')
for n in ['P275_P03','P275_G01']:
 o=s.objects[n];c=np.array([o.matrix_world@x.co for x in o.data.vertices]).reshape(-1,32,3).mean(1)
 print(n,c[[0,1,-2,-1]].round(3).tolist())
print([o.name for o in s.objects if any(k in o.name.lower() for k in ['uart','antenna','jr_'])])
