from P1233 import *
# Preserve all joint angles. Change segment durations only.
ratio=profile(.48,.20,.11)
def test():
 for n,X,L,dt,P in D:
  yield n,X,L,dt*ratio,P
if __name__=='__main__':
 np.savez('P1234.npz',ratio=ratio,dt=D[0][3]*ratio)
 exec(fn.replace('(3,6)','(6,)').replace('P1126.json','P1234.json').replace('P1227.json','P1234.json').replace('P1221.json','P1234.json'))
 out={}
 for args in test():evaluate(*args)
 exec(Path('P1127.py').read_text(encoding='utf-8-sig').split('def evaluate(')[1].split('exec(src[src.index')[0].join(['def force(','']).replace('P1127.json','P1234load.json'))
 out={};nom[-4:]=0
 for args in test():force(*args)
