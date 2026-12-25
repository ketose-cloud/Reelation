/* ---------- Clip-Leiste + Stellen raussuchen (v2.55) ----------
   Nachricht 25.12.: „das Video aufmachen, sich Stellen raussuchen und dann mit den Stellen arbeiten … vorher auskuratieren“.
   Clip antippen → er liegt da, wo sonst die Timeline ist. Drüberziehen = eine Stelle (RECX mit p:1), sie liegt sofort in der Ablage unten.
   Darüberfahren zeigt das Bild unter der Maus, ohne zu klicken. ↵ = in den Schnitt. */
let stSel=null,stDn=null,stIn=null,stMaus=null,stBlick=null,recTlV=null;
const STY={r:[0,20],f:[24,92],t:[120,42]};
function recOeffne(S,t){if(!S||!S.dur)return;recStop();$('recFxImg').hidden=true;if(recOffen){Object.assign(RECF,{pps:recPps,x0:recX0});if(RECF===S&&t==null){recZu();return}}else recTlV={pps:recPps,x0:recX0,fit:!recEdited};
 recOffen=true;stSel=null;stIn=null;stMaus=null;RECF=S;if(!mmAn())recVidQ($('recVid'),S);recPps=S.pps;recX0=S.x0;if(t!=null)S.t=t;$('p-rec').classList.add('offen');recMsg('');recToolSet('v');recKlips();recInfo();recShelfDraw();recLayout();recFollow();stZeig(S.t);ev('mini_clip_auf',{clip:srcNum(S)})}
function recZu(){if(!recOffen)return;recStop();Object.assign(RECF,{pps:recPps,x0:recX0});recOffen=false;stSel=null;stIn=null;$('p-rec').classList.remove('offen');recPps=recTlV&&!recTlV.fit?recTlV.pps:0;recX0=recTlV?recTlV.x0:0;recMsg('');recKlips();recInfo();recLayout();recDraw();recShowTl(recT)}
// ---- Leiste: „Schnitt“ + jeder Clip mit Nummer + „＋“
function recKlips(){const box=$('recKlips'),da=RECS.length>0,wo=da?$('recKz'):$('recKopf');if($('recBar').parentElement!==wo)wo.appendChild($('recBar'));$('recKopf').hidden=da;$('recLib').options[0].textContent=da?'Frühere …':'Frühere Aufnahme …';box.innerHTML='';const mach=(kl,tx,ti)=>{const b=document.createElement('button');b.type='button';b.className=kl;b.title=ti||'';if(tx)b.textContent=tx;return b};
 const sch=mach('kSchnitt'+(recOffen?'':' on'),'Schnitt','Zurück zur Timeline (Esc)');sch.onclick=()=>recZu();box.appendChild(sch);
 RECS.forEach((S,i)=>{const e=document.createElement('div');e.className='kl'+(recOffen&&RECF===S?' on':'')+(S.dur?'':' laedt');e.style.setProperty('--f',srcFarbe(S));e.title=S.name+' – antippen: Stellen raussuchen · reinziehen: ganzer Clip';
  const c=document.createElement('canvas');c.width=144;c.height=84;const T=S.strip;if(T){const r=T.w/T.h,k=Math.max(144/r,84);recThumb(c.getContext('2d'),S.dur*.4,72-k*r/2,42-k/2,k*r,k,T)}e.appendChild(c);
  const n=mach('kn',String(i+1),'Ab dem Spielkopf zu diesem Clip wechseln (Taste '+(i+1)+')');n.onpointerdown=x=>x.stopPropagation();n.onclick=()=>recOffen?recOeffne(S):recWechsel(i);n.disabled=RECS.length<2;e.appendChild(n);
  if(S.runsFor&&song&&S.runsFor===song.id&&S.runs&&S.runs.length||ownSound()&&S.id===song.id){const z=document.createElement('i');z.textContent='🎯';z.title='Dein Song läuft in diesem Clip mit';e.appendChild(z)}
  const x=mach('kx','×','Clip entfernen');x.onpointerdown=q=>q.stopPropagation();x.onclick=()=>recWeg(S);e.appendChild(x);
  e.onpointerdown=q=>{if(S.dur)recShelfDown(q,0,{q:S.id,a:0,b:S.dur})};box.appendChild(e)});
 const l=document.createElement('label');l.className='kplus';l.title='Weiteren Clip laden';l.textContent='＋ Clip';l.htmlFor='fRec2';box.appendChild(l);stKnopf()}
