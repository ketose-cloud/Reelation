// v2.17 – Bericht 20:38: „die Hälfte jetzt schwarz“ nach „Alle“ + Neu laden. WebKit hat nur eine begrenzte Zahl
// Video-Decoder; versteckte/entfernte Vorschauen hielten ihren weiter fest. Jetzt: höchstens PREV_MAX gleichzeitig,
// was aus dem Bild geht oder entfernt wird, gibt den Decoder sofort frei; ohne Decoder zeigt die Kachel das Standbild.
const PREV_MAX=8,liveV=new Set();
function vFree(v){if(!v)return;try{v.pause()}catch(e){}if(v.getAttribute('src')){v.removeAttribute('src');try{v.load()}catch(e){}}liveV.delete(v)}
function freeIn(el){if(!el)return;el.querySelectorAll('video').forEach(v=>{if(vio)vio.unobserve(v);vFree(v)})}
function vLoad(v,force){if(!v.dataset.src||v.dataset.err)return;if(!v.getAttribute('src')){
  for(const o of [...liveV]){if(liveV.size<PREV_MAX)break;if(!o.isConnected||(!o._vis&&!o._hov)||(force&&!o._hov))vFree(o)}
  if(liveV.size>=PREV_MAX)return;v.src=v.dataset.src;liveV.add(v)}v.play().catch(()=>{})}
const vio='IntersectionObserver' in window?new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;v._vis=e.isIntersecting;if(e.isIntersecting)vLoad(v);else vFree(v)}),{rootMargin:'60px'}):null;
function mediaEl(c,big){let m;const src=big?bigSrc(c):c.preview;
 if(src){m=document.createElement('video');m.muted=true;m.loop=true;m.playsInline=true;if(c.thumb)m.poster=c.thumb;
  if(big){m.autoplay=true;m.preload='auto';m.controls=true;const alts=[src].concat((c.var||[]).map(v=>v[2]).filter(u=>u!==src));alts.slice(0,4).forEach(u=>{const so=document.createElement('source');so.src=u;m.appendChild(so)});
   m.addEventListener('loadedmetadata',()=>{if(m.duration>60)m.currentTime=m.duration*0.3})}
  else if(vio){m.preload='none';m.dataset.src=src;vio.observe(m);m.addEventListener('error',()=>{m.dataset.err=1;vFree(m)});
   m.addEventListener('mouseenter',()=>{m._hov=true;vLoad(m,true)});m.addEventListener('mouseleave',()=>{m._hov=false})}else{m.autoplay=true;m.src=src}}
 else{m=document.createElement('img');m.src=c.thumb||'';m.alt='';m.loading='lazy'}return m}
function bigSrc(c){const v=(c.var||[]).slice().sort((a,b)=>a[0]*a[1]-b[0]*b[1]);const ok=v.find(x=>Math.max(x[0],x[1])>=960&&/\.(mp4|webm)(\?|$)/i.test(x[2]))||v.find(x=>/\.(mp4|webm)(\?|$)/i.test(x[2]))||v[v.length-1];return ok?ok[2]:c.preview}
function card(c,inTray){const d=document.createElement('div');d.className='clip'+(sel.has(c.id)?' on':'');d.title=c.src+' · '+Math.round(c.dur)+' s · '+c.term;
 const m=mediaEl(c,false);const tg=document.createElement('span');tg.className='tag';tg.textContent=c.own?'📁 '+c.term+(c.guess?' ?':'')+' · '+Math.round(c.dur)+'s':c.src.split(' ')[0]+' · '+Math.round(c.dur)+'s';
 if(c.own&&!inTray)ownBtns(d,c,tg);
 const n=document.createElement('span');n.className='num';const z=document.createElement('button');z.className='zoom';z.textContent='⤢';z.title='Groß ansehen';
 z.onclick=e=>{e.stopPropagation();openModal(c)};d.append(m,tg,n,z);d.dataset.id=c.id;
 d.onclick=()=>toggle(c);d.ondblclick=e=>{e.preventDefault();openModal(c)};return d}
