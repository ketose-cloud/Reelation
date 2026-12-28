/* ---------- v2.95: Effekt-Punkte selbst setzen ----------
   Beim Setzen läuft das Video ohne Effekte (klein, mit Song und Text), jeder Punkt liegt als eigenes kurzes Video darüber. So ist jede Änderung nach
   ein, zwei Sekunden zu sehen; in voller Größe gerechnet wird erst bei „Übernehmen“. Punkt = {m: Bild, n: Bilder ab da, a: Effekt, c: Farbe/Art}. */
const PK_VOR=4,pkArt=(P,q)=>P.arten.find(x=>x.a===q.a&&(q.a!=='akzente'||x.c===q.c));
const pkF=q=>q.a==='akzente'&&q.m>=PK_VOR?q.m-PK_VOR:q.m,pkB=q=>q.m+q.n,pkKey=q=>[q.m,q.n,q.a,q.c||''].join('|');
const pkStand=P=>JSON.stringify([...P.p].sort((x,y)=>x.m-y.m).map(q=>[q.m,q.n,q.a,q.c])),pkNeu=me=>!!(me.pk&&pkStand(me.pk)!==me.pk.war);
// wie lange ein großer Effekt dauert: bis zu einem Schlag oder Schnitt, etwa anderthalb Sekunden
function pkLang(P,m,a,c){if(a==='akzente')return P.arten.find(x=>x.a===a&&x.c===c).l;const bis=P.fremd.find(x=>x-m>=24)||P.N,x=[...P.beats,...P.F,P.N].filter(b=>b>=m+26&&b<=m+66&&b<=bis),e=x.length?x.reduce((p,b)=>Math.abs(b-m-45)<Math.abs(p-m-45)?b:p):Math.min(bis,m+45);return Math.max(12,(P.N-e<10?P.N:e)-m)}
function pkPlatz(P,q){let von=0,bis=P.N;for(const x of P.p)if(x!==q){if(x.m<q.m)von=Math.max(von,pkB(x));else bis=Math.min(bis,pkF(x))}return[von,bis]}
// passt q an seine Nachbarn an; false = kein Platz
function pkPasst(P,q){const[von,bis]=pkPlatz(P,q);if(pkF(q)<von||q.m<0)return false;if(pkB(q)>bis){if(q.a==='akzente'||bis-q.m<12)return false;q.n=bis-q.m}return true}
function pkFang(P,m,r){let b=null;for(const x of P.F)if(Math.abs(x-m)<=r&&(b===null||Math.abs(x-m)<Math.abs(b-m)))b=x;if(b===null)for(const x of P.beats)if(Math.abs(x-m)<=r*.7&&(b===null||Math.abs(x-m)<Math.abs(b-m)))b=x;return b===null?m:b}
function pkMerk(P){P.zur.push(JSON.stringify([P.p,P.sel]));if(P.zur.length>60)P.zur.shift()}
function pkZurueck(){const P=ER&&ER.pk;if(!P||!P.zur.length)return;[P.p,P.sel]=JSON.parse(P.zur.pop());pkMal();pkRechne()}
async function pkAuf(m){const me=ER;if(!me||me.pk||me.pkAuf)return;me.pkAuf=true;const d=$('wirkSetz');d.disabled=true;d.textContent='Macht auf …';$('finMsg').textContent='';
 const fertig=e=>{me.pkAuf=false;d.disabled=false;d.textContent='＋ Effekte selbst setzen';if(e&&ER===me)$('wirkMsg').textContent=e};$('wirkMsg').textContent='';
 let r;try{if(me.tausch.size){const e=await tsNehmen();if(e)return fertig(e);return fertig()}const e=await erBrennen(me);if(e)return fertig(e);r=await api('/api/punkte',{file:me.f})}catch(x){r={error:'Das hat nicht geklappt.'}}
 if(ER!==me)return fertig();if(r.error)return fertig(r.error);
 if(r.text)await erLive().catch(()=>false);if(ER!==me)return fertig();if(!await erSwap(me,r.klar+'?t='+Date.now()))return fertig('Die Vorschau lässt sich nicht öffnen.');
 fertig();me.istOhne=true;tsZu();me.pk=Object.assign(r,{sel:-1,film:new Map(),kach:new Map(),ov:new Map(),zur:[],nr:0});me.pk.war=pkStand(me.pk);$('post').classList.add('punkte');$('post').scrollTop=0;$('pkBox').hidden=false;$('spiel').classList.add('punkte');ev('punkte_auf',{n:r.p.length});
 if(m!=null){const i=r.p.findIndex(q=>Math.abs(pkF(q)-m)<=6);if(i>=0)return pkWahl(i)}pkMal();pkRechne()}