function stKnopf(){const b=$('recReinB');b.textContent=stSel?'↵ In den Schnitt':'↵ Ganzen Clip rein';b.classList.toggle('voll',!!stSel)}
// ---- Ansicht des Clips
function stZeig(t,nurBild){const S=RECF;t=Math.max(0,Math.min(S.dur-.02,t));if(!nurBild){S.t=t;recFollow();recPhDraw()}$('recTag').textContent='';recSeek(t);recCapStill()}
const stListe=()=>RECX.filter(x=>x.p&&srcOf(x)===RECF);
function stZeichne(cv,W){const S=RECF,dpr=devicePixelRatio||1,PW=Math.round(W*dpr),PH=Math.round(RH*dpr);if(cv.width!==PW||cv.height!==PH){cv.width=PW;cv.height=PH}const c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,RH);const x=recTX,[fy,fh]=STY.f,[ty,th]=STY.t,X0=Math.max(RG,x(0)),X1=Math.min(W,x(S.dur));
 const step=[0.1,0.2,0.5,1,2,5,10,30,60,120].find(s=>s*recPps>=64)||300,sub=step/5;c.font='600 10px system-ui,sans-serif';c.textBaseline='alphabetic';
 for(let k=Math.floor(recX0/sub);k*sub<=Math.min(S.dur,recXT(W));k++){const t=k*sub,X=x(t);if(X<RG-1)continue;const big=k%5===0;c.fillStyle=big?'rgba(255,255,255,.5)':'rgba(255,255,255,.18)';c.fillRect(X,big?11:15,1,big?9:5);if(big){c.fillStyle='#9aa1c0';c.fillText(step<1?fmt(t):Math.floor(t/60)+':'+String(Math.round(t%60)).padStart(2,'0'),X+3,10)}}
 c.save();c.beginPath();c.rect(RG,0,W-RG,RH);c.clip();
 // Bilder
 c.save();rrect(c,x(0),fy,S.dur*recPps,fh,6);c.fillStyle='#151a2e';c.fill();c.clip();if(S.strip){const tw=fh*S.strip.w/S.strip.h;for(let k=Math.max(0,Math.floor((RG-x(0))/tw));x(0)+k*tw<X1;k++)recThumb(c,(k*tw+tw/2)/recPps,x(0)+k*tw,fy,tw+.5,fh,S.strip)}c.restore();
 // Ton des Clips
 c.fillStyle='#0d1020';c.fillRect(X0,ty,X1-X0,th);c.fillStyle='#4a5275';if(S.ton.length)for(let X=Math.floor(X0);X<X1;X+=2){const a=Math.max(0,Math.floor(recXT(X)*20)),b=Math.max(a+1,Math.floor(recXT(X+2)*20));let m=0;for(let j=a;j<b&&j<S.ton.length;j++)if(S.ton[j]>m)m=S.ton[j];const h=Math.max(1,m/99*(th-6));c.fillRect(X,ty+(th-h)/2,1.4,h)}
 else{c.fillStyle='#4a5275';c.fillText('ohne Ton',X0+8,ty+th/2+4)}
 // Wo im Clip läuft die Song-Stelle?
 const s0=srcSoll(S,0);if(song&&s0!=null&&!(recOwn()&&S.id===song.id)){const a=x(s0),w=(recOwn()?recV1L():recL())*recPps;c.fillStyle='rgba(126,231,135,.20)';c.fillRect(a,ty,w,th);c.fillStyle='#7ee787';c.fillRect(a,ty,2,th);c.font='700 10px system-ui,sans-serif';c.fillText('🎯 deine Song-Stelle',Math.max(RG,a)+6,ty+11)}
 // Stellen: hell, der Rest abgedunkelt
 const L=stListe(),neu=stDn&&stDn.neu;const alle=neu&&!L.includes(neu)?L.concat(neu):L;if(alle.length){c.fillStyle='rgba(8,9,18,.55)';let p=RG;alle.slice().sort((a,b)=>a.a-b.a).forEach(o=>{const a=x(o.a),b=x(o.b);if(a>p)c.fillRect(p,fy,a-p,fh);p=Math.max(p,b)});if(p<X1)c.fillRect(p,fy,X1-p,fh)}
 alle.forEach((o,i)=>{const a=x(o.a),w=recLen(o)*recPps,on=o===stSel||o===neu,drin=recDrin(o);rrect(c,a+1,fy+1,Math.max(2,w-2),fh-2,5);c.lineWidth=on?3:2;c.strokeStyle=on?'#ffd60a':'#fff';c.stroke();
  if(on&&w>20){c.fillStyle='#ffd60a';for(const ex of[a+1,a+w-8]){rrect(c,ex,fy+fh/2-15,7,30,3);c.fill()}}
  if(w>30){const t=(drin?'✓ ':'')+recLen(o).toFixed(1).replace('.',',')+' s';c.font='700 11px system-ui,sans-serif';const tw=c.measureText(t).width+10,lx=Math.max(RG,a)+(on?12:5);rrect(c,lx,fy+fh-21,tw,16,4);c.fillStyle='rgba(0,0,0,.72)';c.fill();c.fillStyle='#fff';c.fillText(t,lx+5,fy+fh-9)}});
 if(stIn!=null){const X=x(stIn);c.fillStyle='#ffd60a';c.fillRect(X,fy-4,2,fh+8);c.beginPath();c.moveTo(X,fy-4);c.lineTo(X+9,fy+1);c.lineTo(X,fy+6);c.fill()}
 if(stMaus!=null&&!stDn){c.fillStyle='rgba(255,255,255,.55)';c.fillRect(x(stMaus),fy,1,fh+th+4)}
 if(!L.length&&!neu){const t='Drüberziehen = Stelle merken';c.font='600 13px system-ui,sans-serif';const w=c.measureText(t).width+28,X=RG+(W-RG)/2-w/2;rrect(c,X,fy+fh/2-15,w,30,15);c.fillStyle='rgba(0,0,0,.72)';c.fill();c.fillStyle='#fff';c.fillText(t,X+14,fy+fh/2+5)}
 c.restore();c.fillStyle=srcFarbe(S);rrect(c,7,fy+fh/2-9,16,18,4);c.fill();c.fillStyle='#0b0d18';c.font='800 11px system-ui,sans-serif';c.fillText(srcNum(S),12,fy+fh/2+4);recBalken()}
