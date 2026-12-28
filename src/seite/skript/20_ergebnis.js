// v2.17 – Bericht 20:38: „aus Versehen im falschen Tab gerendert … du siehst nicht mehr, ob Hochformat oder Querformat“
const fmtName=()=>TAB==='mini'?'Mini '+({'54':'5:4','45':'4:5','169':'16:9','239':'2,39:1','11':'1:1','916':'9:16'}[REC.fmt]||'frei'):TAB==='text'?'Video '+vfName():TAB==='studio'?'Tech '+vfName():'Squash 16:9';
function buildLabel(){const n=sel.size;$('clear').hidden=!n;$('build').textContent=fmtName()+' bauen'+(n===1?' · 1 Clip':n>1?' · '+n+' Clips':'')}
let curInfo=null;
// v2.9 „Look-Bereich zu viel – man will rumprobieren, was zur Footage passt, vorher Text (weiß, flackern …) festlegen“:
// 1 · Text (Schnell-Stile, Sekunden), 2 · Look als bewegte Vorschau – antippen = groß im Player, nochmal/„Nehmen“ = rendern.
let lkPrevKey=null;
function lookPrevClose(){lkPrevKey=null;const o=$('lkPrev');if(o)o.remove();document.querySelectorAll('#looks .lk').forEach(b=>b.classList.remove('prev'))}
function lookPrev(l,btn){if(!curInfo)return;if(lkPrevKey===l.key){lookPrevClose();relook({look:l.key});return}
 lookPrevClose();lkPrevKey=l.key;btn.classList.add('prev');const sv=$('stage').querySelector('video');if(sv)sv.pause();
 const o=document.createElement('div');o.id='lkPrev';o.innerHTML='<video autoplay loop muted playsinline></video><div class="pbar"><b></b><button type="button" class="pri">✓ Nehmen</button><button type="button">✕</button></div>';
 const v=o.querySelector('video');v.src=l.vid||l.img;if(!l.vid)v.poster=l.img;o.querySelector('b').textContent='Vorschau: '+l.name+' (ohne Text, kleiner gerechnet)';
 const bs=o.querySelectorAll('.pbar button');bs[0].onclick=()=>{lookPrevClose();relook({look:l.key})};bs[1].onclick=lookPrevClose;$('stage').appendChild(o);ev('look_preview',{look:l.key})}

function txtUI(st){document.querySelectorAll('#txtChips button').forEach(b=>{const p=(PRESETS.find(x=>x[0]===b.dataset.n)||[])[1];
 b.classList.toggle('on',!!p&&!!st&&p.look===st.look)});
 if(st&&$('capY')){$('capY').value=Math.round((+st.yoff||0)*1000)/10;capYUI()}}
async function txtApply(n,b){const p=(PRESETS.find(x=>x[0]===n)||[])[1];if(!p||!last)return;lookPrevClose();capApply(p);capSave();
 txtUI(capStyle());const e=await erText({capstyle:capStyle()},$('txtMsg'));if(e)return;if(curInfo)curInfo.capstyle=capStyle();ev('recaption',{file:last,style:capStyle(),preset:n})}
async function loadLooks(f){$('lookBox').hidden=true;$('cutBox').hidden=true;$('txtBox').hidden=true;$('histBox').hidden=true;$('moshBox').hidden=true;lookPrevClose();curInfo=null;let r={};try{r=await api('/api/lookprev?file='+encodeURIComponent(f))}catch(e){}
 if(f!==last)return;const tc=$('txtChips');tc.innerHTML='';
 if(!r.looks||!r.looks.length){if(r.caps){curInfo=r;PRESETS3.filter(p=>r.mini||!nurMini(p[1].look)).map(p=>p[0]).forEach(n=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.n=n;b.onclick=()=>txtApply(n,b);tc.appendChild(b)});$('txtBox').hidden=false;txtUI(r.capstyle)}return}
 curInfo=r;const g=$('looks');g.innerHTML='';
 PRESETS3.filter(p=>!nurMini(p[1].look)).map(p=>p[0]).forEach(n=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.n=n;b.onclick=()=>txtApply(n,b);tc.appendChild(b)});
 $('txtBox').hidden=!r.caps;txtUI(r.capstyle);$('txtH').textContent=r.caps&&r.looks&&r.looks.length?'1 · Text':'Text';$('lookH').textContent=r.caps?'2 · Look':'Look';
 r.looks.forEach(l=>{const b=document.createElement('button');b.type='button';b.className='lk'+(l.key===r.look?' on':'');
  b.innerHTML=(l.vid?'<video muted loop autoplay playsinline preload="auto"></video>':'<img alt="">')+'<span></span>';
  const im=b.querySelector('video,img');if(l.vid){im.src=l.vid;im.poster=l.img}else im.src=l.img;im.style.aspectRatio=r.ratio;
  b.querySelector('span').textContent=l.name+(l.key===r.look?' ✓':'');b.onclick=()=>{if(l.key===r.look){lookPrevClose();return}lookPrev(l,b)};g.appendChild(b)});
 const hc=$('histChips');hc.innerHTML='';(r.hist||[]).forEach(h=>{const b=document.createElement('button');b.type='button';
  b.textContent=h.t+' · '+h.look+(r.mode==='eins'?'':' · '+h.cut);b.title=h.n+' Schnitte';b.onclick=()=>{lookPrevClose();relook({restore:h.id})};hc.appendChild(b)});
 $('histBox').hidden=!(r.hist||[]).length;
 $('lookBox').hidden=false;$('moshBox').hidden=false;wirkUI(r);$('cutBox').hidden=r.mode==='eins';document.querySelectorAll('#cutBtns button').forEach(b=>b.classList.toggle('on',b.dataset.c===r.cut));if(r.lofi)finUI(r.lofi)}
