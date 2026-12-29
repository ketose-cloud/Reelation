
/* ---------- v2.56: Spieler im Ergebnis ----------
   Leiste unter dem Bild = die Einstellungen des Videos. Antippen → rechts gleich lange Stellen zum Tauschen, sofort im Zusammenhang zu sehen;
   gerechnet wird danach nur die eine Einstellung. Text-Änderungen stehen live über dem Bild (dieselben Ebenen wie beim Einbrennen) und brennen im Hintergrund ein. */
let ER=null;
const erUrl=(f,o)=>'/v/'+encodeURIComponent(f)+'?t='+Date.now()+(o?'&ohne=1':'');
function erVideo(src){const v=document.createElement('video');v.src=src;v.loop=true;v.playsInline=true;v.preload='auto';return v}
const erUhr=t=>{t=Math.max(0,t||0);return Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')};
function erZeig(f,t0){const st=$('stage');freeIn(st);st.innerHTML='<div id="vb"><div id="erOv"></div><canvas id="erT"></canvas></div>';const v=erVideo(erUrl(f)),me=ER={f,v,tausch:new Map(),ov:new Map(),ideen:new Map(),k:-1,shots:[],eb:null,ohne:false,istOhne:false,t:0,schmutz:null};
 $('vb').prepend(v);v.addEventListener('loadedmetadata',()=>{if(t0)v.currentTime=Math.min(t0,v.duration-.05);vbLayout()},{once:true});v.addEventListener('error',()=>{if(ER===me&&v.error)erMsg('Das Video lässt sich nicht öffnen.')});
 erTon(me);pkRaus();tsZu();$('erShots').querySelectorAll('.sh').forEach(x=>x.remove());$('spiel').hidden=false;$('post').inert=false;
 me.info=api('/api/finish_info?file='+encodeURIComponent(f)).then(r=>{if(r&&r.lofi&&ER===me)finUI(r.lofi);me.ohne=!!(r&&r.ohne);me.lines=r&&r.lines;return r}).catch(()=>{});
 api('/api/shots?file='+encodeURIComponent(f)).then(r=>{if(ER!==me||!r)return;me.shots=r.shots||[];me.ratio=r.ratio;pinStart(me);erLeiste();mixUI()}).catch(()=>{});
 requestAnimationFrame(function lauf(){if(ER!==me)return;requestAnimationFrame(lauf);if(STEP==='result')erBild(me)});return v}
function erTon(me){const v=me.v;v.volume=1;if('requestVideoFrameCallback'in v){const cb=(n,m)=>{if(me.v!==v||ER!==me)return;me.t=m.mediaTime;v.requestVideoFrameCallback(cb)};v.requestVideoFrameCallback(cb)}else me.grob=true}
function erMsg(t){$('erMsg').textContent=t||''}
// Größe: so groß wie Platz ist; gestaucht = genau die Form, die gesendet wird
function vbLayout(){const b=$('vb'),st=$('stage');if(!b||!ER)return;const v=ER.v;if(!v.videoWidth)return;const sw=st.clientWidth,sh=st.clientHeight,sq=sqGeht&&(sqH||sqW<1920);
 const ar=sq?sqW/(sqH||1080):v.videoWidth/v.videoHeight,w=Math.min(sq?sw*sqW/1920:sw,sh*ar);b.style.width=Math.floor(w)+'px';b.style.height=Math.floor(w/ar)+'px'}
new ResizeObserver(()=>vbLayout()).observe($('stage'));
function erShot(t){return ER?ER.shots.findIndex(s=>t>=s.a-1e-3&&t<s.b-1e-3):-1}
function erLeiste(){const me=ER,d=$('erShots');$('ebTipp').hidden=false;$('ebTipp').textContent=me.shots.length?'Tippe unten auf einen Clip, um ihn zu behalten, zu tauschen oder zu verschieben.':'Dieses Video besteht aus einem einzigen Clip.';d.querySelectorAll('.sh').forEach(x=>x.remove());me.shots.forEach(s=>{const b=document.createElement('button');b.type='button';b.className='sh'+(s.k===me.k?' on':'')+(me.tausch.has(s.k)?' neu':'')+(pinSet().has(s.k)?' pin':'');b.dataset.k=s.k;b.style.flexGrow=s.b-s.a;
 const q=me.tausch.get(s.k);b.title=(q||s).term+' · '+(s.b-s.a).toFixed(1).replace('.',',')+' s';b.setAttribute('aria-label','Clip '+(s.k+1)+': '+(q||s).term+(pinSet().has(s.k)?', bleibt':''));const im=q&&q.img||s.img;if(im)b.style.backgroundImage='url("'+im+'")';d.insertBefore(b,$('erKopf'))})}
// ---- jedes Bild: Abspielkopf, getauschte Einstellung, Text
function erBild(me){const v=me.v,D=v.duration||0;if(me.grob||v.paused||v.seeking)me.t=v.currentTime;const t=me.t;
 if(D){$('erKopf').style.left=100*Math.min(1,v.currentTime/D)+'%';const z=erUhr(v.currentTime)+' / '+erUhr(D);if($('erZeit').textContent!==z)$('erZeit').textContent=z}
 $('erPlay').classList.toggle('spielt',!v.paused);
 if(me.k>=0&&!v.paused&&!me.zieh){const s=me.shots[me.k];if(s&&(v.currentTime>Math.min(D-.04,s.b+.7)||v.currentTime<s.a-1.2))v.currentTime=Math.max(0,s.a-.7)}   // Auswahl läuft mit etwas Umgebung im Kreis
 const k=me.istOhne?erShot(t):-1;for(const[i,o]of me.ov){const s=me.shots[i],an=i===k&&me.tausch.has(i);if(!an){o.style.visibility='hidden';if(!o.paused)o.pause();if(s&&o.currentTime>.05&&!o.seeking)o.currentTime=0;continue}
  const x=t-s.a;if(Math.abs(o.currentTime-x)>(v.paused?.02:.1)&&!o.seeking)o.currentTime=Math.max(0,x+(v.paused?0:.03));if(o.paused!==v.paused)v.paused?o.pause():o.play().catch(()=>{});o.style.visibility=o.readyState>=2?'visible':'hidden'}
 if(me.pk)pkBild(me,t);erTextMal(me,t)}
function erTextMal(me,t){const c=$('erT');if(!me.istOhne||!me.eb){if(c.dataset.s){c.dataset.s='';c.getContext('2d').clearRect(0,0,c.width,c.height)}return}
 const E=me.eb.filter(x=>t>=x.a-5e-4&&t<x.b-5e-4&&!x.offs.some(o=>t>=o[0]&&t<=o[1])).map(x=>{const s=mmStufe(x,t),im=MM.bilder.get(s[1]);if(!im)mmBild(s[1]).catch(()=>{});return[x,s,im,x.sway?me.h*.0045*Math.sin(2*Math.PI*.45*(t-x.a)):0]});
 for(const x of me.eb)if(x.a>t&&x.a<t+1.2)mmBild(x.st[0][1]).catch(()=>{});for(const[x]of E){const j=x.st.indexOf(mmStufe(x,t));for(let q=j+1;q<Math.min(x.st.length,j+8);q++)mmBild(x.st[q][1]).catch(()=>{})}
 if(E.some(e=>!e[2]))return;const sig=E.map(e=>e[1][1]+'@'+Math.round(e[3]*4)).join('|')||'-';if(c.dataset.s===sig&&c.width===me.w)return;c.dataset.s=sig;if(c.width!==me.w||c.height!==me.h){c.width=me.w;c.height=me.h}const g=c.getContext('2d');g.clearRect(0,0,c.width,c.height);
 E.forEach(([x,s,im,y])=>g.drawImage(im,Math.trunc(x.x+s[2]),Math.trunc(x.y+s[3]+y),s[4],s[5]))}
// ---- auf „Bild ohne Text + Text live“ umschalten (erst, wenn es gebraucht wird)
async function erLive(neu){const me=ER;if(!me)return false;await me.info;if(!me.ohne)return false;if(me.istOhne&&!neu)return true;const nr=me.nr=(me.nr||0)+1;
 const r=await api('/api/textlive',Object.assign({file:me.f},me.schmutz,neu));if(ER!==me||nr!==me.nr)return null;if(!r||!r.live)return false;
 const t=me.v.currentTime;await Promise.race([Promise.all(r.eb.filter(x=>x.b>t&&x.a<t+1).map(x=>mmBild(mmStufe(x,Math.max(t,x.a))[1]).catch(()=>{}))),new Promise(q=>setTimeout(q,1500))]);if(ER!==me||nr!==me.nr)return null;
 me.w=r.w;me.h=r.h;
 if(!me.istOhne){const ok=await erSwap(me,erUrl(me.f,1));if(!ok)return ok;me.istOhne=true}
 me.eb=r.eb;$('erT').dataset.s='';return true}
// anderes Video an dieselbe Stelle setzen, ohne dass Ton oder Bild springen (null = inzwischen läuft ein anderes Ergebnis)
async function erSwap(me,src){const alt=me.v,v=erVideo(src);v.muted=true;await new Promise((ok,x)=>{v.onloadeddata=ok;v.onerror=()=>x(Error('fehlt'))}).catch(()=>{v.weg=1});if(ER!==me)return null;if(v.weg)return false;
  v.currentTime=alt.currentTime;await new Promise(ok=>{v.onseeked=ok;setTimeout(ok,1500)});if(ER!==me)return null;const lief=!alt.paused;if(lief)v.currentTime=alt.currentTime+.05;v.muted=alt.muted;alt.pause();$('vb').replaceChild(v,alt);alt.removeAttribute('src');alt.load();me.v=v;erTon(me);if(lief)v.play().catch(()=>{});v.addEventListener('error',()=>{if(ER===me)erMsg('Das Video lässt sich nicht öffnen.')});return true}
// ---- Text ändern: sofort zu sehen, eingebrannt wird im Hintergrund; Senden wartet darauf
let erBrenn=null;
// v2.66 – Bericht 25.12. 22:05: „dann ging gar nichts mehr“: Das alte Video lief weiter, unten stand nur klein „Setzt den Text …“, 22 s lang. Jetzt steht es im Bild, mit Stand
function erWart(me){const b=$('vb');if(!b)return()=>{};let w=$('erWart');if(!w){w=document.createElement('div');w.id='erWart';w.setAttribute('role','status');b.append(w)}
 const nr=w.dataset.nr=(+w.dataset.nr||0)+1+'';w.textContent='Setzt den Text …';b.classList.add('setzt');
 (async()=>{while(w.isConnected&&w.dataset.nr===nr){await new Promise(q=>setTimeout(q,300));let s;try{s=await api('/api/textstand')}catch(x){continue}
  if(w.isConnected&&w.dataset.nr===nr)w.textContent=s.von?'Setzt den Text … '+Math.min(99,Math.round(100*s.da/s.von))+' %':'Setzt den Text …'}})();
 return()=>{if(w.dataset.nr===nr){w.remove();b.classList.remove('setzt')}}}
async function erText(neu,box){const me=ER;if(!me)return'Kein Video.';const m=t=>{if(box)box.textContent=t};m('');
 // v2.66: gemerkt, bevor gerechnet wird – Senden wartet dann darauf (vorher ging in der Zeit der alte Text raus), und nichts geht verloren, wenn etwas dazwischenkommt
 me.schmutz=Object.assign({},me.schmutz,neu);clearTimeout(me.bt);const weg=erWart(me);let a;try{a=await erLive(neu)}catch(x){a=false}
 const spaeter=()=>{clearTimeout(me.bt);me.bt=setTimeout(()=>erBrennen(me),1200)};
 if(a===null||ER!==me){weg();if(!jobRun)spaeter();return''}
 if(a){weg();spaeter();return''}
 const e=await erBrennen(me);weg();if(e){m(e);return e}if(ER===me&&!me.pk){const t=me.v.currentTime,p=me.v.paused;me.v.src=erUrl(me.f);me.v.addEventListener('loadedmetadata',()=>{me.v.currentTime=t;if(!p)me.v.play().catch(()=>{})},{once:true})}return''}
function erBrennen(me){clearTimeout(me.bt);if(me.brennt)return me.brennt;if(!me.schmutz)return Promise.resolve('');
 return me.brennt=erBrenn=(async()=>{let e='';while(me.schmutz){const s=me.schmutz;me.schmutz=null;let r;try{r=await api('/api/refinish',Object.assign({file:me.f},s))}catch(x){r={error:'Der Text ließ sich nicht einbrennen.'}}if(r.error){e=r.error;if(!me.schmutz)me.schmutz=s;break}}
  me.brennt=null;if(e&&ER===me)erMsg(e);return e})()}
async function erFertig(){const me=ER;if(!me)return'';if(me.tausch.size){const e=await tsNehmen();if(e)return e}if(me.pk&&pkNeu(me)){const e=await pkNehmen();if(e)return e}return erBrennen(ER)}
// ---- Einstellung tauschen
function tsZu(){$('tsBox').hidden=true;$('post').classList.remove('tausch');if(ER)ER.k=-1;document.querySelectorAll('#erShots .sh.on').forEach(b=>b.classList.remove('on'))}
async function tsAuf(k){const me=ER,s=me&&me.shots[k];if(!s)return;me.k=k;document.querySelectorAll('#erShots .sh').forEach(b=>b.classList.toggle('on',+b.dataset.k===k));$('post').classList.add('tausch');$('post').scrollTop=0;$('tsBox').hidden=false;$('tsH').textContent='Clip '+(k+1)+' von '+me.shots.length;ev('tausch_auf',{k});
 ebZeig();tsMal();erLive();if(!me.ideen.has(k)){me.ideen.set(k,null);const r=await api('/api/ideen',{file:me.f,k,n:5});if(ER!==me)return;if(r.error){me.ideen.delete(k);if(me.k===k)$('tsMsg').textContent=r.error;return}me.ideen.set(k,r.ideen);if(me.k===k)tsMal()}}
const tsGl=(a,b)=>a&&b&&a.c===b.c&&Math.abs(a.start-b.start)<.02;
function tsMal(){const me=ER;if(!me||me.k<0)return;const s=me.shots[me.k],q=me.tausch.get(me.k),I=me.ideen.get(me.k),g=$('tsG');g.innerHTML='';g.style.setProperty('--ar',Math.max(.8,Math.min(1.78,me.ratio||.56)));
 const kachel=(x,t,an,f)=>{const b=document.createElement('button');b.type='button';b.className='ts'+(an?' on':'')+(x&&x.laedt?' laedt':'');if(x&&x.img)b.style.backgroundImage='url("'+x.img+'")';const e=document.createElement('span');e.textContent=t;b.append(e);b.title=x?x.term:'';if(f)b.onclick=f;else b.disabled=true;g.append(b)};
 kachel(s,'Jetzt',!q,()=>tsNimm(null));if(I===null||I===undefined)for(let i=0;i<5;i++)kachel(null,'…',false);else{I.forEach(x=>kachel(x,x.term,tsGl(q,x),()=>tsNimm(x)));if(!I.length)$('tsMsg').textContent='Keine freie Stelle, die lang genug ist.'}
 const n=me.tausch.size;$('tsOk').hidden=$('tsWeg').hidden=!n;$('tsL').disabled=!me.k;$('tsR').disabled=me.k>=me.shots.length-1;$('tsOk').textContent=n>1?n+' Clips übernehmen':'Übernehmen';pinUI();tsStreifen();erLeiste()}
async function tsNimm(x,k=ER.k){const me=ER,s=me.shots[k];$('tsMsg').textContent='';if(!x||(x.c===s.c&&Math.abs(x.start-s.start)<.02)){me.tausch.delete(k);const o=me.ov.get(k);if(o){o.remove();me.ov.delete(k)}tsMal();return}
 me.will=x;x.laedt=true;tsMal();const live=erLive(),r=x.vid?x:await api('/api/stueck',{file:me.f,k,c:x.c,start:x.start});x.laedt=false;const L=await live;if(ER!==me)return;if(r.error){$('tsMsg').textContent=r.error;tsMal();return}x.vid=r.vid;if(me.will!==x){tsMal();return}
 if(!L){$('tsMsg').textContent='Vorschau geht bei diesem Video nicht – Übernehmen schon.'}
 let o=me.ov.get(k);if(o)o.remove();o=erVideo(x.vid);o.loop=false;o.muted=true;o.style.visibility='hidden';$('erOv').append(o);me.ov.set(k,o);me.tausch.set(k,x);o.load();ev('tausch',{k,c:x.c,start:x.start,slip:x.slip?1:0});if(me.k===k){me.v.currentTime=Math.max(0,s.a-.4);if(me.v.paused&&!me.still)me.v.play().catch(()=>{})}tsMal()}
// Inhalt verschieben: gleicher Clip, andere Stelle
async function tsStreifen(){const me=ER,k=me.k,s=me.shots[k],q=me.tausch.get(k)||s,b=$('tsS');const w=$('tsW');me.slip={c:q.c,dur:q.dur,start:q.start,term:q.term};w.style.width=100*Math.min(1,s.weg/q.dur)+'%';w.style.left=100*Math.min(q.start/q.dur,1-s.weg/q.dur)+'%';$('tsSl').hidden=s.weg>q.dur-.15;
 me.str=me.str||{};if(me.str[q.c]===undefined){me.str[q.c]='';b.style.backgroundImage='';const r=await api('/api/streifen',{file:me.f,c:q.c});me.str[q.c]=r.img||'';if(ER!==me||!me.slip||me.slip.c!==q.c)return}b.style.backgroundImage=me.str[q.c]?'url("'+me.str[q.c]+'")':''}
(()=>{const b=$('tsS');let z=null,bild=false,naechst=null;const zeig=async()=>{if(bild||!naechst)return;const x=naechst,me=ER;naechst=null;bild=true;const r=await api('/api/standbild',{file:me.f,c:x.c,t:x.t}).catch(()=>null);bild=false;if(ER===me&&z&&r&&r.img){let i=$('erSl');if(!i){i=document.createElement('img');i.id='erSl';i.alt='';$('vb').append(i)}i.src=r.img;z.img=r.img}zeig()};
 b.addEventListener('pointerdown',e=>{const me=ER;if(!me||!me.slip)return;e.preventDefault();b.setPointerCapture(e.pointerId);const R=b.getBoundingClientRect(),s=me.shots[me.k],S=me.slip,x=(e.clientX-R.left)/R.width*S.dur;let von=S.start;if(x<S.start||x>S.start+s.weg)von=x-s.weg/2;z={R,s,S,x0:x,von,war:S.start};me.zieh=true;me.lief=!me.v.paused;me.v.pause();bew(e)});
 const bew=e=>{if(!z)return;const{R,s,S}=z,x=(e.clientX-R.left)/R.width*S.dur;S.start=Math.max(0,Math.min(S.dur-s.weg,z.von+x-z.x0));$('tsW').style.left=100*S.start/S.dur+'%';naechst={c:S.c,t:S.start+s.weg*.5};zeig()};b.addEventListener('pointermove',bew);
 const aus=()=>{if(!z)return;const{S,war,img,s}=z,me=ER;z=null;me.zieh=false;const i=$('erSl');if(i)i.remove();if(me.lief)me.v.play().catch(()=>{});if(Math.abs(S.start-war)<.03)return;tsNimm({c:S.c,start:+S.start.toFixed(2),dur:S.dur,term:S.term,img:img||s.img,slip:1})};b.addEventListener('pointerup',aus);b.addEventListener('pointercancel',aus);
 b.addEventListener('keydown',e=>{if(!/^Arrow(Left|Right)$/.test(e.key)||!ER||!ER.slip)return;e.preventDefault();const S=ER.slip,s=ER.shots[ER.k],n=Math.max(0,Math.min(S.dur-s.weg,S.start+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?1:.2)));if(Math.abs(n-S.start)>.01)tsNimm({c:S.c,start:+n.toFixed(2),dur:S.dur,term:S.term,img:s.img,slip:1})})})();
