/* ---- v2.29 Mini-Musikvideo: Aufnahme = nur das Bild. Song + Stelle + Text wie im Reel, der Server legt den Song drunter */
// v2.55 – mehrere Clips (Nachricht 25.12.: „mehrere Clips reinladen und daraus so ein Hin- und Herschneiden … ein kleiner, effektiver Editor“).
// RECS = alle Clips, der erste ist der Haupt-Clip (Bildrate, Name, Ton bei „Ton aus dem Video“). RECF = der Clip, um den es gerade geht (unterm
// Spielkopf bzw. geöffnet); RECC/recDur/recStrip meinen immer ihn. Jedes Stück der Timeline trägt seinen Clip als q (fehlt = Haupt-Clip).
let RECLIB=[],RECS=[],RECF=null,recNr=0,recOffen=false;const RECALL=new Map();
Object.defineProperties(window,{RECC:{get:()=>RECF?RECF.crop:null,set:v=>{if(RECF)RECF.crop=v}},recDur:{get:()=>RECF?RECF.dur:0},recStrip:{get:()=>RECF?RECF.strip:null}});
const srcVon=q=>q&&(RECS.find(s=>s.id===q)||RECALL.get(q))||RECS[0]||null,srcOf=x=>srcVon(x&&x.q),srcNum=S=>RECS.indexOf(S)+1;
const SRC_FARBE=['#4fd6ff','#ff7ab8','#7ee787','#ffa94d','#b197fc','#f1f3f5'],srcFarbe=S=>SRC_FARBE[Math.max(0,RECS.indexOf(S))%6];
// Ein Clip: das ganze Video mit Rahmen, wie bisher. Ab zwei Clips zeigt der Schnitt nur das fertige Bild (sonst spränge die Ansicht bei jedem Wechsel)
const recNurBild=()=>RECS.length>1&&!recOffen;
async function recLib(){try{RECLIB=await api('/api/songs?mini=1')}catch(e){RECLIB=[]}const s=$('recLib');s.length=1;RECLIB.forEach((x,i)=>{const o=document.createElement('option');o.value=i;o.textContent=x.name;s.appendChild(o)})}
// v2.28: große Dateien (ProRes 4K = mehrere GB) – Fortschritt zeigen, danach wird umgewandelt (dauert je nach Länge ½–2 min)
function upXhr(url,f,hdr,onp){return new Promise((res,rej)=>{const x=new XMLHttpRequest();x.open('POST',url);x.setRequestHeader('X-RG-Token',TOKEN);
 Object.entries(hdr).forEach(([k,v])=>x.setRequestHeader(k,v));x.upload.onprogress=e=>{if(e.lengthComputable)onp(e.loaded/e.total)};x.upload.onload=()=>onp(1);
 x.onload=()=>{try{res(JSON.parse(x.responseText))}catch(e){rej(e)}};x.onerror=()=>rej(new Error('Netz'));x.send(f)})}
async function loadRec(f,wo,nurTon){recLaedt++;try{const neu=TAB==='mini'&&!RECS.length,j=await loadRecJ(f,wo,nurTon);if(neu&&j&&j.id)recPutzen(3000);return j}finally{recLaedt--}}
async function loadRecJ(f,wo,nurTon){const w=wo||(RECS.length?$('recLadt'):$('recWait')),mb=f.size/1e6,big=mb>400||/\.mov$/i.test(f.name);let j;
 const sz=mb>1000?(mb/1000).toFixed(1)+' GB':Math.round(mb)+' MB';if(!nurTon&&!RECS.length){$('recDrop').hidden=false;$('recStage').hidden=true}w.textContent='Lade „'+f.name+'“ ('+sz+') …';
 try{j=await upXhr('/api/song',f,{'X-Filename':encodeURIComponent(f.name),'X-Mini':'1'},p=>{w.textContent=p<1?'Lade „'+f.name+'“ ('+sz+') … '+Math.round(p*100)+' %':
   big?'Bereite vor: ProRes/4K wird in eine schnelle Arbeitskopie umgewandelt … kann 1–2 Minuten dauern':'Bereite vor …'})}
 catch(e){w.textContent='Hochladen hat nicht geklappt. Läuft das Programm noch?';return}
 if(j.error){w.textContent=j.error;return}w.textContent=w===$('recWait')?'ProRes, 4K, iPhone':'';if(!nurTon)await useRec(j,f.name);recLib();return j}
