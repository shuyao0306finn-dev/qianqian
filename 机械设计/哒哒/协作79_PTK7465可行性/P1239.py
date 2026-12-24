from pathlib import Path
exec(Path('P1113.py').read_text(encoding='utf-8-sig').split('X=np.load')[0])
X=np.load("P1237_380.npz")["X"];frames=rd('P1238time')['frames'];e=[]
for f,x in zip(frames,X):
 s.frame_set(int(f),subframe=f-int(f))
 e.append([(body.location-Vector(x[:3])).length,max((Vector(o.rotation_quaternion)-Vector(qs[j]@Quaternion((0,0,1),x[j+6]))).length for j,o in enumerate(hs+ks))])
Path('P1239.json').write_text(json.dumps([len(e),np.max(e,0).tolist(),D['A82_Aux_OPTION'].hide_render]))
exec(Path('P1107.py').read_text(encoding='utf-8-sig').replace('P1107','P1239').replace('180,801,1521','229,296,315').replace('frame_end=1028','frame_end=174').replace('步行与左右挥钳实速','落足停步实速'))
