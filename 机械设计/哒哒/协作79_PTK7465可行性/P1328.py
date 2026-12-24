from pathlib import Path
src=Path('P1321.py').read_text(encoding='utf-8-sig').split('one=np.ones')[0]
exec(src.replace('inputs,idx,starts=calc','P1192.full[:]=[v[:1] for v in P1192.full]\ninputs,idx,starts=calc'))
z=np.load('P1322.npy')
def robust(z,keep=None):
 return np.stack([margin(z*np.tile([a,b],156),keep) for a in [.95,1.05]for b in [.95,1.05]])
if __name__=='__main__':
 m=robust(z);np.save('P1328.npy',m)
 with open('P1328.txt','w')as f:
  print(m.min((0,1,3)),file=f)
  for k in np.unique((np.where(m<.12)[3]+1)%312):
   ix=np.where((np.arange(1,936)%312)==k)[0]
   print(k,m[:,:,:,ix].min().round(4),dt[k],free[k-1],free[k],file=f)
