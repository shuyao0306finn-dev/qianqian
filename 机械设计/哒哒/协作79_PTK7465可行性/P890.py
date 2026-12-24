from pathlib import Path
import json,base64
def img(n):return 'data:image/png;base64,'+base64.b64encode(Path(n).read_bytes()).decode()
a=[img(f'P{k}_1_{j}.png')for j in (1,0,2,3)for k in (755,758)]
b=[img('P888_frames/'+str(i)+'.png')for i in [1,57,117,157,197,257,313,625,937]]
assert json.loads(Path('P801.json').read_text())['X']==json.loads(Path('P861.json').read_text())['X']
h="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>钳钳 · 前臂与三轮短步</title>
<style>body{background:#f6f3ed;color:#243443;max-width:1100px;margin:auto;padding:20px;font:16px/1.6 "Microsoft YaHei",sans-serif}main{display:grid;grid-template-columns:1fr 1fr;gap:12px}article{background:white;border-radius:16px;padding:12px}img{width:100%;border-radius:12px}button{cursor:pointer;font:inherit;border-radius:10px;background:white;border:1px solid #bbb;padding:7px 14px;margin:4px}button.active{color:white;background:#006f68}strong{color:#007268}small{color:#506575}h1{margin:6px 0}@media(max-width:660px){main{grid-template-columns:1fr}}</style>
<small>哒哒　/　前钳 1　/　P888 核查副本</small><h1>弯臂内侧增加一体加强筋</h1>
<p>青色为打印托架，灰色为舵机占位。对照图隐藏了机壳、钳甲和其他装配件。</p>
<nav id=views></nav><main><article>原弯臂<img id=left></article><article><strong>增加渐变加强筋</strong><img id=right></article></main>
<p>Y = −27.01 mm 截面　面积 15.31 → 29.11 mm²　竖向足反力引起的名义正应力峰值 16.88 → 4.17 MPa。仅作几何比较，未测打印件强度。</p>
<h2>三轮短步 · 11.7 秒 / 7.5 mm</h2><article><img id=pose><nav id=frames></nav><p id=info></p></article>
<p>九张关键画面取自 Blender。设计速度 0.64 mm/s。五组回算最低动态余量 3.14 mm，仍可能滑移。保留原有顶壳，不加脚垫。暂缓采购与打印。</p>
<script>
const [before,walk]=DATA;
function menu(id,names,callback){let n=document.getElementById(id);names.forEach((v,i)=>{let b=document.createElement('button');b.textContent=v;b.onclick=()=>{for(let k of n.children)k.classList.remove('active');b.classList.add('active');callback(i)};n.append(b)});n.firstChild.click()}
menu('views',['外侧','正面','内侧','俯视'],i=>{document.getElementById('left').src=before[2*i];document.getElementById('right').src=before[2*i+1]})
menu('frames',['起步','后足 2','前钳 1','换侧','后足 3','前钳 0','第一轮末','第二轮末','第三轮末'],i=>{let f=[1,57,117,157,197,257,313,625,937][i];document.getElementById('pose').src=walk[i];document.getElementById('info').textContent='第 '+f+' 帧  ·  '+((f-1)/80).toFixed(2)+' 秒'})
</script></html>"""
Path('P890_前臂加强与提速过程.html').write_text(h.replace('=DATA;','='+json.dumps([a,b])+';'),encoding='utf8')
