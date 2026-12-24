from P1280 import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from pathlib import Path
def route(dist,start,end,r):
 ids=np.arange(d.size).reshape(d.shape);E=[]
 for i in range(3):
  u,v=np.moveaxis(ids,i,0)[:-1].ravel(),np.moveaxis(ids,i,0)[1:].ravel()
  c=np.minimum(dist.ravel()[u],dist.ravel()[v]);mask=c>=r
  E.append((u[mask],v[mask],1+.3/(c[mask]-r+.12)))
 u,v,w=map(np.concatenate,zip(*E))
 A=coo_matrix((w,(u,v)),shape=(d.size,d.size)).tocsr()
 j=ids[tuple(s+start)];k=ids[tuple(s+end)]
 cost,prev=dijkstra(A,indices=j,directed=False,return_predecessors=True)
 if not np.isfinite(cost[k]):return []
 q=[k]
 while k!=j:k=prev[k];q.append(k)
 return p[q[::-1]].tolist()
if __name__=='__main__':
 with open('P1282.txt','w') as f:
  for a,b in [([27,-7,81],[13,-26,79]),([-1,-26,79],[-41,-14,80]),([-23,-7,81],[-1,-26,79])]:
   for r in [2,1.75,1.5,1.25,1]:
    w=route(d,a,b,r)
    if w:
     print(r,len(w),w[::5],file=f);break
