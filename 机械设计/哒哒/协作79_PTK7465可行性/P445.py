from pathlib import Path
exec(Path('P438.py').read_text(encoding='utf-8-sig').split("D=json.loads")[0])
d=json.loads(Path('P441path.json').read_text());r=json.loads(Path('P441.json').read_text());X=np.array(d['X']);R=np.array(r['normals'])
out=[]
for k in [i*248+j for i in range(4)for j in (64,172)]:
 x=X[k];p=coords(x,sole(x,full));B,H,K=mats(x)
 a=[]
 for j in range(4):
  knee=B@(hp[j]+H[j]@(kp[j]-hp[j]))+x[:3]
  a.append(np.cross(B@H[j]@ka[j],p[j]-knee)[2]/1000)
 A=np.vstack([np.ones(4),p[:,:2].T]);v=np.linalg.svd(A)[2][-1]
 delta=R[k:k+13]-R[k]
 # required change in vertical reaction in redundant direction ignoring inertia
 J=np.array(a);vJ=J*v;alpha=delta@v
 test=[]
 for stiff in [1,2,4]:
  q=-np.outer(alpha,vJ)/stiff
  response=-stiff*(q@vJ)/(vJ@vJ)
  test.append(dict(K=stiff,peak_deg=np.degrees(abs(q).max()),residual_N=abs(np.outer(response,v)-delta).max(),err_02deg_N=stiff*np.radians(.2)*sum(abs(vJ))*max(abs(v))/(vJ@vJ)))
 out.append(dict(frame=k+1,pose_change=abs(X[k:k+13]-x).max(),lever_m=a,deltaN=delta[-1].tolist(),tests=test))
save('P445.json',out)
