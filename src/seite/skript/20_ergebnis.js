// v2.17 – Bericht 20:38: „aus Versehen im falschen Tab gerendert … du siehst nicht mehr, ob Hochformat oder Querformat“
const fmtName=()=>TAB==='mini'?'Mini '+({'54':'5:4','45':'4:5','169':'16:9','239':'2,39:1','11':'1:1','916':'9:16'}[REC.fmt]||'frei'):TAB==='fertig'?'Nicht schneiden':TAB==='studio'?'Tech '+(VFMT==='squash'?'16:9':vfName()):VFMT==='squash'?'Gestaucht':'Format '+vfName();
function buildLabel(){const n=sel.size;$('clear').hidden=!n;$('build').textContent='Schneiden'+(n===1?' · 1 Clip':n>1?' · '+n+' Clips':'')}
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
function lookKacheln(r){const g=$('looks');g.innerHTML='';
 r.looks.forEach(l=>{const b=document.createElement('button');b.type='button';b.className='lk'+(l.key===r.look?' on':'');
  b.innerHTML=(l.vid?'<video muted loop autoplay playsinline preload="auto"></video>':'<img alt="">')+'<span></span>';
  const im=b.querySelector('video,img');b.classList.toggle('laedt',!l.img);if(l.vid){im.src=l.vid;im.poster=l.img}else if(l.img)im.src=l.img;im.style.aspectRatio=r.ratio;
  b.querySelector('span').textContent=l.name+(l.key===r.look?' ✓':'');b.onclick=()=>{r.will=null;if(l.key===r.look)return lookPrevClose();if(!l.img){lookPrevClose();r.will=l.key;b.classList.add('prev');return}lookPrev(l,b)};g.appendChild(b);
  if(r.will===l.key&&l.img&&EB==='look'){r.will=null;lookPrev(l,b)}});}      // schon angetippt, bevor das Bild da war
// Angaben zum Video ohne Vorschau-Bilder (Format, Text, Verlauf …), einmal je show()
const infoHol=f=>api('/api/lookprev?nur=1&file='+encodeURIComponent(f)).catch(()=>({}));
async function loadLooks(f,info){$('lookBox').hidden=true;$('cutBox').hidden=true;$('txtBox').hidden=true;$('histBox').hidden=true;lookPrevClose();curInfo=null;const r=await(info||infoHol(f))||{};
 if(f!==last)return;const tc=$('txtChips');tc.innerHTML='';
 if(!r.looks||!r.looks.length){if(r.caps){curInfo=r;PRESETS3.filter(p=>r.mini||!nurMini(p[1].look)).map(p=>p[0]).forEach(n=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.n=n;b.onclick=()=>txtApply(n,b);tc.appendChild(b)});$('txtBox').hidden=false;txtUI(r.capstyle)}ebUI();mixUI();return}
 curInfo=r;
 PRESETS3.filter(p=>r.ganz||!nurMini(p[1].look)).map(p=>p[0]).forEach(n=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.n=n;b.onclick=()=>txtApply(n,b);tc.appendChild(b)});
 $('txtBox').hidden=!r.caps;txtUI(r.capstyle);
 lookKacheln(r);
 const hc=$('histChips');hc.innerHTML='';(r.hist||[]).forEach(h=>{const b=document.createElement('button');b.type='button';
  b.textContent=h.t+' · '+h.look+(r.mode==='eins'?'':' · '+h.cut);b.title=h.n+' Schnitte';b.onclick=()=>{lookPrevClose();relook({restore:h.id})};hc.appendChild(b)});
 $('histBox').hidden=!(r.hist||[]).length;
 $('lookBox').hidden=false;wirkMarken(r.mosh==='voll'?[]:r.wo||[]);$('cutBox').hidden=r.mode==='eins';document.querySelectorAll('#cutBtns button').forEach(b=>b.classList.toggle('on',b.dataset.c===r.cut));if(r.lofi)finUI(r.lofi);ebZeilen(r.caps?r.zl||[]:[]);ebUI();mixUI();recapUI();$('erShots').style.background='';if(r.ganz)$('nextPart').hidden=true;if(r.ganz||r.mode==='eins'){api('/api/streifen',{file:f,c:-1}).then(x=>{if(f===last&&x.img)$('erShots').style.background='url("'+x.img+'") center/100% 100%'}).catch(()=>{})}}
// „Text-Änderungen übernehmen“ nur, wenn im Text-Schritt wirklich etwas anderes steht als im Video
function recapUI(){const z=c=>JSON.stringify((c||[]).map(x=>[x.t,(+x.s).toFixed(2),(+x.e).toFixed(2)]));$('recap').hidden=!(last&&curInfo&&curInfo.looks&&mitText()&&song&&vidFor[last]===regKey()&&capsFor===regKey()&&CAPS.length&&z(capsOut())!==z(curInfo.zl))}
async function relook(x){if(!last||!curInfo)return;if(x.remix||x.cut)x.keep=[...pinSet()];if(x.look&&!curInfo.ganz)$(curInfo.mode==='eins'?'lookEins':'lookMulti').value=x.look;if(x.cut)$('cut').value=x.cut;
 if(ER&&ER.ruckt)await ER.ruckt;if(ER){if(x.look&&ER.tausch.size)x=Object.assign({tausch:[...ER.tausch].map(([k,q])=>({k,c:q.c,start:q.start}))},x);const e=await erBrennen(ER);if(e){$('finMsg').textContent=e;return}}
 const r=await api('/api/relook',Object.assign({file:last},x.restore?{}:pkDazu(),x));if(r.error){$('finMsg').textContent=r.error;return}
 ev('relook_ui',x);ebBau(r.id,x.restore?'Holt die frühere Fassung zurück':x.look?'Neuer Look':x.remix?'Mischt neu':'Neuer Schnitt')}
document.querySelectorAll('#cutBtns button').forEach(b=>b.onclick=()=>{if(curInfo&&b.dataset.c!==curInfo.cut)relook({cut:b.dataset.c})});
function wirkMarken(w){const me=ER,mal=()=>{if(ER!==me)return;const D=me.v.duration;$('erShots').querySelectorAll('.fxw').forEach(x=>x.remove());if(D)w.forEach(x=>{if(me.pk)return;const m=document.createElement('span');m.className='fxw';m.style.left=100*x.a/D+'%';m.style.width=100*(x.b-x.a)/D+'%';$('erShots').append(m)})};if(!me)return;me.v.readyState>=1?mal():me.v.addEventListener('loadedmetadata',mal,{once:true})}
$('clear').onclick=()=>{[...sel.values()].forEach(c=>ev('deselect',{clip:slim(c)}));sel.clear();upd()};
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

