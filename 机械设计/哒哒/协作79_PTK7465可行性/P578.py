from pathlib import Path
exec(Path('P441.py').read_text(encoding='utf-8-sig').split("XX=")[0])
out={}
for ca in [521,522,523,524,525]:
 d=json.loads(Path(f'P526_{ca}.json').read_text());X=np.array(d['X']);L=d['leg']
 S=[]
 for k,x in enumerate(X):
  ms=mats(x);row=[k,L[k]]
  for i in [0,1]:
   p=full[i];z=fk(p,i,x,ms)[:,2]
   ids=abs(p[:,0])<75
   row+=[float(min(z[~ids])-min(z[ids]))]
  S.append(row)
 a=np.array(S);out[ca]={}
 for i in [0,1]:
  for l in range(4):
   if i==l:continue
   v=a[a[:,1]==l,i+2]
   out[ca][str(i)+'for'+str(l)]=np.percentile(v,[0,10,50,90,100]).round(4).tolist()
save('P578.json',out)