function stTreffer(e){const r=$('recCv').getBoundingClientRect(),X=e.clientX-r.left,y=e.clientY-r.top,t=Math.max(0,Math.min(RECF.dur,recXT(X)));if(y<STY.f[0]-2||X<RG)return{m:'scrub',t};
 const L=stListe(),k=stSel?[stSel].concat(L.filter(x=>x!==stSel)):L;for(const o of k){const a=recTX(o.a),b=recTX(o.b),z=Math.min(9,(b-a)/4+3);if(Math.abs(X-a)<=z)return{m:'l',o,t};if(Math.abs(X-b)<=z)return{m:'r',o,t}}
 for(const o of k)if(t>=o.a&&t<=o.b)return{m:'body',o,t};return{m:'neu',t}}
function stRunter(e,el){e.preventDefault();clearTimeout(stBlick);stMaus=null;const h=stTreffer(e);stDn=Object.assign({x0:e.clientX,t0:h.t,moved:false},h,h.o?{a0:h.o.a,b0:h.o.b}:{});el.setPointerCapture(e.pointerId);if(h.o)stSel=h.o;else if(h.m==='neu')stSel=null;stZeig(h.m==='l'?h.o.a:h.m==='r'?h.o.b-.04:h.t);stNeu()}
function stBewegt(e,el){const d=stDn,h=stTreffer(e);if(!d){el.style.cursor=h.m==='l'||h.m==='r'?'ew-resize':h.m==='body'?'grab':h.m==='neu'?'crosshair':'pointer';if(h.m==='scrub'||recProbe){if(stMaus!=null)stRaus();return}stMaus=h.t;clearTimeout(stBlick);stZeig(h.t,true);recTlDraw();return}
 if(!d.moved&&Math.abs(e.clientX-d.x0)<4)return;d.moved=true;const D=RECF.dur,S0=[0,D,...stListe().filter(x=>x!==d.o&&x!==d.neu).flatMap(x=>[x.a,x.b])];let t=h.t;if(!(e.metaKey||e.ctrlKey)){const z=S0.find(s=>Math.abs(s-t)*recPps<=6);if(z!=null)t=z}t=Math.round(t*100)/100;
 if(d.m==='scrub'){stZeig(h.t);return}
 if(d.m==='neu'){if(!d.neu)d.neu={q:RECF.id,p:1,a:d.t0,b:d.t0};d.neu.a=Math.min(d.t0,t);d.neu.b=Math.max(d.t0,t)}
 else if(d.m==='l')d.o.a=Math.max(0,Math.min(d.o.b-.15,t));else if(d.m==='r')d.o.b=Math.min(D,Math.max(d.o.a+.15,t));else{const l=d.b0-d.a0;d.o.a=Math.max(0,Math.min(D-l,d.a0+h.t-d.t0));d.o.b=d.o.a+l;t=d.o.a}
 stZeig(t);const o=d.neu||d.o;$('recTag').textContent=recLen(o).toFixed(1).replace('.',',')+' s';recTlDraw()}
