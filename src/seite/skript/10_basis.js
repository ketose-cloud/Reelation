const TOKEN='__TOKEN__';{const f0=window.fetch.bind(window);window.fetch=(u,o)=>{o=Object.assign({},o||{});o.headers=Object.assign({},o.headers||{},{'X-RG-Token':TOKEN});return f0(u,o)}}
const $=id=>document.getElementById(id);
let cur=null,last=null;
const fields=['terms','length','bpm','lofi','cut','lookEins','lookMulti'],checks=['slowmo','match','pixabay','pexels','archive','wikimedia'];
function opts(){const o={};fields.forEach(f=>o[f]=$(f).value);checks.forEach(c=>o[c]=$(c).checked);if(song&&song.id)o.song={id:song.id,start:song.start,end:song.end,name:song.name};o.bpm_auto=!!$('bpm').dataset.auto;
 o.mode='auto';o.look=sel.size===1?o.lookEins:o.lookMulti;o.tab=TAB;o.format=TAB==='fertig'?'reel':VFMT;o.pad916=false;if(!FXV)o.fxaus=1;if(mitText()){const c=capsOut();if(c.length){o.captions=c;o.capstyle=capStyle()}}return o}
async function api(p,b){const r=await fetch(p,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:{});const j=await r.json();
 // v2.18 – Bericht 21:31: nach Senden Look gewechselt → „kann es nicht mehr senden“. Neu gerendert = neue Fassung = darf wieder raus.
 if(b&&b.file&&(p==='/api/relook'||p==='/api/refinish')&&j&&!j.error&&sentF)sentF.delete(b.file);return j}
async function init(){const c=await api('/api/config');$('kPix').value=c.pixabay||'';$('kPex').value=c.pexels||'';if(!c.pixabay)openSheet('settings');
 const l=c.last||{};fields.forEach(f=>{if(l[f]!==undefined)$(f).value=l[f]});checks.forEach(k=>{if(l[k]!==undefined)$(k).checked=l[k]});recent();setLofi($('lofi').value||'leicht');setTab(TAB)}
$('saveKeys').onclick=async()=>{await api('/api/config',{pixabay:$('kPix').value.trim(),pexels:$('kPex').value.trim()});$('keyMsg').textContent='Gespeichert.';if($('kPix').value.trim())closeSheet()};
const SQ=[['Smash',408],['Kino',698],['Breit',768],['Schlitz',256]];let sqH=0,sqW=1920,sqGeht=false,sqDa=null;   // sqGeht: das Video ist 16:9 · sqDa: welche Datei fertig eingestellt ist (Senden wartet darauf)

function sqApply(h,w){sqH=h;sqW=w||1920;vbLayout();
 $('sqH').value=h||1080;$('sqHv').textContent=h||1080;$('sqW').value=sqW;$('sqWv').textContent=sqW;document.querySelectorAll('.sq').forEach(d=>d.classList.toggle('on',+d.dataset.h===h&&sqW===1920));sqUI();if(window.exportUI&&last)exportUI()}
