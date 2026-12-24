from pathlib import Path
import traceback
try:
 src=Path('P441.py').read_text(encoding='utf-8-sig').split('XX=')[0]
 scope=Path('P438.py').read_text(encoding='utf-8-sig').split("r=json.loads((folder/'P436_2")[0]
 scope=scope[:scope.index('   dist=-p')]+"""   ref=refN[k]
   R[:,2]=ref+np.linalg.lstsq(V,b-V@ref,rcond=None)[0]
"""+scope[scope.index('  normal.append'):]
 scope=scope.replace('assert R[:,2].min()>-1e-6;','').replace('normals=normals if fps==90 else []','normals=normals,torques=np.array(joint).tolist()')
 exec(scope)
 for case in [495]:
  d=json.loads(Path('P494path.json').read_text());X=np.array(d['X']);L=d['leg']
  u=json.loads(Path(f'P{case}trace.json').read_text());refN=np.array(u['normals'])
  r=runbench(X,L,105,False);N=np.array(r.pop('normals'));T=np.array(r.pop('torques'))[:,4:]
  E=np.degrees(T/2)+np.array(u['bias_deg'])-0
  r.update(mm_s=-X[-1,1]/r['sec'],min_contact=float(N.min()),invalid=int((N.min(1)<-1e-6).sum()),deltaN=float(abs(N-refN).max()),residual_deg=float(abs(E).max()),min_angle_residual_rms=float(np.sqrt(np.mean(E*E))))
  cmd=X[:,10:]-T/2
  r['motion']=[float(abs(np.degrees(np.diff(cmd,n=i,axis=0))).max()*105**i) for i in (1,2,3)]
  save('P496trace.json',dict(normals=N.tolist(),bias_deg=np.degrees(-T/2).tolist()))
  save('P496.json',r)
except:Path('P496err.txt').write_text(traceback.format_exc())



