
/* ---------- v2.68: Tech-Video – Schritt „Stil“ und fertiges Video ----------
   Projekt (Ableton/FL Studio) + Song-Stelle + deine Zeilen → 83_studio_bild.js malt. Hier: laden, einstellen, anhören, exportieren. */
const TV={ansicht:'strom',je:{},rg:{},seed:{},eigen:'#ff5a2b',text:1,vib:1,clips:[]},TV_GR={reel:[1080,1920],p45:[1080,1350],square:[1080,1080],l54:[1350,1080],landscape:[1920,1080],squash:[1920,1080],l43:[1440,1080],w219:[2560,1080]};
try{const a=JSON.parse(localStorage.getItem('tech2')||'{}');['ansicht','je','rg','seed','eigen','text','vib','name','clips'].forEach(k=>{if(a[k]!=null)TV[k]=a[k]});if(!localStorage.getItem('tech2')){const b=JSON.parse(localStorage.getItem('tech')||'{}');if(b.name)TV.name=b.name;if(b.text!=null)TV.text=b.text;if(b.clip)TV.clips=[b.clip]}}catch(e){}
if(!ST_ANS[TV.ansicht])TV.ansicht='strom';for(const k of['je','rg','seed'])if(!TV[k]||typeof TV[k]!=='object')TV[k]={};if(!Array.isArray(TV.clips))TV.clips=[];
// Farben merkt sich jeder Stil für sich: [Palette, Hell/Dunkel getauscht]
const tvFarb=k=>{const a=TV.je[k];return a&&ST_FARBEN[a[0]]?a:[ST_ANS[k].std,0]},tvPal=(k=TV.ansicht)=>{const[f,d]=tvFarb(k);return{ansicht:k,farbe:f,dreh:d,eigen:TV.eigen}};
/* Regler: Auswahl je Stil steht in ST_ANS; die langen Listen (Figuren, Formen, Strich) kommen von hier */
const TV_LISTE={figur:()=>[...Object.keys(RA_FIG).map(k=>[k,RA_FIG[k].n,'Menschen']),['text','Passend zum Text','Gegenstände'],...Object.keys(ST_FIG).concat('kristall').map(k=>[k,tvFigN(k),'Gegenstände']).sort((a,b)=>a[1].localeCompare(b[1],'de')),['keine','Keine Figur','']],
 form:()=>[...Object.keys(MI_FORM).map(k=>[k,MI_FORM[k].n]),['wechsel','Wechselt']],strich:()=>Object.entries(MI_STRICH)};
