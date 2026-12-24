from pathlib import Path
exec(Path('P1003.py').read_text(encoding='utf-8-sig').split('out={}')[0])
def robust(data):
 dt=np.tile(data['dt'],3)
 c,e=data["C"],data['E']
 acc=accel(c,dt)+[0,0,9806.65]
 V=(-np.einsum('ijm,ikm->ijk',e[:,:,:2],c[:,:,:2])-e[:,:,2:3])*acc[:,None,:,2]+np.einsum('ijm,ikm->ijk',e[:,:,:2],acc[:,:,:2])*c[:,None,:,2]
 F=acc[:,None,:,2]
 m=V@nom/(F@nom)
 def f(ll,hh):
  result=m.copy()
  for _ in range(6):
   mass=np.where(V-F*result[:,:,None]>0,ll,hh)
   result=(V*mass).sum(2)/(F*mass).sum(2)
  k,i=np.unravel_index(result.argmin(),result.shape)
  return result[k,i],k+1,mass[k,i,:],i
 def minout(ll,hh):return float(f(ll,hh)[0])
 mm,k,w,i=f(lo,hi)
 change=(V[k-1,i]-m[k-1,i]*F[k-1,0])*(w-nom)/(F[k-1,0]@w)
 test={}
 for key in ['E02','P300','P278','S71','E16','Unrouted','P20_PTK','P316','P289','P340','HW_11']:
  mask=np.array([r['name'].startswith(key)for r in rows])
  test[key]=minout(np.where(mask,lo,nom),np.where(mask,hi,nom))
 return dict(worst=float(mm),frame=int(k),baseline=float(m.min()),tol_5pct=minout(nom*.95,nom*1.05),tol_2pct=minout(nom*.98,nom*1.02),sensitivity=test,contributions={rows[j]['name']:float(change[j])for j in np.argsort(change)[:7]},all_low=float(evalpath(data,data['dt'],lo)['margin']),all_high=float(evalpath(data,data['dt'],hi)['margin']))
results={}
for label in ['P1015_v','P1014_v','P1007_base']:
 for i in range(5):
  data=dict(np.load(f'{label}_{i}.npz'));results[label+'_'+str(i)]=robust(data)
put('P1018',results)
