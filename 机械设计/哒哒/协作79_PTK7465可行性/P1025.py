from pathlib import Path
exec(Path('P1024.py').read_text(encoding='utf-8-sig').split('r={}')[0])
d=dict(np.load('P1015_v_1.npz'))
z=robust(d); d['dt']*=10000; y=robust(d)
t=rd("P880")['tag']
f=np.load('P1013_v.npz')
with open('P1025.txt','w',encoding='utf8')as h:
 for i in range(754,774):
  print(i,i-624,t[i],round(z[i].min(),2),round(y[i].min(),2),np.round(d['P'][i,:,2],3), np.round(f['force'][1,i-624],3),np.round(f['force'][0,i-624],3),file=h)
 for r,w in zip(rows,nom):
  if w>15:print(r['name'],w,file=h)