async function relook(x){if(!last||!curInfo)return;if(x.look)$(curInfo.mode==='eins'?'lookEins':'lookMulti').value=x.look;if(x.cut)$('cut').value=x.cut;
 if(ER){if((x.look||x.mosh)&&ER.tausch.size)x=Object.assign({tausch:[...ER.tausch].map(([k,q])=>({k,c:q.c,start:q.start}))},x);const e=await erBrennen(ER);if(e){$('finMsg').textContent=e;return}}
 const r=await api('/api/relook',Object.assign({file:last},x.restore||x.remix||x.cut?{}:pkDazu(),x));if(r.error){$('finMsg').textContent=r.error;return}
 $('log').textContent='';$('barI').style.width='0';busyUI(x.restore?'Holt die frühere Fassung zurück …':x.mosh?(x.mosh==='aus'?'Nimmt den Effekt raus …':x.mosh==='mix'?'Mischt die Effekte …':x.wirk?'Setzt den Effekt …':'Lässt die Bilder zerfließen …'):x.look?'Rendert mit neuem Look …':x.remix?'Mischt neu …':'Rendert mit neuem Schnitt …');wirkHin=x.mosh&&x.mosh!=="aus";jobGo(r.id,1);ev('relook_ui',x)}
document.querySelectorAll('#cutBtns button').forEach(b=>b.onclick=()=>{if(curInfo&&b.dataset.c!==curInfo.cut)relook({cut:b.dataset.c})});
// v2.73 – erst welcher Effekt, dann wann und in welcher Farbe
// v2.94 – vorn nur noch Aus und Mix, die einzelnen Effekte sind eingeklappt („voll overwhelming, ein Haufen Effekte“)
const wirkArt=r=>(r.mosh||'aus')==='aus'?'aus':r.mosh==='mix'?'mix':r.mosh==='passt'?'passend':r.wirk?r.wirk.a:'mosh';
// v2.91 – wo der Effekt sitzt und warum; nach dem Rechnen springt der Spieler kurz davor (vorher lief das Video von vorn und man sah erst mal nichts)
let wirkHin=null;
function wirkSpring(a){const me=ER;if(!me)return;const los=()=>{if(ER!==me)return;me.v.currentTime=Math.max(0,a-1.2);me.v.play().catch(()=>{})};me.v.readyState>=1?los():me.v.addEventListener('loadedmetadata',los,{once:true})}
function wirkWoUI(r){const d=$('wirkWo'),w=r.mosh==='voll'?[]:r.wo||[],an=(r.mosh||'aus')!=='aus';d.innerHTML='';d.hidden=!an||!w.length;$('erShots').querySelectorAll('.fxw').forEach(x=>x.remove());if(d.hidden){wirkHin=null;return}
 if(r.mosh==='passt'){const h=document.createElement('b');h.textContent=r.wirk&&FXN[r.wirk.a]||'Datamosh';d.append(h)}
 w.forEach(x=>{const b=document.createElement('button');b.type='button';const z=document.createElement('i');z.textContent=erUhr(x.a+.05);b.append(z);if(x.n){const n=document.createElement('em');n.textContent=x.n;b.append(n);if(x.t){const w=document.createElement('s');w.textContent=x.t.split(' · ').pop();b.append(w)}}else b.append(x.t||'');b.title=(x.t?x.t+' · ':'')+'Hier ansehen';b.onclick=()=>pkAuf(Math.round(x.a*30));b.title+=' und ändern';d.append(b)});
 wirkMarken(w);if(wirkHin)wirkSpring(w[0].a);wirkHin=null}