async function loadRecs(fs){for(const f of fs)await loadRec(f)}
// v3.16 – „sobald man das nächste Video anfängt, dann irgendwie wieder löscht“: Mit dem ersten frisch geladenen Clip eines neuen Projekts gehen die
// Arbeitskopien der alten in den Papierkorb. RECDA = alles, was in DIESEM Projekt schon da war (auch rausgenommen – ⌘Z holt es zurück). Aus „Frühere …“ oder
// „Letztes Video“ geöffnet zählt nicht als neu, sonst wären beim Wiederholen die übrigen Clips des Projekts weg.
const RECDA=new Set();let recLaedt=0,recPutzT=0;
function recPutzen(ms){clearTimeout(recPutzT);recPutzT=setTimeout(async()=>{if(!RECS.length)return;if(recLaedt||jobRun)return recPutzen(5000);
 const s=standHolen(),b=[...RECDA,...RECS.map(x=>x.id),song&&song.id,FV&&FV.id,s&&s.fv&&s.fv.id,...Object.values(fvAlt).map(x=>x&&x.song&&x.song.id)].filter(Boolean);
 let r;try{r=await api('/api/aufnahmen_weg',{behalten:[...new Set(b)]})}catch(e){return}if(r.warten)return recPutzen(10000);if(!r.weg||!r.weg.length)return;
 r.weg.forEach(id=>RECALL.delete(id));await recLib();try{songListe()}catch(e){}if(!$('recMsg').textContent)recMsg('Alte Import-Kopien im Papierkorb · '+(r.frei/1e9>=.1?(r.frei/1e9).toFixed(1).replace('.',',')+' GB':Math.max(1,Math.round(r.frei/1e6))+' MB'))},ms)}
// v2.47 – Schnittplatz als echte Timeline (Bericht 22.12.: „muss funktionieren wie bei Premiere: schneiden, Stelle rausnehmen, das Video läuft
// weiter, Teile nach vorne ziehen, wieder einfügen, länger/kürzer – und warum ist da ein ausgegrauter Bereich?“).
// Das GANZE Video liegt auf V1 (RECE = Stücke {a,b,fx} in Video-Zeit, immer lückenlos: Löschen → der Rest rückt nach und läuft weiter).
// V2 (RECV = {t,a,b,fx}, frei platziert) liegt über V1. RECX = Ablage: was du rausschneidest, bleibt greifbar. Fester Maßstab (Pixel je
// Sekunde) – vorher skalierte beim Ziehen alles mit, so wurde aus einem Griff am Rand plötzlich ein 2-Sekunden-Video.
let recAt=null,recSyncAt=null,recKey='',recProbe=null,recSeekT=0,recEdited=false;
let RECE=[],RECV=[],RECX=[],recSel=null,recT=0,recOutL=null,recTool='v',recClip=null,recPps=0,recX0=0,recPhClick=false;
function recClear(){recAt=null;recSyncAt=null;recKey='';RECE=[];RECV=[];RECX=[];recSel=null;recT=0;recOutL=null;recPps=0;recX0=0;recEdited=false}
const recUrl=id=>'/song/'+encodeURIComponent(id);
// Clip dazu. Der erste legt die Timeline an, jeder weitere wartet in der Leiste – was davon in den Schnitt kommt, suchst du selbst aus
async function useRec(j,name){const g=j.neu&&RECALL.get(j.id);if(g){g.mm=null;if(RECS.includes(g)){await recMasse(g).catch(()=>{});recLayout();mmLade(g)}else g.dur=0}      // v3.14: die Arbeitskopie ist jetzt volles 4K
 let S=RECS.find(x=>x.id===j.id);if(S)return S;const erst=!RECS.length;
 S=RECALL.get(j.id)||{id:j.id,nr:++recNr,name:name||j.name||'Clip',prep:j.prep||'',crop:j.crop||null,dur:0,vw:0,vh:0,strip:null,ton:[],runs:null,runsFor:'',t:0,pps:0,x0:0};RECALL.set(S.id,S);RECS.push(S);RECDA.add(S.id);
 if(erst){recClear();recOffen=false;MM.aus=false;RECF=S;$('recDrop').hidden=true;$('recStage').hidden=false;const v=$('recVid');v.src=recUrl(S.id);v.dataset.q=S.id;$('recVid2').src=v.src;$('recVid2').dataset.q=S.id;$('recVid2').style.opacity=0}
 recKlips();ev('mini_rec',{name:S.name,n:RECS.length});
 try{if(!S.dur)await recMasse(S)}catch(e){recWeg(S,true);recMsg('„'+S.name+'“ lässt sich nicht lesen');return null}
 if(!RECS.includes(S))return null;
 api('/api/recstrip?id='+encodeURIComponent(S.id)).then(r=>{if(!r||!r.img)return;S.ton=r.ton||[];const im=new Image();im.onload=()=>{S.strip={im,n:r.n,cols:r.cols,dur:r.dur,w:im.naturalWidth/r.cols,h:im.naturalHeight/Math.ceil(r.n/r.cols)};recKlips();recDraw()};im.src=r.img}).catch(()=>{});
 recMerken();renderStepper();prevBox();mmLade(S);if(erst)recSetup();else{cropAlle();recLayout();recDraw();if(song)recFindSync(S)}
 recKlips();return S}