const tvFigN=k=>k==='kristall'?'Kristall':ST_FIG[k].n,tvWerte=r=>r[2]||(r[2]=TV_LISTE[r[0]]());
function tvRg(k=TV.ansicht){const o={},g=TV.rg[k]||{};for(const r of ST_ANS[k].rg){const W=tvWerte(r);o[r[0]]=W.some(w=>w[0]===g[r[0]])?g[r[0]]:W[0][0]}return o}
let TVN={};try{TVN=JSON.parse(localStorage.getItem('techNamen')||'{}')||{}}catch(e){}   // Name + Titel je Song
let TVS=null,TVD=null,TVT=null,tvKey='',tvSeq=0,tvT=0,tvLauf=null,tvZl=[],tvPend=null,tvOhne='',tvSchriftP=null;
const TV_ROLLE=[['drums:kick','Kick'],['drums:snare','Snare'],['drums:hat','Hi-Hat'],['drums:perc','Percussion'],['bass:','Bass'],['akkorde:','Akkorde'],['melodie:','Melodie'],['fx:','Effekt'],['stimme:','Stimme'],['aus:','Nicht zeigen']];
function tvMerk(){try{localStorage.setItem('tech2',JSON.stringify(TV));localStorage.setItem('techNamen',JSON.stringify(TVN))}catch(e){}}
const tvMsg=t=>{$('tvMsg').textContent=t||''};
// „Künstler - Titel V2.wav“ → Name und Titel vorausgefüllt
function tvNamen(){if(!song)return{name:'',titel:''};const n=song.name;if(TVN[n])return TVN[n];const x=n.replace(/\.[a-z0-9]{2,4}$/i,'').split(/\s+[-–—]\s+/),t=x.length>1?x.slice(1).join(' - '):x[0];return{name:x.length>1?x[0]:TV.name||'',titel:t.replace(/[\s_]+v\d+$/i,'')}}
function tvSchrift(){return tvSchriftP||(tvSchriftP=Promise.all([['rgt-text','geist'],['rgt-mono','geistmono'],['rgt-archivo','archivoc'],['rgt-serif','serif']].map(async([n,k])=>{const f=new FontFace(n,'url(/font/'+k+')',{weight:k==='serif'?'400':'100 900',...(k==='archivoc'?{stretch:'62% 125%'}:{})});await f.load();document.fonts.add(f)})).catch(e=>{tvSchriftP=null;throw e}))}
function tvWav(b){const v=new DataView(b);let q=12;while(q<b.byteLength-8&&v.getUint32(q,false)!==0x64617461)q+=8+v.getUint32(q+4,true);const n=(b.byteLength-q-8)>>2,l=new Float32Array(n),r=new Float32Array(n);for(let i=0,o=q+8;i<n;i++,o+=4){l[i]=v.getInt16(o,true)/32768;r[i]=v.getInt16(o+2,true)/32768}return{l,r,sr:44100}}
function tvSpitzen(){const d=song.buf.getChannelData(0),N=6000,p=new Float32Array(N);for(let i=0;i<d.length;i++){const j=Math.floor(i/d.length*N),v=Math.abs(d[i]);if(v>p[j])p[j]=v}const m=Math.max(...p)||1;return p.map(v=>v/m)}
function tvZeilen(){const sh=+$('capShift').value||0,C=capsFor===regKey()?capsClean():[];return C.map((c,i)=>{const W=capToks(c.t),ws=c.w&&c.w.length===W.length?c.w:W.map((x,j)=>c.s+(c.e-c.s)*j/W.length),nx=C[i+1];return{s:c.s+sh,e:c.e+sh,bis:Math.min(nx?nx.s:1e9,c.e+.35)+sh,w:W.map((x,j)=>({x,t:ws[j]+sh}))}})}
/* ---- v2.83 Gegenstand im Raum: passt zu einem Wort aus deinem Text. Erst zählt der Ausschnitt, dann der ganze Song und der Titel, sonst wächst ein Kristall, den nur dieser Song hat ---- */
let TVL={id:'',w:[]};
async function tvSongText(){const id=song.id;if(TVL.id===id)return;TVL={id,w:[]};try{const r=await api('/api/lyrics?id='+encodeURIComponent(id)+'&start=0&end='+song.an.dur);if(TVL.id===id)TVL.w=(r.lines||[]).flatMap(l=>String(l.t).split(/\s+/))}catch(e){TVL.id=''}}
// Welche Figur kommt in diesen Wörtern am deutlichsten vor? Häufige und handfeste Wörter („Auto“) schlagen lose verwandte („schnell“)
function tvFund(ws){const P={};ws.forEach(([x,g])=>{const k=stWortFigur(x);if(!k)return;const r=x.toLowerCase().replace(/[^\p{L}]/gu,''),i=ST_FIG[k].w.split(' ').indexOf(r),v=g/(1+.09*(i<0?6:i)),q=P[k]||(P[k]={k,p:0,b:0,x:''});q.p+=v;if(v>q.b){q.b=v;q.x=r}});return Object.values(P).sort((a,b)=>b.p-a.p)[0]||null}
function tvAuto(){const n=tvNamen(),t=n.titel.split(/\s+/);return tvFund(tvZl.flatMap(z=>z.w.map(q=>[q.x,1])))||tvFund(TVL.w.map(x=>[x,1]).concat(t.map(x=>[x,3])))||{k:'kristall',x:''}}
function tvZahl(){let s=7;for(const b of song.name)s=(s*31+b.codePointAt(0))%9973;return s}
function tvMotiv(k){if(!song||RA_FIG[k]||k==='keine')return null;if(k==='text'||!ST_FIG[k]&&k!=='kristall')k=tvAuto().k;return{k,seed:tvZahl(),wann:tvZl.flatMap(z=>z.w.filter(q=>stWortFigur(q.x)===k).map(q=>q.t))}}
// seed: jeder Song und jede Stelle bewegt sich von selbst anders, „Würfeln“ zählt weiter
function tvOpt(k=TV.ansicht){const n=tvNamen(),rg=tvRg(k);return{...tvPal(k),rg,seed:(tvZahl()+Math.round((song.start||0)*7)+97*(TV.seed[k]||0))%9973,text:TV.text,vib:TV.vib,name:n.name,titel:n.titel,zeilen:tvZl,motiv:k==='raum'?tvMotiv(rg.figur):null,film:k==='spur'?tvFilm():null}}
const tvBereit=()=>!!(TVD&&song&&tvKey===regKey());
function tvBau(){if(!TVT)return;TVD=stDaten(TVS,song.start,song.end,TVT,TVT.spitzen,song.an.dur,{bpm:curBpm(),downs:song.an.downs});TVD.id=tvBauNr++ +'/'+tvKey}
let tvBauNr=1;

/* ---- Schritt öffnen: Text, Projekt und Ton zur Song-Stelle holen ---- */
async function tvSetup(){if(!song){goStep('song');return}const k=regKey(),me=++tvSeq,id=song.id;$('tvStage').classList.toggle('laedt',k!==tvKey);if(k!==tvKey){tvStop();tvT=0;tvMsg('Lade …')}tvUI();
 try{if(tvPend){const f=tvPend;tvPend=null;await tvDatei(f,true)}if(me!==tvSeq)return;if(k!==capsFor)await memLoad();await tvSongText();
  if(k!==tvKey||!TVT){const vor=Math.min(song.start,2.5),[S,b]=await Promise.all([api('/api/studio',{song:id}),fetch('/api/studio/ton?id='+encodeURIComponent(id)+'&a='+(song.start-vor)+'&b='+(song.end+.5)).then(r=>{if(!r.ok)throw Error('Ton nicht lesbar');return r.arrayBuffer()}),tvSchrift()]);
   if(me!==tvSeq||!song||regKey()!==k)return;TVS=S&&S.projekt?S:null;TVT=Object.assign(tvWav(b),{vor,spitzen:tvSpitzen()});tvKey=k;tvBau()}
  if(me!==tvSeq)return;tvZl=tvZeilen();tvMsg('');$('tvStage').classList.remove('laedt');tvUI();tvBilder();uBase('studio')}
 catch(e){if(me===tvSeq){tvMsg('Ging nicht: '+(e.message||e));$('tvStage').classList.remove('laedt')}}}
