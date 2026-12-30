// v2.42 – Effekte gehören zu den Stücken der Timeline (Bericht 18.12. 23:03: „mehrere Stellen mit Effekt bepacken ging nicht“):
// Stück antippen → Effekt wählen = nur dieses Stück; nichts ausgewählt = alle Stücke. Eine Stelle mitten im Stück: Doppelklick teilt.
// Je Effekt Farbe + weicher/harter Übergang. RECE[i].fx = {m, c, h}.
const FXN={leuchten:'Leuchten',partikel:'Glitzer',waerme:'Wärmebild',echo:'Nachzieher',strahlen:'Strahlen',mosh:'Datamosh',riss:'Riss',punkte:'Lichtpunkte',zeichen:'Zeichen',gravur:'Gravur',brechung:'Brechung',bewegung:'Bewegung',dreiton:'Dreiton',akzente:'Akzente',chrom:'Chrom',zeit:'Zeit',klone:'Klone'};
// v2.73: diese Effekte rechnet der Server (54_mosh.py, 55_wirkung.py) und legt jedes Stück als kleine Videodatei ab; Übergänge haben sie keine
const FXS=new Set(['mosh','riss','punkte','zeichen','gravur','brechung','bewegung','dreiton','akzente','chrom','zeit','klone']);
const FXC={leuchten:[['blau','#5a9eff'],['weiss','#ffebc7'],['rot','#ff4033'],['lila','#b861ff'],['gruen','#59ff8c']],
 partikel:[['blau','#4080ff'],['cyan','#33f2ff'],['pink','#ff52cc'],['gold','#ffbf40']],
 waerme:[['regenbogen','linear-gradient(90deg,#30123b,#1ae4b6,#faba39,#7a0403)'],['glut','linear-gradient(90deg,#1a0010,#d92650,#ff8010,#fff2a0)'],['nacht','#2cff50']],
 echo:[['szene','conic-gradient(#c9785a 0 33%,#e8d9c0 0 66%,#5f9c9b 0)'],['bunt','linear-gradient(90deg,#33f2ff,#3f6cff,#d940f2,#ff5a40)'],['blau','#408cff'],['rot','#ff4033'],['weiss','#fff2e0'],['gruen','#4dff80']],
 strahlen:[['lila','#ad5cff'],['blau','#5299ff'],['gold','#ffbd4d'],['rot','#ff4733'],['weiss','#fff2e0']],
 riss:[['blaurot','linear-gradient(90deg,#1033ff 55%,#ff1f47 0)'],['glut','linear-gradient(90deg,#ff1030 55%,#d8d8dc 0)'],['geist','linear-gradient(90deg,#d8d8dc 55%,#1033ff 0)'],['gift','linear-gradient(90deg,#2bf23c 55%,#1033ff 0)']],
 punkte:[['szene','conic-gradient(#c9785a 0 33%,#e8d9c0 0 66%,#5f9c9b 0)'],['weiss','#fff2e0'],['blau','#66a8ff'],['gold','#ffb84d']],
 zeichen:[['szene','conic-gradient(#c9785a 0 33%,#e8d9c0 0 66%,#5f9c9b 0)'],['rot','linear-gradient(90deg,#e02410,#ffb070)'],['gruen','#59ff80'],['weiss','#fff2e0']],
 gravur:[['szene','linear-gradient(90deg,#fff 0 30%,#111 0 50%,#ff5a33 0)'],['weiss','linear-gradient(90deg,#fff 50%,#111 0)']],
 brechung:[['splitter','#9db8dc']],
 bewegung:[['szene','conic-gradient(#c9785a 0 33%,#e8d9c0 0 66%,#5f9c9b 0)'],['glut','linear-gradient(90deg,#1a0010,#d92650,#ff8010,#fff2a0)'],['weiss','#fff2e0'],['gruen','#40ff66']],
 dreiton:[['rot','linear-gradient(90deg,#000 33%,#ff1208 0 67%,#fff9f0 0)'],['blau','linear-gradient(90deg,#000 33%,#1433ff 0 67%,#fff9f0 0)'],['gruen','linear-gradient(90deg,#000 33%,#00c752 0 67%,#fff9f0 0)'],['pink','linear-gradient(90deg,#000 33%,#ff298f 0 67%,#fff9f0 0)'],['gold','linear-gradient(90deg,#000 33%,#ff8c00 0 67%,#fff9f0 0)']],
 chrom:[['perle','linear-gradient(90deg,#ffd9f4,#b9e6ff,#d8c4ff)'],['silber','linear-gradient(90deg,#fff,#5a5e68,#e8ebf2)'],['gold','linear-gradient(90deg,#ffe7a0,#8a5a10,#ffd257)'],['rot','linear-gradient(90deg,#ff8a80,#6a0806,#ff3b30)']],
 zeit:[['alles','#9db8dc']],
 klone:[['bunt','linear-gradient(90deg,#ff2e1a 25%,#ffdb1f 0 50%,#1a59ff 0 75%,#f5f5ed 0)'],['szene','conic-gradient(#c9785a 0 33%,#e8d9c0 0 66%,#5f9c9b 0)'],['rot','linear-gradient(90deg,#f21410 33%,#f5f5ed 0 66%,#1a1a1c 0)'],['weiss','linear-gradient(90deg,#f5f5ed 33%,#1f1f21 0 66%,#b3b3b0 0)']],
 akzente:[['mix'],['zug'],['linse'],['stoss'],['hoch'],['negativ'],['roehre'],['punch'],['blitz'],['leck'],['schwenk'],['fahrt']],
 mosh:[['beides'],['schmelzen'],['ziehen'],['umher'],['innen']]};   // v2.71: statt Farben die Art
