from P1242 import *
import P1242 as mod
orig=np.loadtxt('P1243_0.csv',delimiter=',',skiprows=1)
pairs=set()
for k,j,i,*_ in orig:
 k=int(k)
 if i<=k+1:continue
 for p in [k+1,k+2,k+3,k+4,k+6,k+8]:
  if p>=i:continue
  if any(a<=p%312<=b for a,b in [(8,26),(84,90),(142,151),(167,171),(221,227),(286,289)]):
   if T[p]-T[k]>=.017:pairs.add((k,p))
mod.pairs=sorted(pairs)
o={'pairs':mod.pairs,'cases':{}}
for args in test():
 v,z=check(*args);o['cases'][args[0]]=[v.tolist(),z.tolist()]
 Path('P1244.json').write_text(json.dumps(o))
