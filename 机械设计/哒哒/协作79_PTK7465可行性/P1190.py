from pathlib import Path
ref=Path('../../../动作研究/迈迈/协作82')
def code(n):return (ref/(n+'.py')).read_text(encoding='utf-8-sig')
exec(code('复算').split('res={}; motion={}')[0])
root=Path.cwd()
geo=read('P1061.json')
rows=read('P1184mass.json')['parts']
ix={r['name']:i for i,r in enumerate(rows)}
ids=[ix['E02_battery_2S']]
assert rows.pop()['name']=='aux_option'
for n,p,w in [('board+support',[-5.5,13,75],[4.8,6.8]),('Win',[-2.75,-8.5,61.5],[1.42,3.26]),('Wout',[-5.5,13,68],[1.42,3.26]),('Wstrain',[-5.5,13,75],[.5,1.5])]:
 rows.append(dict(name=n,group='body',center_mm=p,mass_g=w))
lo,hi=np.array([r['mass_g'] for r in rows]).T
exec(code('挥钳').split('full=',1)[1].split('res={}')[0].join(['full=','']))
mass=dict(grams=[lo.sum(),nom.sum(),hi.sum()],center=np.average(cg,0,nom).tolist(),parts=rows)
Path('P1190mass.json').write_text(json.dumps(mass))
out={}
fn=Path('P1127.py').read_text(encoding='utf-8-sig')
exec(fn[fn.index('def evaluate('):fn.index('exec(src[src.index')].replace('P1127.json','P1190load.json'))
loadcheck=evaluate
def motions():
 for side,a in enumerate(read('P348.json')):
  tilt=np.array([np.zeros(14).tolist()]+a['tilt']);wave=np.array([o['pose']for o in a['wave']])
  X=np.vstack([tilt,np.tile(wave[1:],(3,1)),tilt[-2::-1]])
  L=np.r_[np.full(len(tilt),-1),np.tile(np.full(len(wave)-1,side),3),np.full(len(tilt)-1,-1)]
  yield 'wave'+str(side),X,L,np.full(len(X)-1,.05),None
 for f in sorted(Path.cwd().glob('P1124_*.npz')):
  d=np.load(f);yield f.stem,d['X'],d['L'],d['dt']/np.load('P1184.npz')['speed'],d['P']
def run():
 for args in motions():loadcheck(*args)
if __name__=='__main__':run()
