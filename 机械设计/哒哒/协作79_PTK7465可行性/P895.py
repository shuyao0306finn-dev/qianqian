from pathlib import Path
s=Path('P893.py').read_text(encoding='utf-8-sig')
s=s.replace("s.frame_set(k)","s.frame_set(k);pose=D['P20_BodyPose'].matrix_world.inverted()").replace("b.transform(o.matrix_world)","b.transform(pose@o.matrix_world)").replace("o.matrix_world@Vector(v)","pose@o.matrix_world@Vector(v)").replace("auditdata={};","pose=D['P20_BodyPose'].matrix_world.inverted();auditdata={};").replace('P893.json','P895all.json').replace('P894.json','P895.json').replace(' if k>313:continue','')
exec(s)
