// ---- Timeline-Rechnung
const recOwn=()=>ownSound(),recLen=x=>x.b-x.a,recRt=t=>Math.round(t*30)/30;
function recV1L(){return RECE.reduce((s,x)=>s+recLen(x),0)}
function recStarts(){const o=[];let acc=0;RECE.forEach(x=>{o.push(acc);acc+=recLen(x)});return o}
function recCap(){return recOwn()?recV1L():Math.min(recL(),recOutL||1e9)}      // länger kann das Video nicht werden (Song-Stelle bzw. gekürzt)
// Was am Ende zu sehen ist: V2 über V1, bis zur ersten Lücke oder bis der Song zu Ende ist
function recFlat(){const st=recStarts(),cap=recCap(),P=new Set([0]),out=[];st.forEach((t,i)=>{P.add(t);P.add(t+recLen(RECE[i]))});RECV.forEach(x=>{P.add(x.t);P.add(x.t+recLen(x))});
 const pts=[...P].sort((a,b)=>a-b);
 for(let k=0;k<pts.length-1;k++){const p=pts[k],q=Math.min(cap,pts[k+1]);if(p>=cap-1e-3)break;if(pts[k+1]-p<0.004)continue;const m=(p+pts[k+1])/2;
  let ln=2,i=RECV.findIndex(x=>m>=x.t&&m<x.t+recLen(x)),a;if(i>=0)a=RECV[i].a+p-RECV[i].t;else{ln=1;i=RECE.findIndex((x,j)=>m>=st[j]&&m<st[j]+recLen(x));if(i<0)break;a=RECE[i].a+p-st[i]}
  const L=out[out.length-1];if(L&&L.ln===ln&&L.i===i)L.t1=q;else out.push({t0:p,t1:q,a,ln,i})}
 return out}
function recTotal(){const f=recFlat();return f.length?f[f.length-1].t1:0.1}
function recMap(t,F){F=F||recFlat();if(!F.length)return{k:-1,ln:0,i:-1,s:0};let k=F.findIndex(x=>t<x.t1);if(k<0)k=F.length-1;const x=F[k];return{k,ln:x.ln,i:x.i,s:x.a+Math.max(0,Math.min(t,x.t1)-x.t0)}}
const recObj=s=>s&&((s.ln===1?RECE:RECV)[s.i]||null);
const recPos=s=>s.ln===1?recStarts()[s.i]:RECV[s.i].t;
// ---- Lippensync je Clip (v2.55): S.runs = Läufe des Songs im Ton des Clips [[von, bis, Versatz]], Songzeit = Clipzeit + Versatz. Kein Lauf = der
// Clip hat mit dem Song nichts zu tun – dann mischt sich nichts ein
function songZeit(t){if(!recOwn())return song.start+t;const st=recStarts();for(let i=0;i<RECE.length;i++)if(t>=st[i]-1e-3&&t<st[i]+recLen(RECE[i])+1e-3)return RECE[i].a+t-st[i];return null}
function srcSoll(S,t){if(!S||!song)return null;const z=songZeit(t);if(z==null)return null;if(recOwn()&&S.id===song.id)return z;if(S.runsFor!==song.id||!S.runs)return null;
 for(const mehr of[.3,4.5])for(const[a,b,off]of S.runs){const v=z-off;if(v>=a-mehr&&v<=b+mehr&&v>=0&&v<S.dur)return v}return null}   // Lauf-Enden sind grob gemessen (6-s-Stücke) → notfalls ein Stück weiter
// Umgekehrt: wo in der Timeline läuft die Song-Stelle, die bei Clip-Zeit v zu hören ist?
function sollT(S,v){if(!S||!song||S.runsFor!==song.id||!S.runs)return null;const r=S.runs.find(([a,b])=>v>=a-.3&&v<=b+.3);if(!r)return null;const z=v+r[2];
 if(!recOwn())return z-song.start;const st=recStarts();for(let i=0;i<RECE.length;i++)if(z>=RECE[i].a-1e-3&&z<RECE[i].b)return st[i]+z-RECE[i].a;return null}
const recInSync=(x,t0)=>{const S=srcOf(x);if(!S||recOwn()&&S.id===song.id)return false;const v=srcSoll(S,t0);return v!=null&&Math.abs(x.a-v)<.06};
function recDefault(){const d=RECS[0].dur,q=RECS[0].id;RECV=[];RECX=RECX.filter(x=>x.p);recOutL=null;
 if(recOwn())RECE=[{q,a:song.start,b:Math.min(d,song.end)}];else{const a=recSyncAt!=null&&recSyncAt>0&&recSyncAt<d-1?recSyncAt:0;RECE=[{q,a,b:d}];if(a>0.5)RECX.push({q,a:0,b:a})}
 recSel=null;recT=0;recEdited=false;recAt=RECE[0].a;recPps=0;recX0=0}
function recMsg(t){$('recMsg').textContent=t||''}
function recChanged(lab,v){recEdited=true;recAt=RECE.length?RECE[0].a:0;recT=Math.max(0,Math.min(recT,recTotal()));
 uPush({k:'set',el:'Mini '+lab,v:v||RECE.map(x=>(RECS.length>1?'C'+srcNum(srcOf(x))+' ':'')+fmt(x.a)+'–'+fmt(x.b)).join(' | ')+(RECV.length?' · V2 '+RECV.map(x=>fmt(x.a)+'–'+fmt(x.b)+' @'+fmt(x.t)).join(' | '):''),where:'Bild'});uSync('rec',lab);recMerken();recDraw();if(recProbe&&recProbe.neu)recProbe.neu()}
const recPart=(x,a,b)=>Object.assign({a,b},x.q?{q:x.q}:{},x.fx?{fx:Object.assign({},x.fx)}:{},x.n?{n:Object.assign({},x.n)}:{});   // Teil eines Stücks behält Effekt und „Näher ran“
// ---- Ansicht: Zeit ↔ Pixel
const RG=30,RY={r:[0,20],t:[21,15],v2:[39,36],v1:[78,52],s:[133,30]},RH=166;
const recW=()=>Math.max(200,$('recTl').clientWidth-RG);
function recMaxT(){return Math.max(recV1L(),recOwn()?0:recL(),...RECV.map(x=>x.t+recLen(x)))}
const recCur=()=>recOffen?RECF.t:recT,recSpan=()=>recOffen?RECF.dur*1.01:Math.max(recMaxT(),RECS[0].dur,recOwn()?0:recL())*1.03,recMinPps=()=>recW()/recSpan(),recTX=t=>RG+(t-recX0)*recPps,recXT=x=>recX0+(x-RG)/recPps;
function recFit(all){if(recOffen){recPps=recW()/recSpan();recX0=0;return}const v=recV1L(),L=recOwn()?v:recL(),span=all||v<=L*1.35?recMaxT()*1.03:L*1.35;recPps=recW()/span;recX0=0}
function recViewFix(){if(!recPps)recFit();if(recDn&&!recDn.drag)return;   // beim Rand-Ziehen bleibt der Maßstab stehen
 recPps=Math.max(recMinPps(),Math.min(600,recPps));recX0=Math.max(0,Math.min(recX0,recSpan()-recW()/recPps))}
