// ---- Zeitleiste (v1.8): Einblendungen als Blöcke über der Wellenform, direkt verschieb- und dehnbar
let VOICE=[],TLW=null,tlDrag=null,tlSel=-1;
function tlPeaks(W){if(!song||!song.buf)return null;const key=song.start+'|'+song.end+'|'+W;if(TLW&&TLW.key===key)return TLW;
 const d=song.buf.getChannelData(0),sr=song.buf.sampleRate,a=Math.floor(song.start*sr),b=Math.floor(song.end*sr),step=Math.max(1,Math.floor((b-a)/W)),pk=new Float32Array(W);let mx=0.001;
 for(let x=0;x<W;x++){let m=0;const s0=a+x*step;for(let i=s0;i<s0+step&&i<d.length;i+=3){const v=Math.abs(d[i]);if(v>m)m=v}pk[x]=m;if(m>mx)mx=m}
 for(let x=0;x<W;x++)pk[x]/=mx;TLW={key,pk};return TLW}
function tlDraw(t){const cv=$('tlc');if(!cv||!cv.offsetParent||!song)return;const dpr=devicePixelRatio||1,W=cv.clientWidth,H=cv.clientHeight;
 if(cv.width!==Math.round(W*dpr)||cv.height!==Math.round(H*dpr)){cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr)}
 const g=cv.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,W,H);const D=song.end-song.start;if(D<=0)return;const X=s=>s/D*W,sh=+$('capShift').value;
 const P=tlPeaks(Math.max(1,Math.round(W)));if(P){g.fillStyle='rgba(154,161,189,.30)';for(let x=0;x<P.pk.length;x++){const h=Math.max(1,P.pk[x]*44);g.fillRect(x,26-h/2,1,h)}}
 g.fillStyle='rgba(63,211,106,.55)';VOICE.forEach(([a,b])=>g.fillRect(X(a),54,Math.max(1,X(b)-X(a)),4));
 g.fillStyle='rgba(255,255,255,.35)';g.font='11px -apple-system,sans-serif';for(let s=0;s<=D;s+=D>40?10:D>15?5:2){g.fillRect(X(s),0,1,5);if(s>0)g.fillText(s+'s',X(s)+3,11)}
 CAPS.forEach((c,i)=>{const x0=X(c.s+sh),x1=X(c.e+sh),y=66,h=H-y-8,on=i===tlSel||(t!=null&&t>=c.s+sh&&t<c.e+sh);
  g.fillStyle=on?'rgba(255,214,10,.9)':'rgba(139,123,255,.30)';g.beginPath();g.roundRect?g.roundRect(x0,y,Math.max(2,x1-x0),h,5):g.rect(x0,y,Math.max(2,x1-x0),h);g.fill();
  g.fillStyle=capColor(i);g.fillRect(x0,y,2,h);
  if(c.a&1&&c.w&&c.w.length>1&&x1-x0>26){g.fillStyle=on?'rgba(20,18,31,.45)':'rgba(255,255,255,.35)';for(let k=1;k<c.w.length;k++)g.fillRect(X(+c.w[k].s+sh),y+h-6,1.5,6)}
  if(x1-x0>18){g.save();g.beginPath();g.rect(x0+5,y,x1-x0-8,h);g.clip();g.fillStyle=on?'#14121f':'#f3f4fa';g.font='600 12px -apple-system,sans-serif';g.fillText(c.t.replace(/\s*\/\s*/g,' '),x0+6,y+h/2+4);g.restore()}});
 for(let i=0;i+1<CAPS.length;i++){const a=CAPS[i],b=CAPS[i+1];if(b.s-a.e>TL_JOIN||i===tlSel||i+1===tlSel)continue;const xb=X((a.e+b.s)/2+sh),y=66,h=H-y-8;
  g.fillStyle='rgba(255,255,255,.85)';g.beginPath();g.roundRect?g.roundRect(xb-3,y+h*0.22,6,h*0.56,3):g.rect(xb-3,y+h*0.22,6,h*0.56);g.fill()}   // v2.38: breiter Griff = beide
 if(t!=null){g.fillStyle='#ffd60a';g.fillRect(X(t),0,2,H)}}
