from scipy.ndimage import label
import numpy as np
D=np.load('P1279.npy')
p=np.mgrid[-43:44,-36:23,65:88].reshape(3,-1).T
s=np.array([43,36,-65])
def box(c,w):return np.linalg.norm(np.maximum(0,abs(p-c)-np.array(w)/2),axis=1).reshape(D.shape)
ring=box([6,-24,74],[9,16,16]);plug=box([-30,-14,80],[16,5,4])
d=np.minimum(D,np.minimum(ring,plug))
if __name__=='__main__':
 with open('P1280.txt','w') as f:
  for r in [2.5,2,1.5,1.25,1,.8]:
   l,n=label(d>=r)
   pts=[[27,-7,81],[-23,-7,81],[14,-24,74],[-2,-24,74],[-19,-14,80],[-41,-14,80]]
   print(r,[(round(float(d[tuple(s+t)]),2),int(l[tuple(s+t)])) for t in pts],file=f)
   for c in [ring,plug]:
    near=(c>=r)&(c<=r+1.1)
    print(np.unique(l[near],return_counts=True)[0][:12],file=f)
