from pathlib import Path
src=Path("P1321.py").read_text(encoding="utf-8-sig").split("one=np.ones")[0]
src=src.replace('C=solve(X)[0]','C=solve(X)[0]').replace('inputs,idx,starts=calc','P1192.full[:]=[v[:1] for v in P1192.full]\ninputs,idx,starts=calc')
src=src.replace('a=2*(v/r-u/l)/(l+r);br=-(u/l*r+v/r*l)/(l+r)/.3','''ll=l*l*S[i];rr2=r*r*S[j];l=l*H[i];r=r*H[j]
  den=ll*r+rr2*l
  a=2*(l*v-r*u)/den;br=-(rr2*u+ll*v)/den/.3''')
src=src.replace('  ll=l*l*S[i];rr2=r*r*S[j];l=l*H[i];r=r*H[j]', '  ll=l*l*S[i];rr2=r*r*S[j];le=l*H[i];ri=r*H[j]').replace('den=ll*r+rr2*l','den=ll*ri+rr2*le').replace('2*(l*v-r*u)/den','2*(le*v-ri*u)/den')
src=src.replace('data=list(test())','data=[]\nfor n in range(10):\n a=np.load("P1384_"+str(n)+".npz");data.append((n,a["X"],a["L"],a["dt"],a["P"]))')
src=src.replace('assert all(np.allclose(d,np.tile(dt,3)) for n,X,L,d,P in data)','').replace('for Q,E in inputs:', 'for case,(Q,E) in enumerate(inputs):\n  h=data[case][3];l=h[:-1,None,None];r=h[1:,None,None]')
exec(src)
z=np.ones(312)
H=[.95,1,1.05];S=[.95**2,.95*1.05,1.05**2]
G=np.empty((3,3,10,3,935))
for i in range(3):
 for j in range(3):G[i,j]=margin(z)
np.save('P1386.npy',G)
with open('P1386.txt','w')as f:
 for q in [G[1,1],G]:
  print(q.reshape(-1,3,935).min((0,2)),np.unique((np.where(q<0)[-1]+1)%312),file=f)








