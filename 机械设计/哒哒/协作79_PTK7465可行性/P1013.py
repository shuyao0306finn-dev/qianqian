from pathlib import Path
def use(n):return Path(f'P{n}.py').read_text(encoding='utf-8-sig')
exec(use(1005).split("if __name__")[0])
dt=np.array(rd('P1012')['0.15']['dt'])
met,res,tr=calc(dt)
put('P1013',dict(metric=met,scenarios=res))
np.savez_compressed('P1013_v.npz',dt=dt,force=np.array([x[0]for x in tr]),da=np.array([x[1]for x in tr]))
for n in (1007,1006):
 exec(use(n).split("if __name__")[0].replace('P1005_', 'P1013_').replace('P'+str(n)+'_', 'P'+str(n+8)+'_'))
 check('v')
