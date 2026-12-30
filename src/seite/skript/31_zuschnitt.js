// v2.30 Zuschnitt: Rahmen im ganzen Bild (Anteile), Seitenverhältnis je Format, „Frei“ = selbst aufziehen
const FMT_AR={'54':1.25,'45':0.8,'169':16/9,'239':2.39,'11':1,'916':9/16};
const recVA=()=>RECF&&RECF.vw?RECF.vw/RECF.vh:16/9;
function recArOut(){if(FMT_AR[REC.fmt])return FMT_AR[REC.fmt];const S=RECS[0],c=S&&S.crop,va=S&&S.vw?S.vw/S.vh:16/9;return c?c.w*va/c.h:va}
// festes Seitenverhältnis des Rahmens: vom Format; bei „Frei“ gibt der erste Clip es vor, die anderen richten sich danach
const cropFest=()=>FMT_AR[REC.fmt]||(RECF&&RECF!==RECS[0]?recArOut():null);
function cropAlle(){const S0=RECF;for(const S of RECS){if(!S.vw)continue;RECF=S;const ar=cropFest(),c=S.crop;if(!c||ar&&Math.abs(c.w*recVA()/c.h/ar-1)>.01)cropFit()}RECF=S0;cropDraw()}
function cropFit(){const r0=RECC&&RECC.r||0;if(RECC&&RECC.bw){const c=RECC;RECC={x:c.x+c.w/2-c.bw/2,y:c.y+c.h/2-c.bh/2,w:c.bw,h:c.bh}}const va=recVA(),ar=cropFest()||(RECC?RECC.w*va/RECC.h:va),c=RECC||{x:0,y:0,w:1,h:1},cx=c.x+c.w/2,cy=c.y+c.h/2;
 let w=1,h=va/ar;if(h>1){h=1;w=ar/va}if(RECC&&!cropFest()){w=Math.min(1,c.w);h=Math.min(1,c.h)}
 RECC={w,h,x:Math.max(0,Math.min(1-w,cx-w/2)),y:Math.max(0,Math.min(1-h,cy-h/2))};cropRot(r0)}
function recAvail(){const box=$('recBox'),st=$('recStage'),card=st.closest('.card');if(!matchMedia('(min-width:981px) and (min-height:600px)').matches||!card)return Math.min(innerHeight*0.4,420);
 const cs=getComputedStyle(card);let used=parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom)+(st.offsetHeight-box.offsetHeight);
 for(const ch of card.children){if(ch!==st&&!ch.hidden&&ch.offsetParent)used+=ch.offsetHeight+12}return Math.max(150,Math.min(640,card.clientHeight-used-6))}
function recLayout(){const box=$('recBox'),st=$('recStage');if(!st.clientWidth)return;const va=recNurBild()?recArOut():recVA(),maxH=recAvail();
 const w=Math.min(st.clientWidth,maxH*va);box.style.width=w+'px';box.style.height=(w/va)+'px';cropDraw();recTlDraw()}
function cropDraw(){const nur=recNurBild(),c=nur?{x:0,y:0,w:1,h:1}:RECC,el=$('recCrop');$('recBox').classList.toggle('nur',nur);if(!RECC)return;el.style.left=(c.x*100)+'%';el.style.top=(c.y*100)+'%';el.style.width=(c.w*100)+'%';el.style.height=(c.h*100)+'%';
 if(!recProbe)recVidTf(1);dialDraw()}
// v2.47 – Drehen wie in Apple Fotos: der Rahmen bleibt gerade, das Video dreht sich darunter (um die Rahmenmitte) und der Rahmen wird nur
// so weit kleiner, dass keine schwarzen Ecken reinkommen. bw/bh = deine Größe ohne Drehung – zurück auf 0° ist wieder alles wie vorher.
function recVidTf(z,o){const c=RECC;if(!c)return;const g=recOffen?null:nahVon(o||recObj(recMap(recT))),[tx,ty]=g?nahWeg(RECF,g):[0,0];if(g)z*=g.z;['recVid','recVid2','recAll'].forEach(id=>{const v=$(id),n=recNurBild()&&id!=='recAll';v.style.width=n?100/c.w+'%':'';v.style.height=n?100/c.h+'%':'';v.style.left=n?-100*c.x/c.w+'%':'';v.style.top=n?-100*c.y/c.h+'%':'';v.style.transformOrigin=((c.x+c.w/2)*100)+'% '+((c.y+c.h/2)*100)+'%';
 v.style.transform=(c.r?'rotate('+(-c.r).toFixed(3)+'deg) ':'')+(z!==1?'scale('+z.toFixed(5)+') ':'')+(g?'translate('+(-100*tx).toFixed(3)+'%,'+(-100*ty).toFixed(3)+'%)':'')})}
