from pathlib import Path
exec(Path('P1024.py').read_text(encoding='utf-8-sig').split('r={}')[0])
out={}
for n in (1046,1047):
 for i in range(5):
  d=dict(np.load(f'P{n}_v_{i}.npz'))
  dt=np.tile(d['dt'],3)
  c=d['C'];e=d['E']
  def scores(c):
   acc=accel(c,dt)+[0,0,9806.65]
   return (-np.einsum('ijm,ikm->ijk',e[:,:,:2],c[:,:,:2])-e[:,:,2:3])*acc[:,None,:,2]+np.einsum('ijm,ikm->ijk',e[:,:,:2],acc[:,:,:2])*c[:,None,:,2],acc[:,None,:,2]
  V,F=scores(c)
  mask=np.array([r['name'].startswith(('E02','Unrouted')) for r in rows])
  B=Rotation.from_rotvec(d['X'][:,3:6]).as_matrix()
  def shifted(r):
   vc=[];fc=[]
   for s in product([-1,1],repeat=3):
    offset=np.swapaxes(B@(s*np.array(r)).T,1,2)
    a,b=scores(c[:,mask]+offset)
    vc.append(a);fc.append(b)
   t=V@nom/(F@nom)
   for _ in range(6):
    g=V-F*t[:,:,None]
    choice=np.argmin(np.array(vc)-np.array(fc)*t[None,:,:,None],axis=0)[None]
    g[:,:,mask]=np.min(np.array(vc)-np.array(fc)*t[None,:,:,None],0)
    mass=np.where(g>0,lo,hi)
    den=(F*mass).sum(2)+((np.take_along_axis(np.broadcast_to(fc,np.shape(vc)),choice,axis=0)[0]-F[:,:,mask])*mass[:,:,mask]).sum(2)
    t=t+(g*mass).sum(2)/den
   return float(t.min())
  out[f'{n}_{i}']=[shifted([[0,0,0],[0,0,0]]),shifted([[1,1,1],[5,5,5]]),shifted([[2,2,2],[10,10,10]])]
  put('P1055',out)