async function tvDatei(f,still){if(!song){tvPend=f;if(TAB!=='studio')setTab('studio');goStep('song');uToast('Jetzt noch den fertigen Song wählen');return}
 if(TAB!=='studio')setTab('studio');if(STEP!=='studio'&&!still){tvPend=f;goStep('studio');return}
 tvStop();tvMsg('Lese '+f.name+' …');$('tvDrop').classList.add('laedt');const id=song.id;let r;
 try{r=await(await fetch('/api/studio/datei',{method:'POST',headers:{'X-Song':encodeURIComponent(id),'X-Filename':encodeURIComponent(f.name),'X-Bpm':String(song.an.ai?song.an.bpm:0)},body:f})).json()}catch(e){r={error:'Hochladen ging nicht.'}}
 $('tvDrop').classList.remove('laedt');if(!song||song.id!==id)return;if(r.error){tvMsg(r.error);uToast(r.error);return}
 TVS=r;tvOhne='';tvMsg('');if(TVT&&tvKey===regKey())tvBau();tvUI();tvBilder()}

/* ---- Clips für „Spur“: ein oder mehrere eigene Videos, geschnitten auf den Takt. Dazu die Stellen, die der Server in jedem Clip verfolgt hat ---- */
const tvFilmQ=new Map();let tvFilmB=null,tvClipBusy=false,tvClipWill=-1,tvClips=null,tvLadeP=null;
const tvClipFuer=()=>TV.ansicht==='spur',tvDa=()=>TV.clips.map(id=>tvFilmQ.get(id)).filter(q=>q&&q.q),tvClipAn=()=>tvClipFuer()&&tvDa().length>0;
function tvClipLaden(){return tvLadeP||(tvLadeP=(async()=>{for(const id of[...TV.clips]){if(tvFilmQ.has(id))continue;const Q={id,q:null,P:null};tvFilmQ.set(id,Q);
  try{const r=await api('/api/studio/clip',{id});if(r.error)throw Error(r.error);const q=new MotorQuelle(r.url,r.ix);if(!await q.geht())throw Error('Dieses Video lässt sich hier nicht lesen');Q.q=q;tvMsg('Sucht Stellen im Clip …');Q.pp=api('/api/studio/punkte',{id}).then(p=>{if(p&&p.F)Q.P=p;tvMsg('');tvMal();tvBilder()}).catch(()=>tvMsg(''))}
  catch(e){tvFilmQ.delete(id);TV.clips=TV.clips.filter(x=>x!==id);tvMerk();tvMsg('Clip ging nicht: '+(e.message||e));tvClipUI()}}
 await tvClipBild(tvT);tvMal();tvBilder()})().finally(()=>{tvLadeP=null}))}
// Welcher Clip läuft zur Zeit t, seit wann, welches Bild? Geschnitten wird auf der Eins; jede Einstellung beginnt an einer anderen Stelle, am Ende läuft sie rückwärts weiter
function tvSchnitt(t){const L=tvDa();if(!L.length)return null;const D=TVD,je=+tvRg('spur').schnitt,O=(tvZahl()+97*(TV.seed.spur||0))%997,T=D.takt||2;let nr=0,a=0;if(je){const v=D.takte.filter(x=>x.t<=t+.001&&(x.n-1)%je===0&&x.t>T*.4);nr=v.length;if(nr)a=v[nr-1].t}
 const Q=L[(nr+O)%L.length],q=Q.q,n=Math.min(q.n,Math.round(q.fps*60)),lang=Math.min(n,Math.ceil((je?je*T:D.L)*q.fps)),s=Math.floor(stRnd(nr*3.7+O)*Math.max(0,n-lang)),i=z=>{let x=Math.floor((z-a)*q.fps+.001),m=n-1-s;if(m<1)return s;x=((x%(2*m))+2*m)%(2*m);return s+(x>m?2*m-x:x)};return{Q,nr,a,i}}