// v2.20 – Bericht 10.12.: Pexels gibt keine neuen API-Schlüssel mehr raus („New API key issuance is currently paused“).
// Von Hand laden ist erlaubt → eigene Videos rein (Knopf oder ins Fenster ziehen). Sie bleiben gespeichert (eigene/), stehen als
// erste Reihe „📁 Eigene Clips“, frisch hinzugefügte sind gleich ausgewählt. Begriff aus dem Dateinamen (sonst rät die Bild-KI) –
// er zählt für „Text ↔ Bild“, deshalb ✎ zum Ändern.
// v2.21: Der Ordner Downloads › Reel-Clips IST die Sammlung – von Pexels direkt dort speichern, taucht hier von selbst auf
// (alle 4 s nachsehen, solange die Clips offen sind). Was neu dazukommt, während die App offen ist, wird gleich ausgewählt.
const OWN_T='📁 Eigene Clips';let OWN=[],ownDir='~/Downloads/Reel-Clips',ownSig='',ownSeen=null,ownBusy=[];const ownKey=l=>l.map(c=>c.id+':'+c.term+':'+c.preview).join('|');
const ownHint=()=>'Von Pexels direkt in „'+ownDir.replace(/^~\//,'').replace(/\//g,' › ')+'“ speichern oder reinziehen.';
const isVid=f=>/^video\//.test(f.type)||/\.(mp4|mov|m4v|webm|mkv|avi)$/i.test(f.name);
async function ownLoad(quiet,r0){let r=r0;if(!r)try{r=await api('/api/own')}catch(e){return}if(!r||!r.clips)return;ownDir=r.folder||ownDir;
 const busy=(r.busy||[]).filter(n=>!n.startsWith('.')),wNeu=busy.join('|')!==ownWart.join('|');ownWart=busy;const sig=ownKey(r.clips);
 const fresh=ownSeen?r.clips.filter(c=>!ownSeen.has(c.id)).reverse():[];ownSeen=new Set(r.clips.map(c=>c.id));
 if(sig!==ownSig||(OWN.length&&pools[OWN_T]!==OWN)){ownSig=sig;const gone=OWN.filter(c=>!ownSeen.has(c.id));OWN=r.clips;gone.forEach(c=>sel.delete(c.id));OWN.forEach(c=>{if(sel.has(c.id))sel.set(c.id,c)});
  fresh.forEach(c=>{if(!sel.has(c.id))sel.set(c.id,c)});if(fresh.length)pos[OWN_T]=0;ownPool();if(gone.length||fresh.length)upd()}
 else if(wNeu)ownPool();
 if(ownZug){ownZug.neu+=fresh.length;ownZug.err.push(...(r.fehler||[]))}
 const msg=$('ownMsg');
 if(busy.length)msg.textContent=busy.length>1?'Bereite '+busy.length+' Clips vor …':'Bereite „'+busy[0]+'“ vor …';
 else if(ownZug){if(!ownZug.offen)ownFertig()}
 else if(fresh.length&&quiet)msg.textContent='✓ Neu aus dem Ordner: '+fresh.map(c=>c.term).join(', ')+' – ausgewählt';
 else if(ownBusy.length&&!busy.length&&!fresh.length)msg.textContent=ownHint();
 else if(!quiet&&!msg.dataset.keep)msg.textContent=ownHint();ownBusy=busy}
setInterval(()=>{if(STEP==='clips'&&!document.hidden)ownLoad(true)},4000);
// v2.43 – „Knopf, um selber die Clips zu reloaden“: Ordner sofort einlesen, danach 20 s lang jede Sekunde nachsehen
let ownReT=0;$('ownRe').onclick=async()=>{const b=$('ownRe');b.disabled=true;b.textContent='↻ …';let r;try{r=await api('/api/own_rescan',{})}catch(e){}
 b.disabled=false;b.textContent='↻ Neu laden';if(!r||!r.clips)return;const n0=OWN.length;await ownLoad(true,r);const msg=$('ownMsg');
 if(r.loading&&r.loading.length)msg.textContent='Lädt noch: „'+r.loading[0].replace(/\.(crdownload|download|part)$/i,'')+'“';
 else if(!(r.busy||[]).length&&OWN.length===n0)msg.textContent='✓ Alles da ('+OWN.length+')';
 clearInterval(ownReT);let k=0;ownReT=setInterval(()=>{if(++k>20||document.hidden)clearInterval(ownReT);else ownLoad(true)},1000)};
// v2.60 – „der Weg, den ich jedes Mal gehe“: Suchbegriff bei Pexels im Standardbrowser öffnen. Der Server öffnet, weil
// Links aus dem eigenen Fenster heraus sonst nicht sicher im Browser landen. Mehrere Begriffe = je ein Tab.
$('pexGo').onclick=async()=>{const t=$('terms').value.trim();if(!t){$('terms').focus();return}
 const r=await api('/api/pexels_web',{terms:t}).catch(()=>null);$('ownMsg').textContent=r&&r.ok?ownHint():'⚠ Der Browser ließ sich nicht öffnen.'};
$('ownDir').onclick=()=>{api('/api/reveal',{own:1}).catch(()=>{});$('ownMsg').textContent=ownHint()};
function ownPool(){if(STEP==='format')wBilder();$('ownAll').hidden=OWN.length<2;if(OWN.length||ownWart.length){pools[OWN_T]=OWN;more[OWN_T]=false;if(!(pos[OWN_T]<OWN.length))pos[OWN_T]=0}else delete pools[OWN_T];
 if(Object.keys(pools).length)drawRows();else{$('pickEmpty').hidden=false;$('pickBody').hidden=true}}
function ownSwap(c){OWN=OWN.map(x=>x.id===c.id?c:x);ownSig=ownKey(OWN);if(sel.has(c.id))sel.set(c.id,c);ownPool();renderTray(true)}
function ownBtns(d,c,tg){const ed=document.createElement('button');ed.className='ed';ed.textContent='✎';ed.title='Was ist drauf? (zählt für „Bild passt zum Text“)';
 ed.onclick=e=>{e.stopPropagation();const i=document.createElement('input');i.className='tagIn';i.value=c.term;i.onclick=x=>x.stopPropagation();
  let done=false;const save=async()=>{if(done)return;done=true;const t=i.value.trim();if(!t||t===c.term){i.remove();return}
   const r=await api('/api/own_term',{id:c.id,term:t});if(r.clip){ev('own_term',{id:c.id,from:c.term,to:t});ownSwap(r.clip)}else i.remove()};
  i.onkeydown=x=>{x.stopPropagation();if(x.key==='Enter')save();if(x.key==='Escape'){done=true;i.remove()}};i.onblur=save;d.appendChild(i);i.focus();i.select()};
 const del=document.createElement('button');del.className='del';del.textContent='🗑';del.title='Aus deinen Clips entfernen';let t0=0;
 del.onclick=async e=>{e.stopPropagation();if(!del.classList.contains('warn')){del.classList.add('warn');del.textContent='Weg?';clearTimeout(t0);t0=setTimeout(()=>{del.classList.remove('warn');del.textContent='🗑'},3000);return}
  await api('/api/own_del',{id:c.id});ev('own_del',{id:c.id,term:c.term});OWN=OWN.filter(x=>x.id!==c.id);ownSig=ownKey(OWN);sel.delete(c.id);ownPool();upd();$('ownMsg').textContent='Im Papierkorb – dort kannst du es zurücklegen.'};
 ed.ondblclick=del.ondblclick=e=>{e.stopPropagation();e.preventDefault()};   // v2.28: 2× tippen auf 🗑 = Doppelklick → öffnete groß
 d.append(ed,del)}
// v2.65 – „nicht kopiert, sondern reingezogen“: gezogene Dateien verschiebt der Server (er kennt den Pfad vom Fenster), sonst Upload.
// Bericht 25.12. 21:56: „3 liegen drin, er zeigt nur 2“ – die Reihe wurde erst nach der LETZTEN Datei neu gezeichnet; jetzt nach jeder.
// v2.89 – „nur 1 auf einmal“: Alle gezogenen Dateien gehen in EINER Anfrage an den Server, er verschiebt sofort alle und bereitet sie im
// Hintergrund vor. Jede hat gleich eine Kachel (ownWart), fertige Clips kommen über ownLoad() dazu und sind ausgewählt.
let ownWart=[],ownZug=null,ownTaktT=0;
function ownNimm(c){OWN=[c].concat(OWN.filter(x=>x.id!==c.id));if(ownSeen)ownSeen.add(c.id);ownSig=ownKey(OWN);if(!sel.has(c.id))sel.set(c.id,c)}
function ownTakt(){clearTimeout(ownTaktT);if(ownWart.length||ownZug)ownTaktT=setTimeout(async()=>{await ownLoad(true);ownTakt()},1000)}
function ownFertig(){const z=ownZug;ownZug=null;const n=z.neu;
 $('ownMsg').textContent=(z.err.length?'⚠ '+z.err.join(' ')+' ':'')+(n?'✓ '+n+(n>1?' Clips':' Clip')+(z.von.length?' aus „'+z.von.join('“, „')+'“ verschoben':' drin')+' und ausgewählt':'')+(z.da?(n?' · ':'✓ ')+z.da+(z.da>1?' waren':' war')+' schon da':'')}
async function ownAdd(files,gezogen){files=[...files].filter(isVid);const msg=$('ownMsg');if(!files.length){msg.textContent='Das sind keine Videos.';return}
 if(STEP!=='clips'&&steps().some(x=>x[0]==='clips'))goStep('clips');
 if(!ownZug)ownZug={neu:0,da:0,von:[],err:[],offen:0};const z=ownZug;z.offen++;$('ownBtn').classList.add('busy');
 msg.textContent=files.length>1?files.length+' Clips kommen rein …':'„'+files[0].name+'“ kommt rein …';
 if(gezogen){let r=null;try{r=await api('/api/own_ziehen',{files:files.map(f=>({name:f.name,size:f.size}))})}catch(e){}
  if(r&&r.rest){r.von.forEach(v=>{if(!z.von.includes(v))z.von.push(v)});r.da.forEach(ownNimm);z.da+=r.da.length;if(r.da.length){ownPool();upd()}
   files=r.rest.map(i=>files[i]);await ownLoad(true);ownTakt()}}
 let k=0;for(const f of files){k++;msg.textContent=(files.length>1?k+'/'+files.length+' · ':'')+'„'+f.name+'“ wird vorbereitet …';
  let j;try{const r=await fetch('/api/own',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name)},body:f});j=await r.json()}catch(e){j={error:'Hochladen hat nicht geklappt.'}}
  if(j.error){z.err.push(j.error);continue}
  if(j.dup)z.da++;else if(!ownSeen||!ownSeen.has(j.clip.id))z.neu++;ownNimm(j.clip);pos[OWN_T]=0;ownPool();upd()}
 z.offen--;$('ownBtn').classList.toggle('busy',z.offen>0);$('fOwn').value='';await ownLoad(true);ownTakt()}
