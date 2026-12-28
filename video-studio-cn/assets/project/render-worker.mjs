import {capture} from './browser.mjs';
import {once} from 'node:events';
if(!process.send)throw Error('internal worker');
const opts=await once(process,'message').then(x=>x[0]);
try{
 await capture(opts.width,async({seek,shot})=>{
 for(let i=opts.index;i<opts.count;i+=opts.jobs){
 const ack=once(process,'message');await seek(i/opts.fps);
 process.send({i,buf:await shot(opts.png)});await ack
 }
 },opts.query,opts.cpu)
}finally{process.disconnect()}
