/* ---- v2.29 Mini-Musikvideo: Aufnahme = nur das Bild. Song + Stelle + Text wie im Reel, der Server legt den Song drunter */
let RECLIB=[],RECF=null;async function recLib(){try{RECLIB=await api('/api/songs?mini=1')}catch(e){RECLIB=[]}const s=$('recLib');s.length=1;RECLIB.forEach((x,i)=>{const o=document.createElement('option');o.value=i;o.textContent=x.name;s.appendChild(o)})}
// v2.28: große Dateien (ProRes 4K = mehrere GB) – Fortschritt zeigen, danach wird umgewandelt (dauert je nach Länge ½–2 min)
function upXhr(url,f,hdr,onp){return new Promise((res,rej)=>{const x=new XMLHttpRequest();x.open('POST',url);x.setRequestHeader('X-RG-Token',TOKEN);
 Object.entries(hdr).forEach(([k,v])=>x.setRequestHeader(k,v));x.upload.onprogress=e=>{if(e.lengthComputable)onp(e.loaded/e.total)};x.upload.onload=()=>onp(1);
 x.onload=()=>{try{res(JSON.parse(x.responseText))}catch(e){rej(e)}};x.onerror=()=>rej(new Error('Netz'));x.send(f)})}
async function loadRec(f){const w=$('recWait'),mb=f.size/1e6,big=mb>400||/\.mov$/i.test(f.name);let j;
 const sz=mb>1000?(mb/1000).toFixed(1)+' GB':Math.round(mb)+' MB';$('recDrop').hidden=false;$('recStage').hidden=true;w.textContent='Lade „'+f.name+'“ ('+sz+') …';
 try{j=await upXhr('/api/song',f,{'X-Filename':encodeURIComponent(f.name),'X-Mini':'1'},p=>{w.textContent=p<1?'Lade „'+f.name+'“ ('+sz+') … '+Math.round(p*100)+' %':
   big?'Bereite vor: ProRes/4K wird in eine schnelle Arbeitskopie umgewandelt … kann 1–2 Minuten dauern':'Bereite vor …'})}
 catch(e){w.textContent='Hochladen hat nicht geklappt. Läuft das Programm noch?';return}
 if(j.error){w.textContent=j.error;return}useRec(j,f.name);recLib();return j}
// v2.47 – Schnittplatz als echte Timeline (Bericht 22.12.: „muss funktionieren wie bei Premiere: schneiden, Stelle rausnehmen, das Video läuft
// weiter, Teile nach vorne ziehen, wieder einfügen, länger/kürzer – und warum ist da ein ausgegrauter Bereich?“).
// Das GANZE Video liegt auf V1 (RECE = Stücke {a,b,fx} in Video-Zeit, immer lückenlos: Löschen → der Rest rückt nach und läuft weiter).
// V2 (RECV = {t,a,b,fx}, frei platziert) liegt über V1. RECX = Ablage: was du rausschneidest, bleibt greifbar. Fester Maßstab (Pixel je
// Sekunde) – vorher skalierte beim Ziehen alles mit, so wurde aus einem Griff am Rand plötzlich ein 2-Sekunden-Video.
let recAt=null,recSyncAt=null,recKey='',recDur=0,recProbe=null,recSeekT=0,recEdited=false;
let RECE=[],RECV=[],RECX=[],recSel=null,recT=0,recOutL=null,recTool='v',recClip=null,recStrip=null,recPps=0,recX0=0,recPhClick=false;
function recClear(){recAt=null;recSyncAt=null;recKey='';RECE=[];RECV=[];RECX=[];recSel=null;recT=0;recOutL=null;recPps=0;recX0=0;recEdited=false}
function useRec(j,name){RECF={id:j.id,name,prep:j.prep||''};recClear();RECC=null;recStrip=null;
 $('recDrop').hidden=true;$('recStage').hidden=false;
 const v=$('recVid');v.src='/song/'+encodeURIComponent(j.id);$('recVid2').src=v.src;$('recVid2').style.opacity=0;
 v.onloadedmetadata=()=>{RECF.dur=recDur=v.duration;$('recInfo').textContent=name+' · '+v.duration.toFixed(1)+' s'+(RECF.prep?' · umgewandelt':'');recSetup()};
 $('recInfo').textContent=name;$('recNew').hidden=false;try{localStorage.setItem('recLast',JSON.stringify(RECF))}catch(e){}
 api('/api/recstrip?id='+encodeURIComponent(j.id)).then(r=>{if(!r||!r.img||!RECF||RECF.id!==j.id)return;const im=new Image();
  im.onload=()=>{recStrip={im,n:r.n,cols:r.cols,dur:r.dur,w:im.naturalWidth/r.cols,h:im.naturalHeight/Math.ceil(r.n/r.cols)};recDraw()};im.src=r.img}).catch(()=>{});
 renderStepper();prevBox();mmLade(j.id);ev('mini_rec',{name})}
const recL=()=>song?Math.max(0.5,song.end-song.start):8;