$('fOwn').onchange=e=>ownAdd(e.target.files);
{let t0=0;$('ownAll').onclick=async()=>{const b=$('ownAll');if(!b.classList.contains('warn')){b.classList.add('warn');b.textContent='Wirklich alle '+OWN.length+' weg?';clearTimeout(t0);
  t0=setTimeout(()=>{b.classList.remove('warn');b.textContent='🗑 Alle entfernen'},3500);return}
 clearTimeout(t0);b.classList.remove('warn');b.textContent='🗑 Alle entfernen';const r=await api('/api/own_del_all',{});ev('own_del_all',{n:r.n});
 OWN.forEach(c=>sel.delete(c.id));OWN=[];ownSig='';ownPool();upd();$('ownMsg').textContent='✓ '+(r.n||0)+' Clips im Papierkorb – dort kannst du sie zurücklegen.'}}
function toggle(c){if(sel.has(c.id)){sel.delete(c.id);ev('deselect',{clip:slim(c)});UNDO.clips.lab='Clip abgewählt'}else{sel.set(c.id,c);ev('select',{clip:slim(c)});UNDO.clips.lab='Clip ausgewählt'}upd()}
function upd(){const ids=[...sel.keys()];document.querySelectorAll('.clip').forEach(e=>{const i=ids.indexOf(e.dataset.id);e.classList.toggle('on',i>=0);e.querySelector('.num').textContent=i+1});
 $('selInfo').textContent=ids.length?ids.length+' ausgewählt':'';$('build').disabled=!ids.length;buildLabel();renderTray();
 if(modalClip){$('mSel').textContent=sel.has(modalClip.id)?'✓ Ausgewählt (abwählen)':'Auswählen'}try{uSync('clips')}catch(e){}}
