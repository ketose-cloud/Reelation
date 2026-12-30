/* ---------- v3.1: Startseite ----------
   Erst was du machst, dann das Format. Text ist kein eigener Weg mehr, sondern ein Schalter: geht in jedem Format, auch gestaucht. */
const VFMTS=[['reel','9:16',9/16,'Reel'],['p45','4:5',0.8,'Feed'],['square','1:1',1,'Quadrat'],['l54','5:4',1.25,'Quer'],['landscape','16:9',16/9,'Breit'],['l43','4:3',4/3,'Retro'],['w219','21:9',21/9,'Kino'],['squash','Gestaucht',16/9,'16:9, flach']];
let VFMT='p45';try{const v=localStorage.getItem('vfmt');if(VFMTS.some(x=>x[0]===v))VFMT=v}catch(e){}
const vfEin=()=>VFMTS.find(x=>x[0]===VFMT)||VFMTS[0],vfAr=()=>vfEin()[2],vfName=()=>vfEin()[1];
// Mit oder ohne Text: gestaucht startet ohne, alles andere mit dem, was du zuletzt hattest
const MT={text:1,squash:0,fertig:1};try{const a=JSON.parse(localStorage.getItem('mitText')||'{}');['text','fertig'].forEach(k=>{if(k in a)MT[k]=a[k]?1:0})}catch(e){}
const mtArt=()=>TAB==='text'&&VFMT==='squash'?'squash':TAB,mitText=()=>!!MT[mtArt()];
function mtSetz(v){const k=mtArt();if(!(k in MT)||MT[k]===v)return;if(!v&&STEP==='text')try{memSave(true)}catch(e){}MT[k]=v;try{localStorage.setItem('mitText',JSON.stringify(MT))}catch(e){}ev('click',{label:'Text',v,art:k});mtUI();renderStepper();if(v&&STEP==='text')goStep('text')}
function mtUI(){const an=mitText(),da=mtArt()in MT;document.querySelectorAll('.mtSeg button').forEach(b=>b.classList.toggle('on',(b.dataset.v==='1')===an));$('txAn').hidden=!da;$('p-text').classList.toggle('ohne',da&&!an);startBild()}
document.querySelectorAll('.mtSeg button').forEach(b=>b.onclick=()=>{if(STEP==='format'&&TAB!=='fertig'&&TAB!=='text')setTab('text');mtSetz(+b.dataset.v)});
/* ---------- v3.8: die Wand ----------
   Jedes Format ist ein Bild in seiner echten Form, alle gleich groß (gleiche Fläche). Angetipptes wächst, der Rest rückt lückenlos zusammen.
   ws = Anteil an der Fläche, ar = Seitenverhältnis (fest bei Formaten, sonst [von, bis]), min = kleinste Breite/Höhe */
const WG=8,WAND=$('tabs'),wT=new Map(),wAus=new Set();let wOrt=null,wSel='',wWar=0,wMass='',wGr='',wZahl=7;
const wRnd=()=>(wZahl=wZahl*16807%2147483647)/2147483647;
VFMTS.forEach(([k,l,ar,n])=>{const b=document.createElement('button');b.type='button';b.className='wk vf'+(k==='squash'?' vSq':'');b.dataset.f=k;
 b.innerHTML='<span class="wB"><img class="wI" alt="" hidden></span><img class="wS" alt="" hidden><span class="wT"><b>'+l+'</b><small>'+(k==='squash'?'breit und flach':n)+'</small></span>';
 b.onclick=()=>{const neu=VFMT!==k;VFMT=k;if(k==='squash'&&neu)MT.squash=0;try{localStorage.setItem('vfmt',k)}catch(e){}if(neu)uPush({k:'set',el:'Format',v:k,where:'Start'});wSel=k;setTab('text');ev('tab',{tab:'text',fmt:k})};
 WAND.insertBefore(b,WAND.firstChild);wT.set(k,{k,el:b,ws:1,ar:k==='squash'?1920/408:ar,min:k==='squash'?[200,60]:[84,84]})});
