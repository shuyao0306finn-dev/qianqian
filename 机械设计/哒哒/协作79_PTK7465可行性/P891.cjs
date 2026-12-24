const fs=require('fs'),cp=require('child_process'),url=require('url'),path=require('path');
const dir=fs.mkdtempSync(path.join(process.cwd(),'P891_run_'));
const chrome=cp.spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless','--disable-gpu','--disable-background-networking','--no-first-run','--user-data-dir='+dir,'--remote-debugging-port=0','about:blank'],{windowsHide:true,stdio:'ignore'});
async function run(){
const wait=ms=>new Promise(r=>setTimeout(r,ms));let file=path.join(dir,'DevToolsActivePort');
for(let i=0;i<80&&!fs.existsSync(file);i++)await wait(100);
let port=parseInt(fs.readFileSync(file,'utf8'));let list=await(await fetch('http://127.0.0.1:'+port+'/json')).json();
const w=new WebSocket(list.find(o=>o.type==='page').webSocketDebuggerUrl);await new Promise(r=>w.onopen=r);let uid=0;
const call=(method,params={})=>new Promise(res=>{let id=++uid;w.onmessage=m=>{let a=JSON.parse(m.data);if(a.id===id)res(a.result)};w.send(JSON.stringify({id,method,params}))});
const ev=async expression=>(await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true})).result.value;
await call('Page.navigate',{url:url.pathToFileURL(path.resolve(fs.readdirSync('.').find(f=>f.startsWith('P890_')&&f.endsWith('.html')))).href});await wait(1200);
try {
let data=await ev("(async()=>{let samples=[];for(let id of ['views','frames'])for(let b of document.getElementById(id).children){b.click();let ims=Array.from(document.images);await Promise.all(ims.map(o=>o.decode()));samples.push(ims.map(o=>o.naturalWidth))}return [samples,document.getElementById('info').textContent]})()")
fs.writeFileSync('P891.json',JSON.stringify(data))
}finally{w.send(JSON.stringify({id:++uid,method:'Browser.close'}));await wait(600);w.close()}
}run().catch(e=>{console.error(e);chrome.kill()})

