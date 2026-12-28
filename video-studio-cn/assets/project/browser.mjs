import {spawn,spawnSync} from 'node:child_process';
import {createServer} from 'node:http';
import {readFileSync,existsSync,mkdtempSync,rmSync,mkdirSync} from 'node:fs';
import {dirname,join,resolve,sep,extname} from 'node:path';
import {fileURLToPath} from 'node:url';
import os from 'node:os';
import {once} from 'node:events';
const root=dirname(fileURLToPath(import.meta.url)), args=process.argv.slice(2), arg=(x,d)=>{let i=args.indexOf(x);return i<0?d:args[i+1]};
const candidates=[process.env.VIDEO_BROWSER,...[[process.env.PROGRAMFILES,'Google/Chrome/Application/chrome.exe'],[process.env['PROGRAMFILES(X86)'],'Microsoft/Edge/Application/msedge.exe'],[process.env.LOCALAPPDATA,'Google/Chrome/Application/chrome.exe']].filter(([dir])=>dir).map(([dir,file])=>join(dir,file)),...(process.env.PATH||'').split(process.platform==='win32'?';':':').flatMap(dir=>['google-chrome','chromium','chromium-browser','chrome.exe','msedge.exe'].map(f=>join(dir,f)))].filter(Boolean);
const browser=arg('--browser',candidates.find(p=>existsSync(p)));

export {root,args,arg};
export async function capture(width,fn,query='',cpu=args.includes('--cpu-only')){
 if(!browser||!existsSync(browser))throw Error('browser missing');
const mime={'.html':'text/html;charset=utf-8','.js':'text/javascript;charset=utf-8','.css':'text/css;charset=utf-8','.json':'application/json;charset=utf-8','.srt':'text/plain;charset=utf-8','.wav':'audio/wav','.mp3':'audio/mpeg'};
const server=createServer((req,res)=>{try{const file=resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!file.startsWith(root+sep)||!existsSync(file)||/^(backups|\.git|\.agents)[\\/]/.test(file.slice(root.length+1)))throw Error('path');res.setHeader('Cache-Control','no-store');res.setHeader('Content-Type',mime[extname(file)]||'application/octet-stream');const buf=readFileSync(file);const range=req.headers.range?.match(/^bytes=(\d+)-(\d*)/);if(range){let start=+range[1],end=range[2]?Math.min(+range[2],buf.length-1):buf.length-1;res.writeHead(206,{'Content-Range':'bytes '+start+'-'+end+'/'+buf.length,'Content-Length':end-start+1});res.end(buf.subarray(start,end+1))}else res.end(buf)}catch{res.statusCode=404;res.end()}});server.listen(0,'127.0.0.1');await once(server,'listening');const url=`http://127.0.0.1:${server.address().port}/index.html?`+(query.includes("preview=1")?"":"render=1")+query;
const profile=mkdtempSync(join(os.tmpdir(),'.chrome_'));let chrome,ws;
try{
 chrome=spawn(browser,['--headless=new',...(cpu?['--disable-gpu']:['--use-gl=angle','--enable-gpu-rasterization']),'--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'],{stdio:'ignore'});
 let port;for(let i=0;i<100;i++){try{port=readFileSync(join(profile,'DevToolsActivePort'),'utf8').split('\n')[0];break}catch{await new Promise(r=>setTimeout(r,100))}}if(!port)throw Error('浏览器调试端口未就绪');
 const list=await (await fetch(`http://127.0.0.1:${port}/json`)).json();const target=list.find(x=>x.type==='page');ws=new WebSocket(target.webSocketDebuggerUrl);await once(ws,'open');let id=0;const pending=new Map();ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(m.error.message)):p.resolve(m.result)}});const cdp=(method,params={})=>new Promise((resolve,reject)=>{const n=++id;pending.set(n,{resolve,reject});ws.send(JSON.stringify({id:n,method,params}))});
 await cdp('Page.enable');await cdp('Runtime.enable');await cdp('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:width/1920,mobile:false});await cdp('Page.navigate',{url});
 let ready=false;for(let i=0;i<100;i++){try{const v=await cdp('Runtime.evaluate',{expression:'window.__ready===true',returnByValue:true});if(v.result.value){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,100))}if(!ready)throw Error('预览工程未就绪');

 const rpc=async(method,params)=>{let timer;try{return await Promise.race([cdp(method,params),new Promise((_,fail)=>timer=setTimeout(()=>fail(Error('CDP timeout '+method)),30000))])}finally{clearTimeout(timer)}};
 const evaluate=async expression=>{let v=await rpc('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(v.exceptionDetails.exception?.description||v.exceptionDetails.text);return v.result.value};
 const seek=t=>evaluate('window.__seekAsync('+Number(t)+')');
 const shot=async(png=false)=>Buffer.from((await rpc('Page.captureScreenshot',png?{format:'png'}:{format:'jpeg',quality:98,fromSurface:true})).data,'base64');
 return await fn({seek,shot,evaluate});
 }finally{
 ws?.close();server.close();server.closeAllConnections();
 if(chrome?.exitCode===null){chrome.kill();await Promise.race([once(chrome,'exit'),new Promise(r=>setTimeout(r,1200))])}
 if(profile.startsWith(join(os.tmpdir(),'.chrome_')))rmSync(profile,{recursive:true,force:true,maxRetries:10,retryDelay:120})
 }
}
