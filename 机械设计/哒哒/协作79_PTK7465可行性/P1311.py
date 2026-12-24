from pathlib import Path
exec(Path('P1272.py').read_text(encoding='utf-8-sig').split("Path('P1272mass")[0])
def wc(file):
 segments=[np.array(p)for p in json.loads(Path(file).read_text())]
 return np.average(np.vstack([(x[1:]+x[:-1])/2 for x in segments]),axis=0,weights=np.concatenate([np.linalg.norm(np.diff(x,axis=0),axis=1)for x in segments]))
cg[-3]=wc('P1297.json');cg[-2]=wc('P1285.json')
cg[-4]=([2,-7,81]*np.array(11)+np.array([4,-7,75])*2)/13
Path('P1311mass.json').write_text(json.dumps([cg[-4:].tolist(),np.average(cg,0,nom).tolist()]))
out={}
exec(fn.replace('(3,6)','(6,)').replace('P1126.json','P1311.json').replace("('now','optional')","('optional',)"))
for args in list(motions())[:2]+list(test()):evaluate(*args)