function pkZu(neu){const me=ER;if(!me||!me.pk)return;const t=me.v.currentTime;pkRaus();if(!neu)show(me.f,t)}
function pkRaus(){$('pkBox').hidden=true;$('post').classList.remove('punkte');$('spiel').classList.remove('punkte');$('erShots').querySelectorAll('.pk').forEach(x=>x.remove());if(ER&&ER.pk){ER.pk.nr++;ER.pk.ov.forEach(x=>x.v.remove());ER.pk=null}}
function pkWahl(i){const me=ER,P=me.pk;P.sel=i;$('pkMsg').textContent='';if(i>=0){const q=P.p[i];me.v.currentTime=Math.max(0,(q.m-24)/30);if(!me.still)me.v.play().catch(()=>{})}pkMal();pkRechne()}
function pkSetz(){const me=ER,P=me.pk,m0=Math.round(me.v.currentTime*30),da=P.p.findIndex(q=>m0>=pkF(q)&&m0<pkB(q));if(da>=0)return pkWahl(da);
 const m=pkFang(P,m0,9);for(const s of[m,m0]){const schnitt=P.fremd.includes(s);for(const[a,c]of schnitt?[['mosh',null],['akzente','linse'],['akzente','negativ']]:[['akzente','linse'],['akzente','negativ']]){const q={m:s,a,c,n:0};q.n=pkLang(P,s,a,c);if(s<P.N-12&&pkPasst(P,q)){pkMerk(P);P.p.push(q);ev('punkt_neu',{m:s});return pkWahl(P.p.length-1)}}}
 $('pkMsg').textContent='Hier ist zu wenig Platz bis zum nächsten Effekt.'}
function pkWeg(){const P=ER.pk;if(P.sel<0)return;pkMerk(P);const q=P.p.splice(P.sel,1)[0];P.sel=-1;ev('punkt_weg',{m:q.m,a:q.a});pkMal();pkRechne()}
function pkNimm(a,c){const P=ER.pk,q=P.p[P.sel];if(!q||q.a===a&&(q.c||null)===(c||null))return;const war=Object.assign({},q),n=Object.assign({},q,{a,c});n.n=q.a!=='akzente'&&a!=='akzente'?q.n:pkLang(P,q.m,a,c);const i=P.sel,alt=P.p;P.p=alt.map((x,k)=>k===i?n:x);if(!pkPasst(P,n)){P.p=alt;$('pkMsg').textContent='Dafür ist bis zum nächsten Effekt zu wenig Platz.';return}
 P.p=alt;pkMerk(P);Object.assign(q,n);$('pkMsg').textContent='';ev('punkt_art',{m:q.m,von:war.a+'/'+war.c,a,c});const me=ER;me.v.currentTime=Math.max(0,(q.m-24)/30);if(!me.still)me.v.play().catch(()=>{});pkMal();pkRechne()}
// ---- Rechnen: zuerst der gewählte Punkt, dann die anderen; daneben die Kacheln (v2.97: klein und für sich, vorher je Kachel ein ganzes Video)
function pkHol(P,me,q){const k=pkKey(q);let x=P.film.get(k);if(!x){x={};P.film.set(k,x);x.p=api('/api/punkt',{file:me.f,schluessel:P.schluessel,p:q}).catch(()=>({error:'Die Vorschau hat nicht geklappt.'})).then(r=>{x.r=r;return r})}return x}
function pkRechne(){const me=ER,P=me.pk,nr=++P.nr,q=P.p[P.sel];clearTimeout(P.warte);
 P.warte=setTimeout(()=>{const L=[];if(q)L.push([q,1]);P.p.forEach(x=>{if(x!==q)L.push([x,1])});
  const los=async()=>{while(L.length&&ER===me&&P.nr===nr){const[x,echt]=L.shift(),k=pkKey(x),r=await pkHol(P,me,Object.assign({},x)).p;if(ER!==me||me.pk!==P)return;if(r.error&&echt&&x===q&&P.nr===nr)$('pkMsg').textContent=r.error;if(echt&&P.p.includes(x)&&pkKey(x)===k)pkLeg(P,x,r);pkKacheln()}};los();los();if(q)pkKlein(me,P,q.m)},P.film.size?160:0);pkKacheln()}
function pkKlein(me,P,m){if(P.kach.has(m))return;const K={},T=[[],[],[]],da=()=>ER===me&&me.pk===P,hier=()=>da()&&P.p[P.sel]&&P.p[P.sel].m===m;P.kach.set(m,K);P.arten.forEach((x,i)=>T[i%3].push({a:x.a,c:x.c}));
 T.forEach(async t=>{for(let i=0;i<t.length;i+=2){if(!hier()){if(P.kach.get(m)===K)P.kach.delete(m);return}
  const s=t.slice(i,i+2),r=await api('/api/kacheln',{file:me.f,schluessel:P.schluessel,m,arten:s}).catch(()=>null);s.forEach(x=>{const k=x.a+'|'+(x.c||'');K[k]=r&&r.img&&r.img[k]||''});if(da())pkKacheln()}})}
