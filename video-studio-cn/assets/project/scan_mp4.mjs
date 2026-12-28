import {spawn,spawnSync} from 'node:child_process';
import {writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {join} from 'node:path';
const argv=process.argv.slice(2),file=argv[0],opt=(name,d='')=>argv.includes(name)?argv[argv.indexOf(name)+1]:d;
if(!file)throw Error('node scan_mp4.mjs input.mp4 [--seams 5,10] [--cuts 3] [--reading 1:2,4:6] [--out reports/scan]');
const probe=spawnSync('ffprobe',['-v','error','-show_streams','-show_format','-of','json',file]);
if(probe.status)throw Error('ffprobe failed');
const info=JSON.parse(probe.stdout),video=info.streams.find(s=>s.codec_type==='video');
const [n,d]=video.avg_frame_rate.split('/').map(Number),fps=n/d,duration=Number(info.format.duration);
const list=k=>opt(k).split(',').filter(Boolean).map(Number),seams=list('--seams'),cuts=[...seams,...list('--cuts')],read=opt('--reading').split(',').filter(Boolean).map(a=>a.split(':').map(Number)),out=opt('--out','reports/scan');
if(!fps||!Number.isFinite(fps)||cuts.some(x=>!(x>=0&&x<=duration)))throw Error('invalid time');
mkdirSync(out,{recursive:true});
const report={fps,duration,frames:0,static:[],cuts:[],flash:[],seams:[],visualAcceptance:'not-assessed'};
let proc=spawn('ffmpeg',['-v','error','-xerror','-i',file,'-an','-vf','scale=128:72,format=gray','-fps_mode','passthrough','-f','rawvideo','pipe:1'],{stdio:['ignore','pipe','inherit']});
let exit=new Promise((ok,bad)=>{proc.on('error',bad);proc.on('close',c=>c?bad(Error('decode')):ok())});
let prev,prev2,lastDiff=0,buf=Buffer.alloc(0),size=128*72,still=null;
function diff(a,b){let sum=0;for(let i=0;i<size;i++)sum+=Math.abs(a[i]-b[i]);return sum/size}
function finish(t){if(still!==null&&t-still>=2)report.static.push([still,t]);still=null}
for await(let chunk of proc.stdout){
 buf=Buffer.concat([buf,chunk]);while(buf.length>=size){
 let frame=buf.subarray(0,size);buf=buf.subarray(size);let t=report.frames++/fps;
 if(prev){
 let change=diff(frame,prev);
 if(change<.42&&!read.some(([a,b])=>t>=a&&t<=b))still??=Math.max(0,t-1/fps);else finish(t);
 if(change>26&&!cuts.some(x=>Math.abs(x-t)<=1.5/fps))report.cuts.push(t);
 if(prev2&&change>15&&lastDiff>15&&diff(prev2,frame)<3)report.flash.push(t-1/fps);
 lastDiff=change
 }
 prev2=prev;prev=frame
 }}
await exit;finish(duration);
for(let t of seams){
 if(t<2||t+2>duration+.001)throw Error('seam requires 2s on both sides');
 const name='seam-'+t+'.mp4',dest=join(out,name);
 if(existsSync(dest)||spawnSync('ffmpeg',['-v','error','-n','-ss',String(t-2),'-i',file,'-t','4','-map','0:v:0','-map','0:a:0','-c:v','libx264','-c:a','aac',dest],{stdio:'inherit'}).status!==0)throw Error('seam export failed');
 report.seams.push(name)
}
writeFileSync(join(out,'scan.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report))
