from pathlib import Path
import traceback
try:
 src=Path('P482.py').read_text(encoding='utf-8-sig')
 src=src[:src.index(' for case')].replace(' exec(scope)',''' scope=scope.replace("budget.append(tmp['conditional']-cent[-1]-3)","E2=E.copy();E2[:,2]+=E[:,:2]@(Q[k]-nom@C[k,:,:2]/nom.sum());budget.append(cgcheck(x,E2)['conditional']-3)")
 exec(scope)''')
 src+=''' case=470
 d=json.loads(Path(f'P478_{case}.json').read_text());X=np.array(d['X']);L=d['leg']
 u=json.loads(Path(f'P{case}trace.json').read_text());refN=np.array(u['force'])
 for rate in [105,100,95,90]:
  r=runbench(X,L,rate,False);N=np.array(r.pop('normals'));T=np.array(r.pop('torques'))[:,4:]
  cmd=X[:,10:]-T/2
  e=np.degrees(cmd+T/2-X[:,10:])
  r.update(mm_s=-X[-1,1]/r['sec'],min_contact=float(N.min()),invalid=int((N.min(1)<-1e-6).sum()),deltaN=float(abs(N-refN).max()),residual_deg=float(abs(e).max()),motion=[float(abs(np.degrees(np.diff(cmd,n=i,axis=0))).max()*rate**i) for i in (1,2,3)])
  save(f'P483_{rate}.json',r)
  save(f'P483_trace{rate}.json',dict(normals=N.tolist(),bias_deg=np.degrees(-T/2).tolist()))
except:Path('P483err.txt').write_text(traceback.format_exc())
'''
 exec(src)
except:Path('P483err.txt').write_text(traceback.format_exc())
