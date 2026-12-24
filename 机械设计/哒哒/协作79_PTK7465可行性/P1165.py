from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
from pathlib import Path
exec(Path('P1110.py').read_text(encoding='utf-8-sig').split('frames=rd')[1].split('f=frames')[0].join(['frames=rd','']).replace('P1110_','P1165_'))
exec('def point'+Path('P1110.py').read_text(encoding='utf-8-sig').split('def point')[1].split('point((0')[0])
for o in s.objects:
 if o.name.startswith(('S71','Visual','E08','E09','E17','E18')):o.hide_render=True
point((0,0,48),(.08,-.31,1),237);pic("wire")
for o in s.objects:
 if o.type in ['MESH','CURVE'] and not o.name.startswith(('P300','A82_Post','P289_5','A82_Hip2','A82_Drive2','A82_Tie2','A82_Center2','A82_Bolt2','A82_Cap2','P20_PTK_2_BODY')):o.hide_render=True
point((-48,25,50),(-1,-.6,1),87);pic("in")
for o in s.objects:
 if o.type=='MESH' and not o.hide_render and not o.name.startswith(('P300','A82_Post')):o.matrix_world=Matrix.Translation((0,0,27))@o.matrix_world
point((-48,25,62),(-1,-.6,.62),121);pic("up")