function recMasse(S){return new Promise((ok,nein)=>{const v=document.createElement('video');v.muted=true;v.preload='metadata';v.onloadedmetadata=()=>{S.dur=v.duration;S.vw=v.videoWidth;S.vh=v.videoHeight;v.onerror=null;v.removeAttribute('src');v.load();S.dur>0&&S.vw?ok():nein(Error('leer'))};v.onerror=()=>nein(Error('nicht lesbar'));v.src=recUrl(S.id)})}
// Um welchen Clip geht es gerade? (Zuschnitt, Neigung, Vorschau)
function recAktiv(S){if(!S||S===RECF)return;RECF=S;recInfo();cropDraw();if(!mmAn())recVidQ($('recVid'),S)}
function recVidQ(v,S){if(v.dataset.q===S.id)return false;v.dataset.q=S.id;v.src=recUrl(S.id);return true}
function recInfo(){const S=RECF;$('recInfo').textContent=!S?'':recOffen||RECS.length<2?S.name+(S.dur?' · '+S.dur.toFixed(1).replace('.',',')+' s':'')+(S.prep?' · umgewandelt':''):''}
function recWeg(S,still){if(!still&&ownSound()&&S.id===song.id){recMsg('Aus diesem Clip kommt der Ton – er bleibt');return}recStop();if(recOffen&&RECF===S)recZu();const i=RECS.indexOf(S);if(i<0)return;
 if(RECS.length===1){recNeu();return}const haupt=!i,weg=x=>(x.q||RECS[0].id)===S.id;const E=RECE.filter(x=>!weg(x)),V=RECV.filter(x=>!weg(x)),X=RECX.filter(x=>!weg(x));RECS.splice(i,1);RECE=E;RECV=V;RECX=X;recSel=null;
 if(RECF===S)RECF=RECS[0];if(haupt)recKey='';mmStart();cropAlle();if(!RECE.length){recEdited=false;recDefault()}recLayout();if(haupt)recSetup();if(!still)recChanged('Clip entfernt',S.name);recKlips();recMerken();recShowTl(recT)}
// alles raus, von vorn
function recNeu(){recStop();RECS=[];RECDA.clear();clearTimeout(recPutzT);RECF=null;recOffen=false;recClear();MM.an=false;MM.plan=null;MM.sig='';MM.mk=null;MM.tx=null;$('recBox').classList.remove('mot');$('recDrop').hidden=false;$('recStage').hidden=true;$('recWait').textContent='ProRes, 4K, iPhone';recKlips();recInfo();recMerken();recLastUI();renderStepper();prevBox()}
// Merken: Clips, Stellen und der Schnitt – „Letztes Video“ holt alles zurück
let recMT=0;function recMerken(){clearTimeout(recMT);recMT=setTimeout(()=>{if(!RECS.length)return;try{const D=UDOM.rec;localStorage.setItem('recLast',JSON.stringify({id:RECS[0].id,name:RECS[0].name,clips:RECS.map(s=>({id:s.id,name:s.name,prep:s.prep,crop:s.crop})),X:RECX.filter(x=>x.p),key:D.key(),snap:recEdited?D.snap():null}))}catch(e){}},400)}
let recWieder=null;async function recHol(r){const L=(r.clips&&r.clips.length?r.clips:[r]).filter(c=>RECLIB.some(x=>x.id===c.id));if(!L.length)return;recWieder=L.length===(r.clips||[r]).length?r:null;for(const c of L)await useRec(c,c.name);
 const X=(r.X||[]).filter(x=>srcVon(x.q)&&RECS.some(s=>s.id===x.q));if(X.length&&!RECX.some(x=>x.p)){RECX=RECX.concat(X);recDraw()}recWiederAuf()}
function recWiederAuf(){const r=recWieder;if(!r||!r.snap||recEdited||!RECE.length||UDOM.rec.key()!==r.key||RECS.length<(r.clips||[r]).length)return;recWieder=null;try{UDOM.rec.load(r.snap);uBase('rec');recMsg('Dein letzter Schnitt ist wieder da')}catch(e){console.warn(e)}}
const recL=()=>song?Math.max(0.5,song.end-song.start):8;
