/* ---------- v2.56: weitermachen, nächste Stelle, Erkennung vorab, Gesangsspur ---------- */
// Stand merken: was gerade auf dem Tisch liegt. Startseite → ein Klick holt alles zurück (auch nach „Neues Video“ oder einem Neustart)
let stBusy=false,stSig='';
function stand(){if(stBusy||STEP==='format'||!song&&!sel.size&&!last&&!FV)return;
 const s={tab:TAB,vfmt:VFMT,mt:mitText()?1:0,fv:TAB==='fertig'&&FV?{id:FV.id,name:FV.name}:null,step:STEP,song:song&&TAB!=='fertig'?{id:song.id,name:song.name,a:+song.start.toFixed(3),b:+song.end.toFixed(3),own:OWNSND?1:0}:null,sel:TAB==='mini'?[]:[...sel.values()].slice(0,40),terms:$('terms').value,last:last&&!jobRun?last:null,vf:last&&vidFor[last]||''};
 const j=JSON.stringify(s);if(j===stSig)return;stSig=j;try{localStorage.setItem('stand',j)}catch(e){}}
setInterval(stand,3000);window.addEventListener('pagehide',stand);
function standHolen(){try{return JSON.parse(localStorage.getItem('stand')||'null')}catch(e){return null}}
function weiterUI(){const b=$('weiter'),s=standHolen(),frei=!song&&!sel.size&&!last&&!FV;const war=b.hidden;b.hidden=!(s&&frei);if(b.hidden!==war)wand();if(b.hidden)return;
 const st=(({mini:MINI_STEPS,studio:TECH_STEPS,fertig:FERTIG_STEPS})[s.tab]||STEPS).find(x=>x[0]===s.step),n=s.song?s.song.name.replace(/\.[a-z0-9]+$/i,'').slice(0,34)+' · '+fmt(s.song.a)+'–'+fmt(s.song.b):s.fv?s.fv.name.replace(/\.[a-z0-9]+$/i,'').slice(0,34):s.sel.length?s.sel.length+(s.sel.length===1?' Clip':' Clips'):{squash:'Gestaucht',text:'Video',fertig:'Fertiges Video',mini:'Schnittstudio',studio:'Tech'}[s.tab];
 b.lastElementChild.textContent=n+(st?' · '+st[1]:'')}
$('weiter').onclick=async()=>{const s=standHolen();if(!s||stBusy)return;stBusy=true;const b=$('weiter');b.disabled=true;ev('weiter',{tab:s.tab,step:s.step});
 try{if(s.tab==='squash'){s.tab='text';s.vfmt='squash';s.mt=0}if(s.vfmt&&VFMTS.some(x=>x[0]===s.vfmt))VFMT=s.vfmt;setTab(s.tab);if(s.mt!=null&&mtArt()in MT){MT[mtArt()]=s.mt;mtUI()}if(s.fv)await fvNimm(s.fv,s.fv.name);$('terms').value=s.terms||'';
  let ok=true;if(s.song){if(s.song.own)await recAsSong({id:s.song.id,name:s.song.name},s.song.name);else{if(!LIB.length)await songLib();const x=LIB.find(x=>x.id===s.song.id);if(x)await useSong(x,x.name)}
   ok=!!song&&song.id===s.song.id;if(ok){song.fest=1;setRegion(s.song.a,s.song.b,true);uBase('song')}}
  (s.sel||[]).forEach(c=>{if(!String(c.id).startsWith('own_')||OWN.some(o=>o.id===c.id))sel.set(c.id,c)});if(sel.size)upd();
  if(s.tab==='mini'){let r=null;try{r=JSON.parse(localStorage.getItem('recLast')||'null')}catch(e){}if(r&&r.id&&!RECS.length){if(!RECLIB.length)await recLib();await recHol(r)}}
  let step=s.step,da=false;if(s.last){const L=await api('/api/videos');const x=L.find(x=>x.f===s.last);if(x){da=true;if(s.vf)vidFor[s.last]=s.vf;if(x.sent)sentF.add(s.last);if(step==='result')show(s.last);else last=s.last;}}
  if(step==='result'&&!da)step=s.tab==='mini'?'rec':s.tab==='studio'?'studio':s.tab==='fertig'?'fv':'clips';if(!ok&&step!=='result')step='song';if(STEP!=='result')goStep(step)}
 catch(e){uToast('Ging nicht ganz: '+(e.message||e))}finally{stBusy=false;b.disabled=false;weiterUI()}};
setTimeout(weiterUI,300);
// Gleicher Song, nächste Stelle: gleiche Länge, direkt dahinter; Clips und Video weg, Format/Stil bleiben
$('nextPart').onclick=async()=>{if(!song||$('go').disabled)return;const L=song.end-song.start,D=song.an.dur;try{memSave(true)}catch(e){}ev('click',{label:'Nächste Stelle'});ergLeer();
 sel.clear();upd();let a=song.end;if(a+L*0.6>D)a=0;song.fest=0;setRegion(a,Math.min(D,a+L));uBase('song');goStep('song')};