// v2.32 – „ich nehme aus Versehen immer das Falsche, die dahinter“: an einer gemeinsamen Grenze gewann immer die linke Kante des
// NÄCHSTEN Blocks. Jetzt zählt zuerst, in welchem Block du tippst (Ränder = innere 25 %, max. 8 px); nur neben allen Blöcken die nächste Kante.
// v2.38 – „ich klicke oft den falschen an – wenn sie direkt aneinander sind, sollen immer beide schieben, außer ich wähle vorher einen
// extra aus; und den Strich in der Mitte breiter“: gemeinsame Grenze (Lücke ≤ 0,08 s) = EIN Griff (m:'b'), ±10 px. Ist einer der beiden
// Blöcke schon ausgewählt (tlSel), gilt nur noch sein eigener Rand. Ränder innen 6–14 px statt 3–8 px.
const TL_JOIN=0.08;
function tlHit(x,y){const cv=$('tlc'),W=cv.clientWidth,D=song.end-song.start,sh=+$('capShift').value;if(y!=null&&y<60)return null;   // obere Hälfte = Welle
 for(let i=0;i+1<CAPS.length;i++){const a=CAPS[i],b=CAPS[i+1];if(b.s-a.e>TL_JOIN)continue;const xb=((a.e+b.s)/2+sh)/D*W;
  if(Math.abs(x-xb)<=10&&tlSel!==i&&tlSel!==i+1)return{i,j:i+1,m:'b'}}
 if(tlSel>=0&&CAPS[tlSel]){const c=CAPS[tlSel],x0=(c.s+sh)/D*W,x1=(c.e+sh)/D*W;   // ausgewählter Block: seine Kanten haben Vorrang
  if(Math.abs(x-x0)<=10)return{i:tlSel,m:'l'};if(Math.abs(x-x1)<=10)return{i:tlSel,m:'r'}}
 let near=null,nd=10;
 for(let i=0;i<CAPS.length;i++){const c=CAPS[i],x0=(c.s+sh)/D*W,x1=(c.e+sh)/D*W,ed=Math.min(14,Math.max(6,(x1-x0)*0.3));
  if(x>=x0&&x<=x1)return{i,m:x-x0<=ed?'l':x1-x<=ed?'r':'m'};
  if(Math.abs(x-x0)<nd){nd=Math.abs(x-x0);near={i,m:'l'}}if(Math.abs(x-x1)<nd){nd=Math.abs(x-x1);near={i,m:'r'}}}
 return near}
// v2.22 – „das Schieben wäre geiler, wenn die Dinger aufeinander reagieren: was man zieht, schiebt das andere weg, das wird
// in die Richtung kleiner“. Nachbarn werden erst kleiner (bis TL_MIN), dann mitgeschoben – immer vom Stand beim Anfassen aus
// gerechnet, d. h. zieht man zurück, gehen die Nachbarn wieder in ihre alte Form.
const TL_MIN=0.25,TL_GAP=0.02;
// v2.32 – Wortzeiten gingen beim Ziehen verloren (danach „Wort für Wort“/„Tippen“ nur geschätzt → versetzt). Jetzt wandern sie mit:
// verschieben = alle Wörter mit. v2.52 – „die Texte kommen nicht so, wie man sie einstellt“: beim Ziehen einer KANTE wurden alle Wörter der
// Zeile mitgedehnt und rutschten vom Ton (nur das Ende länger gezogen → „Attack“ 0,24 s zu spät). Jetzt wie im Schnittprogramm: Kante ziehen
// lässt die Wörter auf dem Ton, sie werden nur in die Zeile begrenzt. Passen sie nicht mehr rein, rücken sie zusammen.
function tlWords(d,j){const q=CAPS[j],w0=d.sw&&d.sw[j],S=d.snap[j];if(!w0||!w0.length)return;const ns=q.s,ne=q.e,da=ns-S[0],de=ne-S[1],mv=da*de>0?Math.sign(da)*Math.min(Math.abs(da),Math.abs(de)):0;
 const l=+w0[w0.length-1].s+mv,a=Math.max(ns,+w0[0].s+mv),lim=ne-Math.min(0.2,(ne-ns)*0.3),k=l>lim&&w0.length>1&&l>a?Math.max(0,lim-a)/(l-a):1,
  f=x=>{const y=+x+mv;return +Math.max(ns,Math.min(ne,k<1?a+(Math.max(a,y)-a)*k:y)).toFixed(3)};
 q.w=w0.map(x=>Object.assign({},x,{s:f(+x.s),e:f(+(x.e!=null?x.e:x.s))}))}
