from P1234 import *
dt=np.load("P1234.npz")['dt'];t=np.r_[0,np.cumsum(dt)];period=t[312]
assert max(abs(np.tile(dt[:312],3)-dt))<1e-9
z=np.max([abs(P[:936,:,2]).reshape(3,312,4).max((0,2)) for n,X,L,dt,P in D],0)
land=np.all([L[:936].reshape(3,312)<0 for n,X,L,dt,P in D],(0,1))
valid=(z<.01)&land
valid&=np.roll(valid,1)&np.roll(valid,-1)
assert valid.any()
windows=np.flatnonzero(np.tile(valid,4));time=np.r_[t,t[1:313]+t[-1]]
# For an ordinary cancel at a path knot, cruise until braking can reach a common 4-foot state.
records=[]
for k in range(936):
 i=windows[np.searchsorted(time[windows],t[k]+.15)]
 j=np.searchsorted(time,time[i]-.15,side='right')-1
 assert i>j>=k
 dur=2*(time[i]-time[j]);assert dur>=.3-1e-9
 records.append([k,int(j),int(i),time[j]-t[k],dur,time[j]-t[k]+dur,z[i%312]])
r=np.array(records)
assert np.allclose(r[:312,5],r[312:624,5])
summary=dict(total=t[-1],windows=[[int(g[0]),int(g[-1])] for g in np.split(np.where(valid)[0],np.flatnonzero(np.diff(np.where(valid)[0])>1)+1)],worst=records[r[:,5].argmax()],maxZ=r[:,6].max(),maxBrake=r[:,4].max(),maxWait=r[:,3].max(),mean=r[:,5].mean(),period=period,examples=[records[i]for i in [258,882,136,759]])
Path('P1236.json').write_text(json.dumps(summary))
np.savetxt('P1236.csv',r,delimiter=',',header='request,brake,hold,wait_s,brake_s,total_s,max_abs_z_mm',comments='',fmt=['%d']*3+['%.7f']*4)