// v3.1 – Stauchen ist ein Schalter neben „Senden“, bei jedem 16:9-Video. An ist er von selbst nur, wenn du mit der Kachel „Gestaucht“ gestartet bist
const sqStark=()=>{const p=sqPref();return p.h&&p.h<1080||p.w<1920?p:{h:408,w:1920}};
function sqUI(){const an=sqGeht&&(sqH||sqW<1920);$('navSq').hidden=!sqGeht||STEP!=='result'||$('post').hidden;$('sqBox').hidden=!an;document.querySelectorAll('#sqAn button').forEach(b=>b.classList.toggle('on',(b.dataset.v==='1')===!!an))}
document.querySelectorAll('#sqAn button').forEach(b=>b.onclick=()=>{if(!sqGeht)return;const p=b.dataset.v==='1'?sqStark():{h:0,w:1920};sentF.delete(last);sqApply(p.h,p.w);ev('click',{label:'Stauchen',v:b.dataset.v})});
function sqSetup(f,v,info){sqGeht=false;sqDa=null;$('sqBox').hidden=true;Promise.all([info,new Promise(q=>v.readyState>=1?q():['loadedmetadata','error'].forEach(k=>v.addEventListener(k,q,{once:true})))]).then(([i])=>{if(last!==f)return;sqDa=f;const r=v.videoWidth/v.videoHeight;sqGeht=Math.abs(r-16/9)<0.05&&!/_tech_/.test(f);if(!sqGeht){sqUI();return exportUI()}
 const g=$('sqGrid');freeIn(g);g.innerHTML='';SQ.forEach(([n,h])=>{const d=document.createElement('div');d.className='sq';d.dataset.h=h;
  const m=document.createElement('video');m.src=v.src;m.muted=true;m.loop=true;m.playsInline=true;m.autoplay=true;m.style.aspectRatio='1920/'+h;d.appendChild(m);
  const s=document.createElement('span');s.textContent=n+' '+h;d.appendChild(s);d.onclick=()=>sqApply(h,1920);g.appendChild(d);m.play().catch(()=>{})});
 // v2.19 – Bericht 10.12.: gestaucht gewählt, dann Look gewechselt → Stauchen war still wieder aus, ungestaucht gesendet.
 // Gleiches Video (neu gerendert) behält die Wahl; ein neues startet mit dem, was du zuletzt gesendet hast (anfangs Smash 408).
 if(f===sqFile)sqApply(sqH,sqW);else{const p=i&&i.fmt==='squash'?sqStark():{h:0,w:1920};sqApply(p.h,p.w)}sqFile=f;exportUI()})}
let sqFile='';function sqPref(){try{const p=JSON.parse(localStorage.sqPref||'null');if(p&&p.w)return p}catch(e){}return{h:408,w:1920}}
// v2.17 – Bericht 20:38: „nicht immer beim ersten Mal Senden abgeschickt“. Laut Log WAR es beim ersten Klick gesendet
// (20:36:42), der Knopf sprang aber nach 3,5 s zurück – also nochmal geklickt, zweite Kopie. Jetzt: gesperrt während es läuft,
// danach bleibt „✓ Gesendet“ stehen, und „Neues Video“ wird zum Hauptknopf.
var sentF=new Set();const EXPORT_TXT='An Clip Transfer senden';let askT=0;
function exportUI(){const b=$('exportBtn'),done=sentF.has(last);b.disabled=sqDa!==last||!!(ER&&ER.baut);delete b.dataset.ask;b.classList.toggle('done',done);b.textContent=done?'✓ Gesendet · nochmal senden?':EXPORT_TXT;$('newVid').classList.toggle('pri',done)}
let lastSq='';$('exportBtn').onclick=async()=>{if(!last)return;const btn=$('exportBtn');if(btn.disabled)return;
 if(sentF.has(last)&&!btn.dataset.ask){btn.dataset.ask='1';btn.textContent='Wirklich nochmal senden? Nochmal tippen';clearTimeout(askT);askT=setTimeout(exportUI,4000);return}
 clearTimeout(askT);btn.disabled=true;if(ER&&(ER.tausch.size||ER.pk&&pkNeu(ER)||ER.schmutz||ER.brennt)){btn.textContent='Macht es fertig …';const e=await erFertig();btn.disabled=true;if(e){btn.textContent='⚠ '+e;btn.disabled=false;return}for(let i=0;i<100&&sqDa!==last;i++)await new Promise(q=>setTimeout(q,100));btn.disabled=true}
 let f=last;const src=last;
 try{if(sqGeht&&(sqH||sqW<1920)){btn.textContent='Staucht …';const q=await api('/api/squash',{file:last,h:sqH||1080,w:sqW});if(q.error){btn.textContent='⚠ '+q.error;btn.disabled=false;return}f=q.file}
  btn.textContent='Sendet …';const j=await api('/api/export',{file:f});
  if(j.error){btn.textContent='⚠ '+j.error+' – nochmal tippen';btn.disabled=false;return}
  if(sqGeht&&(sqH||sqW<1920))localStorage.sqPref=JSON.stringify({h:sqH,w:sqW});
  ev('sent',{file:j.file||f});lastSq='';sentF.add(src);logoFertig();recent();if(last===src)exportUI()}
 catch(e){btn.textContent='⚠ Senden hat nicht geklappt – nochmal tippen';btn.disabled=false}};
