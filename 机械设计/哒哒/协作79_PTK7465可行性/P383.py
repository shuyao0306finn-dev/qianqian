from pathlib import Path
import base64,io,json,traceback
root=Path(__file__).parent
try:
 from PIL import Image
 data=json.loads((root/'P381.json').read_text(encoding='utf8'))
 src=[]
 for j in range(len(data['poses'])):
  im=Image.open(root/'P379_frames'/f'{j}.png')
  assert im.size==(800,424)
  b=io.BytesIO();im.save(b,'WEBP',quality=90)
  assert Image.open(io.BytesIO(b.getvalue())).size==im.size
  src.append(base64.b64encode(b.getvalue()).decode())
 html=(root/'P383.template').read_text(encoding='utf-8-sig').replace('CLIPS',json.dumps(data['clips'],ensure_ascii=False)).replace('IMAGES',json.dumps(src))
 (root/'P383_钳钳对话动作预览.html').write_text(html,encoding='utf8')
 (root/'P383测试.txt').write_text(str(len(src))+' frames, '+str(len(html))+' chars',encoding='utf8')
except Exception:
 (root/'P383测试.txt').write_text(traceback.format_exc(),encoding='utf8')

