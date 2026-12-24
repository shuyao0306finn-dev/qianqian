from pathlib import Path
src=Path("P1321.py").read_text(encoding="utf-8-sig").split("one=np.ones")[0]
src=src.replace('C=solve(X)[0]','C=solve(X)[0]').replace('inputs,idx,starts=calc','P1192.full[:]=[v[:1] for v in P1192.full]\ninputs,idx,starts=calc')
src=src.replace('a=2*(v/r-u/l)/(l+r);br=-(u/l*r+v/r*l)/(l+r)/.3','''ll=l*l*S[i];rr2=r*r*S[j];l=l*H[i];r=r*H[j]
  den=ll*r+rr2*l
  a=2*(l*v-r*u)/den;br=-(rr2*u+ll*v)/den/.3''')
src=src.replace('  ll=l*l*S[i];rr2=r*r*S[j];l=l*H[i];r=r*H[j]', '  ll=l*l*S[i];rr2=r*r*S[j];le=l*H[i];ri=r*H[j]').replace('den=ll*r+rr2*l','den=ll*ri+rr2*le').replace('2*(l*v-r*u)/den','2*(le*v-ri*u)/den')
exec(src)
z=np.load('P1329.npy')
H=[.95,1,1.05];S=[.95**2,.95*1.05,1.05**2]
G=np.empty((3,3,10,3,935))
for i in range(3):
 for j in range(3):G[i,j]=margin(z)
ref=np.load('P1329all.npy')
ref[[1,2],:,:,1::2]=ref[[2,1],:,:,1::2]
Path('P1334diff.txt').write_text(str(abs(G[::2,::2].reshape(4,10,3,935)-ref).max()))
np.save('P1334.npy',G)
Path('P1334.txt').write_text(str(G.min((0,1,2,4))))




