from pathlib import Path
exec(Path('P441.py').read_text(encoding='utf-8-sig').split('XX=')[0])
d=json.loads(Path('P512.json').read_text());X=np.array(d['X']);L=np.array(d['leg'])
out={}
for i in range(4):
 s=np.array([sole(x,full)[:2,0]for x,l in zip(X,L) if l==i])
 out[i]=[np.min(abs(s),0).tolist(),np.max(abs(s),0).tolist(),(abs(s)>78).sum(0).tolist(),len(s)]
save('P545.json',out)