let traySig=null;
function renderTray(force){const tr=$('tray'),sig=[...sel.keys()].join('|');if(!force&&sig===traySig&&tr.childElementCount){upd2();return}traySig=sig;freeIn(tr);tr.innerHTML='';if(!sel.size)return;
 [...sel.values()].forEach(c=>{const d=card(c,true);const x=document.createElement('button');x.className='rm';x.textContent='×';x.title='Entfernen';
  x.onclick=e=>{e.stopPropagation();toggle(c)};d.appendChild(x);
  // v2.22: „⏮ ab Anfang“ – der Clip läuft ab seiner ersten Sekunde (wenn am Anfang was Wichtiges passiert)
  const f0=document.createElement('button');f0.className='f0'+(c.from0?' on':'');f0.textContent=c.from0?'⏮ ab Anfang':'⏮';
  f0.title='Ab der ersten Sekunde zeigen (wenn am Anfang was Wichtiges passiert)';
  f0.onclick=e=>{e.stopPropagation();c.from0=!c.from0;ev('click',{label:'Ab Anfang',id:c.id,on:c.from0});renderTray(true);uSync('clips','Ab Anfang')};
  d.appendChild(f0);d.onclick=null;trayDrag(d,c);tr.appendChild(d)});
 if(sel.size>1){const h=document.createElement('p');h.className='hint trayHint';h.textContent='Ziehen = Reihenfolge · 1 = Anfang · ⏮ = ab erster Sekunde';tr.appendChild(h)}upd2()}
