from pathlib import Path
exec(Path('P438.py').read_text(encoding='utf-8-sig').split("r=json.loads((folder/'P436_2")[0].replace("normals=normals if fps==90 else []","normals=normals,torques=np.array(joint).tolist()"))
XX=[];LL=[];audits=[]
for key in ['P440_1','P436_2','P436_2','P439_2']:
 r=json.loads(Path(key+'.json').read_text());x,l=phases(r)
 audits.append(audit(r)['audit'])
 if XX:
  x[:,:3]+=XX[-1][:3]
  assert abs(x[0]-XX[-1]).max()<.00001
  x=x[1:];l=l[1:]
 XX.extend(x);LL.extend(l)
X=np.array(json.loads(Path('P453changes.json').read_text())['X']);dy=15
save('P454path.json',dict(X=X.tolist(),leg=LL,hp=hp.tolist(),kp=kp.tolist(),audit=audits))
res=runbench(X,LL,90,False)
res['mm_s']=abs(X[-1,1]-X[0,1])/res['sec']
save('P454.json',res)