function wirkMarken(w){const me=ER,mal=()=>{if(ER!==me)return;const D=me.v.duration;if(D)w.forEach(x=>{if(me.pk)return;const m=document.createElement('span');m.className='fxw';m.style.left=100*x.a/D+'%';m.style.width=100*(x.b-x.a)/D+'%';$('erShots').append(m)})};if(!me)return;me.v.readyState>=1?mal():me.v.addEventListener('loadedmetadata',mal,{once:true})}
function wirkUI(r){const a=wirkArt(r),c=$('wirkCol');const einzeln=a!=='aus'&&a!=='mix'&&a!=='passend';document.querySelectorAll('#mixBtns button,#wirkBtns button').forEach(b=>{b.classList.toggle('on',b.dataset.a===a);if(b.dataset.a==='mix')b.textContent=a==='mix'?'Mix ↻':'Mix'});if(einzeln)$('wirkMehr').open=true;wirkWoUI(r);document.querySelectorAll('#moshBtns button').forEach(b=>b.classList.toggle('on',b.dataset.m===r.mosh));
 $('moshBtns').hidden=!einzeln;c.hidden=!r.wirk||!einzeln||FXC[a].length<2;c.className=fxArten(a)?'seg fxseg':'fxcols';c.innerHTML='';if(!c.hidden)FXC[a].forEach(([k,f])=>{const b=document.createElement('button');b.type='button';b.className=(f?'fxc':'')+(k===r.wirk.c?' on':'');if(f){b.title=FXCN[k];b.style.background=f}else b.textContent=FXCN[k];b.onclick=()=>{if(curInfo&&k!==curInfo.wirk.c)relook({mosh:curInfo.mosh,wirk:{a,c:k}})};c.appendChild(b)})}
document.querySelectorAll('#mixBtns button,#wirkBtns button').forEach(b=>b.onclick=()=>{const a=b.dataset.a,m=curInfo&&curInfo.mosh||'aus';if(!curInfo)return;if(a==='mix')return relook({mosh:'mix',wirk:{auto:wirkArt(curInfo)===a?(curInfo.wirk&&curInfo.wirk.auto||0)+1:0}});if(a===wirkArt(curInfo))return;relook(a==='aus'?{mosh:'aus'}:{mosh:m==='aus'?a==='akzente'?'oft':'drop':m==='passt'||m==='mix'?'oft':m,wirk:a==='mosh'?null:{a}})});
document.querySelectorAll('#moshBtns button').forEach(b=>b.onclick=()=>{if(curInfo&&b.dataset.m!==curInfo.mosh)relook({mosh:b.dataset.m,wirk:curInfo.wirk||null})});
$('remix').onclick=()=>{if(curInfo)relook({remix:1})};$('clear').onclick=()=>{[...sel.values()].forEach(c=>ev('deselect',{clip:slim(c)}));sel.clear();upd()};
let curRating=null;
function rate(v){const c=$('rComment').value.trim();if(v!=='comment'&&v===curRating)return;if(v==='comment'&&!c)return;
 if(v!=='comment'){curRating=v;$('up').classList.toggle('on',v==='up');$('down').classList.toggle('on',v==='down')}
 ev('rating',{value:v,file:last,comment:c,mode:lastMode,selected:[...sel.keys()]});
 $('rMsg').textContent=v==='comment'?'✓ Kommentar gespeichert':'✓ Bewertung gespeichert';$('rComment').value=''}
$('up').onclick=()=>rate('up');$('down').onclick=()=>rate('down');$('rSend').onclick=()=>rate('comment');
$('go').onclick=()=>{lastMode='auto';go()};let lastNv=1;$('reveal').onclick=async()=>{await erFertig();api('/api/reveal',{file:last})};


/* ---------- Finish (Lo-Fi) ---------- */
function setLofi(l){$('lofi').value=l;document.querySelectorAll('#lofiBtns button').forEach(b=>b.classList.toggle('on',b.dataset.l===l))}
function finUI(l){document.querySelectorAll('#finBtns button').forEach(b=>b.classList.toggle('on',b.dataset.l===l))}
document.querySelectorAll('#lofiBtns button').forEach(b=>b.onclick=()=>setLofi(b.dataset.l));
document.querySelectorAll('#finBtns button').forEach(b=>b.onclick=async()=>{if(!last||b.classList.contains('on'))return;const l=b.dataset.l;
 document.querySelectorAll('#finBtns button').forEach(x=>x.disabled=true);$('finMsg').textContent='Rechnet um …';if(ER)await erFertig();
 const r=await api('/api/refinish',{file:last,lofi:l});document.querySelectorAll('#finBtns button').forEach(x=>x.disabled=false);
 if(r.error){$('finMsg').textContent=r.error;return}finUI(r.lofi);setLofi(r.lofi);$('finMsg').textContent='✓ Gilt auch für neue Videos.';ev('finish',{file:last,lofi:r.lofi});
 if(ER)show(last,ER.v.currentTime);finUI(r.lofi)});

