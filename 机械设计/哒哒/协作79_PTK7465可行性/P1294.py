from pathlib import Path
exec(Path('P1282.py').read_text(encoding='utf-8-sig').split("if __name__")[0])
d=np.load('P1293.npy');p=np.mgrid[-44:17,-43:6,48:89].reshape(3,-1).T
s=np.array([44,43,-48])
if __name__=='__main__':
 with open('P1294.txt','w') as f:
  for e in [[-5,-30,53],[0,-28,54],[4,-30,54]]:
   print(e,d[tuple(s+e)],file=f)
   for r in [3,2.5,2.25,2,1.8,1.5,1]:
    w=route(d,[-23,-7,81],e,r)
    if w:print(r,len(w),w[::4],file=f);break
