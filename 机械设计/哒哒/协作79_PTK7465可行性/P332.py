from pathlib import Path
d=Path(__file__).parent
t=next(d.glob('P250*.py')).read_text(encoding='utf-8-sig').replace('P242_真实轴','P319_设计轴').replace('P250_','P332_')
t=t.replace('for fraction in',"""seed=json.loads(next(folder.glob('P250*.json')).read_text(encoding='utf8'))['rows'][-1]['pose14_mm_radians']
v=np.array(seed)
for it in range(6):
 ms=mats(v)
 local[3]=soles[3][fk(soles[3],3,v,ms)[:,2].argmin()]
 targets[3]=fk(local[3][None,:],3,base,mats(base))[0]
 def end(q):
  mm=mats(q)
  return np.r_[np.concatenate([fk(local[i][None,:],i,q,mm)[0]-targets[i]for i in local]),q[0]-delta[0],q[1]-delta[1],q[5]*50,(q[8]-base[8])*50,(q[12]+math.radians(20))*50]
 v=least_squares(end,v,bounds=np.array(bounds).T).x
eq=ConvexHull(np.array([p[:2]for p in targets.values()])).equations
for fraction in""").replace("result={'scope':","result={'rear_contact':[local[3].tolist(),targets[3].tolist()],'scope':")
exec(compile(t,'P332','exec'))