// v2.38: gemeinsame Grenze ziehen – der eine wird länger, der andere kürzer, die Lücke dazwischen bleibt
function tlJoin(d,dt){const S=d.snap,a=CAPS[d.i],b=CAPS[d.j],g=Math.max(0,S[d.j][0]-S[d.i][1]);
 let nb=(S[d.i][1]+S[d.j][0])/2+dt;nb=Math.max(S[d.i][0]+0.15+g/2,Math.min(S[d.j][1]-0.15-g/2,nb));
 a.e=+(nb-g/2).toFixed(2);b.s=+(nb+g/2).toFixed(2);tlWords(d,d.i);tlWords(d,d.j)}
function tlPush(d,dt,D){const i=d.i,S=d.snap,n=CAPS.length,c=CAPS[i],len=S[i][1]-S[i][0],r=x=>+x.toFixed(2);
 if(d.all){dt=Math.max(dt,(i?S[i-1][0]+TL_MIN+TL_GAP:0)-S[i][0]);dt=Math.min(dt,D-0.15-S[n-1][0]);for(let j=0;j<n;j++){const q=CAPS[j];if(j<i){q.s=S[j][0];q.e=j===i-1?r(Math.min(S[j][1],S[i][0]+dt-TL_GAP)):S[j][1]}else{q.s=r(S[j][0]+dt);q.e=r(Math.min(D,S[j][1]+dt))}tlWords(d,j)}return}   // ⇧: ab hier alles
 const roomL=i*(TL_MIN+TL_GAP),roomR=(n-1-i)*(TL_MIN+TL_GAP);let ns=S[i][0],ne=S[i][1];
 if(d.m==='l')ns=Math.min(Math.max(roomL,S[i][0]+dt),ne-0.15);
 else if(d.m==='r')ne=Math.max(Math.min(D-roomR,S[i][1]+dt),ns+0.15);
 else{ns=Math.min(Math.max(roomL,S[i][0]+dt),D-roomR-len);ne=ns+len}
 c.s=r(ns);c.e=r(ne);tlWords(d,i);
 let b=ne+TL_GAP;for(let j=i+1;j<n;j++){const q=CAPS[j],s0=Math.max(S[j][0],b),e0=Math.max(S[j][1],s0+TL_MIN);   // rechts: kleiner, dann schieben
  q.s=r(s0);q.e=r(e0);tlWords(d,j);b=e0+TL_GAP}
 b=ns-TL_GAP;for(let j=i-1;j>=0;j--){const q=CAPS[j],e0=Math.min(S[j][1],b),s0=Math.min(S[j][0],e0-TL_MIN);        // links genauso
  q.e=r(e0);q.s=r(s0);tlWords(d,j);b=s0-TL_GAP}}