async function tsNehmen(){const me=ER;if(!me||!me.tausch.size)return'';if(me.baut)return me.baut;
 return me.baut=(async()=>{const m=$('tsMsg'),ok=$('tsOk');$('post').inert=true;let e=await erBrennen(me);if(e){$('post').inert=false;me.baut=null;m.textContent=e;return e}
  const T=[...me.tausch].map(([k,x])=>({k,c:x.c,start:x.start})),r=await api('/api/relook',Object.assign({file:me.f,tausch:T},pkDazu()));let s={error:r.error};
  if(!r.error)for(;;){s=await api('/api/status?id='+r.id);ok.textContent='Baut es ein … '+Math.round(s.progress||0)+' %';if(s.state!=='running')break;await new Promise(q=>setTimeout(q,400))}
  $('post').inert=false;me.baut=null;if(s.error||s.state==='cancelled'){if(ER===me){tsMal();m.textContent=s.error||'Abgebrochen.'}return s.error||'Abgebrochen.'}
  ev('tausch_fertig',{n:T.length});sentF.delete(me.f);if(vidFor[me.f])vidFor[s.file]=vidFor[me.f];if(ER===me){const t=me.v.currentTime,p=me.v.paused;show(s.file,t);if(p)ER.v.addEventListener('playing',()=>ER.v.pause(),{once:true})}recent();return''})()}