function pkLeg(P,q,r){if(!r.vid)return;const k=pkKey(q);if(P.ov.has(k))return;const v=erVideo(r.vid);v.loop=false;v.muted=true;v.style.visibility='hidden';$('erOv').append(v);P.ov.set(k,{v,f:r.f,b:r.b});v.load()}
// jedes Bild: den Punkt über das Video legen (aufgerufen aus erBild)
function pkBild(me,t){const P=me.pk,q=P.p[P.sel],v=me.v;if(q&&!v.paused&&!me.zieh){const a=Math.max(0,(q.m-30)/30),b=Math.min(v.duration-.05,(pkB(q)+18)/30);if(v.currentTime>b||v.currentTime<a-.3)v.currentTime=a}
 const an=new Set(P.p.map(pkKey));for(const[k,o]of P.ov){const a=o.f/30,x=t-a,da=an.has(k)&&x>=-1e-3&&x<(o.b-o.f)/30-1e-3,w=o.v;if(!da){w.style.visibility='hidden';if(!w.paused)w.pause();if(w.currentTime>.02&&!w.seeking)w.currentTime=0;continue}
  if(Math.abs(w.currentTime-x)>(v.paused?.02:.1)&&!w.seeking)w.currentTime=Math.max(0,Math.min(w.duration-.02||0,x+(v.paused?.005:.03)));if(w.paused!==v.paused)v.paused?w.pause():w.play().catch(()=>{});w.style.visibility=w.readyState>=2?'visible':'hidden'}}
// ---- Anzeige
function pkMal(){const me=ER,P=me.pk,q=P.p[P.sel],d=$('erShots');d.querySelectorAll('.pk,.fxw').forEach(x=>x.remove());
 P.p.forEach((x,i)=>{const b=document.createElement('button');b.type='button';b.className='pk'+(i===P.sel?' on':'')+(x.a==='akzente'?' kurz':'');b.dataset.i=i;b.style.left=100*pkF(x)/P.N+'%';b.style.width=100*(pkB(x)-pkF(x))/P.N+'%';const n=pkArt(P,x);b.title=(n?n.n:'')+' · '+erUhr(x.m/30)+' · ziehen = verschieben';b.setAttribute('aria-label',b.title);if(x.a!=='akzente')b.append(document.createElement('i'));d.append(b)});
 $('pkH').textContent=q?'Effekt bei '+erUhr(q.m/30+.05):'Effekte setzen';$('pkLeer').hidden=!!q;$('pkWahl').hidden=!q;const c=$('pkCol');c.innerHTML='';c.hidden=!q||q.a==='mosh'||q.a==='akzente'||(FXC[q.a]||[]).length<2;
 if(!c.hidden)FXC[q.a].forEach(([k,f])=>{const b=document.createElement('button');b.type='button';b.className='fxc'+(k===q.c?' on':'');b.title=FXCN[k];b.setAttribute('aria-label',FXCN[k]);b.style.background=f;b.onclick=()=>pkNimm(q.a,k);c.append(b)});
 const neu=pkNeu(me);$('pkOk').hidden=$('pkX2').hidden=!neu;$('pkX').hidden=neu;$('pkDel').disabled=!q;$('pkUndo').disabled=!P.zur.length;pkKacheln()}
function pkKacheln(){const me=ER,P=me&&me.pk,q=P&&P.p[P.sel],g=$('pkG');if(!q)return;g.style.setProperty('--ar',Math.max(.8,Math.min(1.78,me.v.videoWidth/me.v.videoHeight||.8)));
 if(g.children.length!==P.arten.length){g.innerHTML='';P.arten.forEach(x=>{const b=document.createElement('button');b.type='button';b.className='ts';const s=document.createElement('span');s.textContent=x.n;b.append(s);b.onclick=()=>pkNimm(x.a,x.a==='akzente'?x.c:null);g.append(b)})}
 const K=P.kach.get(q.m)||{};P.arten.forEach((x,i)=>{const b=g.children[i],r=K[x.a+'|'+(x.c||'')],u=r?'url("'+r+'")':'';b.classList.toggle('on',x.a===q.a&&(x.a!=='akzente'||x.c===q.c));b.classList.toggle('laedt',r==null);if(b._u!==u){b._u=u;b.style.backgroundImage=u}});
 if(!q.c&&q.a!=='mosh'){const f=P.film.get(pkKey(q));if(f&&f.r&&f.r.c){const o=P.ov.get(pkKey(q));P.ov.delete(pkKey(q));q.c=f.r.c;P.film.set(pkKey(q),f);if(o)P.ov.set(pkKey(q),o);pkMal()}}}
