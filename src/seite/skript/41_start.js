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
function vfUI(){document.querySelectorAll('#vfmts button').forEach(b=>{const an=b.dataset.f===VFMT;b.classList.toggle('on',an);b.setAttribute('aria-pressed',an)})}
VFMTS.forEach(([k,l,ar,n])=>{const b=document.createElement('button'),a=k==='squash'?1920/408:ar,M=56,w=a>=1?M:Math.round(M*a),h=a>=1?Math.round(M/a):M;b.type='button';b.className='vf';b.dataset.f=k;
 b.innerHTML='<span class="bx"><i style="width:'+w+'px;height:'+h+'px"></i></span><b>'+l+'</b><small>'+n+'</small>';
 b.onclick=()=>{const neu=VFMT!==k;VFMT=k;if(k==='squash'&&neu)MT.squash=0;try{localStorage.setItem('vfmt',k)}catch(e){}vfUI();if(neu)uPush({k:'set',el:'Format',v:k,where:'Start'});setTab('text');ev('tab',{tab:'text',fmt:k})};$('vfmts').appendChild(b)});
document.querySelectorAll('#stArt button').forEach(b=>b.onclick=()=>{setTab(b.dataset.v);ev('tab',{tab:b.dataset.v})});
document.querySelectorAll('#tabs .stK').forEach(b=>b.onclick=()=>{setTab(b.dataset.t);ev('tab',{tab:b.dataset.t});goStep('song')});
function startUI(){const v=TAB==='text'||TAB==='fertig',f=TAB==='fertig';$('stV').classList.toggle('on',v);document.querySelectorAll('#stArt button').forEach(b=>b.classList.toggle('on',b.dataset.v===TAB));document.querySelectorAll('#tabs .stK').forEach(b=>b.classList.toggle('on',b.dataset.t===TAB));
 $('vfmts').hidden=f;$('stFx').hidden=!f;$('stTl').textContent=f?'Text, alle Arten':'Text, geht in jedem Format';vfUI();startBild()}
// kleines Bild im gewählten Format: einer deiner Clips und deine Schrift, vom selben Code gesetzt wie im Video
let stBN=0;const stBildAus=new Set();async function startBild(){const P=$('stPrev');if(STEP!=='format'||!P.parentNode.clientWidth)return;const f=TAB==='fertig',sq=!f&&TAB==='text'&&VFMT==='squash',ar=f?(FV&&FV.ar||16/9):vfAr(),R=P.parentNode,bw=R.clientWidth,bh=R.clientHeight,z=sq?1920/408:ar,w=Math.min(bw,bh*z);
 P.style.width=Math.round(w)+'px';P.style.height=Math.round(w/ar)+'px';P.style.transform=sq?'scaleY('+ar/z+')':'';const c=f&&FV?{thumb:recUrl(FV.id)+'.thumb.jpg'}:OWN.find(c=>c.thumb&&!stBildAus.has(c.thumb)),im=$('stBild');
 // v3.4: ein Bild, das nicht lädt, blieb als Fragezeichen stehen → erst zeigen, wenn es da ist, sonst das nächste
 if(!c)im.hidden=true;else if(im.dataset.u!==c.thumb){im.hidden=true;im.dataset.u=c.thumb;im.onload=()=>{im.hidden=false};im.onerror=()=>{im.hidden=true;stBildAus.add(c.thumb);if(!f)startBild()};im.src=c.thumb}else im.hidden=!im.naturalWidth
 const t=$('stText'),n=++stBN;if(!mitText()){t.hidden=true;return}try{const st=Object.assign(capStyle(),{anim:'aus',yoff:0}),r=await api('/api/capprev',{t:'wir fahren vorbei',style:st,pw:600,dur:2,ar});if(n!==stBN||!mitText())return;const s=r.steps&&r.steps[r.steps.length-1];t.hidden=!s;if(s){t.src=s.img;t.style.cssText='left:'+100*s.x+'%;top:'+100*s.y+'%;width:'+100*s.w+'%;height:'+100*s.h+'%'}}catch(e){t.hidden=true}}
new ResizeObserver(()=>startBild()).observe($('stPrev').parentNode);
// Übergänge vorschlagen lassen oder ganz ohne Effekte schneiden
let FXV=1;try{FXV=localStorage.getItem('fxVor')==='0'?0:1}catch(e){}
function fxVorUI(){document.querySelectorAll('#fxVor button').forEach(b=>b.classList.toggle('on',+b.dataset.v===FXV))}
document.querySelectorAll('#fxVor button').forEach(b=>b.onclick=()=>{FXV=+b.dataset.v;try{localStorage.setItem('fxVor',FXV)}catch(e){}ev('click',{label:'Übergänge',v:FXV});fxVorUI()});fxVorUI();