const fxArten=m=>(FXC[m]||[]).length>1&&FXC[m][0].length<2;   // Knöpfe mit Namen statt Farbpunkten
const FXCN={mix:'Im Wechsel',zug:'Dehnen',linse:'Linse',stoss:'Stoß',fahrt:'Zoom',schwenk:'Schwenk',blitz:'Blitz',punch:'Zoom-Punch',leck:'Licht-Leck',hoch:'Säulen',negativ:'Negativ',tafel:'Schmal',roehre:'Bildschirm',blaurot:'Blau und Rot',perle:'Perlmutt',silber:'Silber',geist:'Silber und Blau',gift:'Grün und Blau',schmelzen:'Schmelzen',ziehen:'Ziehen',beides:'Beides',umher:'Um dich herum',innen:'In dir',blau:'Blau',weiss:'Warmweiß',rot:'Rot',lila:'Lila',gruen:'Grün',cyan:'Cyan',pink:'Pink',gold:'Gold',regenbogen:'Regenbogen',glut:'Glut',nacht:'Nachtsicht',bunt:'Bunt',szene:'Farben aus deinem Video'};
const FXT={weich:'Weich',hart:'Hart',flackern:'Flackern',scan:'Scan',glitch:'Glitch'},fxTr=f=>f.u||(f.h?'hart':'weich');   // bis v2.48 nur h = hart
function recFx(){if(!RECE.length)return null;const x=recObj(recSel||recMap(recT));return x&&x.fx||null}
function fxTargets(){const x=recObj(recSel);return x?[x]:RECE.concat(RECV)}
function fxUI(){const f=recFx(),m=f?f.m:'aus',N=RECE.length+RECV.length;document.querySelectorAll('#recFxSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===m));
 $('recFxFor').textContent=recSel?'· dieses Stück':N>1?'· alle Stücke':'';
 const cb=$('recFxCol'),mo=!!f&&fxArten(f.m);cb.hidden=!f||(FXC[f.m]||[]).length<2;cb.className=mo?'seg fxseg':'fxcols';cb.style.marginTop=mo?'10px':'';cb.innerHTML='';if(f)(FXC[f.m]||[]).forEach(([k,c])=>{const b=document.createElement('button');b.type='button';b.title=FXCN[k]||k;b.className='fxc'+((f.c||FXC[f.m][0][0])===k?' on':'');
  if(mo){b.className=b.className.replace('fxc','');b.textContent=FXCN[k];b.title={schmelzen:'Das Bild davor zerfließt in der neuen Bewegung',ziehen:'Die Bewegung zieht Schlieren',beides:'Erst schmelzen, dann ziehen',umher:'Du bleibst sauber, die Umgebung zerfließt aus dem anderen Clip',innen:'Der andere Clip läuft in dir weiter, die Umgebung bleibt sauber'}[k]||''}else b.style.background=c;if(k==='aus')b.textContent='∅';b.onclick=()=>fxSet({c:k});cb.appendChild(b)});
 $('recFxTr').hidden=!f||FXS.has(f.m);if(f)$('recFxHard').querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.v===fxTr(f)));
 $('recFxAll').hidden=!f||!recSel||N<2;if(f&&!$('recFxImg').hidden)return;if(!f)$('recFxImg').hidden=true}
function fxSet(ch){const T=fxTargets(),base=recFx()||{m:'leuchten'};T.forEach(x=>{if(ch.m==='aus'){delete x.fx;return}x.fx=Object.assign({},x.fx||base,ch);if(ch.m&&x.fx.m!==base.m)delete x.fx.c;if(ch.m)x.fx.m=ch.m});
 const lab=ch.m==='aus'?'Effekt aus':ch.m?'Effekt '+FXN[ch.m]:ch.c?(fxArten(base.m)?FXN[base.m]+'-Art':'Effekt-Farbe'):'Effekt-Übergang';
 uPush({k:'set',el:'Mini '+lab,v:(ch.m||ch.c||ch.u)+' → '+(recSel?'Stück '+(recSel.ln===2?'V2.':'')+(recSel.i+1):'alle'),where:'Bild'});uSync('rec',lab);recTlDraw();fxUI();fxZeig(ch.u&&ch.u!=='hart')}