function recZoom(k,at){if(at==null){at=recCur();const x=recTX(at);if(x<RG||x>RG+recW())at=recX0+recW()/recPps/2}const x=recTX(at);recPps=Math.max(recMinPps(),Math.min(600,recPps*k));recX0=at-(x-RG)/recPps;recTlDraw()}
function recFollow(page){const w=recW()/recPps,t=recCur();if(t<recX0)recX0=t-(page?0:w*0.02);else if(t>recX0+w)recX0=page?t:t-w*0.98;else return false;recTlDraw();return true}
// ---- Zeichnen
function recDraw(){recShelfDraw();recTlDraw();if(typeof fxUI==='function')fxUI();nahUI()}
let recWP=null,recWK='';
function recPeaks(){if(!song||!song.buf)return null;if(recWK===song.id)return recWP;const d=song.buf.getChannelData(0),h=Math.floor(song.buf.sampleRate/200),n=Math.floor(d.length/h);recWP=new Float32Array(n);
 for(let i=0;i<n;i++){let m=0;for(let j=i*h,e=j+h;j<e;j+=3){const v=Math.abs(d[j]);if(v>m)m=v}recWP[i]=m}let mx=0.02;for(const v of recWP)if(v>mx)mx=v;for(let i=0;i<n;i++)recWP[i]/=mx;recWK=song.id;return recWP}
function rrect(c,x,y,w,h,r){r=Math.max(0,Math.min(r,w/2,h/2));c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function recThumb(c,s,x,y,w,h,S){S=S||recStrip;if(!S)return;const k=Math.max(0,Math.min(S.n-1,Math.round(s/S.dur*S.n)));c.drawImage(S.im,(k%S.cols)*S.w,Math.floor(k/S.cols)*S.h,S.w,S.h,x,y,w,h)}
function recClipPaint(c,x,o,row,sel,W,o2){const y=RY[row][0],h=RY[row][1],w=recLen(o)*recPps,L=Math.max(RG-20,x),R=Math.min(W+20,x+w);if(R<=L||w<1)return;o2=o2||{};
 c.save();c.globalAlpha=o2.alpha||1;rrect(c,x+0.5,y,Math.max(1.5,w-1),h,5);c.fillStyle=row==='v2'?'#2b2350':'#1d2744';c.fill();c.save();c.clip();const Q=srcOf(o),ST=Q&&Q.strip;
 if(ST){const tw=Math.max(12,h*ST.w/ST.h);for(let k=Math.floor((L-x)/tw);x+k*tw<R;k++)recThumb(c,o.a+(k*tw+tw/2)/recPps,x+k*tw,y,tw+0.5,h,ST)}
 const g=c.createLinearGradient(0,y+h-20,0,y+h);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.72)');c.fillStyle=g;c.fillRect(L,y+h-20,R-L,20);
 if(o.fx&&typeof FXN!=='undefined'){const q=c.createLinearGradient(x,0,x+Math.max(60,w),0);q.addColorStop(0,'#7b5cff');q.addColorStop(1,'#ff5ad1');c.fillStyle=q;c.fillRect(L,y,R-L,13)}
 if(RECS.length>1&&Q){c.fillStyle=srcFarbe(Q);c.fillRect(L,y+h-3,R-L,3)}
 c.fillStyle='#fff';c.textBaseline='alphabetic';let lx=Math.max(x,RG)+6;
 if(RECS.length>1&&Q&&R-lx>16){c.fillStyle=srcFarbe(Q);rrect(c,lx-2,y+h-19,14,13,3);c.fill();c.fillStyle='#0b0d18';c.font='800 10px system-ui,sans-serif';c.fillText(srcNum(Q),lx+2,y+h-9);c.fillStyle='#fff';lx+=16}
 if(R-lx>26){c.font='700 10.5px system-ui,sans-serif';c.fillText(recLen(o).toFixed(1).replace('.',',')+' s'+(o2.sync?' · 🎯':''),lx,y+h-(RECS.length>1?8:5));if(o.fx&&typeof FXN!=='undefined'){c.font='700 9px system-ui,sans-serif';c.fillText('✨ '+FXN[o.fx.m]+(fxTr(o.fx)!=='weich'?' · '+FXT[fxTr(o.fx)]:''),lx,y+10)}}
 if(nahVon(o)&&R-L>74){const t=nahTxt(o.n.z);c.font='800 10px system-ui,sans-serif';const b=c.measureText(t).width+10,X=R-b-(sel?11:5);c.fillStyle='#ffd60a';rrect(c,X,y+h-20,b,15,4);c.fill();c.fillStyle='#111';c.fillText(t,X+5,y+h-9)}
 c.restore();rrect(c,x+1,y+0.5,Math.max(1,w-2),h-1,5);c.lineWidth=sel?2.5:1;c.strokeStyle=sel?'#ffd60a':row==='v2'?'#8f7bff':'rgba(140,160,220,.55)';c.stroke();
 if(sel&&w>22){c.fillStyle='#ffd60a';for(const ex of[x+1,x+w-7]){rrect(c,ex,y+h/2-12,6,24,3);c.fill()}c.fillStyle='rgba(0,0,0,.55)';c.fillRect(x+3.5,y+h/2-6,1,12);c.fillRect(x+w-4.5,y+h/2-6,1,12)}c.restore()}
