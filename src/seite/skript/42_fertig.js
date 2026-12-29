/* ---------- v3.1: Fertiges Video, nicht schneiden ----------
   Ein Video, das schon fertig ist (Bildschirmaufnahme mit Webcam): Bild, Ton und Länge bleiben. Der Ton ist zugleich der „Song“ für Text und Timing,
   deshalb gehören Song und Zeilen getrennt gemerkt – beim Wechsel zwischen beiden Wegen tauscht fvLage() sie aus. */
let FV=null,fvNr=0;const fvAlt={};
function fvLage(rein){if(song&&CAPS.length)try{memSave(true)}catch(e){}if(typeof stopSong==='function'&&song)stopSong();fvAlt[rein?'schnitt':'fertig']={song,CAPS,WORDS,capsFor};const a=fvAlt[rein?'fertig':'schnitt']||{song:null,CAPS:[],WORDS:[],capsFor:''};
 song=a.song;CAPS=a.CAPS;WORDS=a.WORDS;capsFor=a.capsFor;$('txMsg').textContent='';try{capsUI();songListe()}catch(e){}}
function fvReset(){FV=null;fvNr++;delete fvAlt.fertig;delete fvAlt.schnitt;fvUI()}
const fvLen=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
function fvUI(){const da=!!FV,v=$('fvV');$('fvDrop').hidden=da;$('fvDa').hidden=!da;$('fvFr').hidden=da||!RECLIB.length;if(!da){if(v.src){v.removeAttribute('src');v.load();delete v.dataset.id}return}
 $('fvN').textContent=FV.name.replace(/\.[a-z0-9]+$/i,'');$('fvI').textContent=FV.vw?FV.vw+' × '+FV.vh+' · '+fvLen(FV.dur):'';if(v.dataset.id!==FV.id){v.dataset.id=FV.id;v.src=recUrl(FV.id)}}
async function fvAuf(){fvUI();if(FV)return;await recLib();const L=$('fvL');L.innerHTML='';RECLIB.slice(0,12).forEach(x=>{const b=document.createElement('button');b.type='button';b.innerHTML='<img alt="" loading="lazy"><span></span>';b.firstChild.src=recUrl(x.id)+'.thumb.jpg';b.firstChild.onerror=e=>{e.target.style.visibility='hidden'};b.lastChild.textContent=x.name.replace(/\.[a-z0-9]+$/i,'');b.onclick=()=>fvNimm(x,x.name);L.appendChild(b)});fvUI()}
async function fvLaden(f){if(!f)return;if(TAB!=='fertig')setTab('fertig');if(STEP!=='fv')goStep('fv');const m=$('fvMsg'),nr=++fvNr,mb=f.size/1e6,sz=mb>1000?(mb/1000).toFixed(1).replace('.',',')+' GB':Math.round(mb)+' MB';let j;m.textContent='Lade „'+f.name+'“ ('+sz+') …';
 try{j=await upXhr('/api/song',f,{'X-Filename':encodeURIComponent(f.name),'X-Mini':'1'},p=>{if(nr===fvNr)m.textContent=p<1?'Lade „'+f.name+'“ ('+sz+') … '+Math.round(p*100)+' %':'Bereite vor …'})}catch(e){j={error:'Das Laden hat nicht geklappt.'}}
 if(nr!==fvNr)return;m.textContent=j.error||'';if(!j.error)await fvNimm(j,f.name)}
async function fvNimm(j,name){const nr=++fvNr,m=$('fvMsg'),S={id:j.id,name:name||j.name||'Video',dur:0,vw:0,vh:0};m.textContent='';try{await recMasse(S)}catch(e){m.textContent='Das Video lässt sich nicht öffnen.';return}if(nr!==fvNr)return;
 S.ar=S.vw/S.vh;FV=S;if(song)stopSong();song=null;CAPS=[];WORDS=[];capsFor='';capsUI();fvUI();renderStepper();prevBox();ev('fertig_video',{name:S.name,dur:+S.dur.toFixed(1),b:S.vw,h:S.vh});fvTon()}
// der Ton des Videos (oder Stille) als Zeitleiste für den Text; über die ganze Länge
let fvT=null;function fvTon(){if(!FV)return Promise.resolve(false);if(song&&song.id===FV.id)return Promise.resolve(true);if(fvT&&fvT.id===FV.id)return fvT.p;const S=FV,z=fvT={id:S.id};
 return z.p=(async()=>{const m=$('txMsg');m.textContent='Hole den Ton aus dem Video …';try{const r=await api('/api/recaudio',{id:S.id,still:1});if(r.error)throw Error(r.error);const ab=await(await fetch(r.preview)).arrayBuffer(),buf=await new Promise((ok,x)=>{const p=ac().decodeAudioData(ab,ok,x);if(p&&p.then)p.then(ok,x)});
  if(FV!==S||TAB!=='fertig')return false;song={buf,an:analyze(buf),name:S.name,id:S.id,start:0,end:buf.duration,fest:1};$('bpm').value='';delete $('bpm').dataset.auto;m.textContent='';renderStepper();return true}
  catch(e){if(FV===S)m.textContent='Der Ton ließ sich nicht lesen.';return false}finally{if(fvT===z)fvT=null}})()}
$('fFv').onchange=e=>{const f=e.target.files[0];e.target.value='';fvLaden(f)};$('fvX').onclick=()=>{const a=FV;FV=null;fvNr++;if(song&&a&&song.id===a.id){memSave(true);stopSong();song=null;CAPS=[];capsFor='';capsUI()}renderStepper();fvAuf()};
async function fertigGo(){if(!FV){goStep('fv');return}const b=$('navNext');b.disabled=true;const S=FV;let o;try{if(mitText()&&await fvTon()){if(regKey()!==capsFor)await memLoad();await timingReady();memSave(true)}if(FV!==S)return;o=opts();delete o.song;Object.assign(o,{mode:'fertig',fertig:{id:S.id,name:S.name},look:'orig',lofi:'aus',selected:[]});
  if(mitText()&&!o.captions&&!confirm('Noch kein Text da. Trotzdem ohne Text machen?'))return}finally{b.disabled=false}
 $('log').textContent='';$('barI').style.width='0';busyUI('Macht dein Video fertig …');const r=await api('/api/generate',o);if(r.error)return jobNein(r.error);lastMode='fertig';jobGo(r.id)}
