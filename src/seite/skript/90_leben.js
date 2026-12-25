
/* ---------- v2.62: Leben ----------
   Das Logo lädt sich auf und ein Licht zieht durch. Der Abstand ist jedes Mal neu gewürfelt und lässt sich nicht erahnen; zwischendurch läuft nichts,
   nur ein einzelner Timer. Beim Bauen füllt sich der Schein mit dem Fortschritt und entlädt sich, wenn das Video fertig ist. */
const LG={t:0,an:[],stand:0,letzt:0};
{const g=$('logo'),t=g.querySelector('.lgT');for(const k of['lgS','lgH','lgG']){const e=t.cloneNode(true);e.className=k;e.setAttribute('aria-hidden','true');LG[k]=e;if(k==='lgG')g.append(e);else g.insertBefore(e,t)}}
const lbRed=matchMedia('(prefers-reduced-motion: reduce)');
const lbAn=()=>document.documentElement.classList.contains('lb');
// 14 s Ruhe, danach zufällig: Wer schon lange wartet, weiß trotzdem nicht mehr (Ø gut eine halbe Minute, höchstens 90 s)
const lgPause=()=>Math.min(90,14-Math.log(1-Math.random())*22)*1000;
// Nicht stören: beim Tippen, Ziehen, Anhören und Bauen
let lbEben=0;['keydown','pointerdown','wheel'].forEach(k=>window.addEventListener(k,()=>{lbEben=Date.now()},{capture:true,passive:true}));
const lgStoert=()=>jobRun||!!srcNode||!!capSrc||!!recProbe||!!MM.ex||Date.now()-lbEben<1500;
function lgPlan(ms){clearTimeout(LG.t);if(lbAn()&&!document.hidden)LG.t=setTimeout(()=>lgStoert()?lgPlan(3000+Math.random()*6000):logoLos(),ms==null?lgPause():ms)}
function lgAus(){clearTimeout(LG.t);LG.an.forEach(a=>a.cancel());LG.an=[]}
// art: 'voll' = aufladen + durchziehen, 'atem' = glimmt nur kurz auf (ab und zu, damit es nie Routine wird), 'fertig' = ist schon geladen, zieht gleich durch
function logoLos(art){lgAus();if(!lbAn())return;art=art||(Math.random()<.2?'atem':'voll');LG.letzt=Date.now();
 const r=Math.random,lad=art==='fertig'?450:1500+r()*900,zug=art==='atem'?0:1500+r()*450,aus=art==='atem'?1500:1300,D=lad+zug+aus,a=lad/D,b=(lad+zug)/D,von=art==='fertig'?LG.stand:0,hell=art==='atem'?.55:.95;
 LG.an=[LG.lgS.animate([{opacity:von,easing:'ease-in-out'},{opacity:Math.max(von,hell),offset:a,easing:'ease-in-out'},{opacity:hell*.7,offset:b,easing:'ease-out'},{opacity:0}],{duration:D})];
 // Das Licht sammelt sich erst am R (75 % = linker Rand) und läuft dann los
 if(zug)for(const[e,o]of[[LG.lgH,.9],[LG.lgG,1]])LG.an.push(e.animate([{opacity:o,backgroundPosition:'100% 0',easing:'ease-in-out'},{opacity:o,backgroundPosition:'78% 0',offset:lad/(lad+zug),easing:'cubic-bezier(.45,0,.45,1)'},{opacity:o,backgroundPosition:'7% 0'}],{duration:lad+zug}));
 const erst=LG.an[0];erst.onfinish=()=>{if(LG.an[0]===erst)LG.an=[];lgPlan()}}
function logoStand(p){LG.stand=lbAn()?p:0;LG.lgS.style.opacity=LG.stand||''}
function logoFertig(neu){const v=$('vb');if(neu&&v)v.classList.add('frisch');logoLos('fertig');logoStand(0)}
// Fortschritt → Schein. Der Balken bekommt seine Breite an mehreren Stellen, deshalb hier beobachtet statt überall eingebaut
new MutationObserver(()=>{if(!jobRun)return;if(LG.an.length||LG.t)lgAus(),LG.t=0;document.documentElement.classList.add('baut');logoStand(.12+.7*Math.min(1,(parseFloat($('barI').style.width)||0)/100))}).observe($('barI'),{attributes:true,attributeFilter:['style']});
function lbJobEnde(fertig){document.documentElement.classList.remove('baut');if(fertig)logoFertig(true);else{logoStand(0);lgPlan()}}
// Drüberfahren zeigt es auch sofort
$('logo').addEventListener('pointerenter',()=>{if(!LG.an.length&&!jobRun&&Date.now()-LG.letzt>4000)logoLos('voll')});
document.addEventListener('visibilitychange',()=>{if(document.hidden)lgAus();else if(!jobRun)lgPlan(4000+Math.random()*9000)});
// Schrittleiste: der gelbe Punkt gleitet zum neuen Schritt. Die Leiste wird oft neu gebaut – bewegt wird nur beim echten Wechsel
{let vor=STEP,x0=null;const mess=()=>{const i=$('stepper').querySelector('.st.on i');return i?i.getBoundingClientRect().left:null};
 new MutationObserver(()=>{const x=mess(),wechsel=vor!==STEP;vor=STEP;const d=x0!=null&&x!=null?x0-x:0;x0=x;if(!wechsel||!lbAn()||Math.abs(d)<2)return;
  const i=$('stepper').querySelector('.st.on i');i.style.position='relative';i.style.zIndex=1;i.animate([{transform:'translateX('+d+'px)'},{transform:'none'}],{duration:340,easing:'cubic-bezier(.32,.72,0,1)'})}).observe($('stepper'),{childList:true});
 x0=mess();window.addEventListener('resize',()=>{x0=mess()})}
// Schalter in den Einstellungen; „Bewegung reduzieren“ von macOS gilt immer
function lbSetz(){let aus=false;try{aus=!!localStorage.getItem('ruhig')}catch(e){}$('lebAn').checked=!aus;document.documentElement.classList.toggle('lb',!aus&&!lbRed.matches);if(lbAn())lgPlan(6000+Math.random()*6000);else{lgAus();logoStand(0)}}
$('lebAn').onchange=()=>{try{$('lebAn').checked?localStorage.removeItem('ruhig'):localStorage.setItem('ruhig','1')}catch(e){}lbSetz()};
lbRed.addEventListener('change',lbSetz);document.documentElement.classList.add('start');setTimeout(()=>document.documentElement.classList.remove('start'),1500);lbSetz();