// Bild zum Zeitpunkt t holen und hinstellen (im Export wartet jedes Bild darauf)
async function tvClipBild(t){const S=tvSchnitt(t);if(!S)return;const i=S.i(t),Q=S.Q;if(tvFilmB&&tvFilmB.Q===Q&&tvFilmB.i===i)return;const f=await Q.q.einzel(i);if(!f)return;const w=f.displayWidth,h=f.displayHeight,k=Math.min(1,1920/Math.max(w,h)),cv=tvFilmB&&tvFilmB.cv||document.createElement('canvas');stLein(cv,Math.round(w*k),Math.round(h*k));cv.getContext('2d').drawImage(f,0,0,cv.width,cv.height);f.close();tvFilmB={Q,i,cv}}
/* Für den Stil: Bild, Nummer der Einstellung und verfolgte Stellen. punkte(t0, t, z, gut) = die Stelle, die der Ton von t0 gewählt hat, da, wo sie jetzt ist: [x, y, Nummer], 0 … 1 */
function tvFilm(){if(!tvDa().length)return null;return t=>{const S=tvSchnitt(t),P=S.Q.P,B=tvFilmB;if(!B)return null;return{cv:B.cv,nr:S.nr,seit:t-S.a,punkte:P?(t0,t1,z,gut)=>{const F=P.F[Math.min(P.F.length-1,S.i(Math.max(S.a,t0)))]||[],K=F.filter(p=>gut(p[1],p[2]));if(K.length<4)return null;const id=K[Math.floor(stRnd(z+.6)*K.length)][0];let i=S.i(t1);const zu=S.i(Math.max(S.a,t0));for(let k=0;k<90;k++){const p=(P.F[Math.min(P.F.length-1,i)]||[]).find(p=>p[0]===id);if(p)return[p[1],p[2],id];if(i===zu)break;i+=i<zu?1:-1}return null}:null}}}
// Vorschau: immer nur eine Anfrage, danach das neueste Bild
async function tvClipNach(t){if(!tvClipAn())return;tvClipWill=t;if(tvClipBusy)return;tvClipBusy=true;try{while(tvClipWill>=0&&tvClipAn()){const z=tvClipWill;tvClipWill=-1;const v=tvFilmB;await tvClipBild(z);if(!tvLauf&&tvFilmB!==v)tvMal()}}catch(e){}finally{tvClipBusy=false}}
function tvClipUI(){const an=tvClipFuer(),L=$('tvClips');$('tvClipBox').hidden=!an;if(!an)return;if(!tvClips){tvClips=[];api('/api/own').then(r=>{tvClips=r.clips||[];const w=TV.clips.filter(id=>tvClips.some(c=>c.id===id));if(w.length!==TV.clips.length){TV.clips=w;tvMerk()}tvClipUI()}).catch(()=>{tvClips=null});return}
 const sig=tvClips.map(c=>c.id).join();if(L.dataset.sig!==sig){L.dataset.sig=sig;L.innerHTML='';tvClips.forEach(c=>{const b=document.createElement('button');b.type='button';b.dataset.v=c.id;b.title=(c.page||c.term||'').replace(/^Datei: /,'');b.setAttribute('aria-label',b.title);if(c.thumb){const i=new Image();i.alt='';i.loading='lazy';i.src=c.thumb;b.appendChild(i)}else b.textContent=c.term;const n=document.createElement('b');b.appendChild(n);b.onclick=()=>tvSetz({clips:TV.clips.includes(c.id)?TV.clips.filter(x=>x!==c.id):TV.clips.concat(c.id).slice(-6)},'Clip');L.appendChild(b)})}
 L.hidden=!tvClips.length;$('tvClipH').hidden=TV.clips.length>0;L.querySelectorAll('button').forEach(b=>{const i=TV.clips.indexOf(b.dataset.v);b.classList.toggle('on',i>=0);b.setAttribute('aria-pressed',i>=0);b.lastElementChild.textContent=i>=0?i+1:''});if(TV.clips.some(id=>!tvFilmQ.has(id)))tvClipLaden()}

/* ---- Regler des Stils ---- */
function tvRegler(){const B=$('tvReg'),k=TV.ansicht,g=tvRg();if(B.dataset.k!==k){B.dataset.k=k;B.innerHTML='';for(const r of ST_ANS[k].rg){const W=tvWerte(r),d=document.createElement('div'),h=document.createElement('h3');h.textContent=r[1];d.dataset.r=r[0];d.appendChild(h);const setz=v=>{if(tvRg()[r[0]]!==v)tvSetz({rg:{...TV.rg,[k]:{...TV.rg[k],[r[0]]:v}}},r[1])};
   if(r[0]==='figur'){const S=document.createElement('select');S.setAttribute('aria-label',r[1]);let G=null;W.forEach(([v,n,gr])=>{const o=new Option(n,v);if(gr){if(!G||G.label!==gr){G=document.createElement('optgroup');G.label=gr;S.appendChild(G)}G.appendChild(o)}else S.appendChild(o)});S.onchange=()=>setz(S.value);d.appendChild(S)}
   else{const S=document.createElement('div');S.className=r[0]==='form'?'tvForm':'tvWahl';W.forEach(([v,n])=>{const b=document.createElement('button');b.type='button';b.dataset.v=v;if(r[0]==='form')b.appendChild(document.createElement('canvas'));const t=document.createElement('span');t.textContent=n;b.appendChild(t);b.onclick=()=>setz(v);S.appendChild(b)});d.appendChild(S)}B.appendChild(d)}}
 for(const r of ST_ANS[k].rg){const d=B.querySelector('[data-r="'+r[0]+'"]');d.hidden=!!r[3]&&!r[3](g);const S=d.querySelector('select');if(S){S.value=g[r[0]];const a=tvAuto(),o=[...S.options].find(o=>o.value==='text');if(o)o.text='Passend zum Text: '+tvFigN(a.k)+(a.x&&a.x!==tvFigN(a.k).toLowerCase()?' („'+a.x+'“)':'')}d.querySelectorAll('button').forEach(b=>{const an=b.dataset.v===g[r[0]];b.classList.toggle('on',an);b.setAttribute('aria-pressed',an)})}}
// Würfeln: neue Farben, neue Regler, neue Bewegung. Clips, Text und Format bleiben
function tvWuerfel(){const k=TV.ansicht,z=L=>L[Math.floor(Math.random()*L.length)],g={},alt=tvRg();for(const r of ST_ANS[k].rg){let W=tvWerte(r).map(w=>w[0]);if(r[0]==='namen'){g.namen=alt.namen;continue}if(r[0]==='figur')W=[...Object.keys(RA_FIG),...Object.keys(RA_FIG),'text','text','keine'];if(r[0]==='form')W=W.filter(w=>w!==alt.form);g[r[0]]=z(W)}
 const P=Object.keys(ST_FARBEN).filter(f=>f!=='eigen'&&f!==tvFarb(k)[0]);tvSetz({rg:{...TV.rg,[k]:g},je:{...TV.je,[k]:[z(P),Math.random()<.22?1:0]},seed:{...TV.seed,[k]:(TV.seed[k]||0)+1}},'Würfeln')}