/* ---- Erkennung vorab: steht der Ausschnitt 4 s still und hat noch keinen Text, hört er schon zu (nur wenn das Modell auf dem Mac liegt) */
let FR=null,frKey='',frAt=0,frNo=new Set();
async function frLos(){if(!song||!['song','text'].includes(STEP)||!mitText()&&(TAB==='text'||TAB==='fertig')||jobRun||$('txGo').disabled)return;const k=regKey();
 if(k!==frKey){frKey=k;frAt=Date.now();if(FR&&FR.key!==k){api('/api/cancel',{id:FR.id}).catch(()=>{});FR=null}return}
 if(FR||frNo.has(k)||Date.now()-frAt<4000||srcNode&&STEP==='song'&&Date.now()-frAt<9000)return;
 if($('songWait').textContent.startsWith('Song wird')||!song.an.ai&&Date.now()-frAt<15000)return;           // erst der Takt, der rastet den Ausschnitt noch ein
 frNo.add(k);let m;try{m=await api('/api/lyrics?id='+encodeURIComponent(song.id)+'&start='+song.start+'&end='+song.end)}catch(e){return}
 if(regKey()!==k||m.frac>0||capsFor===k&&CAPS.length||FR)return;
 const r=await api('/api/transcribe',{song:{id:song.id,start:song.start,end:song.end},lang:$('lang').value,quality:$('quality').value,lyrics:$('lyrics').value||m.pasted||'',frueh:1});if(r.error)return;
 FR={key:k,id:r.id};frWarten(FR)}
async function frWarten(F){while(FR===F){let st;try{st=await api('/api/status?id='+F.id)}catch(e){break}if(FR!==F)return;
  if(st.state==='running'){if(STEP==='text'&&capsFor===F.key&&!CAPS.length)$('txMsg').textContent=(st.log||[]).slice(-1)[0]||'…';await new Promise(z=>setTimeout(z,900));continue}
  if(st.state!=='done'){if(STEP==='text'&&!CAPS.length&&st.error!=='kein Modell')$('txMsg').textContent='';break}
  for(let i=0;i<30&&capsFor!==F.key&&regKey()===F.key;i++){if(STEP==='text')await new Promise(z=>setTimeout(z,300));else{await memLoad();await new Promise(z=>setTimeout(z,50))}}
  if(FR!==F)return;if(regKey()===F.key&&capsFor===F.key&&!CAPS.length)txRein(st.result,F.key,false);break}if(FR===F)FR=null}
setInterval(()=>{frLos().catch(()=>{})},1000);
/* ---- Gesangsspur: nur deine Stimme, für Erkennung und Timing */
function stimmeUI(){const s=song&&song.stimme;$('stB').hidden=!!s;$('stN').hidden=!s;if(s)$('stN').firstElementChild.textContent='Gesangsspur: '+s.name}
$('fStimme').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f||!song)return;const id=song.id,m=$('stMsg');m.textContent='Suche die Stelle im Song …';let r;
 try{r=await (await fetch('/api/stimme',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name),'X-Song':encodeURIComponent(id)},body:f})).json()}catch(x){r={error:'Hochladen ging nicht.'}}
 if(!song||song.id!==id)return;if(r.error){m.textContent=r.error;ev('stimme_fehler',{e:r.error});return}m.textContent='✓ Passt. Erkennung und Timing hören jetzt nur auf deine Stimme.';song.stimme=r;frNo.clear();rtNo='';stimmeUI();ev('stimme',{off:r.off,passt:r.passt})};
$('stX').onclick=async()=>{if(!song)return;await api('/api/stimme_weg',{id:song.id});song.stimme=null;$('stMsg').textContent='';stimmeUI()};
/* ---- Text-Schritt: gibt es zu dieser Stelle schon ein Video, läuft es (ohne den alten Text) hinter der Vorschau mit */
function capVid(on){let v=$('capPrevV');if(!on){if(v){v.pause();v.removeAttribute('src');v.load();v.remove()}return}
 if(!v){v=document.createElement('video');v.id='capPrevV';v.muted=true;v.playsInline=true;v.preload='auto';$('capPrev').prepend(v)}
 const u='/v/'+encodeURIComponent(last)+'?ohne=1&s='+((ER&&ER.f===last&&ER.stand)||0);if(v.dataset.u!==u){v.dataset.u=u;v.src=u}}
function capVidZeit(t,lauf){const v=$('capPrevV');if(!v||!v.duration)return;t=Math.max(0,Math.min(v.duration-0.05,t));
 if(!lauf){if(!v.paused)v.pause();if(Math.abs(v.currentTime-t)>0.04)v.currentTime=t;return}
 // kleine Abweichung (Anlaufen, Last): etwas schneller/langsamer laufen lassen statt springen – sonst hinkt es nach jedem Sprung wieder
 const d=t-v.currentTime;if(v.paused&&!v.dataset.w){v.currentTime=t+.1;v.dataset.w=1;v.play().catch(()=>{}).finally(()=>{delete v.dataset.w})}
 else if(!v.seeking&&Math.abs(d)>.8)v.currentTime=t+.1;const r=RATE*(Math.abs(d)<.03||Math.abs(d)>.8?1:1+Math.max(-.4,Math.min(.4,d*1.5)));if(Math.abs(v.playbackRate-r)>.02)v.playbackRate=r}