(()=>{const cv=$('tlc');if(!cv)return;const tx=e=>e.clientX-cv.getBoundingClientRect().left,ty=e=>e.clientY-cv.getBoundingClientRect().top;
 cv.addEventListener('pointerdown',e=>{if(!song||HOLD)return;const x=tx(e),h=tlHit(x,ty(e)),W=cv.clientWidth,D=song.end-song.start;
  if(!h){tlSel=-1;playCaps(Math.max(0,x/W*D));return}const c=CAPS[h.i];tlSel=h.m==='b'?-1:h.i;prevShow(c);tlDrag={i:h.i,j:h.j,m:h.m,all:e.shiftKey&&h.m==='m',x0:x,s:c.s,e:c.e,moved:false,snap:CAPS.map(q=>[q.s,q.e]),sw:CAPS.map(q=>q.w?q.w.map(x=>Object.assign({},x)):null)};cv.setPointerCapture(e.pointerId);tlDraw(capSrc?capNow:null)});
 cv.addEventListener('pointermove',e=>{const x=tx(e);if(!tlDrag){const h=song&&tlHit(x,ty(e));cv.style.cursor=h?(h.m==='m'?'grab':'ew-resize'):'pointer';return}
  const W=cv.clientWidth,D=song.end-song.start,dt=(x-tlDrag.x0)/W*D;
  if(Math.abs(x-tlDrag.x0)>2)tlDrag.moved=true;if(tlDrag.m==='b')tlJoin(tlDrag,dt);else tlPush(tlDrag,dt,D);tlDraw(capSrc?capNow:null)});
 const up=e=>{if(!tlDrag)return;const d=tlDrag,c=CAPS[d.i];tlDrag=null;
  if(!d.moved&&e&&e.type==='pointerup'){const D=song.end-song.start;playCaps(Math.max(0,Math.min(D-0.05,tx(e)/cv.clientWidth*D)));return}   // nur geklickt → ab da abspielen
  if(d.moved){CAPS.forEach((q,j)=>{if(j===d.i||j===d.j||d.all&&j>d.i){q.m=1;retimeSoon(q)}else if(q.s!==d.snap[j][0]||q.e!==d.snap[j][1]){q.k=1;retimeSoon(q)}});/* weggeschoben: bleibt, wo es jetzt ist */uPush({k:'set',el:'Zeitleiste '+({l:'Anfang',r:'Ende',m:'verschoben',b:'Grenze'})[d.m],v:c.t+' '+d.s+'–'+d.e+' → '+c.s+'–'+c.e,where:'Text erkennen'});capsUI();memSoon(true)}};
 cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
 cv.addEventListener('dblclick',()=>{if(tlSel>=0&&CAPS[tlSel])playCaps(CAPS[tlSel].s,CAPS[tlSel].e)});
 window.addEventListener('resize',()=>tlDraw())})();
// v2.34 – „Live einsprechen hab ich nie genutzt, nie richtig gecheckt“ (Log: 2× geöffnet, 0× gestartet) → entfernt
let HOLD=null;function holdEnded(){}
$('capPlay').onclick=()=>{if(capSrc){try{capSrc.stop()}catch(e){}return}playCaps(0)};
$('capAdd').onclick=()=>{uSync('text');UNDO.text.lab='Neue Zeile';const l=CAPS[CAPS.length-1],s=l?+(l.e+0.05).toFixed(2):0;CAPS.push({t:'',s,e:+(s+1).toFixed(2)});capsUI();memSoon(true);const ins=$('caps').querySelectorAll('input[type=text]');ins[ins.length-1].focus()};
$('wpc').onchange=()=>{try{localStorage.setItem('wpc',$('wpc').value)}catch(e){}const src=CAPS.length&&CAPS.every(c=>c.w)?CAPS.flatMap(c=>c.w):WORDS.length?WORDS:null;if(!src)return;
 if(CAPS_EDITED&&!confirm('Zeilen neu aufteilen? (⌘Z holt deine Zeilen zurück)'))return;uSync('text');UNDO.text.lab='Neu aufgeteilt';const al=!CAPS.length||CAPS.every(c=>c.a&1),av=Math.min(3,...CAPS.map(c=>c.a||WGEN));CAPS=group(src,wpcN());if(al)CAPS.forEach(c=>c.a=av);else retimeSoon(null,300);capsUI();memSoon(false)};
