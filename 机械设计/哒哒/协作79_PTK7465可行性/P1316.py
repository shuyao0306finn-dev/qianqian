from pathlib import Path
exec(Path('P1242.py').read_text(encoding='utf-8-sig').split('if __name__')[0])
exec(Path('P1272.py').read_text(encoding='utf-8-sig').split('Path(\'P1272mass')[0])
cg[-4:]=np.array(json.loads(Path('P1311mass.json').read_text())[0])
import P1192
assert [o['name']for o in rows]==[o['name']for o in P1192.rows]
P1192.cg[:]=cg
plan=np.loadtxt('P1281.csv',delimiter=',',skiprows=1)
pairs=sorted(set(map(tuple,plan[:,1:3].astype(int))))
M=[]
for args in test():
 v,z=check(*args);M.append(v)
r=np.min(M,0)
np.savetxt('P1316.csv',np.c_[pairs,r],delimiter=',',header='brake,hold,without_kit_mm,ubec_mm',comments='')
Path('P1316.txt').write_text(str([r.min(0),pairs[r[:,1].argmin()],(r[:,1]<.66).sum(),len(pairs),r.max(0)]))

