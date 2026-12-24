from pathlib import Path
import traceback
try:
 exec(Path('P441.py').read_text(encoding='utf-8-sig').split("XX=")[0])
 d=json.loads(Path('P441path.json').read_text())
 X=np.array(json.loads(Path('P493changes.json').read_text())['X']);L=d['leg']
 save("P494path.json",dict(X=X.tolist(),leg=L,hp=d['hp'],kp=d['kp']))
 a=[]
 for x in X:
  p=coords(x,sole(x,full));B,H,K=mats(x)
  j=[np.cross(B@H[i]@ka[i],p[i]-B@(hp[i]+H[i]@(kp[i]-hp[i]))-x[:3])[2]/1000 for i in range(4)]
  v=np.linalg.svd(np.vstack([np.ones(4),p[:,:2].T]))[2][-1]
  a.append([j,v.tolist(),(p[:,2]/1000).tolist()])
 save('P494geom.json',a)
 for rate in (105,):
  r=runbench(X,L,rate,False);r['mm_s']=15/r['sec']
  save('P494_'+str(rate)+'.json',r)
 Path('P494err.txt').write_text('done')
except:
 Path('P494err.txt').write_text(traceback.format_exc())



