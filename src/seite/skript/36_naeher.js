// v3.15 – „innerhalb nochmal einzelne Szenen näher ranholen“, von Gabriel gewählt: direkt im Bild. Stück antippen, mit zwei Fingern (oder ＋) größer
// ziehen, dann hinschieben. Stück.n = {z, x, y}: Vergrößerung und Mitte im großen Rahmen (Anteile). Der große Zuschnitt des Clips bleibt, wie er ist.
const NAH_MAX=3;
function nahVon(o){return o&&o.n&&o.n.z>1.004?o.n:null}
function nahTxt(z){return z.toFixed(1).replace('.',',')+'×'}
const nahKey=o=>{const n=nahVon(o);return n?[n.z,n.x,n.y].map(v=>v.toFixed(4)).join():''};
// Verschiebung der Mitte als Anteil des ganzen Videos (der Rahmen kann gedreht sein)
function nahWeg(S,n){const c=S.crop,va=S.vw?S.vw/S.vh:16/9,r=(c.r||0)*Math.PI/180,dx=(n.x-.5)*c.w*va,dy=(n.y-.5)*c.h;return[(dx*Math.cos(r)-dy*Math.sin(r))/va,dx*Math.sin(r)+dy*Math.cos(r)]}
const nahCrop=(S,o)=>{const n=nahVon(o);return n?Object.assign({},S.crop,{n:[n.z,n.x,n.y].map(v=>+v.toFixed(5))}):S.crop};   // so rechnet der Server ihn aus (mini_rahmen)
// Für den Server ist ein näher geholtes Stück derselbe Clip nochmal mit eigenem Rahmen
function nahClips(){const L=RECS.map(s=>({id:s.id,crop:s.crop})),da=new Map();return{clips:L,nr:o=>{const S=srcOf(o),i=srcNum(S)-1;if(!nahVon(o))return i;const k=i+'|'+nahKey(o);if(!da.has(k)){da.set(k,L.length);L.push({id:S.id,crop:nahCrop(S,o)})}return da.get(k)}}}
function nahDa(){if(!recSel||recOffen)return false;const m=recMap(recT);return m.ln===recSel.ln&&m.i===recSel.i}   // das angetippte Stück steht im Bild
function nahSetz(o,z,x,y){z=Math.max(1,Math.min(NAH_MAX,z));if(z<1.03){delete o.n;return}const g=.5/z,k=v=>Math.max(g,Math.min(1-g,v));o.n={z:+z.toFixed(4),x:+k(x).toFixed(5),y:+k(y).toFixed(5)}}
// auf z gehen; die Stelle (px, py) im Bild bleibt dabei unter dem Finger
function nahZu(o,z,px=.5,py=.5){const n=nahVon(o)||{z:1,x:.5,y:.5};z=Math.max(1,Math.min(NAH_MAX,z));nahSetz(o,z,n.x+(px-.5)*(1/n.z-1/z),n.y+(py-.5)*(1/n.z-1/z))}
function nahZeig(){recTlDraw();nahUI();if(mmAn())mmZeig(recT);else{recVidTf(1);$('recFxImg').hidden=true}}
let nahT=0;
function nahFertig(sofort){clearTimeout(nahT);const f=()=>{const o=recObj(recSel);if(!o)return;const n=nahVon(o);uPush({k:'set',el:'Mini Näher ran',v:(n?nahTxt(n.z)+' @'+n.x.toFixed(2)+','+n.y.toFixed(2):'aus')+' → Stück '+(recSel.ln===2?'V2.':'')+(recSel.i+1),where:'Bild'});recEdited=true;uSync('rec','Näher ran');recMerken();fxPrevSoon()};if(sofort)f();else nahT=setTimeout(f,350)}
function nahUI(){const p=$('recNah');if(!p)return;const o=!recOffen&&recSel?recObj(recSel):null,n=nahVon(o),z=n?n.z:1,r=$('recNr');p.hidden=!o||!!recProbe||!nahDa();$('recNz').textContent=nahTxt(z);$('recN0').hidden=!n;if(!p.hidden){const t=$('recBox').clientWidth<240?'↺':'Zurücksetzen';if($('recN0').textContent!==t){$('recN0').textContent=t;$('recN0').title='Zurücksetzen'}}$('recBox').classList.toggle('nah',!!n&&!p.hidden);
 r.disabled=!o;if(document.activeElement!==r||!r._zieht)r.value=z;$('recNFor').textContent=o?'· dieses Stück'+(n?' '+nahTxt(z):''):'· erst Stück antippen'}