function stHoch(e){const d=stDn;stDn=null;if(!d)return;$('recTag').textContent='';if(d.neu){if(recLen(d.neu)>=.15&&e.type!=='pointercancel')stMerke(d.neu);else recTlDraw();return}if(d.moved&&d.o){recChanged('Stelle geändert',fmt(d.o.a)+'–'+fmt(d.o.b));return}recTlDraw()}
function stRaus(){if(stMaus==null)return;stMaus=null;recTlDraw();clearTimeout(stBlick);stBlick=setTimeout(()=>{if(recOffen&&!stDn&&!recProbe)stZeig(RECF.t,true)},60)}
// Stelle merken: nur die Ablage ändert sich, der Schnitt nicht (recEdited bleibt, wie es war – sonst legte die Lippensync-Suche nichts mehr zurecht)
function stMerke(o){RECX.push(o);stSel=o;const ed=recEdited;recChanged('Stelle gemerkt',(RECS.length>1?'Clip '+srcNum(RECF)+' ':'')+fmt(o.a)+'–'+fmt(o.b));recEdited=ed;stNeu();recMsg('')}
function stNeu(){stKnopf();recShelfDraw();recTlDraw()}
function stRein(){const o=stSel||{q:RECF.id,a:0,b:RECF.dur};recRein(o);stNeu()}
function stWeg(){if(!stSel){recMsg('Erst eine Stelle antippen');return}const o=stSel;RECX=RECX.filter(x=>x!==o);stSel=null;const ed=recEdited;recChanged('Stelle weg',fmt(o.a)+'–'+fmt(o.b));recEdited=ed;stNeu()}
function stTaste(e,k){const S=RECF,ok=()=>{e.preventDefault();recStop()};if(e.metaKey||e.ctrlKey||e.altKey)return;
 if(k==='escape'){ok();recZu()}else if(k==='enter'){ok();stRein()}else if(k==='delete'||k==='backspace'){ok();stWeg()}
 else if(k==='i'){const t=recProbe?recProbe.v.currentTime:S.t;e.preventDefault();if(stSel&&t<stSel.b-.15&&t>=stSel.a-1e-3&&!recProbe){stSel.a=t;recChanged('Stelle geändert')}else{stIn=t;stSel=null;stNeu()}}
 else if(k==='o'){const t=recProbe?recProbe.v.currentTime:S.t;e.preventDefault();if(stIn!=null&&t>stIn+.15){const o={q:S.id,p:1,a:stIn,b:t};stIn=null;stMerke(o)}else if(stSel&&t>stSel.a+.15){stSel.b=t;recChanged('Stelle geändert')}else recMsg('Erst I = Anfang, dann O = Ende')}
 else if(k==='arrowleft'||k==='arrowright'){ok();stZeig(S.t+(k==='arrowleft'?-1:1)*(e.shiftKey?1:1/30))}
 else if(k==='arrowup'||k==='arrowdown'){ok();const L=stListe().sort((a,b)=>a.a-b.a),n=k==='arrowup'?L.filter(x=>x.a<S.t-.02).pop():L.find(x=>x.a>S.t+.02);if(n){stSel=n;stZeig(n.a);stNeu()}}
 else if(k==='home'||k==='end'){ok();stZeig(k==='home'?0:S.dur)}else if(k==='+'||k==='=')recZoom(1.6);else if(k==='-')recZoom(1/1.6);else if(k==='0')recZfit()}
// Abspielen mit dem Ton des Clips; ist eine Stelle ausgewählt, nur sie
function stSpiel(){const S=RECF,v=$('recVid'),o=stSel,a=o?(S.t>=o.a-.05&&S.t<o.b-.1?S.t:o.a):S.t>=S.dur-.1?0:S.t,b=o?o.b:S.dur,me=recProbe={st:1,srcs:[],raf:0,v};clearTimeout(recSeekT);stMaus=null;$('recPlay').innerHTML=IC_STOP;
 const los=()=>{if(recProbe!==me)return;recVidTf(1);$('recBox').classList.add('spielt');v.muted=false;try{v.currentTime=a}catch(e){}v.play().catch(()=>{v.muted=true;v.play().catch(()=>recStop())});
  const tick=()=>{if(recProbe!==me)return;if(v.ended||!v.seeking&&v.currentTime>=b){S.t=o?o.a:0;me.fest=true;recStop();return}if(!v.seeking){S.t=v.currentTime;if(!recFollow(1))recPhDraw()}me.raf=requestAnimationFrame(tick)};tick()};
 if(recVidQ(v,S)||v.readyState<1)v.addEventListener('loadedmetadata',los,{once:true});else los()}
function stStopp(p){const v=p.v;if(!p.fest&&v.readyState&&!v.seeking)RECF.t=v.currentTime;v.pause();v.muted=true;$('recBox').classList.remove('spielt');$('recPlay').innerHTML=IC_PLAY;stZeig(RECF.t)}
$('recReinB').onclick=()=>stRein();$('recAlleB').onclick=()=>recAlleRein();recKlips();