/* ---- Bedienfeld ---- */
function tvUI(){if(!song)return;const pr=TVS&&TVS.projekt,frei=!pr&&tvOhne!==song.id,n=tvNamen();$('tvDrop').hidden=!frei||$('tvStage').classList.contains('laedt');$('tvPlayer').hidden=frei;$('p-studio').classList.toggle('leer',frei);
 $('tvProj').hidden=!pr;$('tvLade').hidden=!!pr;
 if(pr){const lg=TVS.lage||{},an=pr.spuren.filter(s=>s.rolle!=='aus').length;$('tvPn').textContent=TVS.datname||pr.name;$('tvPi').textContent=(pr.app||'')+' · '+String(Math.round(pr.bpm*10)/10).replace('.',',')+' BPM · '+an+' Spuren';
  const ok=lg.sicher||lg.hand;$('tvPs').textContent=lg.hand?'Von Hand verschoben':lg.sicher?'✓ Liegt genau auf dem Song':'⚠ Nicht sicher, ob es genau passt. Hör rein und verschieb es.';$('tvPs').classList.toggle('warn',!ok);if(!ok)$('tvLage').open=true;
  $('tvOff').textContent=Math.abs(lg.off||0)<.005?'±0':(lg.off>=0?'+':'−')+Math.abs(lg.off||0).toFixed(2).replace('.',',')+' s';tvSpuren()}
 document.querySelectorAll('#tvAns button').forEach(b=>{b.classList.toggle('on',b.dataset.v===TV.ansicht)});
 document.querySelectorAll('#tvFmt button').forEach(b=>b.classList.toggle('on',b.dataset.v===(VFMT==='squash'?'landscape':VFMT)));const[fa,dr]=tvFarb(TV.ansicht);document.querySelectorAll('#tvFarbe button').forEach(b=>{const an=b.dataset.v===fa;b.classList.toggle('on',an);b.setAttribute('aria-pressed',an);tvStreif(b.firstElementChild,b.dataset.v,an?dr:0)});$('tvEigen').hidden=fa!=='eigen';if(document.activeElement!==$('tvEigen'))$('tvEigen').value=TV.eigen;
 [['tvText','text'],['tvVib','vib']].forEach(([i,k])=>document.querySelectorAll('#'+i+' button').forEach(b=>b.classList.toggle('on',+b.dataset.v===+TV[k])));
 $('tvTh').hidden=!(TV.text&&!tvZl.length&&tvBereit());if(document.activeElement!==$('tvName'))$('tvName').value=n.name;if(document.activeElement!==$('tvTitel'))$('tvTitel').value=n.titel;
 tvClipUI();tvRegler();tvGroesse();tvMal();renderStepper()}
function tvStreif(el,k,d){const[a,b,c,e]=stPalette(k,d,TV.eigen).F;el.style.background=k==='schwarz'||k==='weiss'?`linear-gradient(90deg,${a} 0 62%,${c} 62% 86%,${e} 86%)`:`linear-gradient(90deg,${a},${b} 45%,${c} 82%,${e} 82%)`}
function tvSetz(o,lab){Object.assign(TV,o);tvMerk();uPush({k:'set',el:'Tech '+Object.keys(o)[0],v:Object.values(o)[0],where:'Stil'});tvUI();tvBilder();uSync('studio',lab)}
function tvSpuren(){const L=$('tvSp'),pr=TVS.projekt;L.innerHTML='';pr.spuren.forEach(s=>{const d=document.createElement('div'),n=document.createElement('span'),w=document.createElement('select');d.className='tvSp';n.textContent=s.name;n.title=s.name+(s.noten.length?' · '+s.noten.length+' Töne':'');w.setAttribute('aria-label','Was ist '+s.name);
  const v=s.rolle+':'+(s.rolle==='drums'?s.art||'perc':'');TV_ROLLE.forEach(([k,t])=>w.add(new Option(t,k,false,k===v)));w.onchange=async()=>{const r=await api('/api/studio',{song:song.id,rollen:{[s.id]:w.value}});if(r&&r.projekt){TVS=r;tvBau();tvMal();tvBilder()}};d.append(n,w);L.appendChild(d)})}
let tvOffT=0;function tvSchieb(d){if(!TVS||!TVD)return;const lg=TVS.lage,off=d===null?(TVS.auto||lg).off:+(lg.off+d).toFixed(3);TVS.lage=Object.assign({},lg,{off,hand:d===null?0:1});tvBau();tvUI();clearTimeout(tvOffT);const id=song.id;tvOffT=setTimeout(()=>{api('/api/studio',{song:id,off,auto:d===null?1:0}).catch(()=>{});tvBilder()},400)}

/* ---- Vorschau ---- */
function tvGroesse(){const st=$('tvStage'),[W,H]=TV_GR[VFMT]||TV_GR.reel,cv=$('tvCv'),sw=st.clientWidth,sh=st.clientHeight;if(!sw||!sh)return;const k=Math.min(sw/W,sh/H),w=Math.floor(W*k),h=Math.floor(H*k),d=Math.min(2,devicePixelRatio||1),z=Math.min(1,k*d);
 cv.style.width=w+'px';cv.style.height=h+'px';const a=Math.round(W*z),b=Math.round(H*z);if(cv.width!==a||cv.height!==b){cv.width=a;cv.height=b}}
