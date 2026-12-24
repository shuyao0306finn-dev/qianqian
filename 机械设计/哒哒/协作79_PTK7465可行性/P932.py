from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
r={};trees={o:geo(o)for o in obs}
def gap(a,b):
 best=1000
 for x,y in [(a,b),(b,a)]:
  for v in list(x.data.vertices)[::max(1,len(x.data.vertices)//4000)]:
   p=x.matrix_world@v.co
   d=trees[y].find_nearest(p,best)[3]
   if d!=None:best=min(best,d)
 r[a.name+' / '+b.name]=round(best,5)
for i,name in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 a=D[name];o=D[['P289_2','P170_FrontLower_1','P316_Rear_2','P316_Rear_3'][i]]
 h=next(j for j in obs if 'HornPlan' in j.name and j.name.endswith(str(i)))
 w=next(j for j in obs if j.name.startswith('HW_11') and ['FL_PosX','FR_NegX','RR_NegX','RL_PosX'][i]in j.name)
 gap(w,a);gap(h,o);gap(w,D['P300_Joined']);gap(w,D['S71_UpperShell_InternalSeat_CandidateA'])
for a,b in [('E10_fuse_holder.002','C71_Fuse_RearKeeper'),('E16_DFR0753_motor','C71_DFR_motor_RearKeeper'),('E16_DFR0753_logic','C71_DFR_logic_RearKeeper')]:gap(D[a],D[b])
Path('P932.json').write_text(json.dumps(r))