try{if(!localStorage.getItem('wpc49')){localStorage.setItem('wpc49','1');localStorage.removeItem('wpc')}const w=localStorage.getItem('wpc');if(w&&[...$('wpc').options].some(o=>o.value===w))$('wpc').value=w}catch(e){}
$('txGo').onclick=async()=>{if(!song){$('txMsg').textContent='Erst oben einen Song laden und den Ausschnitt wählen.';return}
 if(regKey()!==capsFor)await memLoad();
 const full=MEM&&MEM.frac>=0.9;if(full&&!confirm('Schon fertig. Neu erkennen und deine Zeilen ersetzen?'))return;
 if(!full&&CAPS_EDITED&&!(MEM&&MEM.frac>0)&&!confirm('Neu erkennen? Die jetzigen Zeilen werden ersetzt.'))return;
 if(typeof FR!=='undefined')FR=null;$('txGo').disabled=true;$('txMsg').textContent='Starte …';const key=regKey();
 const r=await api('/api/transcribe',{song:{id:song.id,start:song.start,end:song.end},lang:$('lang').value,quality:$('quality').value,lyrics:$('lyrics').value});
 if(r.error){$('txMsg').textContent=r.error;$('txGo').disabled=false;return}
 const tp=async()=>{const st=await api('/api/status?id='+r.id);$('txMsg').textContent=(st.log||[]).slice(-1)[0]||'…';
  if(st.state==='running'){setTimeout(tp,800);return}$('txGo').disabled=false;
  if(st.state==='error'){$('txMsg').innerHTML='<span class="err"></span>';$('txMsg').firstChild.textContent=st.error;return}
  if(regKey()!==key){$('txMsg').textContent='Ausschnitt wurde inzwischen geändert – bitte nochmal erkennen.';return}
  txRein(st.result,key,full)};tp()};
function txRein(res,key,full){uSync('text');WORDS=res.words||[];VOICE=res.voice||[];WGEN=res.genau?3:1;
  const P=WORDS.map(w=>w.p).filter(p=>p!=null).sort((a,b)=>a-b),gr=P.length?Math.min(0.4,P[Math.floor(P.length*0.2)]+1e-9):0;WORDS.forEach(w=>{if(w.p!=null&&w.p<=gr&&gr>0&&w.p<0.4)w.q=1});   // höchstens das unsicherste Fünftel
  const fresh=group(WORDS,wpcN());const cov=(!full&&MEM&&MEM.covered)||[];
  const inCov=c=>cov.some(([a,b])=>(c.s+c.e)/2>=a&&(c.s+c.e)/2<=b);let kept=0;
  if(cov.length){const old=CAPS.filter(inCov);kept=old.length;CAPS=old.concat(fresh.filter(c=>!inCov(c))).sort((a,b)=>a.s-b.s)}else{CAPS=fresh;CAPS_EDITED=false}rtNo='';fresh.forEach(c=>c.a=WGEN);if(rtOffen().length)retimeSoon(null,300);
  capsFor=key;capsUI();UNDO.text.lab='Text erkannt';memSoon(false);$('txGo').textContent=txGoN();
  $('txMsg').textContent=WORDS.length?WORDS.length+' Wörter erkannt'+(kept?' · '+kept+' Zeilen aus dem Gedächtnis behalten':'')+'.':'Kein Gesang erkannt.';
  ev('transcribed',{words:WORDS.length,lines:CAPS.length,kept,unsicher:WORDS.filter(w=>w.q).length})}
let regSeen='',regAt=0;
setInterval(()=>{if(STEP!=='text'||!song||!mitText()&&(TAB==='text'||TAB==='fertig'))return;const k=regKey();if(k!==regSeen){regSeen=k;regAt=Date.now();return}
 if(k!==capsFor&&Date.now()-regAt>1200)memLoad()},500);
$('lyrics').addEventListener('change',()=>memSoon(false));
let recapNr=0;$('recap').onclick=async()=>{if(!last||!ER)return;const nr=++recapNr,me=ER,b=$('recap');b.textContent='Setzt Text …';const fertig=()=>{if(nr===recapNr)b.textContent='Text-Änderungen übernehmen'};   // v2.66: nie gesperrt, der neueste Klick zählt
 const weg=erWart(me);try{await timingReady();if(nr!==recapNr||ER!==me)return;memSave(true);const c=capsOut(),st=capStyle(),e=await erText({captions:c,capstyle:st},$('erMsg'));if(e||nr!==recapNr||ER!==me)return;if(curInfo&&curInfo.looks){curInfo.zl=c;curInfo.caps=c.length>0;ebZeilen(c)}recapUI();ev('recaption',{file:me.f,lines:c.length,style:st})}finally{weg();fertig()}};
capsUI();
{let t='';try{t=localStorage.getItem('tab')||''}catch(e){}if(t==='squash'){t='text';VFMT='squash'}setTab(['text','fertig','mini','studio'].includes(t)?t:'text')}goStep('format');
init();
