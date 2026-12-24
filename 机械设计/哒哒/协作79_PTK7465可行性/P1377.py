from pathlib import Path
exec(Path('P1331.py').read_text(encoding='utf-8-sig').split('exec(f)')[0])
a=f.index('  wt=');b=f.index('  err.append',a)
f=f[:a]+'''  rhs=np.r_[R[k,:2],M[k,2]]
  ref=r.copy()
  best=None
  for exp in [1.,.5,.65,.8]:
   wt=np.repeat(ref**exp,2)
   h=(np.linalg.lstsq(A*wt,rhs,rcond=None)[0]*wt).reshape(4,2)
   delta=np.array([0,h[:,0]@p[:,2],h[:,1]@p[:,2]])
   active=ref>1e-8
   rv=ref.copy()
   rv[active]+=np.linalg.lstsq(Q[:,active],delta,rcond=None)[0]
   if rv.min()<-1e-7:continue
   mu=np.max(np.linalg.norm(h,axis=1)/np.maximum(1e-7,rv))
   if best is None or mu<best[0]:best=(mu,h,rv)
  assert best is not None
  _,h,r=best
  loads=np.column_stack([h,r]);B=Rotation.from_rotvec(x[3:6]).as_matrix()
  tk=[]
'''+f[b:]
f=f.replace('   vals.append','   tk.append(abs(t@B@H@a["knee_axis"]))\n   vals.append').replace(' peak=np.max','  total.append([sum(tk),max(tk),np.linalg.norm(R[k,:2])/R[k,2]])\n peak=np.max').replace(' vals=[]',' total=[];vals=[]').replace('dict(reaction_N','dict(totals=np.max(total,axis=0).tolist(),reaction_N').replace('P1331.json','P1377.json')
exec(f)
out={}
full[:]=[v[:1]for v in full]
for n in range(10):
 y=np.load(f'P1374_{n}.npz')
 X,L,h,P=[y[k] for k in ['X','L','dt','P']]
 cache=np.array([fk(x)[0]for x in X])
 for i,q in enumerate([[1,1],[.95,.95],[.95,1.05],[1.05,.95],[1.05,1.05]]):evaluate(str(n)+'_'+str(i),X,L,h*np.tile(q,468),P)
