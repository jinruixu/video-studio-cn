(function(g){
'use strict';
const clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>1-(1-clamp(x))**4,
evalSpring=(t,d=9,w=14)=>t<=0?0:1-Math.exp(-d*t)*(Math.cos(w*t)+d/w*Math.sin(w*t)),
evalAnticipateOut=t=>t<=0?0:t<.2?-.12*Math.sin(t*Math.PI*2.5):t>=1?1:-.12+1.12*evalSpring(t-.2,10,13),
evalGravityBounce=(t,h=.48)=>{
 t=Math.max(0,t);let y=t*t;
 if(t>=1){let u=t-1;y=1;for(let i=1;i<=4;i++){let r=h**i;if(u<2*r){y=1-u*(2*r-u);break}u-=2*r}}
 let compression=t<1?0:.18*Math.exp(-18*(t-1))*Math.sin(35*(t-1));return {y,scaleX:1+compression,scaleY:1-compression}
},
evalDelayedImpact=(t,fps=60,frames=5)=>{let u=Math.max(0,t-Math.min(7,Math.max(3,frames))/fps);return Math.sin(23*u)*Math.exp(-11*u)},
evalSecondaryFollow=(t,delay=.08)=>evalSpring(t-delay,8,11),
evalImpactShake=(t,strength=8)=>t<0?0:strength*Math.sin(85*t)*Math.exp(-14*t),
cameraArc=(t,a={},b={},lift=80)=>{let p=ease(t),v=k=>(a[k]??0)*(1-p)+(b[k]??0)*p;return{x:v('x'),y:v('y')-4*p*(1-p)*lift,z:v('z'),yaw:v('yaw')}},
createPaper3DCamera=(el,depth=1500)=>pose=>{el.style.transformStyle='preserve-3d';el.style.transform='perspective('+depth+'px) rotateY('+(-pose.yaw)+'deg) translate3d('+[-pose.x,-pose.y,-pose.z].join('px,')+'px)';return pose},
detectMotionGaps=(windows,end,min=2)=>{let last=0,out=[];for(let [a,b] of [...windows,[end,end]].sort((a,b)=>a[0]-b[0])){if(a-last>=min)out.push([last,a]);last=Math.max(b,last)}return out},
evalPipLift=t=>{let p=ease(t);return {scale:1+.42*p,y:-125*p,rotation:-4*p,shadow:36*p}},
evalTypeRetype=(t,a,b)=>{let p=clamp(t);return p<.55?a.slice(0,Math.round(a.length*clamp(p/.35))):p<.7?a.slice(0,Math.round(a.length*clamp((.7-p)/.15))):b.slice(0,Math.round(b.length*clamp((p-.7)/.3)))},
calcClampedUiPan=(x,y,w,h,scale=1,vw=1920,vh=1080)=>{let axis=(n,l,v)=>l*scale<=v?(v-l*scale)/2:Math.max(v-l*scale,Math.min(0,v/2-n*scale));return{x:axis(x,w,vw),y:axis(y,h,vh)}},
applySplitSlider=(el,p)=>el.style.clipPath='inset(0 '+100*(1-clamp(p))+'% 0 0)',
createFramePlayer=(img,frames,fps=60)=>async t=>{const src=frames[Math.min(frames.length-1,Math.floor(Math.max(0,t)*fps))];if(!src)throw Error('empty frames');if(img.getAttribute('src')!==src)img.setAttribute('src',src);await img.decode()},
mulberry32=seed=>(i=0)=>{let n=seed+Math.imul(i+1,0x6D2B79F5)|0;n=Math.imul(n^n>>>15,n|1);n^=n+Math.imul(n^n>>>7,n|61);return ((n^n>>>14)>>>0)/4294967296};
g.MotionHelpers={clamp,ease,evalSpring,evalAnticipateOut,evalGravityBounce,evalDelayedImpact,evalSecondaryFollow,evalImpactShake,cameraArc,evalCameraArc:cameraArc,createPaper3DCamera,detectMotionGaps,evalPipLift,evalTypeRetype,calcClampedUiPan,applySplitSlider,createFramePlayer,mulberry32}
})(globalThis);
