from pathlib import Path
import base64,io,json,traceback
root=Path(__file__).parent
try:
 from PIL import Image
 data=json.loads((root/'P409.json').read_text(encoding='utf8'))
 src=[]
 for j in range(len(data['poses'])):
  im=Image.open(root/('P411_frames' if j>=195 else 'P402_frames' if j in list(range(20,26))+list(range(95,101))+list(range(151,157)) else 'P395_frames')/f'{j}.png')
  assert im.size==(800,424)
  b=io.BytesIO();im.save(b,'WEBP',quality=90)
  assert Image.open(io.BytesIO(b.getvalue())).size==im.size
  src.append(base64.b64encode(b.getvalue()).decode())
 prior=json.loads((root/'P401.json').read_text(encoding='utf8'))['clips']
 old=[prior[5],prior[8]]
 for c in old:c['name']='原版'+c['name'];c['reply']='先看原来的幅度。'
 html=(root/'P414.template').read_text(encoding='utf-8-sig').replace('OLD',json.dumps(old)).replace('CLIPS',json.dumps(data['clips'],ensure_ascii=False)).replace('IMAGES',json.dumps(src))
 (root/'P414_钳钳对话动作预览.html').write_text(html,encoding='utf8')
 (root/'P414测试.txt').write_text(str(len(src))+' frames, '+str(len(html))+' chars',encoding='utf8')
except Exception:
 (root/'P414测试.txt').write_text(traceback.format_exc(),encoding='utf8')

