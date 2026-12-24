from pathlib import Path
import traceback,sys
i=int(sys.argv[1]);mode=[(.035,.035),(.04,.055),(.025,.04),(.05,.05),(-.04,-.04)][i]
pref=f'P579v{i}'
insert="""for j,bias in enumerate(%s):
 p=full[j];p[:,2]+=bias*np.clip((abs(p[:,0])-69)/12,0,1)*np.clip(1-p[:,2]/3,0,1)
"""%str(mode)
s=Path("P526.py").read_text(encoding="utf-8-sig").replace('P526',pref).replace('out=[]',insert+'out=[]')
exec(s)
s=Path('P527.py').read_text(encoding='utf-8-sig').replace('P526',pref).replace('P527',pref+'dyn').replace('for case in',insert+'for case in')
exec(s)
