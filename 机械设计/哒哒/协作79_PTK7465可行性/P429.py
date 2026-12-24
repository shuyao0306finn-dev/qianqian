from pathlib import Path
import base64,io,json,traceback
root=Path(__file__).parent
try:
 from PIL import Image
 src=[]
 def add(path):
  im=Image.open(path);b=io.BytesIO();im.save(b,'WEBP',quality=89)
  src.append(base64.b64encode(b.getvalue()).decode())
 for j in range(0,497,3):add(root/'P428_frames'/f'{j}.png')
 for j in range(76):add(root/('P402_frames' if 20<=j<=25 else 'P395_frames')/f'{j}.png')
 seq=json.loads((root/'P409.json').read_text(encoding='utf8'))['clips'][0]['frames']
 assert max(seq)<=75
 forces=json.loads((root/'P427.json').read_text())['4']['results']['walk'][2]['normals']
 html=(root/'P429.template').read_text(encoding='utf-8-sig').replace('FORCES',json.dumps(forces)).replace('SEQ',json.dumps(seq)).replace('IMAGES',json.dumps(src))
 (root/'P429_行走分载与招手对比.html').write_text(html,encoding='utf8')
except Exception:
 (root/'P429_err.txt').write_text(traceback.format_exc(),encoding='utf8')