[['mini',2.3,[1.1,2.1],[250,170]],['studio',1,[.8,1.9],[150,120]],['fertig',1,[.8,1.9],[150,120]]].forEach(([k,ws,ar,min])=>{const el=WAND.querySelector('[data-t='+k+']');wT.set(k,{k,el,ws,ar,min});
 el.onclick=()=>{wSel=k==='fertig'?k:'';setTab(k);ev('tab',{tab:k});if(k!=='fertig')goStep('song')}});
wT.set('weiter',{k:'weiter',el:$('weiter'),ws:.6,ar:[1.3,3],min:[200,92]});wT.set('tipp',{k:'tipp',el:$('wTipp'),ws:.6,ar:[1.1,2.6],min:[196,124]});
$('wGo').onclick=()=>goStep(steps()[1][0]);
/* Aufteilung: Baum aus „nebeneinander“ und „übereinander“. Für jeden Baum ist die Höhe eine gerade Linie der Breite (h = a·w + b), daraus folgen alle
   Maße samt Lücken genau. Gesucht wird der Baum, der die Fläche füllt und jedem seinen Anteil gibt */
const wBl=n=>n.t?[n]:[...wBl(n.l),...wBl(n.r)];
function wAB(n){if(n.t){n.a=1/n.ar;n.b=0;return}wAB(n.l);wAB(n.r);const l=n.l,r=n.r;if(n.q){const s=1/l.a+1/r.a;n.a=1/s;n.b=(l.b/l.a+r.b/r.a-WG)/s}else{n.a=l.a+r.a;n.b=l.b+r.b+WG}}
function wLeg(n,x,y,w){const h=n.a*w+n.b;n.x=x;n.y=y;n.w=w;n.h=h;if(n.t)return;if(n.q){const a=(h-n.l.b)/n.l.a;wLeg(n.l,x,y,a);wLeg(n.r,x+a+WG,y,w-a-WG)}else{wLeg(n.l,x,y,w);wLeg(n.r,x,y+n.l.h+WG,w)}}
function wNote(B,L,W,H,S){wAB(B);wLeg(B,0,0,W);if(!(B.h>0))return 1e9;let e=700*Math.log(B.h/H)**2;const F=W*H*.96/S;
 for(const n of L){const t=n.t,an=t.k===wSel,m=an?(t.k==='squash'?[520,110]:[236,190]):t.min;if(!(n.w>8&&n.h>8))return 1e9;if(wOrt){const o=wOrt.get(t.k);if(o)e+=(an?16:6)*(((n.x+n.w/2-o[0])/W)**2+((n.y+n.h/2-o[1])/W)**2)}e+=(t.el.dataset.f?6:t.k==='mini'?3:.8)*Math.log(n.w*n.h/(F*(an?2.3:t.ws)))**2;if(n.w<m[0])e+=(m[0]-n.w)/m[0]*9;if(n.h<m[1])e+=(m[1]-n.h)/m[1]*9}return e}
function wSuch(B,W,H,N,T0){const T=wBl(B).map(n=>n.t),S=T.reduce((s,t)=>s+(t.k===wSel?2.3:t.ws),0);let L=wBl(B),e=wNote(B,L,W,H,S),best=e,bB=wKopie(B);
 for(let i=0;i<N;i++){const heiss=T0*(1-i/N)**2+1e-4,C=wKopie(B),K=wAlle(C),z=wRnd(),bl=K.filter(n=>n.t),in_=K.filter(n=>!n.t),nm=a=>a[wRnd()*a.length|0];
  if(z<.35){const a=nm(bl),b=nm(bl);[a.t,b.t]=[b.t,a.t];[a.ar,b.ar]=[b.ar,a.ar]}else if(z<.5){const n=nm(in_);n.q=!n.q}else if(z<.6){const n=nm(in_);[n.l,n.r]=[n.r,n.l]}
  else if(z<.78){const f=bl.filter(n=>Array.isArray(n.t.ar)),n=nm(f);n.ar=Math.max(n.t.ar[0],Math.min(n.t.ar[1],n.ar*Math.exp((wRnd()-.5)*.5)))}
  else{const p=nm(in_),li=wRnd()<.5,b=li?p.l:p.r,rest=li?p.r:p.l;const Z=wAlle(b);if(!Z.includes(C)){Object.keys(p).forEach(k=>delete p[k]);Object.assign(p,rest);const zi=nm(wAlle(C)),alt={...zi};Object.keys(zi).forEach(k=>delete zi[k]);const v=wRnd()<.5;Object.assign(zi,{q:wRnd()<.5,l:v?alt:b,r:v?b:alt})}}
  const M=wBl(C),f=wNote(C,M,W,H,S);if(f<e||wRnd()<Math.exp((e-f)/heiss)){B=C;e=f;if(e<best){best=e;bB=wKopie(B)}}}
 wNote(bB,wBl(bB),W,H,S);return[bB,best]}
