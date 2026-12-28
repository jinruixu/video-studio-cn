import {createHash} from 'node:crypto';
import {arg,args,root} from './browser.mjs';
import {spawn,spawnSync,fork} from 'node:child_process';
import {join,resolve} from 'node:path';
import {existsSync,readFileSync,mkdirSync,linkSync,unlinkSync} from 'node:fs';
import {dirname} from 'node:path';
import {once} from 'node:events';
const run=(cmd,argv)=>{if(spawnSync(cmd,argv,{stdio:'inherit'}).status!==0)throw Error('Blocked: '+argv.join(' '))};
const py=process.platform==='win32'?'python':'python3';
const demo=args.includes('--demo-test'),hook=arg('--hook',''),short=Number(arg('--test-seconds','0'));
if(demo&&hook)throw Error('choose one');
const file=demo?'demo/episode.json':hook?'hook-demos/'+hook+'/episode.json':'episode.json';
if(hook&&!/^H0[123]$/.test(hook))throw Error('hook id');
const ep=JSON.parse(readFileSync(join(root,file),'utf8')),fps=ep.video_style.fps,width=Number(ep.video_style.resolution.split('x')[0]);
if(demo&&createHash('sha256').update(readFileSync(join(root,file))).digest('hex')!=='efb4445d38c6b27d91266c6a1b2a64673ae9a94138fa6f11fedba2477329cb13')throw Error('demo fixture changed');
if(demo&&(!(short>0)||short>3||short>=ep.duration))throw Error('demo test limited to 3s');
if(hook&&(ep.duration<5||ep.duration>10))throw Error('hook length');
if(!demo&&!hook&&!args.includes('--approved'))throw Error('需要明确渲染指令');
run(py,['-X','utf8',join(root,'check.py'),'--episode',file]);
if(!demo)run(py,['-X','utf8',join(root,'review.py'),'verify','--through',hook?'voice':'video_preview']);
const out=resolve(arg('--out',demo?'tests/demo-test.mp4':hook?'hook-demos/'+hook+'/sample.mp4':'output/video.mp4'));
if(existsSync(out)||!out.endsWith('.mp4'))throw Error('新 MP4 路径必需');
mkdirSync(dirname(out),{recursive:true});
const tmp=out+'.'+process.pid+'.partial.mp4',duration=short||ep.duration,count=Math.round(duration*fps);
if(!(count>0&&duration<=ep.duration))throw Error('duration');
const cpu=args.includes('--cpu-only'),png=args.includes('--lossless-png'),jobs=Math.min(count,Number(arg('--jobs','2')));
if(!Number.isInteger(jobs)||jobs<1||jobs>12)throw Error('jobs 1..12');
const nv=['-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','17','-b:v','0'];
const gpu=!cpu&&spawnSync('ffmpeg',['-v','error','-f','lavfi','-i','color=s='+ep.video_style.resolution+':r='+fps,'-frames:v','1',...nv,'-f','null','-'],{timeout:10000}).status===0;
const codec=gpu?nv:['-c:v','libx264','-crf','17'];
console.log({jobs,codec:codec[1],count});
let ff=spawn('ffmpeg',['-v','error','-n','-f','image2pipe','-framerate',String(fps),'-vcodec',png?'png':'mjpeg','-i','pipe:0','-i',join(root,ep.mix||ep.audio),'-t',String(duration),...codec,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ar','48000','-movflags','+faststart',tmp],{stdio:['pipe','ignore','inherit']});
let workers=[],next=0,pending=new Map();
try{
 await new Promise((ok,fail)=>{
 let sending=false,finished=0,encoded=false;
 function complete(){if(encoded&&finished===jobs)ok()}
 ff.stdin.on('error',fail);ff.on('error',fail);ff.on('close',code=>{if(code||next!==count)fail(Error('encoding failed'));else{encoded=true;complete()}});
 async function flush(){
 if(sending)return;sending=true;
 while(pending.has(next)){
 let [w,buf]=pending.get(next);pending.delete(next++);
 if(!ff.stdin.write(buf))await once(ff.stdin,'drain');
 w.send(true);
 if(next===count)ff.stdin.end()
 }
 sending=false
 }
 for(let index=0;index<jobs;index++){
 const w=fork(join(root,'render-worker.mjs'),args,{serialization:'advanced'});workers.push(w);
 w.on('error',fail);w.on('exit',c=>{if(c!==0)fail(Error('worker failed'));else{finished++;complete()}});
 w.on('message',({i,buf})=>{pending.set(i,[w,buf]);flush().catch(fail)});
 w.send({width,count,index,jobs,fps,png,cpu,query:demo?'&demo':hook?'&hook='+hook:''})
 }
 });
 linkSync(tmp,out);console.log('Rendered',out)
}finally{for(let w of workers)if(w.exitCode===null)w.kill();if(ff.exitCode===null)ff.kill();if(existsSync(tmp))unlinkSync(tmp)}
