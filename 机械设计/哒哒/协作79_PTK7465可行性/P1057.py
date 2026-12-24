from pathlib import Path
exec(Path('P1045.py').read_text(encoding='utf-8-sig').split('met,res,tr=')[0])
F,total,b,N,bot,top,R=state(dt)
src=use(1003);src=src[src.index('def angles'):src.index('def metrics')]
fx=[]
exec(src.replace("mu.append","fx.append(fxy.tolist());mu.append"))
angles(R,F,total)
put('P1057forces',dict(normals=R.tolist(),fx=fx))
code=use(996).replace('P861.json','P1045.json').replace('P865trace','P1057forces').replace('40.02','37.02').replace('for x,R in zip(X,N):',"for (x,R),f in zip(zip(X,N),json.loads(Path('P1057forces.json').read_text())['fx']):")
for key in ['P1057','P1058']:
 if key=='P1058':code=code.replace('[0,0,R[i]]','[*f[i],R[i]]')
 for ref,n in [('P990',key+'a'),('P994',key+'b')]:
  exec(code.replace('P994',ref).replace('P996',n),dict(__file__=__file__))
 exec(use(1020)[use(1020).index('r={}'):].replace('P1020',key))