let recDn=null;                                                                 // laufendes Ziehen
function recOff(j){const d=recDn;if(!d||d.m!=='l'||d.ln!==1||!d.moved)return 0;const g=RECE[d.i].a-d.a0;return j>=d.i?(d.i===0&&g<0?0:g):0}   // linken Rand ziehen: die Kante folgt der Maus, die Lücke schließt sich beim Loslassen
function recTlDraw(){const cv=$('recCv');if(!cv||!recDur||!RECE.length||!song)return;const W=$('recTl').clientWidth;if(!W)return;recViewFix();if(recOffen){stZeichne(cv,W);return}const dpr=devicePixelRatio||1,PW=Math.round(W*dpr),PH=Math.round(RH*dpr);
 if(cv.width!==PW||cv.height!==PH){cv.width=PW;cv.height=PH}const c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,RH);
 const own=recOwn(),Tend=recTotal(),st=recStarts(),v1=recV1L(),x=recTX,d=recDn;
 for(const k of['v2','v1','s']){c.fillStyle='#0d1020';c.fillRect(RG,RY[k][0],W-RG,RY[k][1])}
 // Lineal + Takt
 const step=[0.1,0.2,0.5,1,2,5,10,30,60,120].find(s=>s*recPps>=64)||300,sub=step/5;c.font='600 10px system-ui,sans-serif';c.textBaseline='alphabetic';
 for(let k=Math.floor(recX0/sub);k*sub<=recXT(W);k++){const t=k*sub,X=x(t);if(X<RG-1)continue;const big=k%5===0;c.fillStyle=big?'rgba(255,255,255,.5)':'rgba(255,255,255,.18)';c.fillRect(X,big?11:15,1,big?9:5);
  if(big){c.fillStyle='#9aa1c0';c.fillText(step<1?fmt(t):Math.floor(t/60)+':'+String(Math.round(t%60)).padStart(2,'0'),X+3,10)}}
 if(!own&&song.an&&song.an.downs)for(const b of song.an.downs){const t=b-song.start;if(t<0||t>recL())continue;const X=x(t);if(X<RG||X>W)continue;c.fillStyle='rgba(255,214,10,.16)';c.fillRect(X,RY.v2[0],1,RY.s[0]+RY.s[1]-RY.v2[0])}
 c.save();c.beginPath();c.rect(RG,0,W-RG,RH);c.clip();
 // V1, V2
 RECE.forEach((o,i)=>recClipPaint(c,x(st[i]+recOff(i)),o,'v1',recSel&&recSel.ln===1&&recSel.i===i,W,{alpha:d&&d.drag&&!d.copy&&d.ln===1&&d.i===i?0.3:1,sync:recInSync(o,st[i])}));
 RECV.forEach((o,i)=>recClipPaint(c,x(o.t),o,'v2',recSel&&recSel.ln===2&&recSel.i===i,W,{alpha:d&&d.drag&&!d.copy&&d.ln===2&&d.i===i?0.3:1,sync:recInSync(o,o.t)}));
 // Ton
 const pk=recPeaks(),[sy,sh]=RY.s;const wave=(t0,s0,len)=>{const X0=Math.max(RG,x(t0)),X1=Math.min(W,x(t0+len));if(X1<=X0)return;rrect(c,x(t0)+0.5,sy,Math.max(2,len*recPps-1),sh,5);c.fillStyle='#12352b';c.fill();if(!pk)return;c.fillStyle='#4fd6a0';
  for(let X=Math.floor(X0);X<X1;X+=2){const a=Math.floor((s0+recXT(X)-t0)*200),b=Math.max(a+1,Math.floor((s0+recXT(X+2)-t0)*200));let m=0;for(let j=Math.max(0,a);j<b&&j<pk.length;j++)if(pk[j]>m)m=pk[j];const h=Math.max(1,m*(sh-5));c.fillRect(X,sy+(sh-h)/2,1.4,h)}};
 if(own)RECE.forEach((o,i)=>wave(st[i],o.a,recLen(o)));else wave(0,song.start,recL());
 // Text
 const so=+(($('capShift')||{}).value)||0;c.font='600 10px system-ui,sans-serif';
 for(const o of capsEdl(typeof CAPS!=='undefined'?CAPS:[])){const X=x(o.s+so),w=(o.e-o.s)*recPps;if(X>W||X+w<RG)continue;rrect(c,X+0.5,RY.t[0],Math.max(2,w-1),RY.t[1]-1,3);c.fillStyle='rgba(126,231,135,.24)';c.fill();if(w>16){c.save();c.clip();c.fillStyle='#c9f7cf';c.fillText(o.t,Math.max(RG,X)+4,RY.t[0]+11);c.restore()}}
 // Ende: alles dahinter ist da, kommt aber nicht ins Video – und da steht auch, warum
 const mt=recMaxT(),eX=x(Tend);if(mt>Tend+0.04){c.fillStyle='rgba(8,9,18,.45)';c.fillRect(eX,RY.t[0],Math.max(0,x(mt)-eX),RH-RY.t[0])}
 const say=(t,y)=>{c.font='600 11px system-ui,sans-serif';const w=c.measureText(t).width+16,X=Math.max(RG,eX)+8;if(X+w>W-2)return;rrect(c,X,y,w,20,6);c.fillStyle='rgba(0,0,0,.75)';c.fill();c.fillStyle='#ffd60a';c.fillText(t,X+8,y+14)};
 if(!own&&Tend>=recCap()-0.04&&v1>Tend+0.04)say(recOutL?'Hier hört dein Video auf':'Song zu Ende – Rest bleibt draußen',sy+5);
 else if(!own&&Tend<recCap()-0.04)say('Kein Bild mehr – Video hört hier auf',RY.v1[0]+16);
 c.fillStyle='#ffd60a';c.fillRect(eX-1,0,2,RH);rrect(c,eX-31,0,31,13,3);c.fill();c.fillStyle='#111';c.font='800 9px system-ui,sans-serif';c.fillText('ENDE',eX-28,10);
 if(!own){const X=x(recCap());c.fillStyle='#4fd6a0';rrect(c,X-7,sy+4,6,sh-8,3);c.fill()}
 // Ziehen: Geist + Einfüge-Strich / Platz auf V2, Raster-Linie
 if(d&&d.drag){const T=d.tgt;if(T&&T.ln===1){const X=x(T.t);c.fillStyle='#7ee787';c.fillRect(X-1.5,RY.v1[0]-5,3,RY.v1[1]+10);c.beginPath();c.moveTo(X-6,RY.v1[0]-8);c.lineTo(X+6,RY.v1[0]-8);c.lineTo(X,RY.v1[0]-1);c.fill()}
  else if(T&&T.ln===2)recClipPaint(c,x(T.t),d.obj,'v2',true,W,{alpha:0.85})}
 if(d&&d.snap!=null){c.fillStyle='#ffd60a';c.fillRect(x(d.snap)-0.5,RY.t[0],1.5,RH-RY.t[0])}
 c.restore();
 // Spurnamen
 c.fillStyle='#0b0d18';c.fillRect(0,0,RG-1,RH);c.fillStyle='#8088a8';c.font='700 11px system-ui,sans-serif';[['V2','v2'],['V1','v1'],['♪','s'],['T','t']].forEach(([n,k])=>c.fillText(n,7,RY[k][0]+RY[k][1]/2+4));
 recBalken()}
