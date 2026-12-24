from P1190 import *
fn=Path('P1126.py').read_text(encoding='utf-8-sig')
fn=fn[fn.index('def evaluate('):fn.index('exec(src[src.index')]
a=fn.index('   alt=');b=fn.index('   t=V',a)
fn=fn[:a]+'''   alt=[]
   for j,i in enumerate(idx):
    name=rows[i]['name']
    shifts=corners*(2 if j==0 else ([25,25,10] if name=='Wout' else 6))
    if name=='W1' and wide:shifts=np.vstack([shifts,shifts+[-3,15,3]])
    alt.append(coeff(C[:,i:i+1]+shifts@B.transpose(0,2,1)))
'''+fn[b:]
exec(fn.replace('(3,6)','(6,)').replace('P1126.json','P1191.json'))
base=lo.copy()
for wide in [False,True]:
 if wide:
  for j,r in enumerate(rows):
   if r['name'].startswith(('HW_11','P20_PTK_')):lo[j]-=2.5
 for n,X,L,dt,P in motions():evaluate(('wide_' if wide else 'kit_')+n,X,L,dt,P)
