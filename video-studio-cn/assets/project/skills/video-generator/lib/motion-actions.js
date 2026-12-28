(function(g){
const H=g.MotionHelpers,C=g.MotionComponents;
function mountAction(root,d){
 const key=d.action, id=Number(key.slice(1)), host=document.createElement('div');
 if(!/^C(0[1-9]|1[0-6])$/.test(key))throw Error(key);
 host.className='action';root.append(host);
 const add=(cls,text='')=>{let e=document.createElement('div');e.className=cls;e.textContent=text;host.append(e);return e};
 const main=add('prop'),label=document.createElement('span');main.append(label);
 C.MaterialLight(main);
 const aux=add('aux'),spot=add('spot'),more=Array.from({length:9},()=>add('piece'));
 const graphic=document.createElementNS('http://www.w3.org/2000/svg','svg');
 graphic.setAttribute('viewBox','0 0 800 400');host.append(graphic);
 const node=(tag,attrs)=>{let e=document.createElementNS(graphic.namespaceURI,tag);for(let k in attrs)e.setAttribute(k,attrs[k]);graphic.append(e);return e};
 const stroke=node('path',{transform:'translate(110 60) scale(2.9)'});
 const pipes=[45,200,355].map(y=>[node('path',{d:'M20 '+y+' C340 '+y+' 395 200 770 200',fill:'none',stroke:'#216663','stroke-width':7}),node('circle',{r:14,fill:'#F7CA48'}),node('circle',{fill:'none',stroke:'#C84332','stroke-width':6})]);
 let image;
 if(d.events){
 const actor=document.createElement('img');actor.className='actor';actor.style.cssText='width:290px;height:360px;left:-355px;bottom:-70px';host.append(actor);
 host.actor=actor;
 host.events=new Map();let current;const byFrame=new Map(d.events.map(e=>[e.frame,e]));
 for(let i=0;i<=Math.ceil((d.duration||0)*60);i++){
 const event=byFrame.get(i);if(event)current=event;
 if(current)host.events.set(i,current)
 }
 }
 if(d.image||d.frames){image=document.createElement('img');if(d.image)image.src=d.image;main.prepend(image)}
 const play=d.frames?H.createFramePlayer(image,d.frames,d.frameFps):null;
 if(d.compare){let e=document.createElement('img');e.src=d.compare;aux.append(e)}
 if(id===5){stroke.dataset.marker='1';stroke.dataset.speech=d.speech_at??d.title_at}
 return t=>{
 const start=d.action_at??d.title_at??0,u=t-start,p=H.clamp(u/(d.speed||.8)),q=H.ease(p),b=H.evalAnticipateOut(p);
 if(host.actor){const f=Math.floor(t*60+.000001),event=host.events.get(f);host.actor.hidden=!event;if(event){const url=event.frames?.[Math.min(event.frames.length-1,f-event.frame)]||event.image;if(host.actor.getAttribute('src')!==url)host.actor.src=url}}
 host.hidden=u<0;if([1,3,4,10].includes(id))host.dataset.overlay='transition';
 let title=t>=d.title_at?d.title||'':'',next=t>=d.next_at?d.next||'':'';
 label.textContent=title;aux.firstChild?.nodeType===1|| (aux.textContent=next);
 aux.hidden=![1,3,4,8,10].includes(id);spot.hidden=id!==6;
 main.hidden=[11,12,14].includes(id);
 graphic.style.display=[4,5,11,12].includes(id)?'block':'none';
 pipes.forEach(([path,o,r],i)=>{let show=id===11||id===12&&i===1;for(let el of [path,o,r])el.style.display=show?'':'none';if(show){path.setAttribute('pathLength',1);path.style.strokeDasharray=1;path.style.strokeDashoffset=1-p;C.DataFlow(path,o,p,r)}});
 more.forEach((el,i)=>{
 el.hidden=![9,12,14,15].includes(id)||id===12&&i>2||id===15&&i>=d.values.length;
 if(el.hidden)return;
 let x=i%3-1,y=Math.floor(i/3)-1,k=H.ease((p-i*.045)*1.7);
 if(id===9){el.style.transform='translate('+x*260*(1-q)+'px,'+y*145*(1-q)+'px) scale('+(1-q)+')';main.style.opacity=q}
 if(id===12){el.style.transform='translateX('+((i-1)*300)+'px) scale('+H.clamp((p-.38*i)*6)+')';el.textContent=t>=d.items?.[i]?.value_at?d.items[i].value:''}
 if(id===14){el.style.background=i<Math.round(d.ratio*9)?'#C84332':'#216663';el.style.transform='translate('+x*210+'px,'+y*142+'px) scale('+H.evalAnticipateOut(k)+')'}
 if(id===15){el.style.width='54px';el.style.height=260*k*d.values[i]/Math.max(1,...d.values)+'px';el.style.top='auto';el.style.bottom='-20px';el.style.left=(i+1)*100/(d.values.length+1)+'%';el.textContent=Math.round(k*d.values[i]);el.hidden=t<d.values_at}
 });
 switch(id){
 case 1:aux.style.transform='scaleX('+(1-H.ease(p*2))+')';main.style.transform='scale('+H.evalAnticipateOut(H.clamp((p-.2)/.8))+')';break;
 case 2:label.textContent=H.evalTypeRetype(p,title,next);break;
 case 3:main.style.transform='perspective(850px) rotateX('+90*q+'deg)';aux.style.transform='perspective(850px) rotateX('+(-90+90*q)+'deg)';break;
 case 4:C.PathReveal(stroke,p*2,'slash');stroke.style.opacity=1-H.clamp((p-.5)*5);main.style.opacity=1-H.clamp((p-.5)*5);aux.style.opacity=H.clamp((p-.7)*4);break;
 case 5:C.PathReveal(stroke,p,d.marker||'marker');break;
 case 6:C.FocusSpot(spot,170+450*q,205,100);break;
 case 7:{let v=H.evalPipLift(p);main.style.transform='translateY('+v.y+'px) rotate('+v.rotation+'deg) scale('+v.scale+')';break}
 case 8:main.style.transform='translateX(-355px) scale(.72)';aux.style.transform='translateX('+(540-185*b)+'px) rotate('+(1-b)*12+'deg) scale(.72)';aux.style.opacity=q;break;
 case 10:H.applySplitSlider(aux,p);break;
 case 13:{let v=H.evalGravityBounce(p*3);main.style.transform='translateY('+((v.y-1)*290)+'px) scale('+v.scaleX+','+v.scaleY+')';host.style.translate='0 '+H.evalDelayedImpact(u-(d.speed||.8)/3)*15+'px';break}
 case 15:main.style.transform='translateY(-220px) scale(.5)';break;
 case 16:main.style.transform='translateY('+(-235*q)+'px) scale('+(1-.44*q)+')';break
 }
 return play?play(Math.max(0,u)):null
 }
}
g.MotionActions={mountAction}
})(globalThis);