const wAlle=n=>n.t?[n]:[n,...wAlle(n.l),...wAlle(n.r)],wKopie=n=>n.t?{t:n.t,ar:n.ar}:{q:n.q,l:wKopie(n.l),r:wKopie(n.r)};
const wMit=()=>[...wT.values()].filter(t=>t.k!=='weiter'||!t.el.hidden);
function wNeu(T){const L=T.map(t=>({t,ar:Array.isArray(t.ar)?(t.ar[0]+t.ar[1])/2:t.ar}));while(L.length>1){const a=L.splice(wRnd()*L.length|0,1)[0],b=L.splice(wRnd()*L.length|0,1)[0];L.push({q:wRnd()<.5,l:a,r:b})}return L[0]}
const wPlan=new Map();
function wand(){if(STEP!=='format'||!WAND.clientWidth)return;const T=wMit(),app=matchMedia('(min-width:981px) and (min-height:600px)').matches,W=WAND.clientWidth;
 WAND.style.height=app?'':Math.round(Math.max(innerHeight-150,T.reduce((s,t)=>s+t.ws,1)*42000/W))+'px';const H=WAND.clientHeight,m=W+'x'+H+'/'+T.length+'/',k=m+wSel;wGr=W+'x'+H;if(H<100)return;
 const plan=x=>{if(wPlan.has(x))return;let r;const da=wPlan.get(m);if(x!==m&&da){wZahl=31;r=wSuch(wKopie(da[0]),W,H,12000,1.2)}else for(let i=0;i<4;i++){wZahl=11+i*97;const n=wSuch(wNeu(T),W,H,16000,4);if(!r||n[1]<r[1])r=n}wPlan.set(x,r)};
 // erst die Wand ohne Auswahl; mit Auswahl von dort aus weitersuchen und jedes Bild möglichst da lassen, wo es war
 const war=wSel;wSel='';plan(m);if(war){wOrt=new Map(wBl(wPlan.get(m)[0]).map(n=>[n.t.k,[n.x+n.w/2,n.y+n.h/2]]));wSel=war;plan(k);wOrt=null}
 const[B]=wPlan.get(k);if(wMass!==m)WAND.classList.add('sofort');wMass=m;const q=H/B.h;
 wBl(B).forEach(n=>{const x=Math.round(n.x),y=Math.round(n.y*q),w=Math.round(n.x+n.w)-x,h=Math.round((n.y+n.h)*q)-y,s=n.t.el.style;s.left=x+'px';s.top=y+'px';s.width=w+'px';s.height=h+'px';n.t.el.classList.toggle('eng',w<170);n.t.el.classList.toggle('kurz',h<165);n.t.wh=[w,h];
  if(n.t.k===wSel)$('wL').style.cssText='left:'+x+'px;top:'+y+'px;width:'+w+'px;height:'+h+'px'});
 $('wL').hidden=!wSel;$('wL').classList.toggle('schmal',!!wSel&&wT.get(wSel).wh[0]<360);if(WAND.classList.contains('sofort')){WAND.offsetWidth;WAND.classList.remove('sofort')}}
