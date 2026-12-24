from P1242 import *
plan=np.loadtxt('P1247.csv',delimiter=',',skiprows=1)
pairs=sorted(set(map(tuple,plan[:,1:3].astype(int))))
nom[-4:]=0;out={}
src=Path('P1127.py').read_text(encoding='utf-8-sig').split('def evaluate(')[1].split('exec(src[src.index')[0].join(['def force(',''])
src=src.replace("for k,(x,p,l)in enumerate(zip(X,P,L)):","for k in keep:\n  x,p,l=X[k],P[k],L[k]").replace("P1127.json","P1248.json").replace('data=[fk(x)for x in X];C=np.array([u[0]for u in data])','C=allc[ids]')
exec(src)
for n,X,L,dt,P in test():
 X,L=extend(X,L);P=contact(X)[0];allc=solve(X)[0]
 ids=[];dd=[];keep=[]
 for j,i in pairs:
  w,t=index(i,j);keep.extend(range(len(ids)+1,len(ids)+len(w)-1));ids.extend(w);dd.extend(t);dd.append(.1)
 force(n,X[ids],L[ids],np.array(dd[:-1]),P[ids])
