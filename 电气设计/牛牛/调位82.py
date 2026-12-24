from pathlib import Path
here=Path(__file__).parent
exec((here/'对齐82.py').read_text('utf-8-sig').split('exec(src)')[0])
exec(src.split('hits={}')[0])
prefix+='B'
offsets=sorted(itertools.product(np.arange(-3,3.01,.25),repeat=3),key=lambda x:sum(i*i for i in x))
def trybox(i,pad):
    rows=np.tile(boxes[i],(len(offsets),1))
    rows[:,:3]+=offsets
    for j,b in enumerate(boxes):
        if i!=j:rows=rows[(abs(rows[:,:3]-b[:3])>=(rows[:,3:]+b[3:])/2+2*pad).any(1)]
    rows[:,3:]+=2*pad
    for o in trees:
        if not len(rows):break
        rows=np.delete(rows,list(check(o,rows,initial@initial.inverted())),axis=0)
        if not o.name.startswith(('S71_','E08','E09','E17','E18','Visual')):
            tall=rows.copy();tall[:,2]+=25;tall[:,5]+=50
            rows=np.delete(rows,list(check(o,tall,initial@initial.inverted())),axis=0)
    if len(rows):
        boxes[i,:3]=rows[0,:3]
        return True
for i in [0,13,8,4,5]:
    if i==5:offsets=sorted(itertools.product(np.arange(-4,12.01,.25),np.arange(-5,5.01,.25),np.arange(-4,1.01,.25)),key=lambda x:sum(j*j for j in x))
    for pad in [.5,.4,.3,.25]:
        if trybox(i,pad):break
    print(i,pad,boxes[i],flush=True)
(here/(prefix+'区域.json')).write_text(json.dumps(boxes.tolist()))
exec(src.split('hits={}')[1].split('print(str(hits)')[0].replace('lift=boxes.copy()','hits={};boxes[:,3:]+=1;lift=boxes.copy()'))
print(str(hits)[:400],flush=True)
(here/(prefix+'扩边.json')).write_text(json.dumps(hits))
exec((here/'重心82.py').read_text('utf8').replace('试排82.json',prefix+'区域.json').replace('82重心.json',prefix+'电气增量重心.json'))

