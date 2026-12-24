from pathlib import Path
def execute(k,changes):
 s=Path(f'P{k}.py').read_text(encoding='utf-8-sig')
 for a,b in changes:s=s.replace(a,b)
 exec(s,dict(__file__=__file__))
execute(520,[('P512','P701'),('P513','P702'),('P515','P704'),('P520','P716'),('521+number','717+number'),('solve(110)','solve(62)'),('if g<worst:', 'if number in [3,4] and ss==(1,1,-1,1) and ee==(1,1,-1,-1):'),('  save(\'P\'+str(717+number)',"  if number<3:continue\n  save('P'+str(717+number)")])
execute(526,[('P512','P701'),('P526','P722'),('521,526','720,722')])
execute(527,[('P526','P722'),('P527','P723'),('521,526','720,722'),('110**2','62**2')])
