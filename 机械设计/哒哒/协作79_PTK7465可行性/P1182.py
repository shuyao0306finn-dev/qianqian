from pathlib import Path
exec(Path('P1177.py').read_text(encoding='utf-8-sig').split("r={}")[0])
from scipy.spatial import ConvexHull
d=np.load("P1124_1047_1.npz");m=759;X=d['X'][m];P=d['P'][m];idx=np.where(np.arange(4)!=d['L'][m])[0]
h=ConvexHull(P[idx,:2]);n=h.equations[0,:2];pair=idx[h.simplices[0]];B=R.from_rotvec(X[3:6]).as_matrix()
out=dict(pair=pair.tolist(),n=n.tolist())
for deg in [.25,.5,.75,1]:
 res=[]
 for i in pair:
  ax=axes[i];H=R.from_rotvec(X[i+6]*np.array(ax['hip_axis'])).as_matrix()
  p=np.array(ax['hip_mm']);u=np.array(ax['knee_mm'])-p;loc=B.T@(P[i]-X[:3])-p
  vals=[]
  for dh,dk in itertools.product([-1,1],repeat=2):
   y=R.from_rotvec(np.deg2rad(deg*dk)*np.array(ax['knee_axis'])).as_matrix()
   t=R.from_rotvec(np.deg2rad(deg*dh)*np.array(ax['hip_axis'])).as_matrix()
   dp=B@(t@(H@y@H.T@(loc-H@u)+H@u)-loc)
   vals.append([float(-n@dp[:2]),float(dp[2]),dh,dk])
  res.append(max(vals))
 out[deg]=res
Path("P1182.json").write_text(json.dumps(out))