// v2.15 – Bericht 08.12. 19:15: „warum kann ich die nicht einfach ziehen, dass das andere die 1 wird?“ Zeiger-Ereignisse statt
// HTML-Drag&Drop (geht im App-Fenster zuverlässiger). Antippen ohne Ziehen = groß ansehen (Abwählen über ×).
function trayDrag(d,c){d.style.touchAction='none';d.addEventListener('pointerdown',e=>{if(e.button||e.target.closest('button'))return;
 const x0=e.clientX,y0=e.clientY;let on=false,ghost=null;const tr=$('tray');
 const mv=ev2=>{const dx=ev2.clientX-x0,dy=ev2.clientY-y0;if(!on&&Math.hypot(dx,dy)<6)return;
  if(!on){on=true;d.classList.add('dragging');ghost=d.cloneNode(true);ghost.className='clip ghostDrag';const r=d.getBoundingClientRect();
   Object.assign(ghost.style,{position:'fixed',width:r.width+'px',height:r.height+'px',left:r.left+'px',top:r.top+'px',pointerEvents:'none',zIndex:99,opacity:.85});document.body.appendChild(ghost)}
  ghost.style.transform='translate('+dx+'px,'+dy+'px)';
  const cards=[...tr.querySelectorAll('.clip:not(.dragging)')];let best=null,bd=1e9;
  cards.forEach(k=>{const q=k.getBoundingClientRect(),cx=q.left+q.width/2,cy=q.top+q.height/2,dd=Math.hypot(ev2.clientX-cx,ev2.clientY-cy);if(dd<bd){bd=dd;best=k}});
  cards.forEach(k=>k.classList.remove('dropL','dropR'));if(best){const q=best.getBoundingClientRect();best.classList.add(ev2.clientX<q.left+q.width/2?'dropL':'dropR')}};
 const up=ev2=>{window.removeEventListener('pointermove',mv);window.removeEventListener('pointerup',up);
  if(!on){openModal(c);return}ghost&&ghost.remove();d.classList.remove('dragging');
  const t=tr.querySelector('.dropL,.dropR');if(!t)return renderTray();const before=t.classList.contains('dropL'),tid=t.dataset.id;
  const ids=[...sel.keys()].filter(i=>i!==c.id);let k=ids.indexOf(tid)+(before?0:1);ids.splice(k,0,c.id);
  const m=new Map();ids.forEach(i=>m.set(i,sel.get(i)));sel=m;ev('click',{label:'Reihenfolge',v:ids.join(',')});UNDO.clips.lab='Reihenfolge';upd()};
 window.addEventListener('pointermove',mv);window.addEventListener('pointerup',up)})}
