from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
exec(Path('P1110.py').read_text(encoding='utf-8-sig').split('frames=rd')[1].split('f=frames')[0].join(['frames=rd','']).replace('P1110_','P1146_'))
for o in s.objects:
 if o.type in ['MESH','CURVE'] and not o.name.startswith(('P300','A82_Post')):o.hide_render=True
exec('def point'+Path('P1110.py').read_text(encoding='utf-8-sig').split('def point')[1].split('point((0')[0])
point((0,0,45),(.08,-.31,1),211);pic("base")
