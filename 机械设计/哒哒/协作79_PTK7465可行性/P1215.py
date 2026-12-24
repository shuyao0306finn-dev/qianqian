from P1192 import *
d=np.load('P1197_1047_4.npz');X=d['X'];L=d['L'];P=d['P'];dt=d['dt']
B,H,K=mats(X);R=B[:,None]@H@K
a=mv(tr(K),mv(tr(H),mv(tr(B[:,None]),P-X[:,None,:3])-hp)+hp-kp)+kp
f=open('P1215.txt','w')
for i,h in enumerate(full):
 print(i,len(h),h[h[:,2]<.01].shape, h.min(0),h.max(0),file=f)
for k in [0,28,95,136,187,230,258,280,312]:
 print(k,L[k],X[k,:3].round(2),np.degrees(X[k,3:]).round(2),file=f)
 print(a[k].round(2),file=f)
 print([np.linalg.norm((h-a[k,i])@R[k,i,:2].T,axis=1)[(h-a[k,i])@R[k,i,2]<.01].max().round(2) for i,h in enumerate(full)],file=f)
for i in range(4):
 mask=(L[1:]!=i)&(L[:-1]!=i)
 slip=np.linalg.norm(np.diff(P[:,i],axis=0)-mv(R[1:,i],np.diff(a[:,i],axis=0)),axis=1)
 print('slip',i,slip[mask].sum(),slip[mask].max(),file=f)
print('phases',[(g[0].item(),g[-1].item(),L[g[0]].item())for g in np.split(np.arange(312),np.flatnonzero(np.diff(L[:312]))+1)],file=f)