function recBalken(){recPhDraw();const mx=recSpan(),vw=recW()/recPps,b=$('recSbT');b.style.left=(recX0/mx*100)+'%';b.style.width=Math.min(100,vw/mx*100)+'%'}
function recPhDraw(){nahUI();const X=recTX(recCur()),p=$('recTlPh');p.style.left=X+'px';p.hidden=X<RG-1||X>RG+recW()+1;$('recTime').textContent=recOffen?fmt(RECF.t)+' / '+fmt(RECF.dur):fmt(recT)+' / '+fmt(recTotal())}
// Ablage: deine Stellen (p, bleiben liegen, ✓ = im Schnitt) + was du aus der Timeline rausgeschnitten hast
const recDrin=o=>RECE.concat(RECV).some(y=>srcOf(y)===srcOf(o)&&Math.min(y.b,o.b)-Math.max(y.a,o.a)>.5*recLen(o)&&recLen(y)<2*recLen(o));
function recShelfDraw(){const s=$('recShelf'),was=s.hidden;s.hidden=!RECX.length;const box=$('recShelfB');box.innerHTML='';$('recShelfT').textContent=RECX.some(x=>x.p)?'Stellen':'Rausgeschnitten';
 RECX.forEach((o,i)=>{const e=document.createElement('div'),S=srcOf(o),ST=S&&S.strip,drin=o.p&&recDrin(o);e.className='sx'+(drin?' drin':'')+(recOffen&&o===stSel?' on':'');e.dataset.i=i;e.title=o.p?'Reinziehen oder klicken = in den Schnitt':'Reinziehen – oder klicken = am Spielkopf einfügen';const c=document.createElement('canvas');c.width=128;c.height=72;if(ST){const r=ST.w/ST.h,k=Math.max(128/r,72);recThumb(c.getContext('2d'),o.a+0.1,64-k*r/2,36-k/2,k*r,k,ST)}
  const b=document.createElement('b');b.textContent=(drin?'✓ ':'')+recLen(o).toFixed(1).replace('.',',')+' s';const x=document.createElement('button');x.type='button';x.className='sxw';x.textContent='×';x.title='Aus der Ablage nehmen';x.onpointerdown=ev=>ev.stopPropagation();x.onclick=()=>{RECX=RECX.filter(y=>y!==o);if(stSel===o)stSel=null;recChanged('Ablage')};
  e.append(c,b,x);if(RECS.length>1&&S)e.style.boxShadow='inset 0 -3px '+srcFarbe(S);e.onpointerdown=ev=>recShelfDown(ev,i);box.appendChild(e)});
 const frei=RECX.filter(x=>x.p&&!recDrin(x));$('recAlleB').hidden=frei.length<2;$('recAlleB').textContent='Alle '+frei.length+' rein';
 if(was!==s.hidden)requestAnimationFrame(recLayout)}
// ---- Vorschau
function recSeek(t){if(mmAn()){mmZeig(recT,t);return}const v=$('recVid');recVidQ(v,RECF);clearTimeout(recSeekT);recSeekT=setTimeout(()=>{$('recVid2').style.opacity=0;try{v.currentTime=Math.max(0,Math.min(t,(recDur||t)-0.05))}catch(e){}},16)}
function recShowTl(t){if(recOffen){stZeig(RECF.t);return}recT=Math.max(0,Math.min(recTotal(),t));recAktiv(srcOf(recObj(recMap(recT))));if(mmAn())mmZeig(recT);else{fxPrevSoon();recSeek(recMap(recT).s)}$('recTag').textContent='';recFollow();recPhDraw();recCapStill()}
function recShowEdge(s,txt){if(recDn&&recDn.obj)recAktiv(srcOf(recDn.obj));recSeek(s);$('recTag').textContent=txt;$('recFxImg').hidden=true}
// ---- Schneiden (Klinge, S, ⌘K)
function recCutAt(ln,i,t){const x=(ln===1?RECE:RECV)[i],t0=recPos({ln,i}),s=x.a+recRt(t)-t0;if(s-x.a<0.066||x.b-s<0.066){recMsg('Zu nah am Rand zum Schneiden');return false}
 if(ln===1)RECE.splice(i,1,recPart(x,x.a,s),recPart(x,s,x.b));else RECV.splice(i,1,Object.assign(recPart(x,x.a,s),{t:x.t}),Object.assign(recPart(x,s,x.b),{t:x.t+s-x.a}));
 if(recSel&&recSel.ln===ln&&recSel.i>i)recSel.i++;recChanged('Geschnitten',fmt(t));recMsg('✂ '+fmt(t));return true}
function recAtT(t){const m=recMap(t),st=recStarts();if(recSel){const x=recObj(recSel),p=x?recPos(recSel):0;if(x&&t>p&&t<p+recLen(x))return recSel}
 return m.i>=0&&t<recTotal()-1e-3?{ln:m.ln,i:m.i}:(()=>{const i=RECE.findIndex((x,j)=>t>=st[j]&&t<st[j]+recLen(x));return i<0?null:{ln:1,i}})()}
function recSplit(){const h=recAtT(recT);if(h)recCutAt(h.ln,h.i,recT)}
// ---- Rausnehmen: V1 rückt nach, das Stück liegt danach in der Ablage
function recShelve(o){RECX.push(recPart(o,o.a,o.b));if(RECX.length>24)RECX.shift()}
function recTake(s,shelf){const x=recObj(s);if(!x)return null;if(s.ln===1){if(RECE.length===1){recMsg('Ein Stück muss auf V1 bleiben');return null}
  const t0=recPos(s),l=recLen(x);RECE.splice(s.i,1);if(recT>t0)recT=Math.max(t0,recT-l)}else RECV.splice(s.i,1);if(shelf)recShelve(x);return x}
function recDelete(){if(!recSel){recMsg('Erst ein Stück antippen');return}const x=recTake(recSel,true);if(!x)return;recSel=null;recChanged('Gelöscht',fmt(x.a)+'–'+fmt(x.b));recShowTl(recT);recMsg('🗑 '+recLen(x).toFixed(1).replace('.',',')+' s raus – liegt in der Ablage')}
// Q / W wie in Premiere: vom letzten Schnitt bis zum Spielkopf weg / vom Spielkopf bis zum nächsten Schnitt weg
function recRipple(left){const st=recStarts(),i=RECE.findIndex((x,j)=>recT>=st[j]-1e-3&&recT<st[j]+recLen(x)-1e-3);if(i<0)return;const x=RECE[i],s=x.a+recRt(recT)-st[i];
 if(left?s-x.a<0.03:x.b-s<0.03)return;if((left?x.b-s:s-x.a)<0.066){recSel={ln:1,i};recDelete();return}
 recShelve(left?recPart(x,x.a,s):recPart(x,s,x.b));if(left){x.a=s;recT=st[i]}else x.b=s;recChanged(left?'Links weg':'Rechts weg',fmt(s));recShowTl(recT)}
// ---- Einfügen
function recPutV1(o,k){RECE.splice(k,0,recPart(o,o.a,o.b));recSel={ln:1,i:k}}
function recPutAt(o,t){const st=recStarts();let k=RECE.length;for(let i=0;i<RECE.length;i++){const e=st[i]+recLen(RECE[i]);if(t<=st[i]+0.066){k=i;break}if(t<e-0.066){const x=RECE[i],s=x.a+t-st[i];RECE.splice(i,1,recPart(x,x.a,s),recPart(x,s,x.b));k=i+1;break}}recPutV1(o,k);return recStarts()[k]}
// V2: was drunterliegt, wird überschrieben (wie Premiere)
function recPutV2(o,t,still){const e=t+recLen(o),keep=[];for(const x of RECV){const p=x.t,q=x.t+recLen(x);if(q<=t+1e-3||p>=e-1e-3){keep.push(x);continue}
  if(p<t-0.05)keep.push(Object.assign(recPart(x,x.a,x.a+t-p),{t:p}));if(q>e+0.05)keep.push(Object.assign(recPart(x,x.a+e-p,x.b),{t:e}));if(p>=t-0.05&&q<=e+0.05&&!still)recShelve(x)}
 const n=Object.assign(recPart(o,o.a,o.b),{t});keep.push(n);RECV=keep.sort((a,b)=>a.t-b.t);recSel={ln:2,i:RECV.indexOf(n)}}