function upd2(){const ids=[...sel.keys()];document.querySelectorAll('#tray .clip').forEach(e=>{e.querySelector('.num').textContent=ids.indexOf(e.dataset.id)+1})}
let modalClip=null;
function openModal(c){modalClip=c;ev('open',{clip:slim(c)});const b=$('mBody');b.innerHTML='';b.appendChild(mediaEl(c,true));
 $('mInfo').textContent=c.src+' · '+Math.round(c.dur)+' s · „'+c.term+'“';$('mLink').href=c.page||'#';$('mLink').hidden=!!c.own;$('modal').hidden=false;upd()}
// v2.17 – Bericht 20:38: „nach so 'nem gefinishten Video einen Knopf, um von neu anzufangen … nicht löschen, frische Instanz“.
// Leert Auswahl, Suchen, Song-Auswahl, Textzeilen und die Video-Ansicht. Videos, Songs, Song-Gedächtnis und Einstellungen bleiben.
function ergLeer(){ER=null;$('spiel').hidden=true;tsZu();freeIn($('stage'));freeIn($('sqGrid'));$('sqGrid').innerHTML='';$('sqBox').hidden=true;sqGeht=false;$('stage').innerHTML='<div class="empty">Noch kein Video.</div>';$('vbox').innerHTML='';$('post').hidden=true;$('log').textContent='';$('barI').style.width='0';
 last=null;cur=null;curInfo=null;try{lookPrevClose()}catch(e){}}
function resetAll(){if(finding)findCancel();if(cur&&$('go').disabled)return;ev('click',{label:'Neues Video'});
 try{if(STEP==='text'&&typeof memSave==='function')memSave(true)}catch(e){}
 pools={};more={};pg={};pos={};allMode={};loading={};IDEAS={};$('terms').value='';$('typeIdeas').innerHTML='';drawRows();ownPool();$('ownMsg').textContent=ownHint();
 stand();sel.clear();upd();closeModal();ergLeer();
 if(typeof song!=='undefined'&&song)$('sClear').onclick();fvReset();if(RECS.length)recNeu();CAPS=[];WORDS=[];capsFor='';$('lyrics').value='';try{capsUI()}catch(e){}
 goStep('format');weiterUI()}
$('newVid').onclick=resetAll;
function closeModal(){$('modal').hidden=true;freeIn($('mBody'));$('mBody').innerHTML='';modalClip=null}
$('mClose').onclick=closeModal;$('modal').onclick=e=>{if(e.target.id==='modal')closeModal()};
$('mSel').onclick=()=>{if(modalClip)toggle(modalClip)};document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal()});
async function buildSel(nv){if(mitText()&&song){if(regKey()!==capsFor)await memLoad();$('build').disabled=true;await timingReady();$('build').disabled=false}memSave(true);const o=opts();if(mitText()&&!o.captions&&!confirm('Noch kein Text da. Trotzdem ohne Text bauen?'))return;o.selected=[...sel.values()];$('build').disabled=true;$('go').disabled=true;$('log').textContent='';$('barI').style.width='0';busyUI();
 const r=await api('/api/generate',o);if(r.error)return jobNein(r.error);lastMode='sel';lastNv=nv;jobGo(r.id)}
$('find').onclick=find;$('terms').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();findNow()}});$('build').onclick=()=>buildSel(1);