$('sqH').oninput=e=>{sqApply(+e.target.value,sqW);sentF.delete(last);exportUI()};$('sqW').oninput=e=>{sqApply(sqH||1080,+e.target.value);sentF.delete(last);exportUI()};
function show(f,t0){lastSq='';$('sqBox').hidden=true;const v=erZeig(f,t0),info=infoHol(f);last=f;sqSetup(f,v,info);v.play().catch(()=>{v.muted=true;v.play().catch(()=>{})});closeSheet();goStep('result');$('post').hidden=false;$('finMsg').textContent='';
 $('recap').hidden=true;$('post').classList.toggle('tech',/_tech_/.test(f));$('nextPart').hidden=!song||TAB==='fertig';exportUI();loadLooks(f,info);$('rMsg').textContent='';curRating=null;$('up').classList.remove('on');$('down').classList.remove('on')}
async function recent(){const r=await api('/api/videos');$('recent').innerHTML='';r.forEach(x=>{const f=x.f||x,b=document.createElement('button');
 // v2.19: gesendete stehen mit ☁️ drin (liegen in der Cloud) – ansehen, neu rendern und danach nochmal senden geht
 b.textContent=(x.sent?'☁️ ':'')+f;b.title=x.sent?f+' – schon gesendet':f;if(x.sent)b.classList.add('sent');b.onclick=()=>{if(x.sent)sentF.add(f);show(f)};$('recent').appendChild(b)})}
// v2.42 – „mittendrin abgebrochen … trotzdem kam das alte Video“: Zurück (oder ✕) während es baut = wirklich abbrechen
let jobRun=false,jobFrom='';
function jobCancel(){if(jobRun&&MM.ex){MM.ex=null;jobRun=false;lbJobEnde();ev('cancel',{motor:1});return}if(!jobRun)return;const id=cur;jobRun=false;lbJobEnde();cur=null;if(id)api('/api/cancel',{id}).catch(()=>{});ev('cancel',{id});$('go').disabled=false;$('build').disabled=!sel.size}
function jobGo(id,alt){lastFor=alt?vidFor[last]||'':song?regKey():'';if(!jobRun){api('/api/cancel',{id}).catch(()=>{});return}cur=id;poll()}   // schon abgebrochen, bevor die Antwort kam
function busyUI(msg){jobFrom=STEP;jobRun=true;goStep('result');ER=null;$('spiel').hidden=true;$('erMsg').textContent='';$('post').hidden=true;$('stage').innerHTML='<div class="empty"><span></span><button type="button" class="chip jobX">✕ Abbrechen</button></div>';$('stage').querySelector('span').textContent=msg||'Wird gebaut …';
 $('stage').querySelector('.jobX').onclick=()=>{if(jobFrom==='result'){jobCancel();if(last)show(last);return}goStep(jobFrom||steps()[steps().length-2][0])};$('vbox').innerHTML=''}
// v2.66: der Auftrag kam gar nicht zustande – sagen warum, statt für immer „Wird gebaut …“ zu zeigen
function jobNein(t){jobRun=false;cur=null;lbJobEnde();$('go').disabled=false;$('build').disabled=!sel.size;$('log').innerHTML='<span class="err"></span>';$('log').firstChild.textContent=t;const e=$('stage').querySelector('.empty');if(STEP==='result'&&e)e.textContent=t}
async function go(){$('go').disabled=true;$('log').textContent='';$('barI').style.width='0';busyUI();
 const r=await api('/api/generate',opts());if(r.error)return jobNein(r.error);jobGo(r.id)}
async function poll(){if(!cur)return;const id=cur,s=await api('/api/status?id='+id);if(id!==cur)return;$('barI').style.width=s.progress+'%';$('log').textContent=s.log.join('\n');$('log').scrollTop=1e9;
 if(s.state==='running'){setTimeout(poll,600);return}jobRun=false;$('go').disabled=false;$('build').disabled=!sel.size;if(s.state==='cancelled'){lbJobEnde();return}
 if(s.state==='error'){lbJobEnde();$('stage').innerHTML='<div class="empty">Hat nicht geklappt.</div>';const e=document.createElement('div');e.className='err';e.textContent=s.error;$('log').appendChild(e);if(/Schlüssel/.test(s.error))openSheet('settings');return}
 $('vbox').innerHTML='';if(TAB==='text'||TAB==='fertig')(s.files&&s.files.length?s.files.map(x=>x.file):[s.file]).forEach(f=>vidFor[f]=lastFor);show(s.file);lbJobEnde(true);if(s.files&&s.files.length>1)variantBar(s.files,s.files[0].a!=null?s.files.length+' Clips aus deiner Aufnahme. ▶ ansehen, jeden einzeln senden. ⭐ = Favorit (daraus lernt er).':null);recent()}
