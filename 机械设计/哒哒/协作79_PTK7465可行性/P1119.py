from pathlib import Path
exec(Path('P1113.py').read_text(encoding='utf-8-sig').split('def put')[0])
frames=rd("P1050time")["frames"]
out={}
for n in range(3):
 if n==0:seq=zip(frames,X)
 else:
  a=rd("P348")[n-1];tilt=np.array([np.zeros(14).tolist()]+a['tilt']);wave=np.array([o['pose']for o in a['wave']])
  path=np.vstack([tilt,np.tile(wave[1:],(3,1)),tilt[-2::-1]])
  path[:,:2]+=X[-1,:2];seq=zip(range(675+720*(n-1),2056,3),path)
 err=0;pos=0;zz=[];floor=[];height=[]
 for k,(f,x) in enumerate(seq):
  s.frame_set(int(f),subframe=f-int(f))
  for j,o in enumerate(hs+ks):
   err=max(err,(Vector(o.rotation_quaternion)-Vector(qs[j]@Quaternion((0,0,1),x[j+6]))).length)
  pos=max(pos,(body.location-Vector(x[:3])).length)
  if n:
   o=D[['P289_2','P170_FrontLower_1'][n-1]]
   t=o.matrix_world[2]
   if k==0:p=np.array([list(v.co)+[1]for v in o.data.vertices])
   z=p@np.array(t)
   if k==0:mask=z<.05
   zz.append(float(z.min()));floor.append(float(z[mask].min()))
  if k%3==0:
   o=D['S71_UpperShell_InternalSeat_CandidateA']
   if k==0:u=np.array([list(v.co)+[1]for v in o.data.vertices])
   height.append(float((u@np.array(o.matrix_world[2])).max()))
 out[n]=[k+1,err,pos,max(zz,default=None),max(floor,default=None),max(height)]
 if n:out[n].extend([min(zz[32:69]),min(floor[32:69]),zz[-1]])
Path('P1119.json').write_text(json.dumps(out))
sc=bpy.data.scenes.new("clip")
m=sc.sequence_editor_create().sequences.new_movie("video",str(next(Path.cwd().glob('P1114*.mp4'))),1,1)
print("check",m.frame_duration,m.fps)