function recPaste(o,lab){const t=recPutAt(o,recRt(recT));recT=t;recChanged(lab,fmt(o.a)+'–'+fmt(o.b));recShowTl(t+0.001);recMsg('＋ '+recLen(o).toFixed(1).replace('.',',')+' s eingefügt')}
// ---- Eine Stelle (oder ein ganzer Clip) in den Schnitt (v2.55). Nur wenn im Clip der Song läuft, bestimmt der Ton den Platz; sonst: Spielkopf.
// Solange du noch nichts geschnitten hast und das erste Video nur so daliegt, fängt die Timeline mit deiner Stelle an.
function recRein(o,still){const S=srcOf(o),own=recOwn(),l=recLen(o),n=recPart(o,o.a,o.b);let t=sollT(S,o.a);
 if(t!=null&&!(own&&S.id===song.id)){const L=own?recV1L():recL();if(t<0){n.a-=t;t=0}const m=recMap(t+.01),da=recObj(m);if(da&&srcOf(da)===S&&Math.abs(m.s-n.a)<.08){if(!still)recMsg('Liegt schon genau da – 🎯');return}if(recLen(n)>.3&&t<L-.3){n.b=Math.min(n.b,n.a+L-t);recPutV2(n,t);recT=Math.min(recTotal(),t+recLen(n));if(!still)recFertig(n,t,'🎯 Passend zum Ton gelegt');return}}
 const fremd=own&&S.id!==song.id,st=recStarts(),leer=!own&&!recEdited&&RECE.length===1&&!RECV.length&&!recInSync(RECE[0],0);
 if(leer){RECE=[n];recT=l;recEdited=true;recPps=0;if(!still)recFertig(n,0,'');return}
 const i=RECE.findIndex((x,j)=>recT>=st[j]-1e-3&&recT<st[j]+recLen(x)-1e-3),drueber=fremd||i>=0&&recInSync(RECE[i],st[i]);t=recRt(recT);
 if(drueber){t=Math.min(t,Math.max(0,(own?recV1L():recCap())-.3));recPutV2(n,t)}else t=recPutAt(n,t);recT=t+l;if(!still)recFertig(n,t,'')}
function recFertig(o,t,m){const p=recT;recChanged('Stelle rein',(RECS.length>1?'Clip '+srcNum(srcOf(o))+' ':'')+fmt(o.a)+'–'+fmt(o.b)+' @'+fmt(t));recT=Math.min(p,recTotal());if(!recOffen)recShowTl(recT);recMsg(m||'＋ '+recLen(o).toFixed(1).replace('.',',')+' s im Schnitt')}
function recAlleRein(){const L=RECX.filter(x=>x.p&&!recDrin(x));if(!L.length)return;recStop();if(!recEdited)recT=0;L.forEach(x=>recRein(x,true));const o=L[L.length-1];recFertig(o,Math.max(0,recT-recLen(o)),'＋ '+L.length+' Stellen im Schnitt');recShowTl(recT)}
// ---- Hin und Her: ab dem Spielkopf übernimmt Clip k, bis zum nächsten Schnitt (Taste 1–9, auch während es läuft – dann auf den Schlag gerückt).
// Läuft im Clip der Song mit, sitzt er lippensynchron. Sonst: deine nächste freie Stelle daraus, und ohne Stellen dort weiter, wo er zuletzt aufgehört hat
function recWechsel(k){const S=RECS[k];if(!S||!S.dur||!song)return;const laeuft=!!recProbe,own=recOwn(),st=recStarts();let t=recRt(Math.min(recT,recTotal()-.1));if(t<0)t=0;
 if(laeuft&&!own&&song.an&&song.an.beats){let b=null;for(const x of song.an.beats){const y=x-song.start;if(Math.abs(y-t)<=.12&&(b==null||Math.abs(y-t)<Math.abs(b-t)))b=y}if(b!=null&&b>=0)t=b}
 const i2=RECV.findIndex(x=>t>=x.t-.034&&t<x.t+recLen(x)-.066),i1=RECE.findIndex((x,j)=>t>=st[j]-.034&&t<st[j]+recLen(x)-.066),x=i2>=0?RECV[i2]:RECE[i1];if(!x)return;const p=i2>=0?x.t:st[i1];if(t-p<.066)t=p;
 if(own&&S.id===song.id){if(i2<0)return;const l=t-x.t;if(l<.066)RECV.splice(i2,1);else x.b=x.a+l}
 else{let bis=p+recLen(x);if(own&&i2<0){const nx=RECV.find(y=>y.t>t+1e-3);bis=Math.min(recV1L(),nx?nx.t:1e9)}
  const frei=RECX.find(y=>y.p&&srcOf(y)===S&&!recDrin(y)),soll=srcSoll(S,t);if(srcOf(x)===S&&(soll!=null||!frei))return;
  let a=soll,ende=S.dur;if(a==null&&frei){a=frei.a;ende=frei.b}if(a==null){a=0;let z=-1;recFlat().forEach(f=>{if(f.t0<t+1e-3&&srcOf(recObj(f))===S&&f.t0>z){z=f.t0;a=f.a+Math.min(f.t1,Math.max(f.t0,t))-f.t0}});if(S.dur-a<.5)a=0}
  const o={q:S.id,a,b:Math.min(ende,S.dur,a+bis-t)};if(recLen(o)<.1)return;
  if(i2>=0||own)recPutV2(o,t,true);else{const s=x.a+t-p,rest=x.b-s-recLen(o),neu=[];if(t>p+1e-3)neu.push(recPart(x,x.a,s));neu.push(o);if(rest>.05)neu.push(recPart(x,x.b-rest,x.b));RECE.splice(i1,1,...neu)}}
 recSel=null;const m=recT;recChanged('Wechsel','Clip '+(k+1)+' @'+fmt(t));recT=m;recMsg('');if(!laeuft)recShowTl(Math.max(m,t));else if(!recProbe||!recProbe.neu){recStop();$('recPlay').click()}}
// ---- Einrasten: Spielkopf, Schnitte, Takt, Text (⌘ halten = frei)
function recSnaps(skip){const o=[0,recT],st=recStarts();if(!recOwn()){o.push(recL());if(song.an&&song.an.downs)song.an.downs.forEach(b=>{const t=b-song.start;if(t>0&&t<recL())o.push(t)})}
 if(!skip||skip.ln!==1||skip.move)st.forEach((t,i)=>o.push(t,t+recLen(RECE[i])));RECV.forEach((x,i)=>{if(!(skip&&skip.ln===2&&skip.i===i))o.push(x.t,x.t+recLen(x))});if(!recOwn()&&typeof CAPS!=='undefined')CAPS.forEach(c=>o.push(c.s));if(skip&&skip.obj){const z=sollT(srcOf(skip.obj),skip.obj.a);if(z!=null&&z>=0)o.push(z)}return o}