function variantBar(files,hint){const box=document.createElement('div');box.className='vbar';const h=document.createElement('p');h.className='hint';
 h.textContent=hint||'A = dein Modus · B = anderer Look · C = anderer Schnitt/Effekte. ▶ ansehen, ⭐ = Favorit (daraus lernt er).';box.appendChild(h);
 files.forEach(f=>{const r=document.createElement('div');r.className='btns';const pl=document.createElement('button');pl.textContent='▶ '+f.name+': '+f.label;
  pl.onclick=()=>{show(f.file);box.querySelectorAll('.vplay').forEach(x=>x.classList.remove('on'));pl.classList.add('on')};pl.className='vplay';
  const st=document.createElement('button');st.textContent='⭐ Favorit';st.onclick=()=>{ev('variant_pick',{picked:f,shown:files});box.querySelectorAll('.vstar').forEach(x=>{x.classList.remove('on');x.textContent='⭐ Favorit'});st.classList.add('on');st.textContent='⭐ Gemerkt'};st.className='vstar';
  r.append(pl,st);box.appendChild(r)});box.querySelector('.vplay').classList.add('on');$('vbox').appendChild(box)}

let pools={},more={},pg={},pos={},allMode={},loading={},shownOnce=new Set(),rejOnce=new Set(),sel=new Map(),lastMode='auto';
const ev=(type,extra)=>api('/api/event',Object.assign({type},extra||{})).catch(()=>{});
let tiT=0,tiQ='';$('terms').addEventListener('input',()=>{clearTimeout(tiT);tiT=setTimeout(async()=>{const parts=$('terms').value.split(/[,\n;]+/);const q=(parts[parts.length-1]||'').trim();if(q===tiQ)return;tiQ=q;const box=$('typeIdeas');box.innerHTML='';if(q.length<3)return;
 let arr=[];try{arr=await api('/api/related?q='+encodeURIComponent(q))}catch(e){}if(tiQ!==q)return;arr.forEach(t=>{const b=document.createElement('button');b.type='button';b.className='chip';b.textContent='+ '+t;b.onclick=()=>{addTerm(t);b.remove()};box.appendChild(b)})},500)});
