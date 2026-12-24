from pathlib import Path
import traceback
try:
 src=Path('P446.py').read_text(encoding='utf-8-sig')
 src=src[:src.index('d=json.loads')]+"""
out=[]
for step,ff,mode in [(i,0,.5) for i in range(470,478)]:
 d=json.loads(Path('P460path.json').read_text());trace=json.loads(Path(f'P{step}trace.json').read_text())
 Y=np.array(d['X']);Y[:,10:]+=np.radians(trace['angle_change'])
 legs=np.where(np.min(trace['force'],1)<1e-7,np.argmin(trace['force'],1),-1)
 r=dict(path=[dict(x=x,leg=l) for x,l in zip(Y[1:],legs[1:])])
 rec=[Y[0].tolist()];deviation=[]
"""+src[src.index(' gaps=[];'):]
 src=src.replace('if (k+1)%248 in (64,172):','if legs[k]>=0 and legs[k+1]<0:').replace('leg=2 if (k+1)%248==64 else 3','leg=legs[k]').replace('prev=np.zeros(14)','prev=Y[0].copy()').replace('   prev=x','   rec.append(x.tolist());prev=x\n   if d["leg"][k+1]>=0:deviation.append(pp[d["leg"][k+1],2])').replace("out.append(dict(width","save(f'P478_{step}.json',dict(X=rec,leg=legs.tolist(),hp=d['hp'],kp=d['kp']))\n out.append(dict(planned=min(deviation),width").replace("'P446.json'","'P478.json'")
 exec(src.replace('np.radians(step/2)','0.0'))
except:Path('P478err.txt').write_text(traceback.format_exc())