function recSnap(t,S,e){if(e&&(e.metaKey||e.ctrlKey))return null;let b=null;for(const s of S)if(Math.abs(s-t)*recPps<=7&&(b==null||Math.abs(s-t)<Math.abs(b-t)))b=s;return b}
function recGhost(on,x,y,txt){let g=$('recGhost');if(!g){g=document.createElement('div');g.id='recGhost';document.body.appendChild(g)}g.hidden=!on;if(!on)return;g.textContent=txt||g.textContent;g.style.left=(x+12)+'px';g.style.top=(y-14)+'px'}
// Wohin fällt das gezogene Stück? obere Hälfte = V2 (frei), sonst V1 (zwischen zwei Stücke), unter der Timeline = raus
function recTarget(e,d){const r=$('recCv').getBoundingClientRect(),y=e.clientY-r.top,X=e.clientX-r.left;d.snap=null;if(y<-40||X<-40||X>r.width+40)return null;if(y>RH+14)return d.shelf!=null?null:{ln:0};
 const t=recXT(Math.max(RG,X));
 if(y<RY.v1[0]-2||recOwn()&&srcOf(d.obj).id!==song.id){let a=Math.max(0,t-d.grab);const l=recLen(d.obj),S=recSnaps({ln:d.ln,i:d.i,move:1,obj:d.obj}),s0=recSnap(a,S,e),s1=recSnap(a+l,S,e);if(s0!=null&&(s1==null||Math.abs(s0-a)<=Math.abs(s1-a-l))){a=s0;d.snap=s0}else if(s1!=null&&s1-l>=0){a=s1-l;d.snap=s1}return{ln:2,t:a}}
 const st=recStarts();let k=0;while(k<RECE.length&&t>st[k]+recLen(RECE[k])/2)k++;return{ln:1,k,t:k<RECE.length?st[k]:recV1L()}}
let recScT=0;
function recDragMove(e){const d=recDn;d.ev=e;d.drag=true;d.copy=!!e.altKey&&d.shelf==null;d.tgt=recTarget(e,d);const out=d.tgt&&d.tgt.ln===0;recGhost(true,e.clientX,e.clientY,(out?'🗑 ':d.copy?'＋ ':'🎞 ')+recLen(d.obj).toFixed(1).replace('.',',')+' s');recTlDraw();
 if(!recScT)recScT=setInterval(()=>{const q=recDn;if(!q||!q.drag){clearInterval(recScT);recScT=0;return}const r=$('recCv').getBoundingClientRect(),X=q.ev.clientX-r.left,v=X<RG+30?-1:X>r.width-30?1:0;if(v&&q.ev.clientY>r.top-40&&q.ev.clientY<r.bottom+20){const o=recX0;recX0+=v*12/recPps;recViewFix();if(o!==recX0){q.tgt=recTarget(q.ev,q);recTlDraw()}}},30)}
function recDragEnd(d){recGhost(false);const T=d.tgt;if(!T){recTlDraw();return}const o=d.obj;
 if(T.ln===0){if(d.copy){recTlDraw();return}if(recTake({ln:d.ln,i:d.i},true)){recSel=null;recChanged('Rausgezogen',fmt(o.a)+'–'+fmt(o.b));recShowTl(recT)}else recTlDraw();return}
 if(d.shelf!=null&&!d.obj.p&&!d.clip)RECX=RECX.filter(x=>x!==d.obj);
 let k=T.k;const same=d.shelf==null&&!d.copy;
 if(same){if(d.ln===1){if(T.ln===1&&(k===d.i||k===d.i+1)){recTlDraw();return}if(T.ln===2&&RECE.length===1){recMsg('Ein Stück muss auf V1 bleiben – erst schneiden');recTlDraw();return}RECE.splice(d.i,1);if(T.ln===1&&k>d.i)k--}else RECV.splice(d.i,1)}
 let t;if(T.ln===1){recPutV1(o,k);t=recStarts()[k]}else{recPutV2(o,T.t);t=T.t}
 recT=t;recChanged(d.shelf!=null?'Wieder rein':d.copy?'Kopiert':'Verschoben',fmt(o.a)+'–'+fmt(o.b)+' → '+(T.ln===1?'V1':'V2')+' '+fmt(t));recShowTl(t+0.001);recMsg('')}