function addTerm(t){const cur=$('terms').value.split(/[,\n;]+/).map(x=>x.trim()).filter(Boolean);if(!cur.includes(t))cur.push(t);$('terms').value=cur.join(', ');ev('idea',{term:t})}
function chip(t,box){const b=document.createElement('button');b.type='button';b.className='chip';b.textContent='+ '+t;b.title='Als weitere Suche hinzufügen';b.onclick=()=>{addTerm(t);find()};box.appendChild(b)}
const slim=c=>({id:c.id,src:c.src,dur:c.dur,term:c.term,page:c.page,var:c.var});
const sid=t=>'strip_'+t.replace(/\W/g,'_');
// Clip-Auswahl (v1.8): jede Reihe blättert durch ALLE Treffer (◀ ▶, am Ende wieder von vorn),
// lädt am Ende automatisch die nächste Seite nach und kann alles als Raster zeigen (▦ Alle).
const perPage=()=>{const w=($('rows')&&$('rows').clientWidth)||900;return Math.max(3,Math.min(6,Math.floor((w+10)/200)))};
let PER=4;
// v2.17 – Bericht 20:38: „wenn man sich vertippt und schon auf Abschicken drückt, kann man gar nicht neu laden“.
// Während der Suche wird der Knopf zu „✕ Abbrechen“; Enter mit geändertem Begriff startet sofort neu (die alte Suche wird ignoriert).
let findSeq=0,finding=false;
function findIdle(){finding=false;$('find').textContent='Suchen';$('find').classList.remove('stop');$('find').disabled=false}
function findCancel(){findSeq++;findIdle();ev('click',{label:'Suche abgebrochen'});const has=Object.keys(pools).length;$('pickEmpty').hidden=!!has;$('pickBody').hidden=!has;if(!has)$('pickEmpty').textContent='Abgebrochen – Begriff ändern und nochmal suchen.';$('terms').focus()}
async function find(){if(finding){findCancel();return}return findNow()}
async function findNow(){const o=opts();if(!o.terms.trim()){$('terms').focus();return}const my=++findSeq;finding=true;$('find').textContent='✕ Abbrechen';$('find').classList.add('stop');
 $('pickEmpty').hidden=false;$('pickBody').hidden=true;$('pickEmpty').textContent='Suche „'+o.terms.trim()+'“ …';
 let r;try{r=await api('/api/search',o)}catch(e){r={error:'Suche fehlgeschlagen – Internet da?'}}
 if(my!==findSeq)return;findIdle();
 if(r.error){$('pickEmpty').innerHTML='<span class="err"></span>';$('pickEmpty').firstChild.textContent=r.error;if(/Schlüssel/.test(r.error))openSheet('settings');return}
 // v2.15: alte Suchen bleiben stehen (neue oben, ✕ entfernt eine Reihe) – vorher war alles weg und man musste neu suchen
 const fresh=Object.keys(r.pools),old=Object.keys(pools).filter(t=>!fresh.includes(t));
 const P2={};fresh.forEach(t=>{P2[t]=r.pools[t];pg[t]=1;pos[t]=0;allMode[t]=false;loading[t]=null;more[t]=!!(r.more||{})[t];IDEAS[t]=(r.ideas||{})[t]||[]});
 (r.log||[]).forEach(l=>{const m=/Nichts zu „(.+?)“ – ich zeige stattdessen „(.+?)“/.exec(l);if(m)NOTE[m[2]]='„'+m[1]+'“ fand nichts – allgemeiner';const w=/Wenig zu „(.+?)“ \(\d+\) – dazu allgemeiner: „(.+?)“/.exec(l);if(w)NOTE[w[2]]='wenig zu „'+w[1]+'“ – allgemeiner'});
 old.forEach(t=>P2[t]=pools[t]);pools=P2;drawRows()}
let NOTE={};
let IDEAS={};
function drawRows(){freeIn($('rows'));$('rows').innerHTML='';
 $('pickEmpty').hidden=true;$('pickBody').hidden=false;PER=perPage();$('rows').style.setProperty('--per',PER);
 for(const t of Object.keys(pools).sort((a,b)=>(b===OWN_T)-(a===OWN_T))){const row=document.createElement('div');row.className='trow';row.dataset.t=t;
  const h=document.createElement('div');h.className='rowhead';const b=document.createElement('b');b.textContent=t;if(NOTE[t]){const n=document.createElement('small');n.className='hint';n.textContent=' '+NOTE[t];b.appendChild(n)}
  const ch=document.createElement('span');ch.className='chips rel';(IDEAS[t]||[]).forEach(x=>chip(x,ch));
  const nav=document.createElement('div');nav.className='rnav';
  const pv=document.createElement('button');pv.textContent='◀';pv.title='Zurück blättern';pv.onclick=()=>step(t,-1);
  const ps=document.createElement('span');ps.className='rpos';
  const nx=document.createElement('button');nx.textContent='▶';nx.title='Weitere Clips';nx.onclick=()=>step(t,1);
  const al=document.createElement('button');al.className='ghost';al.textContent='▦ Alle';al.title='Alle Treffer als Raster zeigen';al.onclick=()=>{allMode[t]=!allMode[t];ev('click',{label:'Alle '+t,on:allMode[t]});showRow(t)};
  const cl=document.createElement('button');cl.className='ghost rx';cl.textContent='✕';cl.title='Diese Suche ausblenden';cl.onclick=()=>{delete pools[t];ev('click',{label:'Suche ausblenden '+t});drawRows()};
  nav.append(pv,ps,nx,al);if(t!==OWN_T)nav.append(cl);h.append(b,ch,nav);
  const st=document.createElement('div');st.className='strip';st.id=sid(t);row.append(h,st);$('rows').appendChild(row);showRow(t)}
 if(!Object.keys(pools).length){$('pickEmpty').hidden=false;$('pickBody').hidden=true;$('pickEmpty').textContent='Such oben nach Clips.'}
 renderTray();$('rows').scrollTop=0}