// Mit dem neuen Bildmotor (v2.51) steht der Effekt sofort im Bild, ein Übergang spielt sich kurz vor
function fxZeig(tr){if(!mmAn()){fxPrev(tr);return}const x=recObj(recSel),m=recMap(recT);if(x&&(m.ln!==recSel.ln||m.i!==recSel.i))recT=Math.min(recTotal(),recPos(recSel)+.3*recLen(x));recPhDraw();if(tr&&mmVorspiel(x?recSel:m))return;recShowTl(recT);if(tr)fxPrev(true)}
const fxWorte=()=>typeof CAPS==='undefined'?'':capsClean().map(c=>c.t.replace(/\//g,' ')).join(' ').slice(0,1500);
let fxSeq=0,fxT=0;
async function fxPrev(tr){const im=$('recFxImg');clearTimeout(fxT);const f=recFx();if(!f||!RECF||recProbe||recOffen){im.hidden=true;return}const n=++fxSeq;if(f.m==='mosh'){im.hidden=true;if(!mmAn())$('recMsg').textContent='Datamosh siehst du im fertigen Video';return}
 const mm=recMap(recT),x=recObj(recSel),S=srcOf(x&&(tr||mm.ln!==recSel.ln||mm.i!==recSel.i)?x:recObj(mm)),t=tr?(x||recObj(mm)||RECE[0]).a:x&&(mm.ln!==recSel.ln||mm.i!==recSel.i)?x.a+0.3*recLen(x):mm.s;
 const mm_=mmAn(),t0=recT;if(!mm_)$('recMsg').textContent='✨ Rechne die Vorschau … (beim ersten Mal lädt die Erkennung, 15 MB)';let r={};
 try{r=await api('/api/fxprev',{rec:S.id,t:+t.toFixed(3),mode:f.m,col:f.c||null,crop:S.crop,tr:tr&&!FXS.has(f.m)?fxTr(f):null,text:f.m==='zeichen'?fxWorte():''})}catch(e){r={error:String(e)}}if(n!==fxSeq||recProbe||recFx()!==f&&!recFx())return;
 if(mm_&&(!mmAn()||!MM.fehlt||recT!==t0||MM.ex))return;   // inzwischen zeigt der Bildmotor das Richtige
 if(r.error){$('recMsg').textContent=r.error;im.hidden=true;return}im.src=r.img;im.hidden=false;if(mm_)return;
 $('recMsg').textContent='✨ '+FXN[f.m]+(tr?' · Übergang '+FXT[fxTr(f)]:' – Vorschau für dieses Bild')}
const fxPrevSoon=()=>{clearTimeout(fxT);if(mmAn()){mmZeig(recT);return}$('recFxImg').hidden=true;if(recFx())fxT=setTimeout(fxPrev,450)};
document.querySelectorAll('#recFxSeg button').forEach(b=>b.onclick=()=>fxSet({m:b.dataset.v}));
document.querySelectorAll('#recFxHard button').forEach(b=>b.onclick=()=>fxSet({u:b.dataset.v}));
$('recFxAll').onclick=()=>{const f=recFx();if(!f)return;RECE.concat(RECV).forEach(x=>{x.fx=Object.assign({},f)});uPush({k:'set',el:'Mini Effekt auf alle',v:f.m,where:'Bild'});uSync('rec','Effekt auf alle');recTlDraw();fxUI();if(mmAn())mmZeig(recT)};
fxUI();

window.addEventListener('dragover',e=>{e.preventDefault();if(($('sheet').hidden||$('sheetStats').hidden)&&[...(e.dataTransfer&&e.dataTransfer.items||[])].some(i=>i.kind==='file'&&/^video\//.test(i.type)))document.body.classList.add('dropping')});
window.addEventListener('dragleave',e=>{if(!e.relatedTarget)document.body.classList.remove('dropping')});
window.addEventListener('drop',e=>{e.preventDefault();document.body.classList.remove('dropping');if(!$('sheet').hidden&&!$('sheetStats').hidden)return;
 const pj=[...(e.dataTransfer&&e.dataTransfer.files||[])].find(f=>/\.(als|flp|zip)$/i.test(f.name));if(pj){const au=[...e.dataTransfer.files].find(f=>/\.(wav|mp3|m4a|aac|flac|aif|aiff|ogg)$/i.test(f.name));if(au){if(TAB!=='studio')setTab('studio');tvPend=pj;goStep('song');loadSong(au)}else tvDatei(pj);return}   // v2.68: Ableton/FL-Projekt
 const vs=[...(e.dataTransfer&&e.dataTransfer.files||[])].filter(isVid);if(vs.length&&TAB==='mini'){const n=RECS.length;goStep('rec');loadRecs(vs).then(()=>recNeuDa(n));return}if(vs.length&&TAB==='fertig'){fvLaden(vs[0]);return}if(vs.length){ownAdd(vs,true);return}
 const f=[...(e.dataTransfer&&e.dataTransfer.files||[])].find(f=>/^audio\//.test(f.type)||/\.(wav|mp3|m4a|aac|flac|aif|aiff|ogg)$/i.test(f.name));if(f)loadSong(f)});
$('slAuf').onclick=()=>{slOffen=!slOffen;if(slOffen)stopSong();songListe();if(!slOffen)draw()};$('slSuch').oninput=()=>songListe();songLib();ownLoad();$('ownMsg').textContent=ownHint();
function stopSong(){try{srcNode&&srcNode.stop()}catch(e){}srcNode=null;cancelAnimationFrame(raf);if($('sPlay'))$('sPlay').textContent='▶ Anhören';if(song)draw()}
function playSong(){if(srcNode){stopSong();return}const a=ac();a.resume();srcNode=a.createBufferSource();srcNode.buffer=song.buf;srcNode.connect(a.destination);
 srcNode.start(0,song.start,song.end-song.start);playT0=a.currentTime;const n=srcNode;n.onended=()=>{if(srcNode===n){srcNode=null;stopSong()}};$('sPlay').textContent='■ Stopp';
 const tick=()=>{if(!srcNode)return;draw(song.start+(a.currentTime-playT0));raf=requestAnimationFrame(tick)};tick()}
$('fSong').onchange=e=>{const f=e.target.files[0];if(f)loadSong(f)};
$('sPlay').onclick=playSong;

$('sClear').onclick=()=>{stopSong();song=null;slOffen=false;$('songWait').textContent='';songListe();$('fSong').value='';$('length').disabled=false;$('length').title='';delete $('bpm').dataset.auto;renderStepper()};
$('bpm').addEventListener('change',()=>{delete $('bpm').dataset.auto;if(song)setRegion(song.start,song.end)});
// v2.97: Antippen setzt den ganzen Kasten dorthin, Ziehen in der Fläche nimmt ihn mit, nur die Griffe an den Seiten ändern die Länge (Shift = frei)
(()=>{let drag=null;const cv=$('wave');const tAt=e=>{const r=cv.getBoundingClientRect();return Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*song.an.dur};
 const griff=t=>{const px=song.an.dur/cv.clientWidth*9,a=Math.abs(t-song.start),b=Math.abs(t-song.end);return Math.min(a,b)>px?'':a<b?'s':'e'};
 cv.addEventListener('mousedown',e=>{if(!song||e.button)return;e.preventDefault();const t=tAt(e),g=griff(t),lief=!!srcNode;stopSong();
  drag={g,lief,x:e.clientX,zug:false,m:t-song.start,t,a:song.start,b:song.end};
  if(!g&&(t<song.start||t>song.end)){moveRegion(t,e.shiftKey);drag.m=t-song.start;drag.t=null}});
 cv.addEventListener('mousemove',e=>{if(drag||!song)return;const t=tAt(e);cv.style.cursor=griff(t)?'ew-resize':t>song.start&&t<song.end?'grab':'pointer'});
 window.addEventListener('mousemove',e=>{if(!drag||!song)return;if(!drag.zug&&Math.abs(e.clientX-drag.x)<4)return;drag.zug=true;const t=tAt(e),bar=barLen(),d=song.an.dur,f=drag.frei=e.shiftKey;
  if(drag.g==='s'){const st=snapBar(Math.min(t,song.end-bar),f);song.start=Math.max(0,f?st:song.end-snapLen(song.end-st))}
  else if(drag.g==='e')song.end=Math.min(d,f?snapBar(Math.max(t,song.start+bar),f):song.start+snapLen(Math.max(t,song.start+bar)-song.start));
  else{moveRegion(t-drag.m,f);return}info();draw()});
 window.addEventListener('mouseup',()=>{if(!drag||!song){drag=null;return}const D=drag;drag=null;
  if(!D.g&&!D.zug&&D.t!=null)moveRegion(D.t);else if(D.g&&D.zug)setRegion(song.start,song.end,D.frei);
  if(song.start!==D.a||song.end!==D.b){uSync('song','Ausschnitt');$('songWait').textContent='';ev('song_region',{start:+song.start.toFixed(2),end:+song.end.toFixed(2)})}if(D.lief)playSong()});
 window.addEventListener('resize',()=>song&&draw());
 document.addEventListener('keydown',e=>{if(e.code!=='Space'||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))return;e.preventDefault();if(e.repeat)return;spaceKey()})})();