function cropKeep(c){const va=recVA(),r=Math.abs(c.r||0)*Math.PI/180;if(!r)return c;const co=Math.cos(r),si=Math.sin(r),W=c.w*va,H=c.h,ex=(W*co+H*si)/2,ey=(W*si+H*co)/2,k=Math.min(1,va/2/ex,0.5/ey),X=ex*k/va,Y=ey*k,
  cx=Math.max(X,Math.min(1-X,c.x+c.w/2)),cy=Math.max(Y,Math.min(1-Y,c.y+c.h/2)),w=c.w*k,h=c.h*k;return Object.assign({},c,{w,h,x:cx-w/2,y:cy-h/2})}
function cropRot(r){if(!RECC)return;r=Math.max(-45,Math.min(45,Math.round(r*10)/10))||0;const w=RECC.bw||RECC.w,h=RECC.bh||RECC.h,cx=RECC.x+RECC.w/2,cy=RECC.y+RECC.h/2;
 RECC=cropKeep({w,h,x:Math.max(0,Math.min(1-w,cx-w/2)),y:Math.max(0,Math.min(1-h,cy-h/2)),r,bw:w,bh:h});cropDraw()}
const dialTxt=r=>(r>0?'+':r<0?'−':'')+Math.abs(r).toFixed(1).replace('.',',').replace(',0','')+'°';
function dialDraw(){const cv=$('recDial');if(!cv||!cv.clientWidth)return;const W=cv.clientWidth,H=44,dpr=devicePixelRatio||1,PW=Math.round(W*dpr);if(cv.width!==PW){cv.width=PW;cv.height=H*dpr}const c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);
 const r=RECC&&RECC.r||0,m=W/2;c.textAlign='center';c.font='600 10px system-ui,sans-serif';
 for(let d=-45;d<=45;d++){const x=m+(d-r)*DIAL;if(x<4||x>W-4)continue;const big=d%5===0,al=Math.pow(1-Math.abs(x-m)/(W/2),0.7),on=r&&(d>0)===(r>0)&&Math.abs(d)<=Math.abs(r)&&d!==0||d===0;
  c.fillStyle=on?'rgba(255,214,10,'+al+')':'rgba(255,255,255,'+(big?0.9:0.4)*al+')';c.fillRect(x-0.75,big?22:26,1.5,big?16:9);if(big&&Math.abs(x-m)>13){c.fillStyle='rgba(154,161,192,'+al+')';c.fillText(d,x,14)}}
 c.fillStyle='#ffd60a';c.fillRect(m-1.25,17,2.5,25);c.font='700 12px system-ui,sans-serif';$('recDeg').textContent=dialTxt(r)}
const DIAL=11;
function dialDone(){uPush({k:'set',el:'Mini Neigung',v:dialTxt(RECC&&RECC.r||0),where:'Bild'});uSync('rec','Drehen');$('recBox').classList.remove('drag');prevBox();recCapStill();fxPrevSoon()}
{const cv=$('recDial');let d=null,wT=0;
 cv.onpointerdown=e=>{if(!RECC||e.button>0)return;recStop();$('recFxImg').hidden=true;d={x:e.clientX,r:RECC.r||0,mv:false};cv.setPointerCapture(e.pointerId);e.preventDefault()};
 cv.onpointermove=e=>{if(!d)return;const dx=e.clientX-d.x;if(!d.mv&&Math.abs(dx)<3)return;d.mv=true;$('recBox').classList.add('drag');const st=e.shiftKey?0.1:0.5;cropRot(Math.round((d.r-dx/DIAL)/st)*st)};
 cv.onpointerup=cv.onpointercancel=e=>{if(!d)return;const o=d;d=null;if(!o.mv&&e.type==='pointerup'){const r=cv.getBoundingClientRect();cropRot(Math.round(o.r+(e.clientX-r.left-r.width/2)/DIAL))}dialDone()};
 cv.ondblclick=()=>{cropRot(0);dialDone()};
 cv.addEventListener('wheel',e=>{if(!RECC)return;e.preventDefault();recStop();d=null;cv._a=(cv._a||0)+(Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY);const n=Math.trunc(cv._a/12);if(n){cv._a-=n*12;cropRot((RECC.r||0)+n*0.5);clearTimeout(wT);wT=setTimeout(dialDone,350)}},{passive:false});
 const stp=n=>()=>{if(!RECC)return;recStop();cropRot(Math.round(((RECC.r||0)+n)*2)/2);dialDone()};$('recRm').onclick=stp(-0.5);$('recRp').onclick=stp(0.5);$('recDeg').onclick=()=>{if(RECC){cropRot(0);dialDone()}}}