function rowEl(t){return [...document.querySelectorAll('#rows .trow')].find(r=>r.dataset.t===t)}
function showRow(t){const P=pools[t]||[],row=rowEl(t);if(!row)return;const st=row.querySelector('.strip');
 const all=!!allMode[t];st.classList.toggle('all',all);row.querySelector('.ghost').classList.toggle('on',all);
 freeIn(st);st.innerHTML='';const w=t===OWN_T&&(all||!pos[t])?ownWart:[];if(!P.length&&!w.length){st.innerHTML='<p class="hint">Keine Clips.</p>'}
 (all?w:w.slice(0,PER)).forEach(n=>{const d=document.createElement('div');d.className='wart';d.textContent=n;st.appendChild(d)});
 const items=all?P:P.slice(pos[t],pos[t]+Math.max(0,PER-w.length));items.forEach(c=>st.appendChild(card(c)));
 if(all&&more[t]){const m=document.createElement('button');m.className='moreBtn';m.textContent=loading[t]?'Lade …':'＋ Mehr laden';m.onclick=async()=>{await loadMore(t);showRow(t)};st.appendChild(m)}
 const n=P.length+(more[t]?'+':'');row.querySelector('.rpos').textContent=w.length?(P.length?P.length+' da · ':'')+w.length+' in Arbeit':all?n+' Clips':P.length?(pos[t]+1)+'–'+Math.min(P.length,pos[t]+PER)+' von '+n:'0';
 row.querySelectorAll('.rnav button:not(.ghost)').forEach(b=>b.disabled=all||P.length<=PER&&!more[t]);
 const fresh=items.filter(c=>!shownOnce.has(c.id));fresh.forEach(c=>shownOnce.add(c.id));if(fresh.length)ev('shown',{term:t,clips:fresh.map(slim)});
 upd()}
async function loadMore(t){if(!more[t])return 0;if(loading[t])return loading[t];
 loading[t]=(async()=>{const o=opts();o.term=t;o.page=(pg[t]||1)+1;let r={};try{r=await api('/api/more',o)}catch(e){r={error:String(e)}}
  if(r.error){more[t]=false;return 0}pg[t]=o.page;const have=new Set(pools[t].map(c=>c.id));const add=(r.clips||[]).filter(c=>!have.has(c.id));
  pools[t]=pools[t].concat(add);more[t]=!!r.more&&add.length>0;return add.length})();
 const n=await loading[t];loading[t]=null;return n}
async function step(t,dir){const P=pools[t]||[];if(!P.length)return;
 if(dir>0){const gone=P.slice(pos[t],pos[t]+PER).filter(c=>!sel.has(c.id)&&!rejOnce.has(c.id));gone.forEach(c=>rejOnce.add(c.id));if(gone.length)ev('refresh',{term:t,rejected:gone.map(slim)});
  let np=pos[t]+PER;if(np>=pools[t].length&&more[t]){const row=rowEl(t);row.querySelector('.rpos').textContent='lade mehr …';await loadMore(t)}
  if(np>=pools[t].length){np=0;flash(t,'Alle '+pools[t].length+' durch – wieder von vorn.')}pos[t]=np;
  if(more[t]&&pos[t]+2*PER>=pools[t].length)loadMore(t).then(()=>{if(!allMode[t])rowEl(t).querySelector('.rpos').textContent=(pos[t]+1)+'–'+Math.min(pools[t].length,pos[t]+PER)+' von '+pools[t].length+(more[t]?'+':'')})}
 else{let np=pos[t]-PER;if(np<0)np=Math.max(0,Math.floor((P.length-1)/PER)*PER);pos[t]=np}
 showRow(t)}
function flash(t,msg){const row=rowEl(t);if(!row)return;const n=document.createElement('p');n.className='hint flash';n.textContent=msg;row.appendChild(n);setTimeout(()=>n.remove(),2600)}
window.addEventListener('resize',()=>{const n=perPage();if(n!==PER&&Object.keys(pools).length){PER=n;$('rows').style.setProperty('--per',PER);Object.keys(pools).forEach(t=>{pos[t]=Math.floor(pos[t]/PER)*PER;showRow(t)})}});
// Vorschauen erst laden/abspielen, wenn sie sichtbar sind (sonst laufen 50 Videos gleichzeitig)
