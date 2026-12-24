from pathlib import Path
exec(Path('P1311.py').read_text(encoding='utf-8-sig').split("Path('P1311mass")[0])
f=Path('P1127.py').read_text(encoding='utf-8-sig')
f=f[f.index("def evaluate("):f.index("exec(src[src.index")].replace('P1127.json','P1331.json').replace("data=[fk(x)for x in X];C=np.array([u[0]for u in data])","C=cache")
exec(f)
out={}
full[:]=[v[:1] for v in full]
z=np.tile(np.load('P1329.npy'),3)
for n,X,L,dt,P in test():
 cache=np.array([fk(x)[0] for x in X])
 for label,h in [('trial',dt*z)]+[('jit'+str(i),dt*z*np.tile(q,468)) for i,q in enumerate([[.95,.95],[.95,1.05],[1.05,.95],[1.05,1.05]])]:evaluate(label+n,X,L,h,P)