function tvMal(){if(!tvBereit()||STEP!=='studio')return;const cv=$('tvCv');try{stMale(cv.getContext('2d'),cv.width,cv.height,tvT,TVD,tvOpt())}catch(e){tvMsg('Dieser Stil geht hier nicht: '+(e.message||e));if(!tvMal.f){tvMal.f=1;api('/api/motor/log',{m:'Tech-Video '+TV.ansicht+': '+(e.message||e)}).catch(()=>{})}}tvLeiste();tvClipNach(tvT)}
function tvLeiste(){const cv=$('tvZl'),w=cv.clientWidth,h=cv.clientHeight,d=devicePixelRatio||1;if(!w)return;if(cv.width!==Math.round(w*d)||cv.height!==Math.round(h*d)){cv.width=Math.round(w*d);cv.height=Math.round(h*d);cv._b=null}
 const c=cv.getContext('2d'),L=TVD.L,k=tvKey+w+(TVS?TVS.lage.off:'')+tvZl.length;if(!cv._b||cv._k!==k){cv._k=k;const b=cv._b=document.createElement('canvas');b.width=cv.width;b.height=cv.height;const g=b.getContext('2d');g.scale(d,d);TVD.takte.forEach(q=>{if(q.t>=0&&q.t<L){g.fillStyle=(q.n-1)%4?'rgba(255,255,255,.08)':'rgba(255,255,255,.22)';g.fillRect(q.t/L*w,0,1,h)}});
   const T=TVT,n=Math.floor(w/3);g.fillStyle='#8d95b8';for(let i=0;i<n;i++){let m=0;const a=Math.floor((T.vor+i/n*L)*T.sr),e=Math.min(T.l.length,Math.floor((T.vor+(i+1)/n*L)*T.sr));for(let j=a;j<e;j+=24)m=Math.max(m,Math.abs(T.l[j]));const y=Math.max(2,m*(h-16));g.fillRect(i*3,(h-y)/2-2,2,y)}
   g.fillStyle='#4ade80';tvZl.forEach(z=>g.fillRect(z.s/L*w,h-4,Math.max(2,(z.e-z.s)/L*w-1),3))}
 c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,cv.width,cv.height);c.drawImage(cv._b,0,0);c.fillStyle='#ffd60a';c.fillRect(Math.min(cv.width-2*d,tvT/L*cv.width),0,2*d,cv.height);$('tvUhr').textContent=erUhr(tvT)+' / '+erUhr(L)}
// kleine Bilder der Ansichten: dein Song, deine Farben, eine Stelle, an der etwas los ist
let tvBT=0;function tvBilder(){clearTimeout(tvBT);tvBT=setTimeout(async()=>{if(!tvBereit()||STEP!=='studio')return;const[W,H]=TV_GR[VFMT]||TV_GR.reel,quer=W>H*1.05,b=quer?300:170,h=Math.round(b*H/W),me=tvBT,T=TVD.toene.filter(n=>n.t>.5&&n.t<TVD.L-1).map(n=>n.t),t=T.length?T[Math.floor(T.length*.4)]+.09:TVD.L*.4;$('tvAns').classList.toggle('quer',quer);
  const mal=(cv,w,h,k,rg)=>{cv.width=w;cv.height=h;const o=Object.assign(tvOpt(k),{klein:1});if(rg)o.rg={...o.rg,...rg};try{stMale(cv.getContext('2d'),w,h,t,TVD,o)}catch(e){}},weiter=()=>me===tvBT&&tvBereit()&&!tvLauf;
  for(const x of $('tvAns').children){if(!weiter()){if(tvLauf)tvBilder();return}mal(x.firstElementChild,b,h,x.dataset.v);await new Promise(r=>setTimeout(r,0))}
  // jede Form der Midi-Art als kleines Bild, ohne Text
  for(const x of document.querySelectorAll('#tvReg .tvForm button')){if(!weiter()){if(tvLauf)tvBilder();return}mal(x.firstElementChild,132,132,'midi',{form:x.dataset.v});await new Promise(r=>setTimeout(r,0))}},160)}
function tvStop(){const l=tvLauf;tvLauf=null;if(l){if(l.n>30){const s=(performance.now()-l.p0)/1000;ev('tech_vorschau',{ansicht:TV.ansicht,proSek:Math.round(l.n/s),laengsteMs:Math.round(l.ma),ton:+(l.src.context.currentTime-l.c0).toFixed(2),uhr:+s.toFixed(2)})}cancelAnimationFrame(l.raf);try{l.src.onended=null;l.src.stop()}catch(e){}}$('tvPlay').classList.remove('spielt')}
function tvPlay(){if(tvLauf){tvStop();tvMal();return}if(!tvBereit())return;const A=ac();A.resume();if(!TVT.buf){const b=TVT.buf=A.createBuffer(2,TVT.l.length,TVT.sr);b.copyToChannel(TVT.l,0);b.copyToChannel(TVT.r,1)}
 if(tvT>=TVD.L-.05)tvT=0;const me=tvLauf={n:0,ma:0,p0:performance.now()},s=me.src=A.createBufferSource(),t0=tvT,L=TVD.L;s.buffer=TVT.buf;s.connect(A.destination);const w0=A.currentTime+.03,lat=Math.min(.5,(A.outputLatency||0)+(A.baseLatency||0));s.start(w0,TVT.vor+t0,L-t0);
 s.onended=()=>{if(tvLauf!==me)return;tvStop();tvT=0;tvPlay()};$('tvPlay').classList.add('spielt');me.c0=A.currentTime;let lz=me.p0;const lauf=()=>{if(tvLauf!==me)return;const jz=performance.now();me.ma=Math.max(me.ma,jz-lz);lz=jz;me.n++;if(!tvBereit()){tvStop();return}tvT=Math.max(t0,Math.min(L-.001,t0+A.currentTime-w0-lat));tvMal();me.raf=requestAnimationFrame(lauf)};lauf()}