// Lage des Mauszeigers im fertigen Bild (0…1)
function nahOrt(e){const r=$('recCrop').getBoundingClientRect();return[(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]}
const nahIn=p=>p[0]>=0&&p[0]<=1&&p[1]>=0&&p[1]<=1;
// Ziehen im Bild: nur wenn das angetippte Stück schon näher geholt ist – sonst schiebt Ziehen wie bisher den großen Rahmen
function nahGreif(e){if(!nahDa()||e.target.dataset&&e.target.dataset.h)return false;const o=recObj(recSel),n=nahVon(o),p=nahOrt(e);if(!n||!nahIn(p))return false;
 recStop();const box=$('recBox'),r=$('recCrop').getBoundingClientRect(),x0=e.clientX,y0=e.clientY,s=Object.assign({},n);let mv=false;box.setPointerCapture(e.pointerId);e.preventDefault();
 const m=v=>{const dx=v.clientX-x0,dy=v.clientY-y0;if(!mv&&Math.hypot(dx,dy)<3)return;mv=true;nahSetz(o,s.z,s.x-dx/r.width/s.z,s.y-dy/r.height/s.z);nahZeig()},u=()=>{box.removeEventListener('pointermove',m);box.removeEventListener('pointerup',u);box.removeEventListener('pointercancel',u);if(mv)nahFertig(true)};
 box.addEventListener('pointermove',m);box.addEventListener('pointerup',u);box.addEventListener('pointercancel',u);return true}
{const box=$('recBox');
 const kann=p=>nahDa()&&nahIn(p);
 box.addEventListener('wheel',e=>{const p=nahOrt(e);if(!kann(p))return;e.preventDefault();if(recProbe)recStop();const d=e.deltaY*(e.deltaMode===1?16:1),o=recObj(recSel);nahZu(o,(nahVon(o)?o.n.z:1)*Math.exp(-Math.max(-60,Math.min(60,d))*(e.ctrlKey?.012:.004)),p[0],p[1]);nahZeig();nahFertig()},{passive:false});
 // Zwei Finger auf dem Trackpad: WebKit (die App) meldet eigene Gesten, Chrome ein Mausrad mit Strg
 let g=null;box.addEventListener('gesturestart',e=>{const p=nahOrt(e);if(!kann(p))return;e.preventDefault();if(recProbe)recStop();const o=recObj(recSel);g={o,z:nahVon(o)?o.n.z:1}});
 box.addEventListener('gesturechange',e=>{if(!g)return;e.preventDefault();const p=nahOrt(e);nahZu(g.o,g.z*e.scale,p[0],p[1]);nahZeig()});box.addEventListener('gestureend',e=>{if(!g)return;e.preventDefault();g=null;nahFertig(true)});
 const stufe=d=>()=>{const o=recObj(recSel);if(!o)return;nahZu(o,Math.round(((nahVon(o)?o.n.z:1)+d)*10)/10);nahZeig();nahFertig()};$('recNm').onclick=stufe(-.1);$('recNp').onclick=stufe(.1);$('recNah').onpointerdown=e=>e.stopPropagation();
 const weg=()=>{const o=recObj(recSel);if(!o||!nahVon(o))return;delete o.n;nahZeig();nahFertig(true)};$('recN0').onclick=weg;
 const r=$('recNr');r.oninput=()=>{const o=recObj(recSel);if(!o)return;if(recProbe)recStop();r._zieht=true;if(!nahDa())recShowTl(recPos(recSel)+.3*recLen(o));nahZu(o,+r.value);nahZeig()};r.onchange=()=>{r._zieht=false;nahFertig(true);r.blur()};r.ondblclick=weg}
nahUI();
