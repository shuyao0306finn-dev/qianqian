from pathlib import Path
ref=Path('../../../动作研究/迈迈/协作82')
def code(n):return (ref/(n+'.py')).read_text(encoding='utf-8-sig')
exec(code("复算").split('res={}; motion={}')[0])
root=Path.cwd()
src=code('倾身修正')
src=src[src.index('from scipy.ndimage'):src.index('    if deg==0.5:')]
src=src.replace("tilt=gaussian_filter1d(sign,4,mode='nearest')*np.deg2rad(deg)",'''u=np.arange(len(X))%312
    def bump(m,w):return np.maximum(0,1-((u-m)/w)**2)**3
    tilt=np.deg2rad(-.16*bump(43,26)-.24*bump(130,23)+.085*bump(173,27)+.28*bump(278,26))''')
exec(src+'''
    np.savez_compressed(f'P1124_{tag}_{run}.npz',X=q,P=ground,L=L,dt=dt/.82)
    return [float(abs(np.degrees(q[:,8:10])).max()),float(np.max(abs(ground[stance_mask,2]))) if False else float(np.max(abs(ground[:,:,2][np.arange(4)[None,:]!=L[:,None]]))),float(abs(foot(q,attached)-P).max())]
''')
report={}
for i,j in itertools.product([1047,1046],[1,0,2,3,4]):
 report[f'{i}_{j}']=evaluate(i,j,0)
 Path('P1124.json').write_text(json.dumps(report))
