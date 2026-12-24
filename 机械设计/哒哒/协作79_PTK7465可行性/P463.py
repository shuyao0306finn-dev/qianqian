from pathlib import Path
import traceback
try:
 exec(Path('P441.py').read_text(encoding='utf-8-sig').split("XX=")[0])
 d=json.loads(Path('P441path.json').read_text())
 X=np.array(json.loads(Path('P458changes.json').read_text())['X']);L=d['leg']
 save("P460path.json",dict(X=X.tolist(),leg=L,hp=d['hp'],kp=d['kp']))
 a=[]
 for x in X:
  p=coords(x,sole(x,full));B,H,K=mats(x)
  j=[np.cross(B@H[i]@ka[i],p[i]-B@(hp[i]+H[i]@(kp[i]-hp[i]))-x[:3])[2]/1000 for i in range(4)]
  v=np.linalg.svd(np.vstack([np.ones(4),p[:,:2].T]))[2][-1]
  a.append(p.tolist())
  save('P463feet.json',a)
except:Path('P463err.txt').write_text(traceback.format_exc())