// ---- Maus auf der Timeline
{const el=$('recTl');let last=null;
 const P=e=>{const r=$('recCv').getBoundingClientRect(),x=e.clientX-r.left;return{x,y:e.clientY-r.top,t:recXT(x)}};
 const inR=(p,k)=>p.y>=RY[k][0]-1&&p.y<=RY[k][0]+RY[k][1]+1;
 const clipAt=p=>{for(const[ln,k]of[[2,'v2'],[1,'v1']])if(inR(p,k)){const A=ln===1?RECE:RECV,st=recStarts();for(let i=0;i<A.length;i++){const t0=ln===1?st[i]:A[i].t,l=recLen(A[i]);if(p.t>=t0&&p.t<t0+l){const px=(p.t-t0)*recPps,w=l*recPps,tol=Math.min(9,w*0.25);return{ln,i,m:px<=tol?'l':w-px<=tol?'r':'body',t0}}}
   if(ln===1){const v=recV1L(),n=A.length-1;if(p.t>=v&&(p.t-v)*recPps<=6)return{ln:1,i:n,m:'r',t0:st[n]}}}return null};
 const hit=p=>{if(p.x<RG-2||p.y<=RY.t[0]+RY.t[1])return{m:'scrub'};const h=clipAt(p);if(recTool==='c')return h?Object.assign(h,{m:'cut'}):{m:'scrub'};
  if(!recPhClick&&!(h&&h.m!=='body')&&Math.abs(recTX(recT)-p.x)<=5)return{m:'scrub'};
  if(inR(p,'s')&&!recOwn()&&Math.abs(recTX(recCap())-p.x)<=9)return{m:'end'};return h||{m:'scrub',empty:true}};
 el.onpointerdown=e=>{if(!recDur||!RECE.length||e.button>0||e.target.closest('.sb'))return;recStop();if(document.activeElement&&document.activeElement.blur)document.activeElement.blur();if(recOffen){stRunter(e,el);return}const p=P(e),h=hit(p);e.preventDefault();
  if(h.m==='cut'){const s=recSnap(p.t,[recT],e);recCutAt(h.ln,h.i,s!=null?s:p.t);return}
  const now=performance.now(),dbl=last&&now-last.t<350&&Math.abs(e.clientX-last.x)<5&&Math.abs(e.clientY-last.y)<5;last={t:now,x:e.clientX,y:e.clientY};
  if(dbl&&h.i!=null){last=null;recCutAt(h.ln,h.i,p.t);return}
  el.setPointerCapture(e.pointerId);recDn=Object.assign({x0:e.clientX,y0:e.clientY,moved:false,p0:p},h);
  if(h.i!=null){recSel={ln:h.ln,i:h.i};const o=recObj(recSel);Object.assign(recDn,{obj:o,a0:o.a,b0:o.b,tt0:o.t,grab:p.t-h.t0});if(h.m==='body'){recPhClick=true;recShowTl(p.t)}recTlDraw();fxUI()}
  else{if(h.m==='scrub'){recPhClick=false;recShowTl(p.t)}if(h.empty&&recSel){recSel=null;recTlDraw();fxUI()}}};
 el.onpointermove=e=>{if(!recDur||!RECE.length)return;if(recOffen){stBewegt(e,el);return}const p=P(e),d=recDn,rz=$('recRz');
  if(!d){const h=hit(p);el.style.cursor=h.m==='l'||h.m==='r'||h.m==='end'?'ew-resize':h.m==='body'?'grab':h.m==='cut'?'crosshair':p.y<=RY.r[1]?'pointer':h.empty?'default':'col-resize';
   const cut=h.m==='cut';rz.hidden=!cut;if(cut){const s=recSnap(p.t,[recT],e);rz.style.left=(s!=null?recTX(s):p.x)+'px'}return}
  if(!d.moved&&Math.abs(e.clientX-d.x0)<4&&Math.abs(e.clientY-d.y0)<4)return;d.moved=true;
  if(d.m==='scrub'){recShowTl(p.t);return}
  if(d.m==='body'){recDragMove(e);return}
  if(d.m==='end'){let t=Math.max(2,Math.min(recL(),p.t));const s=recSnap(t,recSnaps(),e);if(s!=null&&s>=2)t=s;d.snap=s;recOutL=t>=recL()-0.05?null:+t.toFixed(3);recT=Math.min(recT,recTotal());$('recTag').textContent='Länge '+recTotal().toFixed(1).replace('.',',')+' s';recTlDraw();return}
  // Rand ziehen = kürzer / länger
  const x=d.obj,dt=p.t-d.p0.t,S=recSnaps({ln:d.ln,i:d.i}),MIN=0.1;d.snap=null;
  if(d.m==='r'){let n=d.b0+dt;const pe=d.t0+n-x.a,s=recSnap(pe,S,e);if(s!=null&&s-d.t0>=MIN){n=x.a+s-d.t0;d.snap=s}let mx=srcOf(x).dur;if(d.ln===2){const nx=RECV[d.i+1];if(nx)mx=Math.min(mx,x.a+nx.t-x.t)}x.b=Math.max(x.a+MIN,Math.min(mx,n));recShowEdge(x.b-0.04,'Ende '+recLen(x).toFixed(1).replace('.',',')+' s')}
  else{let n=d.a0+dt;const ps=d.t0+n-d.a0,s=recSnap(ps,S,e);if(s!=null){n=d.a0+s-d.t0;d.snap=s}let mn=0;if(d.ln===2){const pv=RECV[d.i-1];mn=Math.max(0,d.a0-d.tt0,pv?d.a0-(d.tt0-pv.t-recLen(pv)):0)}x.a=Math.max(mn,Math.min(x.b-MIN,n));if(d.ln===2)x.t=d.tt0+x.a-d.a0;recShowEdge(x.a,'Anfang '+recLen(x).toFixed(1).replace('.',',')+' s')}
  recTlDraw()};
 el.onpointerup=el.onpointercancel=e=>{if(recOffen){stHoch(e);return}const d=recDn;if(!d)return;recDn=null;if(!d.moved)return;
  if(d.drag){if(e.type==='pointercancel'){recGhost(false);recTlDraw()}else recDragEnd(d);return}
  if(d.m==='end'){recChanged('Länge',recTotal().toFixed(1)+' s');setTimeout(()=>{$('recTag').textContent=''},700)}
  else if(d.m==='l'||d.m==='r'){const x=d.obj;if(d.ln===1&&d.m==='l'&&recT>d.t0+recLen(x))recT=Math.max(0,recT-(x.a-d.a0));recChanged(d.m==='l'?'Anfang gezogen':'Ende gezogen',fmt(x.a)+'–'+fmt(x.b));$('recTag').textContent='';recShowTl(recT)}};
 el.onpointerleave=()=>{$('recRz').hidden=true;if(recOffen)stRaus()};
 // Ablage: Stück reinziehen oder antippen
 window.recShelfDown=(e,i,clip)=>{if(e.button>0)return;e.preventDefault();recStop();const o=clip||RECX[i],x0=e.clientX,y0=e.clientY;recDn={m:'body',shelf:i,clip:!!clip,obj:o,grab:0,x0,y0,moved:false};
  const mv=q=>{if(!recDn)return;if(!recDn.moved&&Math.abs(q.clientX-x0)<4&&Math.abs(q.clientY-y0)<4)return;recDn.moved=true;if(recOffen)recZu();recDragMove(q)};
  const up=()=>{window.removeEventListener('pointermove',mv);window.removeEventListener('pointerup',up);const d=recDn;recDn=null;if(!d)return;if(d.moved)recDragEnd(d);else if(clip)recOeffne(srcOf(o));else if(o.p){if(recOffen&&srcOf(o)===RECF){stSel=o;stZeig(o.a);recDraw()}else recRein(o)}else{if(recOffen)recZu();RECX=RECX.filter(y=>y!==o);recPaste(o,'Wieder rein')}};
  window.addEventListener('pointermove',mv);window.addEventListener('pointerup',up)}}
// Balken unten: schieben = scrollen, Enden ziehen = zoomen (wie Premiere)
{const sb=$('recSb'),th=$('recSbT');let d=null;sb.onpointerdown=e=>{if(!recDur)return;const r=sb.getBoundingClientRect(),mx=recSpan(),t=(e.clientX-r.left)/r.width*mx,vw=recW()/recPps,b=th.getBoundingClientRect();
  let m=e.clientX<b.left||e.clientX>b.right?'jump':e.clientX-b.left<9?'l':b.right-e.clientX<9?'r':'move';if(m==='jump'){recX0=t-vw/2;recTlDraw();m='move'}d={m,x:e.clientX,x0:recX0,x1:recX0+vw,k:mx/r.width};sb.setPointerCapture(e.pointerId);e.preventDefault()};
 sb.onpointermove=e=>{if(!d)return;const dt=(e.clientX-d.x)*d.k;if(d.m==='move')recX0=d.x0+dt;else{let a=d.x0,b=d.x1;if(d.m==='l')a=Math.max(0,Math.min(b-0.5,a+dt));else b=Math.max(a+0.5,b+dt);recPps=recW()/(b-a);recX0=a}recTlDraw()};sb.onpointerup=sb.onpointercancel=()=>{d=null}}
