from pathlib import Path
# Reuse only calculation functions from 迈迈 协作82. Results are local.
ref=Path('../../../动作研究/迈迈/协作82')
def code(n):return (ref/(n+'.py')).read_text(encoding='utf-8-sig')
exec(code("复算").split('res={}; motion={}')[0])
root=Path.cwd()
geo=read('P1061.json')
wire=ids[1]
rows.pop(wire);ids=[ids[0]]
for n,(v,p) in read("P1110mesh.json").items():
 if n.startswith(("P316","P289")):row=next(a for a in rows if a['name']==n)
 else:
  row=dict(name=n,group='body' if 'Post' in n else 'hip_'+n[-1]);rows.append(row)
 row.update(mass_g=[.001116*v,.001364*v],center_mm=p)
for a in rows:
 if a['name'].startswith('HW_11'):
  i=['FL','FR','RR','RL'].index(a['name'].split('_')[4]);a['center_mm']=(np.array(geo['axes'][i]['hip_mm'])+[0,5.6,-15.875]).tolist()
z=np.array(read('P1081zones.json')[1:]);zones=np.vstack([[9.91,8.55,52.94],[0,-15,45],[0,0,62],(z[:8,:3]+z[8:,:3])/2])
for k,(p,w) in enumerate(zip(zones,[[1.6,2.2],[3,8],[2,6]]+[[1,2.5]]*8)):
 rows.append(dict(name='W'+str(k),mass_g=w,center_mm=p.tolist(),group='body'))
rows.append(dict(name='aux_option',mass_g=[0,3.8],center_mm=read('P1081zones.json')[0][:3],group='body'))
lo,hi=np.array([r['mass_g']for r in rows]).T
exec(code("挥钳").split('assert geo')[1].split('full=')[0] if False else code("挥钳")[code("挥钳").index("full="):].split("res={}")[0])
out={}
def evaluate(n,X,L,dt,P=None):
 centers=[];pp=[]
 for x in X:
  c,p=fk(x);centers.append(c);pp.append(p)
 C=np.array(centers)
 if P is None:P=np.array(pp)
 E=edges(P,L)
 stat=margins(C,E,X,dt,0,[2])
 r=dict(static=summarize(stat),dynamic=summarize(margins(C,E,X,dt,1,[2])),battery1=summarize(margins(C,E,X,dt,1,[1])),halfSpeed=summarize(margins(C,E,X,dt,.25,[2])),peakVel=float(abs(np.diff(np.degrees(X[:,6:]),axis=0)/dt[:,None]).max()))
 # conservative braking instant at every time, local speed derivative -1/T
 for T in (.15,.3,.6):
  src=code("复算").split("def margins")[1].split("def summarize")[0]
  exec('def brake'+src.replace('acc(p,dt)*scale','acc(p,dt)*scale-np.gradient(p,np.r_[0,np.cumsum(dt)],axis=0)/'+str(T)),globals())
  r['brake'+str(T)]=summarize(brake(C,E,X,dt,1,[2]))
 out[n]=r
 Path('P1125.json').write_text(json.dumps(out,indent=1))
Path('P1125mass.json').write_text(json.dumps(dict(grams=[lo.sum(),nom.sum(),hi.sum()],center=np.average(cg,0,nom).tolist(),parts=rows)))
for side,a in enumerate(read('P348.json')):
 tilt=np.array([np.zeros(14).tolist()]+a['tilt']);wave=np.array([o['pose']for o in a['wave']])
 X=np.vstack([tilt,np.tile(wave[1:],(3,1)),tilt[-2::-1]])
 L=np.r_[np.full(len(tilt),-1),np.tile(np.full(len(wave)-1,side),3),np.full(len(tilt)-1,-1)]
 evaluate('wave'+str(side),X,L,np.full(len(X)-1,.05))
for f in sorted(Path.cwd().glob("P1124_*.npz")):
 d=np.load(f);evaluate(f.stem,d['X'],d['L'],d['dt'],d['P'])


