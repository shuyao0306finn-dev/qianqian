from pathlib import Path
import json,base64
def read(k):return json.loads(Path('P'+k+'.json').read_text())
tr=read('725trace')['normals'];prev=read('704trace')['normals']
a=[read(f'739_{i}')['all'] for i in range(728,738)]
h=Path('P748.template').read_text(encoding='utf-8-sig')
images={f:base64.b64encode(Path(f'P715_frames/{f}.png').read_bytes()).decode() for f in [1,54,108,145,182,236,289]}
data=dict(img=images,load=tr,old=prev,edge=[[x[3] for x in row]for row in a],before=[x[3] for x in read('723_721')['all']])
Path('P748_换脚逐帧对照.html').write_text(h.replace('DATA_HERE',json.dumps(data,separators=(',',':'))),encoding='utf8')
