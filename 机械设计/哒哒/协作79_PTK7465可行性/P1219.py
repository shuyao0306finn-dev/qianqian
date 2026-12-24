from pathlib import Path
exec(Path('P1209.py').read_text(encoding='utf-8-sig').split('assert len(list(batch()))')[0])
classes={'OLED':['E01_'],'S2':['E03_','E04_'],'S3':['E05_','E06_'],'speaker':['E07_'],'switch':['E08_','E09_'],'fuse':['E10_','E11_'],'terminal':['E12_','E13_','E14_','E15_'],'DFR':['E16_'],'battery':['E02_'],'MG':['HW_11_']}
grp={k:np.array([r['name'].startswith(tuple(p)) for r in rows])for k,p in classes.items()}
def calc(n,X,L,dt,P):
 C=np.array([fk(x)[0]for x in X]);B=Rotation.from_rotvec(X[:,3:6]).as_matrix()
 if P is None:P=np.array([fk(x)[1]for x in X])
 E=edges(P,L);D=E.copy();D[:,:,2]+=1.5
 for st in (0,1,2):
  def M(p):
   a=acc(p,dt)*(st!=2)+[0,0,9806.65]
   if st:a-=np.gradient(p,np.r_[0,np.cumsum(dt)],axis=0)/.3
   q=p[:,:,:2]*a[:,:,2:]-p[:,:,2:]*a[:,:,:2]
   return -(D[:,:,:2]@q.transpose(0,2,1)+D[:,:,2:]*a[:,None,:,2])/9806.65/nom.sum()
  A=M(C)
  for i,o in enumerate(rows):
   k=o['name']
   if not k.startswith(('E02','W')):continue
   z=corners*(2 if k.startswith('E02') else ([25,25,10]if k=='Wout' else 6))
   if k=='W1':z=np.vstack([z,z+[-3,15,3]])
   A[:,:,i]=M(C[:,i:i+1]+z@B.transpose(0,2,1)).min(2)
  f=A*np.where(A>0,lo,hi)
  diff=A*nom-f
  a=f.sum(2);g=np.stack([diff[:,:,v].sum(2)for v in grp.values()],axis=-1)
  j=a.argmin();out[n+'_'+str(st)]=[a.min(),int(j//4),(a+g.sum(2)).min(),dict(zip(grp,g.reshape(-1,len(grp))[j].tolist()))]
  hist.append(np.c_[a.ravel(),g.reshape(-1,len(grp))])
hist=[]
for args in batch():calc(*args)
h=np.vstack(hist);v=h[:,0].copy();ranking=[];keys=list(grp)
for j in range(len(keys)):
 c=np.array([(v+h[:,k+1]).min() if keys[k] else -1e6 for k in range(len(keys))]);k=c.argmax();ranking.append([keys[k],c[k]]);keys[k]=None;v+=h[:,k+1]
Path('P1219.json').write_text(json.dumps([ranking,out],indent=1))