// Bilder: deine Clips, hochkante in die hohen Formate, jeder zuerst einmal. Ein Bild, das nicht lädt, wird übersprungen
function wBilder(){const C=OWN.filter(c=>c.thumb&&!wAus.has(c.thumb)),frei=[...C],nimm=ar=>{if(!C.length)return null;if(!frei.length)frei.push(...C);const v=c=>c.var&&c.var[0]?c.var[0][0]/c.var[0][1]:1;let i=0,b=9;frei.forEach((c,j)=>{const d=Math.abs(Math.log(v(c)/ar))+j*.03;if(d<b){b=d;i=j}});return frei.splice(i,1)[0]};
 ['reel','w219','squash','p45','landscape','square','l43','l54'].forEach(k=>{const t=wT.get(k),im=t.el.querySelector('.wI'),c=nimm(k==='squash'?16/9:t.ar);if(!c){im.hidden=true;return}if(im.dataset.u===c.thumb){im.hidden=!im.naturalWidth;return}
  im.dataset.u=c.thumb;im.onload=()=>{im.hidden=false};im.onerror=()=>{im.hidden=true;wAus.add(c.thumb);wBilder()};im.src=c.thumb});
 const S=WAND.querySelector('.wTl');S.querySelectorAll('i').forEach((e,i)=>{const c=C[(i*3+1)%Math.max(1,C.length)];e.style.backgroundImage=c?'url("'+c.thumb+'")':''})}
WAND.querySelector('.wTl').innerHTML='<span class="v2"><i style="left:14%;width:19%"></i><i style="left:58%;width:27%"></i></span><span class="v1"><i style="flex:5"></i><i style="flex:3"></i><i style="flex:7"></i><i style="flex:2"></i><i style="flex:5"></i></span><span class="to">'+Array.from({length:72},(_,i)=>'<u style="height:'+Math.round(18+wRnd()*55*(i%8<2?1.45:1))+'%"></u>').join('')+'</span><em></em>';
WAND.querySelector('.wN').innerHTML=Array.from({length:9},()=>{let x=wRnd()*14,o='';while(x<98){const l=4+wRnd()*17;o+='<u style="left:'+x.toFixed(1)+'%;width:'+l.toFixed(1)+'%"'+(wRnd()<.14?' class="a"':'')+'></u>';x+=l+3+wRnd()*16}return'<span>'+o+'</span>'}).join('');
function startUI(da){if(da===true&&wWar)wSel=TAB==='text'?VFMT:TAB==='fertig'?TAB:'';wT.forEach(t=>{t.el.classList.toggle('on',t.k===wSel);if(t.el.dataset.f||t.k==='fertig')t.el.setAttribute('aria-pressed',t.k===wSel)});
 $('wGo').textContent=wSel==='fertig'?'Video wählen →':'Weiter: Song →';wand();wBilder();startBild()}
// Text auf dem gewählten Bild: deine Schrift, vom selben Code gesetzt wie im Video
let stBN=0;async function startBild(){const n=++stBN;document.querySelectorAll('#tabs .wS').forEach(x=>{if(x.closest('.wk').dataset.f!==wSel||!mitText())x.hidden=true});if(STEP!=='format'||!wSel||wSel==='fertig'||!mitText())return;
 const t=wT.get(wSel).el.querySelector('.wS'),sq=wSel==='squash';try{const st=Object.assign(capStyle(),{anim:'aus',yoff:0}),r=await api('/api/capprev',{t:'wir fahren',style:st,pw:700,dur:2,ar:vfAr()});if(n!==stBN||!mitText())return;const s=r.steps&&r.steps[r.steps.length-1];t.hidden=!s;if(s){t.src=s.img;t.style.cssText='left:'+100*s.x+'%;top:'+100*s.y+'%;width:'+100*s.w+'%;height:'+100*s.h+'%'}}catch(e){t.hidden=true}}
let wUhr=0;new ResizeObserver(()=>{if(STEP!=='format'||WAND.clientWidth+'x'+WAND.clientHeight===wGr)return;clearTimeout(wUhr);wUhr=setTimeout(wand,wMass?120:0)}).observe(WAND);
// Übergänge vorschlagen lassen oder ganz ohne Effekte schneiden
let FXV=1;try{FXV=localStorage.getItem('fxVor')==='0'?0:1}catch(e){}
function fxVorUI(){document.querySelectorAll('#fxVor button').forEach(b=>b.classList.toggle('on',+b.dataset.v===FXV))}
document.querySelectorAll('#fxVor button').forEach(b=>b.onclick=()=>{FXV=+b.dataset.v;try{localStorage.setItem('fxVor',FXV)}catch(e){}ev('click',{label:'Übergänge',v:FXV});fxVorUI()});fxVorUI();
