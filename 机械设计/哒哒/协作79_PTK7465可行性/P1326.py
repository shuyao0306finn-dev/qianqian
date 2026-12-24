from pathlib import Path
src=Path('P1321.py').read_text(encoding='utf-8-sig').split('one=np.ones')[0]
exec(src.replace('C=solve(X)[0]','C=np.array([fk(x)[0] for x in X])').replace("inputs,idx,starts=calc","full[:]=[v[:1] for v in full]\ninputs,idx,starts=calc"))
z=np.load('P1322.npy')
with open('P1326.txt','w')as f:
 for r in [0,.001,.005,.01,.02,.05]:
  worst=np.full((3,),np.inf)
  for a,b in ([(0,0)] if r==0 else [(-1,-1),(-1,1),(1,-1),(1,1)]):
   g=margin(z*(1+r*np.tile([a,b],156)))
   worst=np.minimum(worst,g.min((0,2)))
  print(r,worst,file=f,flush=True)
 print('dt',np.percentile(dt*z,[0,50,100]),file=f)