// Mausrad/Trackpad spult (v2.42), mit ⌘/⌥ oder zwei Fingern auseinander = Zoom an der Maus
$('recTl').addEventListener('wheel',e=>{if(!recDur||!RECE.length)return;e.preventDefault();const X=e.clientX-$('recCv').getBoundingClientRect().left;if(e.ctrlKey||e.metaKey||e.altKey){recZoom(Math.exp(-e.deltaY*(e.ctrlKey&&Math.abs(e.deltaY)<40?0.01:0.0025)),recXT(Math.max(RG,X)));return}
 recStop();recPhClick=false;if(recOffen){stZeig(RECF.t+(Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY)*(e.shiftKey?3:0.6)/recPps);return}recShowTl(recT+(Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY)*(e.shiftKey?3:0.6)/recPps)},{passive:false});
{let k=1;$('recTl').addEventListener('gesturestart',e=>{e.preventDefault();k=1});$('recTl').addEventListener('gesturechange',e=>{e.preventDefault();const X=e.clientX-$('recCv').getBoundingClientRect().left;recZoom(e.scale/k,recXT(Math.max(RG,X)));k=e.scale})}
function recToolSet(t){recTool=t;$('recToolV').classList.toggle('on',t==='v');$('recToolC').classList.toggle('on',t==='c');$('recRz').hidden=true}
$('recToolV').onclick=()=>recToolSet('v');$('recToolC').onclick=()=>recToolSet('c');
$('recSplit').onclick=()=>recSplit();$('recDel').onclick=()=>recDelete();$('recZi').onclick=()=>recZoom(1.6);$('recZo').onclick=()=>recZoom(1/1.6);
$('recZf').onclick=()=>recZfit();function recZfit(){const p=recPps;recFit(true);if(Math.abs(p-recPps)<0.01*p)recFit(false);recTlDraw()}
$('recKeys').onclick=()=>{$('recKeyBox').hidden=!$('recKeyBox').hidden};document.addEventListener('pointerdown',e=>{if(!e.target.closest('#recKeyBox,#recKeys'))$('recKeyBox').hidden=true});
$('recReset').onclick=()=>{recStop();recDefault();uPush({k:'set',el:'Mini Timeline',v:'neu',where:'Bild'});uSync('rec','Timeline neu');recMsg('');recDraw();recShowTl(0)};
document.addEventListener('keydown',e=>{if(STEP!=='rec'||TAB!=='mini'||!RECF||!RECE.length||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)&&document.activeElement.type!=='range')return;const k=e.key.toLowerCase(),done=()=>e.preventDefault();if(!$('sheet').hidden)return;
 if(!e.metaKey&&!e.ctrlKey&&!e.altKey&&/^[1-9]$/.test(k)&&RECS.length>1){done();if(e.repeat||!RECS[+k-1])return;if(recOffen)recOeffne(RECS[+k-1]);else recWechsel(+k-1);return}
 if(recOffen){stTaste(e,k);return}
 if(e.metaKey||e.ctrlKey){if(e.shiftKey||e.altKey)return;if(k==='k'){done();recStop();recSplit()}
  else if((k==='c'||k==='x')&&recSel){done();const o=recObj(recSel);recClip=recPart(o,o.a,o.b);if(k==='x'){recStop();if(recTake(recSel,false)){recSel=null;recChanged('Ausgeschnitten',fmt(o.a)+'–'+fmt(o.b));recShowTl(recT);recMsg('Ausgeschnitten – ⌘V fügt am Spielkopf ein')}}else recMsg('Kopiert – ⌘V fügt am Spielkopf ein')}
  else if(k==='v'&&recClip&&RECS.includes(srcOf(recClip))){done();recStop();if(recOwn()&&srcOf(recClip).id!==song.id)recRein(recClip);else recPaste(recClip,'Eingefügt')}return}
 if(e.altKey)return;const go=t=>{done();recStop();recPhClick=false;recShowTl(t)};
 if(k==='delete'||k==='backspace'){done();recStop();recDelete()}
 else if(k==='s'){done();recStop();recSplit()}else if(k==='c')recToolSet('c');else if(k==='v')recToolSet('v');
 else if(k==='q'||k==='w'){done();recStop();recRipple(k==='q')}
 else if(k==='+'||k==='=')recZoom(1.6);else if(k==='-')recZoom(1/1.6);else if(k==='0'||k==='\\')recZfit();
 else if(k==='arrowleft'||k==='arrowright')go(recT+(k==='arrowleft'?-1:1)*(e.shiftKey?1:1/30));
 else if(k==='arrowup'||k==='arrowdown'){const S=recFlat().map(x=>x.t0).concat(recTotal());go(k==='arrowup'?Math.max(0,...S.filter(t=>t<recT-0.02)):Math.min(recTotal(),...S.filter(t=>t>recT+0.02)))}
 else if(k==='home')go(0);else if(k==='end')go(recTotal());
 else if(k==='escape'){recSel=null;recToolSet('v');recDraw()}});
async function recSetup(){if(TAB!=='mini'||!RECF){$('recDrop').hidden=!!RECF;$('recStage').hidden=!RECF;return}
 if(!recDur)return;cropAlle();recLayout();recKlips();
 if(!song){recMsg('Erst im Schritt „Song“ die Stelle im Song wählen.');return}
 if(recOwn()&&RECS[0].id!==song.id){const S=srcVon(song.id);if(S&&RECS.includes(S)){const q0=RECS[0].id;RECE.concat(RECV,RECX).forEach(x=>{x.q=x.q||q0});RECS=[S].concat(RECS.filter(x=>x!==S));cropAlle();recKlips()}}
 const k=[RECS[0].id,song.id,song.start.toFixed(2),song.end.toFixed(2)].join('|');
 // andere Song-Stelle: dein Schnitt bleibt (nur die Länge ändert sich) – neu anfangen nur bei anderem Video oder Ton aus dem Video
 if(k!==recKey||!RECE.length){const keep=RECE.length&&recEdited&&!recOwn()&&recKey.split('|')[1]!==RECS[0].id&&recKey.split('|')[0]===RECS[0].id;recKey=k;recMsg('');if(keep){recOutL=null;recPps=0;recSyncAt=null}else{recSyncAt=recOwn()?song.start:null;recDefault()}recWiederAuf();RECS.forEach(recFindSync)}
 recLayout();recDraw();recShowTl(recT);uEnter()}
// Lippensync läuft still im Hintergrund, je Clip und Song einmal: passt der Song in den Haupt-Clip, steht das erste Stück gleich an der passenden
// Stelle (🎯). Bei den anderen Clips merkt er sich nur, wo der Song läuft
async function recFindSync(S){S=S||RECS[0];if(!S||!song||recOwn()&&S.id===song.id)return;const id=song.id;
 if(S.runsFor!==id){let r=null;try{r=await api('/api/minisync',{rec:S.id,song:{id,start:song.start,end:song.end}})}catch(e){}if(!song||song.id!==id||!RECS.includes(S))return;S.runs=r&&r.runs||[];S.runsFor=id}
 if(S.runs.length)recKlips();if(S!==RECS[0]){if(S.runs.length){recDraw();recMsg('🎯 Clip '+srcNum(S)+': dein Song läuft mit');ev('mini_sync',{clip:srcNum(S)})}return}
 const r=S.runs.find(([a,b,o])=>a-.1<=song.start-o&&song.end-o<=b+.1);if(!r)return;recSyncAt=+(song.start-r[2]).toFixed(3);
 if(!recEdited&&!jobRun){recDefault();uBase('rec')}recDraw();if(!recProbe&&STEP==='rec')recShowTl(recT);recMsg('🎯 Lippensynchron');ev('mini_sync',{at:recSyncAt})}
// Probe: Bild + Text drüber, Ton = Song-Stelle (oder der Ton der Stücke)
