import {createHash} from 'node:crypto';
import {capture,root,arg} from './browser.mjs';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
const file=arg('--episode','episode.json'),hook=file.match(/^hook-demos\/(H0[123])\/episode.json$/)?.[1];
if(!hook&&!['episode.json','demo/episode.json'].includes(file))throw Error('unsupported episode');
const source=createHash('sha256').update(readFileSync(join(root,file))).digest('hex');
const ep=JSON.parse(readFileSync(join(root,file),'utf8'));
const folder=join(root,hook?'hook-demos/'+hook+'/qa':file.startsWith('demo')?'tests/demo-qa':'reports/qa');
mkdirSync(folder,{recursive:true});
export function inspect(t){
 const stage=document.querySelector('#stage'),s=window.__episode.scenes.find(s=>t>=s.start&&t<s.end),errors=[],warn=[];
 const visible=e=>{for(let a=e;a&&a!==stage;a=a.parentElement){let c=getComputedStyle(a);if(c.display==='none'||c.visibility==='hidden'||+c.opacity<.05)return false}return true};
 const rect=e=>e.getBoundingClientRect(),hit=(a,b)=>a.left<b.right-2&&b.left<a.right-2&&a.top<b.bottom-2&&b.top<a.bottom-2;
 const els=[...stage.querySelectorAll('*')].filter(visible),texts=[];
 const w=document.createTreeWalker(stage,NodeFilter.SHOW_TEXT);
 while(w.nextNode()){
 let n=w.currentNode,e=n.parentElement;if(!visible(e)||!n.textContent.trim())continue;
 let range=document.createRange();range.selectNodeContents(n);let r=rect(range);texts.push({e,r});
 if(/ACT\s*\d+|F\d{4}|IMPACT\s*\+|SYNC\s*\d+MS/i.test(n.textContent))errors.push('debug');
 if(e.closest('.impact-tray,.tray-dot'))errors.push('G13 tray text');
 if(r.top<110&&(r.left<230||r.right>1690)&&r.width<450)errors.push('G12 badge');
 for(let p=e;p&&p!==stage;p=p.parentElement){let b=rect(p);if(getComputedStyle(p).overflow==='hidden'&&(r.left<b.left-2||r.right>b.right+2||r.top<b.top-2||r.bottom>b.bottom+2))errors.push('clipped '+e.className)}
 if(r.left<-1||r.top<-1||r.bottom>1081||r.right>1921)errors.push('text outside')
 }
 let cap=stage.querySelector('#caption'),safe=cap?.textContent?rect(cap):null;
 for(let {e,r} of texts){if(safe&&e!==cap&&hit(r,safe))errors.push('caption collision');for(let x of texts)if(x.e!==e&&hit(x.r,r)&&!e.closest('[data-overlay]')&&!x.e.closest('[data-overlay]'))errors.push('text overlap')}
 for(const el of els){
 let b=rect(el);
 if(el.matches('img')&&!el.naturalWidth)errors.push('broken image');
 if(el.matches('img,video,[class*=sticker],.prop,.piece,.aux,.paper-card,.bento-card,.warm-card,[data-check-bounds]')){
 if(b.left< -1||b.top< -1||b.right>1921||b.bottom>1081)errors.push('outside '+el.className);
 if(safe&&hit(b,safe)&&!el.matches('video,[data-background]'))errors.push('unsafe '+el.className)
 }
 if(el.matches('.sc-head,#top-badge'))errors.push('G12');
 if(el.matches('[data-marker]')&&t-s.start<Number(el.dataset.speech)&&parseFloat(getComputedStyle(el).strokeDashoffset)<1)errors.push('G11');
 if(el.matches('.impact-tray')&&getComputedStyle(el).overflow!=='hidden')errors.push('G13');
 if(el.dataset.zoom>2.5)warn.push('zoom')
 }
 if(stage.querySelectorAll('path,line').length>8)warn.push('lines');
 return {errors:[...new Set(errors)],warn,cards:[...stage.querySelectorAll('.card,.bento-card,.paper-card,[data-card]')].map(e=>visible(e)?els.indexOf(e.parentElement):null)}
}
if(!process.argv[1].endsWith("qa_dom_check.mjs")){}else{
const frames=[],issues=[],warnings=[],shots=[];
await capture(2560,async({evaluate,seek,shot})=>{
 for(let [i,s] of ep.scenes.entries()){
 let len=s.end-s.start,points=new Set([0,.08,.2,.34,.5,.8,len*.5,len-.02]),chosen=new Set();
 for(let f of [.08,.36,.65,.92]){points.add(f*len);chosen.add(f*len)}
 function add(obj){for(let [k,v] of Object.entries(obj||{})){if(k.endsWith('_at'))for(let dt of [-.03,.04,.36])points.add(v+dt);else if(v&&typeof v==='object')add(v)}}add(s.data);
 let prev=[];
 for(let u of [...points].filter(x=>x>=0&&x<len).sort((a,b)=>a-b)){
 const t=s.start+u,id=s.id||i+1;
 try{
 await seek(t);let r=await evaluate('('+inspect.toString()+')('+t+')');
 const groups={};r.cards.forEach((p,j)=>{if(p!==null&&prev[j]==null)groups[p]=(groups[p]||0)+1});prev=r.cards;
 if(Object.values(groups).some(n=>n>=3))r.errors.push('G10');
 for(let e of r.errors)issues.push({id,t,e});
 for(let e of r.warn)warnings.push({id,t,e});
 if(chosen.has(u)){let name='frame-'+String(shots.length).padStart(4,'0')+'.png';writeFileSync(join(folder,name),await shot(true));shots.push(name);frames.push({cell:shots.length,id,t,name})}
 }catch(e){issues.push({id,t,e:e.message})}
 }
 }
});
for(let i=0;i<shots.length;i+=4){
 let x=spawnSync('ffmpeg',['-v','error','-y','-start_number',String(i),'-i','frame-%04d.png','-vf','scale=640:360,tile=2x2','-frames:v','1','sheet-'+(i/4+1)+'.jpg'],{cwd:folder});if(x.status)issues.push({e:'tile failed'})
}
writeFileSync(join(folder,'layout.json'),JSON.stringify({source,frames,issues,warnings,visualAcceptance:'not-assessed'},null,2));
console.log('QA',shots.length,issues.length,warnings.length,issues.slice(0,3));if(issues.length)process.exitCode=1

}
