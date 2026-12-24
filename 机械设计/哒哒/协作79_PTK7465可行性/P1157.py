from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
for n in ['P20_PTK_0_BODY','P20_PTK_2_BODY','A82_Tie2_10','A82_Center2','A82_Bridge1']:
 o=D[n];a=assess(o);print(n,a[0]['vol'],a[0]['open'],a[1][:5]);p=np.array([list(o.matrix_world@v.co)for v in o.data.vertices]);print(p.min(0),p.max(0))
print([k for k in ts if k.startswith("A82_")][:22])