(()=>{const cv=$('tvZl');let zieh=null;const geh=e=>{const r=cv.getBoundingClientRect();tvT=Math.max(0,Math.min(TVD.L-.01,(e.clientX-r.left)/r.width*TVD.L));tvMal()};
 cv.addEventListener('pointerdown',e=>{if(!tvBereit())return;zieh={an:!!tvLauf};tvStop();cv.setPointerCapture(e.pointerId);geh(e)});cv.addEventListener('pointermove',e=>{if(zieh)geh(e)});const aus=()=>{if(!zieh)return;const z=zieh;zieh=null;if(z.an)tvPlay()};cv.addEventListener('pointerup',aus);cv.addEventListener('pointercancel',aus);
 new ResizeObserver(()=>{if(STEP==='studio')requestAnimationFrame(()=>{tvGroesse();if(!tvLauf)tvMal()})}).observe($('tvStage'))})();

/* ---- Knöpfe ---- */
Object.entries(ST_ANS).forEach(([k,n])=>{const b=document.createElement('button');b.type='button';b.dataset.v=k;b.innerHTML='<canvas width="10" height="10"></canvas><span></span>';b.lastElementChild.textContent=n.n;b.onclick=()=>tvSetz({ansicht:k},'Stil');$('tvAns').appendChild(b)});
VFMTS.filter(x=>x[0]!=='squash').forEach(([k,l,ar,n])=>{const b=document.createElement('button');b.type='button';b.dataset.v=k;b.textContent=l;b.title=n;b.onclick=()=>{VFMT=k;try{localStorage.setItem('vfmt',k)}catch(e){}vfUI();uPush({k:'set',el:'Format',v:k,where:'Stil'});tvUI();tvBilder();uSync('studio','Format')};$('tvFmt').appendChild(b)});
Object.entries(ST_FARBEN).forEach(([k,f])=>{const b=document.createElement('button');b.type='button';b.dataset.v=k;b.innerHTML='<i></i><span></span>';b.lastElementChild.textContent=f.n;b.onclick=()=>{if(tvFarb(TV.ansicht)[0]!==k)tvSetz({je:{...TV.je,[TV.ansicht]:[k,0]}},'Farben')};$('tvFarbe').appendChild(b)});
[['tvText','text','Text'],['tvVib','vib','Bewegung']].forEach(([i,k,n])=>document.querySelectorAll('#'+i+' button').forEach(b=>b.onclick=()=>tvSetz({[k]:+b.dataset.v},n)));
$('tvClipF').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;tvMsg('„'+f.name+'“ wird vorbereitet …');let j;try{j=await(await fetch('/api/own',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name)},body:f})).json()}catch(x){j={error:'Hochladen hat nicht geklappt.'}}tvMsg(j.error||'');if(j.clip){tvClips=[j.clip].concat((tvClips||[]).filter(c=>c.id!==j.clip.id));tvSetz({clips:TV.clips.filter(x=>x!==j.clip.id).concat(j.clip.id).slice(-6)},'Clip')}};
['tvName','tvTitel'].forEach(i=>{$(i).addEventListener('input',()=>{if(!song)return;const n=TVN[song.name]={name:$('tvName').value,titel:$('tvTitel').value};if(i==='tvName')TV.name=n.name;tvMerk();if(!tvLauf)tvMal()});$(i).addEventListener('change',()=>uSync('studio','Name'))});
$('tvTausch').onclick=()=>{const[f,d]=tvFarb(TV.ansicht);tvSetz({je:{...TV.je,[TV.ansicht]:[f,d?0:1]}},'Farben')};$('tvWurf').onclick=tvWuerfel;
$('tvEigen').oninput=()=>{TV.eigen=$('tvEigen').value;if(!tvLauf)tvMal()};$('tvEigen').onchange=()=>tvSetz({eigen:$('tvEigen').value},'Farbe');
$('tvPlay').onclick=tvPlay;$('tvThB').onclick=()=>goStep('text');$('tvOhneB').onclick=()=>{tvOhne=song.id;tvUI();tvBilder()};
document.querySelectorAll('.tvFile').forEach(x=>x.onchange=e=>{const f=e.target.files[0];e.target.value='';if(f)tvDatei(f)});
$('tvWeg').onclick=async()=>{tvStop();await api('/api/studio',{song:song.id,weg:1});TVS=null;tvBau();tvUI();tvBilder()};
document.querySelectorAll('#tvLage button').forEach(b=>b.onclick=()=>{const v=b.dataset.d,T=TVD?TVD.takt:2;tvSchieb(v==='auto'?null:v.endsWith('T')?parseFloat(v)*T:v.endsWith('S')?parseFloat(v)*T/(TVD?TVD.zaehler:4):+v)});

