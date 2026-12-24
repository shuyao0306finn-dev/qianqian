from pathlib import Path
s0=Path('P1209.py').read_text(encoding='utf-8-sig').split('assert len(list(batch()))')[0].replace('P1209mass','P1221mass').replace("P1197_*.npz","P1220_*_1.npz").replace("P1209.json","P1221.json")
exec(s0)
assert len(list(batch()))==12
src=Path('P1126.py').read_text(encoding='utf-8-sig')
m=fn[fn.index('   t=V@'):fn.index(' out[n]=')]
fn=fn[:fn.index('   t=V@')]+'''   for label in ('now','optional'):
    ll=lo.copy();hh=hi.copy()
    if label=='now':ll[-4:]=0;hh[-4:]=0
'''+''.join(' '+k+'\n'for k in m.replace('hi,lo','hh,ll').replace("report[f'{wire}_{stage}']","report[f'{label}_{stage}']").splitlines())+fn[fn.index(' out[n]='):]
exec(fn.replace('(3,6)','(6,)').replace('P1126.json','P1221.json'))
out={}
for args in batch():evaluate(*args)
exec(Path('P1127.py').read_text(encoding='utf-8-sig').split('def evaluate(')[1].split('exec(src[src.index')[0].join(['def force(','']).replace('P1127.json','P1221load.json'))
out={}
for k in ['optional','now']:
 if k=='now':nom[-4:]=0
 for n,*a in batch():force(k+n,*a)