window.addEventListener('resize',()=>{if(STEP==='rec')recLayout()});
if(window.ResizeObserver)new ResizeObserver(()=>requestAnimationFrame(()=>{if(STEP==='rec'&&RECF)recLayout()})).observe($('recStage').closest('.card'));
// v2.41 – „dämlich, dass man das nicht von jeder Seite packen kann“: 4 Ecken + 4 Kanten. Festes Format: Ecke = Größe (gegenüber bleibt
// stehen), Kante = Größe um die Mitte der anderen Achse; Frei: jede Seite einzeln.
{let op=null;const box=$('recBox');
 box.onpointerdown=e=>{if(!RECC||e.button>0||e.target.closest('#recGrid,#recNah'))return;if(nahGreif(e))return;if(recNurBild()){const x=recObj(recMap(recT));if(x)recOeffne(srcOf(x),recMap(recT).s);return}const r=box.getBoundingClientRect(),px=(e.clientX-r.left)/r.width,py=(e.clientY-r.top)/r.height;
  const h=e.target.dataset&&e.target.dataset.h,inside=px>=RECC.x&&px<=RECC.x+RECC.w&&py>=RECC.y&&py<=RECC.y+RECC.h,mode=h||(inside?'move':'jump');
  if(mode==='jump'){RECC.x=Math.max(0,Math.min(1-RECC.w,px-RECC.w/2));RECC.y=Math.max(0,Math.min(1-RECC.h,py-RECC.h/2));RECC=cropKeep(RECC);cropDraw()}
  op={mode,r,px,py,c:Object.assign({},RECC)};box.classList.add('drag');box.setPointerCapture(e.pointerId);e.preventDefault()};
 box.onpointermove=e=>{if(!op)return;const px=Math.max(0,Math.min(1,(e.clientX-op.r.left)/op.r.width)),py=Math.max(0,Math.min(1,(e.clientY-op.r.top)/op.r.height)),c=op.c;
  if(op.mode==='move'||op.mode==='jump'){RECC=Object.assign({},c,{x:Math.max(0,Math.min(1-c.w,c.x+px-op.px)),y:Math.max(0,Math.min(1-c.h,c.y+py-op.py))});RECC=cropKeep(RECC);cropDraw();return}
  const va=recVA(),ar=cropFest(),m=op.mode,MIN=0.1;let x0=c.x,y0=c.y,x1=c.x+c.w,y1=c.y+c.h;
  if(m.includes('w'))x0=Math.min(px,x1-MIN);if(m.includes('e'))x1=Math.max(px,x0+MIN);if(m.includes('n'))y0=Math.min(py,y1-MIN);if(m.includes('s'))y1=Math.max(py,y0+MIN);
  if(ar){const k=va/ar;let w=x1-x0,hh=y1-y0;                    // h = w·va/ar (Anteile)
   if(m.length===2){if(w*k>hh)hh=w*k;else w=hh/k;const ax=m.includes('w')?c.x+c.w:c.x,ay=m.includes('n')?c.y+c.h:c.y;
    const lim=Math.min(m.includes('w')?ax:1-ax,(m.includes('n')?ay:1-ay)/k);w=Math.min(w,lim);hh=w*k;x0=m.includes('w')?ax-w:ax;y0=m.includes('n')?ay-hh:ay}
   else{const cx=c.x+c.w/2,cy=c.y+c.h/2;if(m==='n'||m==='s'){w=hh/k}else{hh=w*k}
    const ay=m==='n'?c.y+c.h:c.y,ax=m==='w'?c.x+c.w:c.x;
    if(m==='n'||m==='s'){w=Math.min(w,2*Math.min(cx,1-cx),(m==='n'?ay:1-ay)/k);hh=w*k;x0=cx-w/2;y0=m==='n'?ay-hh:ay}
    else{hh=Math.min(hh,2*Math.min(cy,1-cy),(m==='w'?ax:1-ax)*k);w=hh/k;y0=cy-hh/2;x0=m==='w'?ax-w:ax}}
   x1=x0+w;y1=y0+hh}
  RECC=cropKeep({x:Math.max(0,x0),y:Math.max(0,y0),w:Math.min(1,x1)-Math.max(0,x0),h:Math.min(1,y1)-Math.max(0,y0),r:c.r||0});RECC.bw=RECC.w;RECC.bh=RECC.h;cropDraw()};
 box.onpointerup=box.onpointercancel=()=>{box.classList.remove('drag');if(op){op=null;uPush({k:'set',el:'Mini Zuschnitt',v:REC.fmt+' '+['x','y','w','h'].map(k=>RECC[k].toFixed(2)).join(','),where:'Bild'});if(!FMT_AR[REC.fmt]&&RECF===RECS[0])cropAlle();uSync('rec','Zuschnitt');prevBox();recCapStill();fxPrevSoon()}}}
