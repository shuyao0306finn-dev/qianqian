from pathlib import Path
exec(Path('P1303.py').read_text(encoding='utf-8-sig').split('out={}')[0].replace("split('pts=np.mgrid')[0]","split('pts=np.mgrid')[0]"))
for k,b,l,u in objs:
 if k.startswith('E02'):break
for y in [0,.4,.8,1.2,1.6,2,-.4]:
 t,v=box((l+u)/2+[0,y,0],u-l-.01)
 print(y,[name for name,j,_,_ in objs if name!=k and t.overlap(j)])
