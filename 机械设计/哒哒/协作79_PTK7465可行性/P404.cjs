const fs=require('fs'),cp=require('child_process'),url=require('url'),path=require('path');
const dir=fs.mkdtempSync(path.join(process.cwd(),'P404_run_'));
const chrome=cp.spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless','--disable-gpu','--disable-background-networking','--no-first-run','--user-data-dir='+dir,'--remote-debugging-port=0','about:blank'],{windowsHide:true,stdio:'ignore'});
async function run(){
const wait=ms=>new Promise(r=>setTimeout(r,ms));let file=path.join(dir,'DevToolsActivePort');
for(let i=0;i<80&&!fs.existsSync(file);i++)await wait(100);
let port=parseInt(fs.readFileSync(file,'utf8'));let list=await(await fetch('http://127.0.0.1:'+port+'/json')).json();
const w=new WebSocket(list.find(o=>o.type==='page').webSocketDebuggerUrl);await new Promise(r=>w.onopen=r);let uid=0;
const call=(method,params={})=>new Promise(res=>{let id=++uid;w.onmessage=m=>{let a=JSON.parse(m.data);if(a.id===id)res(a.result)};w.send(JSON.stringify({id,method,params}))});
const ev=async expression=>(await call('Runtime.evaluate',{expression,returnByValue:true})).result.value;
await call('Page.navigate',{url:url.pathToFileURL(path.resolve(fs.readdirSync('.').find(f=>f.startsWith('P403_')&&f.endsWith('.html')))).href});await wait(1200);
for(let k=0;k<30&&!await ev('typeof ready!=="undefined" && ready');k++)await wait(200);
let test=await ev("({ready,images:imgs.filter(i=>i.naturalWidth===800).length,match:clips.map(c=>match(c.input)),neutral:clips.every(c=>c.frames[0]===0&&c.frames.at(-1)===0),reject:match('不要挥手')})");
await ev("$('#word').value='你好';$('form').requestSubmit()");await wait(850);
let a=await ev("choose(3);[active.i,active.pos,next]");await wait(3350);let b=await ev("[active?.i,active?.pos,next]");await ev("choose(5);stop()");await wait(1800);let c=await ev("[active,next,$('#tag').textContent]");
await ev("$('#compare').click()");await wait(450);let orig=await ev('[active.i,next]');await wait(6000);let updated=await ev('[active.i,active.pos]');fs.writeFileSync('P404_cdp.json',JSON.stringify({test,a,b,c,orig,updated}));w.send(JSON.stringify({id:++uid,method:'Browser.close'}));await wait(700);w.close()
}run().catch(e=>{console.error(e);chrome.kill()})

