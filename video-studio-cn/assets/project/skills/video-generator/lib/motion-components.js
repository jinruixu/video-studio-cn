(function(g){
const H=g.MotionHelpers, css=(el,v)=>Object.assign(el.style,v);
function MaterialLight(el,seed=7){
 const rnd=H.mulberry32(seed);
 let fibers=Array.from({length:200},(_,i)=>'M'+Math.floor(160*rnd(i))+' '+Math.floor(160*rnd(i+200))+'l'+(1+5*rnd(i+400))+' 1').join('');
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160"><path stroke="#694d30" opacity=".09" d="'+fibers+'"/></svg>';
 css(el,{backgroundImage:'linear-gradient(45deg,#00000008,#ffffff50),url("data:image/svg+xml,'+encodeURIComponent(svg)+'")',boxShadow:'0 4px 5px #271d1524,0 26px 56px #271d1520'})
}
function PathReveal(path,p,kind='line'){
 const defs={circle:'M12 50C6 -4 190 -7 194 44S22 117 10 49Q8 37 29 26',slash:'M4 76L196 17',marker:'M5 54Q105 42 195 48'};
 if(defs[kind])path.setAttribute('d',defs[kind]);
 path.setAttribute('pathLength',1);path.setAttribute('fill','none');
 css(path,{stroke:kind==='marker'?'#FFE45E':'#C84332',strokeWidth:kind==='marker'?40:5,strokeDasharray:'1',strokeDashoffset:1-H.clamp(p),mixBlendMode:kind==='marker'?'multiply':'normal'})
}
function PaperFold(el,p){let a=H.clamp(p);css(el,{transformOrigin:'left center',transform:'perspective(1250px) rotateY('+(-158*a)+'deg)',backgroundImage:'linear-gradient(105deg,#0002,transparent 16%,#fff9 '+(100-70*a)+'%,#0001)',boxShadow:(22*a)+'px 16px 38px #0002',borderBottomRightRadius:(80*a)+'px'})}
function DataFlow(path,orb,p,ring){
 p=H.clamp(p);let q=path.getPointAtLength(path.getTotalLength()*p);
 orb.setAttribute('cx',q.x);orb.setAttribute('cy',q.y);
 if(ring){ring.setAttribute('cx',q.x);ring.setAttribute('cy',q.y);let k=H.clamp((p-.88)/.12);ring.setAttribute('r',k*34);ring.style.opacity=1-k}
}
function CameraPush(el,p,zoom=1.15){css(el,{transform:'scale('+(1+(zoom-1)*H.ease(p))+')',boxShadow:'inset 0 0 150px #0002'})}
function FocusSpot(el,x,y,r){css(el,{position:'absolute',left:x-r+'px',top:y-r+'px',width:r*2+'px',height:r*2+'px',borderRadius:'50%',boxShadow:'0 0 0 3px white,0 0 28px 8px #fff8,0 0 0 6000px #08132785',pointerEvents:'none'})}
g.MotionComponents={MaterialLight,PathReveal,PaperFold,DataFlow,CameraPush,FocusSpot}
})(globalThis);
