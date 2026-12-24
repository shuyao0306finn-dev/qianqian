from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parent
web=next(root.glob('P383*.html')).read_text(encoding='utf8')
test="""<script>
let ok=[],fail=[];function expect(t,n){(t?ok:fail).push(n)}
Promise.all(imgs.map(i=>i.decode())).then(()=>{
expect(imgs.every(i=>i.naturalWidth===800),'images')
for(let i=0;i<8;i++){let c=clips[i];expect(match(c.input)===i,c.name);expect(c.frames.every(k=>imgs[k].complete)&&c.frames[0]===0&&c.frames.at(-1)===0,'pose'+i)}
expect(match('不要挥手')===-1&&match('停下')===-2,'reject')
window.requestAnimationFrame=()=>{};
$('#word').value='你好';$('form').requestSubmit();expect(active.i===0,'hello');tick(active.start+1500);choose(3);expect(next===3,'queue');tick(active.start+10000);expect(active.i===3,'transition');tick(active.start+1300);choose(2);stop();tick(active.start+10000);expect(active===null&&next===null,'stop')
document.body.innerHTML='<pre>'+JSON.stringify({ok,fail})+'</pre>'}).catch(e=>document.body.innerText='ERROR '+e)
</script>"""
with tempfile.TemporaryDirectory(dir=root) as tmp:
 p=Path(tmp)/'test.html';p.write_text(web.replace('</html>',test+'</html>'),encoding='utf8')
 r=subprocess.run([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--no-first-run','--disable-extensions','--disable-background-networking','--user-data-dir='+tmp+'/profile','--virtual-time-budget=12000','--dump-dom',p.as_uri()],capture_output=True,timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
 (root/'P384_browser.txt').write_text(str(r.returncode)+r.stdout.decode('utf8',errors='replace')[-550:]+r.stderr.decode('utf8',errors='replace')[-160:],encoding='utf8')