$('tsOk').onclick=()=>tsNehmen();$('tsX').onclick=()=>tsZu();$('tsWeg').onclick=()=>{const me=ER;me.tausch.clear();me.ov.forEach(o=>o.remove());me.ov.clear();tsMal()};
$('erPlay').onclick=()=>{if(ER){if(ER.v.paused){ER.still=false;ER.v.play().catch(()=>{})}else{ER.still=true;ER.v.pause()}}};
(()=>{const d=$('erShots');let z=null;const hin=e=>{const R=d.getBoundingClientRect(),v=ER.v;if(v.duration)v.currentTime=Math.max(0,Math.min(v.duration-.04,(e.clientX-R.left)/R.width*v.duration))};
 d.addEventListener('pointerdown',e=>{if(!ER||e.button)return;d.setPointerCapture(e.pointerId);z={x:e.clientX,k:e.target.dataset&&e.target.dataset.k};ER.zieh=true;hin(e)});
 d.addEventListener('pointermove',e=>{if(!z)return;if(Math.abs(e.clientX-z.x)>5)z.zug=true;if(z.zug)hin(e)});
 const aus=()=>{if(!z||!ER)return;const q=z;z=null;ER.zieh=false;if(ER.pk&&!ER.pk.zu){if(!q.zug)pkZiel({g:pkClip(ER.pk,Math.round(ER.v.currentTime*30))[0]});return}if(ER.pkAuf)return;if(!q.zug&&q.k!=null&&+q.k!==ER.k&&!ER.baut)erClip(+q.k);else if(q.zug&&ER.k>=0)tsZu()};d.addEventListener('pointerup',aus);d.addEventListener('pointercancel',aus);
 d.addEventListener('keydown',e=>{const b=e.target.closest&&e.target.closest('.sh');if(b&&e.key==='Enter'){e.preventDefault();ER.v.currentTime=ER.shots[+b.dataset.k].a;erClip(+b.dataset.k)}})})();
{const b=$('erVoll'),kann=document.fullscreenEnabled||document.webkitFullscreenEnabled;b.hidden=!kann;b.onclick=()=>{const v=$('stage');if(document.fullscreenElement||document.webkitFullscreenElement)(document.exitFullscreen||document.webkitExitFullscreen).call(document);else(v.requestFullscreen||v.webkitRequestFullscreen).call(v)}}
document.addEventListener('keydown',e=>{if(STEP!=='result'||!ER||$('spiel').hidden||e.metaKey||e.ctrlKey||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)||!$('sheet').hidden||!$('modal').hidden)return;
 if(e.key==='Escape'&&(ER.k>=0||ER.zl!=null)){tsZu();zlZu();e.preventDefault()}else if((e.key==='ArrowLeft'||e.key==='ArrowRight')&&document.activeElement!==$('tsS')){e.preventDefault();ER.v.currentTime=Math.max(0,Math.min((ER.v.duration||1)-.04,ER.v.currentTime+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?1:1/30)))}});
