from pathlib import Path
here=Path(__file__).parent
exec((here/'对齐82.py').read_text('utf-8-sig').split('exec(src)')[0])
B=np.array(json.loads((here/'P1091B区域.json').read_text()))
assert np.allclose(B[:,3:],actual[:,3:])
moves={}
for i,row in enumerate(B):
    d=row[:3]-actual[i,:3]
    if not np.any(d):continue
    for name in [names[i]]+(['A82_卷线示意_'+str(i-1)] if 1<=i<=8 else []):
        ob=s.objects[name]
        mat=ob.matrix_world.copy()
        mat.translation+=__import__('mathutils').Vector(d)
        ob.matrix_world=mat
        moves[name]=d.tolist()
bpy.context.view_layer.update()
assert np.allclose([box(s.objects[n]) for n in names],B)
gaps=[]
order=[]
for i,x in enumerate(B):
    for j,y in enumerate(B[:i]):
        gap=abs(x[:3]-y[:3])-(x[3:]+y[3:])/2
        gaps.append((max(gap),i,j))
        if max(gap[:2])<=1:order.append([i,j] if x[2]>y[2] else [j,i])
print(min(gaps),order,moves,flush=True)
report=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),moves=moves,gap=min(gaps),upper_first=order)
for pad in [0,.5]:
    exec(src.split('here.joinpath')[0].replace("boxes=np.array(json.loads((here/"+repr(prefix+"区域.json")+").read_text()))","boxes=B.copy();boxes[:,3:]+=2*pad"))
    assert np.allclose(boxes[:,3:],B[:,3:]+2*pad) and np.allclose(boxes[:,:3],B[:,:3])
    report[str(pad)]=dict(meshes=len(trees),moving=len(moving),frames=len(frames),hits=hits)
(here/(prefix+'B复验.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
assert min(gaps)[0]>=1 and all(not report[str(k)]['hits'] for k in [0,.5])
boxes=B
exec('scene.frame_set(1)\nlayer='+ (here/'验82.py').read_text('utf8').split('layer=')[1].replace('P1050',prefix+'B').replace('82占位层.blend',prefix+'B占位层.blend'))