/* ---- Fertiges Video: jedes Bild mit derselben Funktion wie in der Vorschau ---- */
async function tvGo(){if(!song){goStep('song');return}if(!tvBereit()){tvSetup();return}tvStop();$('navNext').disabled=true;await timingReady();if(tvClipFuer()&&TV.clips.length){if(tvLadeP||!tvClipAn())await tvClipLaden();await Promise.race([Promise.all(tvDa().map(q=>q.pp)),mWarte(40000)])}$('navNext').disabled=false;if(STEP!=='studio')return;tvZl=tvZeilen();memSave(true);
 if(TVD.L>180){tvMsg('Höchstens 3 Minuten. Kürz den Ausschnitt im Schritt „Song“.');return}
 const O=tvOpt(),D=TVD;O.fest=1;const S={id:song.id,start:song.start,end:song.end,name:song.name},C=TV.text?capsClean():[],an=TV.ansicht,fm=VFMT;$('log').textContent='';$('barI').style.width='0';busyUI('Malt dein Tech-Video …');let z='',e=null;
 try{e=await tvExport(D,O,fm,(t,p)=>{if(t!==z){z=t;$('log').textContent=t;const x=$('stage').querySelector('.empty span');if(x)x.textContent=t}$('barI').style.width=p+'%'})}catch(x){api('/api/motor/log',{m:'Tech-Video ging nicht: '+(x.message||x)}).catch(()=>{});if(jobRun)jobNein('Das Video ließ sich hier nicht bauen ('+(x.message||x)+').');return}
 if(!e||!jobRun)return;const r=await api('/api/studio/bauen',Object.assign(e,{song:S,fmt:fm,ansicht:an,farbe:O.farbe,dreh:O.dreh,text:O.text,titel:O.titel,regler:O.rg,clips:O.film?TV.clips:[],captions:C}));if(r.error)return jobNein(r.error);jobGo(r.id)}
// kleines Bild der Leinwand (Flächenmittel) zum Vergleich mit der fertigen Datei
function tvKlein(cv,w,h){let q=cv;while(q.width>=w*2&&q.height>=h*2){const k=document.createElement('canvas');k.width=Math.max(w,q.width>>1);k.height=Math.max(h,q.height>>1);k.getContext('2d').drawImage(q,0,0,k.width,k.height);q=k}const k=document.createElement('canvas');k.width=w;k.height=h;const g=k.getContext('2d');g.drawImage(q,0,0,w,h);return btoa(String.fromCharCode(...g.getImageData(0,0,w,h).data.filter((v,i)=>i%4<3)))}
async function tvExport(D,O,fm,say){for(const nur of['','voll']){const e=await tvExportWache(D,O,fm,say,nur);if(!e)return null;
  // v2.80: Zeigt die Datei dasselbe wie die Vorschau? Sonst einmal auf dem anderen Weg, danach lieber eine Meldung als ein kaputtes Video
  say('Prüft das Video …',92);const r=await api('/api/studio/pruefen',e);if(!jobRun)return null;if(r.ok){delete e.probe;return e}api('/api/motor/log',{m:'Tech-Video '+fm+' weicht ab: '+r.ab+(nur?' (Leinwand)':' (erster Weg)')}).catch(()=>{});if(!nur&&e.voll)break}throw Error('das Bild kommt hier verzerrt an, schick mir bitte den Bericht')}
async function tvExportWache(D,O,fm,say,nur){const me=MM.ex={z:performance.now()},w=setInterval(()=>{if(performance.now()-me.z>30000)me.fest(Error('Export bleibt stehen'))},1000);
 try{return await Promise.race([tvExportLauf(me,D,O,fm,say,nur),new Promise((_,x)=>me.fest=x)])}finally{clearInterval(w);if(MM.ex===me)MM.ex=null}}
async function tvExportLauf(me,D,O,fm,say,nur){if(typeof VideoEncoder==='undefined')throw Error('dafür braucht es macOS 13.3 oder neuer');const[W,H]=TV_GR[fm],fps=60,N=Math.round(D.L*fps),t0=performance.now(),stopp=()=>MM.ex!==me;let enc=null,bu=null;
 try{say('Bereitet vor …',1);await tvSchrift();tvClipWill=-1;while(O.film&&tvClipBusy)await mWarte(20);const weg=nur||await mmFarbWeg(),pn=[.1,.5,.9].map(x=>Math.floor(x*(N-1))),ph=Math.max(8,Math.round(54*H/W)),pb=[],cfg=await MotorKodierer.cfg(W,H,fps);cfg.bitrate=Math.round(W*H*fps*.16);if(stopp())return null;
  bu=new MiniBuehne(W,H);const g=bu.g,x=bu.tex(g.NEAREST),cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d',{alpha:false});enc=new MotorKodierer(W,H,fps,cfg);
  for(let i=0;i<N;i++){if(stopp())return null;if(O.film)await tvClipBild(i/fps);stMale(c,W,H,i/fps,D,O);if(pn.includes(i))pb.push([i,tvKlein(cv,54,ph)]);if(bu.tot)throw Error('Grafikchip weg');for(const q of bu.belegt)bu.frei[q.k].push(q);bu.belegt=[];
   if(weg==='begrenzt'){g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,x);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,cv);await enc.rein(mmYuvBild(bu,{x},i,fps),i)}else await enc.rein(new VideoFrame(cv,mmZeiten(i,fps)),i);
   me.z=performance.now();if(i%6===0){const s=(me.z-t0)/1000,rest=s/(i+1)*(N-i-1);say('Malt die Bilder … '+Math.round(100*i/N)+' %'+(s>4&&rest>6?' · noch '+Math.ceil(rest)+' s':''),2+88*i/N);await mWarte(0)}}
  say('Speichert …',91);const roh=await enc.fertig();if(stopp())return null;return{probe:{w:54,h:ph,b:pb},roh,fps,n:N,voll:weg==='begrenzt'?0:enc.farbraum==='begrenzt'?0:1,sek:+((performance.now()-t0)/1000).toFixed(1)}}
 finally{if(enc)enc.weg();if(bu){const l=bu.g.getExtension('WEBGL_lose_context');if(l)l.loseContext()}}}