async function pkNehmen(){const me=ER,P=me&&me.pk;if(!P)return'';if(!pkNeu(me)){pkZu();return''}if(me.baut)return me.baut;
 return me.baut=(async()=>{const m=$('pkMsg'),ok=$('pkOk');$('post').inert=true;$('spiel').inert=true;const frei=()=>{$('post').inert=false;$('spiel').inert=false;me.baut=null;ok.textContent='Übernehmen'};
  let s;try{const p=P.p.map(({m,n,a,c})=>({m,n,a,c})),r=await api('/api/relook',Object.assign({file:me.f},p.length?{mosh:'mix',wirk:{p}}:{mosh:'aus'}));s=r;
   if(!r.error)for(;;){s=await api('/api/status?id='+r.id);ok.textContent='Baut es ein … '+Math.round(s.progress||0)+' %';if(s.state!=='running')break;await new Promise(q=>setTimeout(q,400))}}catch(x){s={error:'Das hat nicht geklappt.'}}
  frei();if(s.error||s.state==='cancelled'){const e=s.error||'Abgebrochen.';if(ER===me)m.textContent=e;return e}
  ev('punkte_fertig',{n:P.p.length});sentF.delete(me.f);if(vidFor[me.f])vidFor[s.file]=vidFor[me.f];if(ER===me){const t=me.v.currentTime,p=me.v.paused;pkRaus();show(s.file,t);if(p)ER.v.addEventListener('playing',()=>ER.v.pause(),{once:true})}recent();return''})()}
$('wirkSetz').onclick=()=>pkAuf();$('pkPlus').onclick=()=>pkSetz();$('pkDel').onclick=()=>pkWeg();$('pkOk').onclick=()=>pkNehmen();$('pkX').onclick=$('pkX2').onclick=()=>pkZu();$('pkUndo').onclick=()=>pkZurueck();
// Punkt in der Leiste: antippen = wählen, ziehen = verschieben (rastet auf Schnitt und Schlag), rechter Rand = Länge
(()=>{const d=$('erShots');let z=null;
 d.addEventListener('pointerdown',e=>{const b=e.target.closest&&e.target.closest('.pk');if(!b||!ER||!ER.pk||e.button)return;e.stopPropagation();e.preventDefault();const P=ER.pk,q=P.p[+b.dataset.i],R=d.getBoundingClientRect();z={q,b,R,x:e.clientX,m:q.m,n:q.n,rand:e.target.tagName==='I',alt:JSON.stringify([P.p,P.sel]),pl:pkPlatz(P,q)};b.setPointerCapture(e.pointerId);
  const bew=e=>{if(!z)return;const dx=e.clientX-z.x;if(!z.zug&&Math.abs(dx)<4)return;if(!z.zug){z.zug=true;ER.zieh=true;z.lief=!ER.v.paused;ER.v.pause()}const df=Math.round(dx/R.width*P.N),fang=e.metaKey||e.altKey?0:Math.max(2,Math.round(7/R.width*P.N)),[von,bis]=z.pl;
   if(z.rand)q.n=Math.max(12,Math.min(bis,pkFang(P,z.m+z.n+df,fang))-q.m);else{const l=q.a==='akzente'?PK_VOR:0;q.m=Math.max(von?von+l:0,Math.min(bis-q.n,pkFang(P,z.m+df,fang)));if(q.a==='akzente'&&q.m<PK_VOR)q.m=0}
   b.style.left=100*pkF(q)/P.N+'%';b.style.width=100*(pkB(q)-pkF(q))/P.N+'%';ER.v.currentTime=Math.min(ER.v.duration-.04,(z.rand?pkB(q)-1:q.m)/30)};
  const aus=()=>{b.removeEventListener('pointermove',bew);const w=z;z=null;if(!w||!ER||ER.pk!==P)return;ER.zieh=false;const i=P.p.indexOf(q);if(w.zug&&(q.m!==w.m||q.n!==w.n)){P.zur.push(w.alt);ev('punkt_zieh',{m:q.m,n:q.n,von:w.m})}if(w.lief)ER.still=false;pkWahl(i)};
  b.addEventListener('pointermove',bew);b.addEventListener('pointerup',aus,{once:true});b.addEventListener('pointercancel',aus,{once:true})},true)})();
document.addEventListener('keydown',e=>{const P=ER&&ER.pk;if(!P||STEP!=='result'||ER.baut||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)||!$('sheet').hidden||!$('modal').hidden)return;const nimm=()=>{e.preventDefault();e.stopImmediatePropagation()};
 if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'&&!e.shiftKey){nimm();pkZurueck()}else if(e.metaKey||e.ctrlKey)return;else if(e.key==='Backspace'||e.key==='Delete'){nimm();pkWeg()}else if(e.key==='Escape'){nimm();P.sel>=0?pkWahl(-1):pkNeu(ER)||pkZu()}},true);
