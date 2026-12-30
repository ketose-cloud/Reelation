/* ---------- v2.98: Effekte selbst setzen ----------
   Nachricht 28.12.: „dass ich am Ende die Effekte selber lege … dass ich dann halt anklicke, wo es sich anbietet“, auf einen Übergang oder einen ganzen Clip.
   Unten in der Leiste tippt man einen Schnitt (Punkt) oder einen Clip an = Ziel; rechts laufen alle Effekte klein an genau dieser Stelle. Antippen setzt, tauscht, entfernt.
   Dabei läuft das Video ohne Effekte (klein, mit Song und Text), jeder Effekt liegt als eigenes kurzes Video darüber; in voller Größe gerechnet wird erst bei „Einbauen“,
   beim Senden oder mit dem nächsten Look. Punkt = {m: Bild, n: Bilder ab da, a: Effekt, c: Farbe/Art, s: Stärke, g: erstes Bild des Clips, wenn er auf dem ganzen Clip liegt, t: [von, bis] = nur dieser Teil des Clips, null = bis zum Rand, e: 1 = läuft bis zum letzten Bild, v: 1 = Vorschlag der App}. */
// Ziel = {m} Schnitt/Stelle, {g} ganzer Clip, {m: 0, a: 1} Anfang, {e: 1} Ende
const pkFl=q=>q.a==='mosh'&&q.c==='fluss'&&!q.e,pkVor=q=>{if(pkFl(q))return q.s==='sanft'?7:15;const x=ER&&ER.pk&&pkArt(ER.pk,q);return x&&x.vor||4},pkArt=(P,q)=>P.arten.find(x=>x.a===q.a&&(q.a!=='akzente'||x.c===q.c));
const pkF=q=>pkFl(q)?Math.max(1,q.m-pkVor(q)):q.a==='akzente'&&q.g==null&&!q.e&&q.m>=pkVor(q)?q.m-pkVor(q):q.m,pkB=q=>q.m+q.n,pkKey=q=>[q.m,q.n,q.a,q.c||'',q.s||'',q.g==null?'':q.g,q.e?1:''].join('|');
const pkPack=({m,n,a,c,s,g,t,e,v})=>Object.assign({m,n,a,c:c||null},s?{s}:{},g!=null?{g}:{},g!=null&&t&&(t[0]!=null||t[1]!=null)?{t}:{},e?{e:1}:{},v?{v:1}:{});
// v3.8, Nachricht 30.12.: „entweder ein nicer Übergang oder ein cooler Effekt in der Szene … ein Swoosh ist nicht cool für mittendrin“. Auf einem Schnitt gibt es nur Übergänge,
// in einem Clip nur, was die Person maskiert oder das ganze Bild verwandelt. Die ersten 9 Übergänge stehen gleich da, der Rest hinter „Mehr“.
const PK_SCHNITT=['mosh','punch','blitz','leck','glitch','fahrt','schwenk','unscharf','linse','zug','hoch','negativ','roehre'],PK_PERSON=['leuchten','partikel','echo','waerme','strahlen','gravur'],PK_CLIP=[...PK_PERSON,'dreiton','zeichen','riss','punkte','bewegung','brechung','negativ','roehre'],PK_VORN=9,pkWas=x=>x.c&&x.a==='akzente'?x.c:x.a;
const pkSzene=(P,z)=>z.g!=null||!z.a&&!z.e&&z.m!==0&&!P.F.some(m=>Math.abs(m-z.m)<=2);
function pkArten(P,z){const sz=pkSzene(P,z),v=sz?PK_CLIP:PK_SCHNITT,i=x=>v.indexOf(pkWas(x)),mo=z.e?P.fremd.length>0:!z.a&&z.m!==0&&P.fremd.some(m=>Math.abs(m-z.m)<=2),
 L=P.arten.filter(x=>i(x)>=0&&(x.a!=='mosh'||mo)).sort((x,y)=>i(x)-i(y));return{L,n:sz?L.filter(x=>i(x)<PK_VORN).length:Math.min(9,L.length)}}      // 30.12., Karte „Aussortieren, dann Szene stärker“: Lichtpunkte, Bewegung, Brechung, Negativ und Bildschirm liegen hinter „Mehr“
const PK_WARUM={punch:'Das Bild springt auf dem Schlag kurz näher.',blitz:'Ein kurzer Blitz auf dem Schnitt.',leck:'Licht zieht einmal durchs Bild.'};
const pkWo=z=>z.g!=null?pkClip(ER.pk,z.g)[0]:z.e?ER.pk.N-40:z.m;
const pkStand=P=>JSON.stringify([...P.p].sort((x,y)=>x.m-y.m).map(pkPack)),pkNeu=me=>!!(me.pk&&pkStand(me.pk)!==me.pk.war);
// offene Änderungen für andere Aufträge (neuer Look, Einstellung getauscht)
function pkDazu(){const me=ER;if(!me||!pkNeu(me))return{};const p=me.pk.p.map(pkPack);return p.length?{mosh:'mix',wirk:{p}}:{mosh:'aus'}}
// ein Clip = alles zwischen zwei Schnitten zu einem anderen Clip
function pkClip(P,m){const G=[0,...P.fremd,P.N];let i=0;while(i<G.length-2&&m>=G[i+1])i++;return[G[i],G[i+1]]}
// v3.10, Nachricht 30.12.: „dass man die Effekte auf dem ganzen Clip noch teilen kann, dass man die erst ab der Hälfte abspielen lässt“. Platz im Clip = der Clip ohne seine Übergänge
function pkFrei(P,g){let[a,b]=pkClip(P,g);for(const y of P.p.filter(y=>y.g==null&&pkB(y)>a&&pkF(y)<b).sort((x,y)=>x.m-y.m)){if(pkF(y)<=a+6)a=Math.max(a,pkB(y));else{b=Math.min(b,pkF(y));break}}return[a,b]}
const pkImClip=(P,g)=>{const A=pkClip(P,g)[0];return P.p.filter(x=>x.g!=null&&pkClip(P,x.g)[0]===A).sort((x,y)=>x.m-y.m)};
// was liegt an diesem Bild? Ein Effekt, ein freies Stück neben einem Effekt oder der ganze Clip
function pkHier(P,f){const[A]=pkClip(P,f),L=pkImClip(P,f),q=L.find(x=>f>=x.m&&f<pkB(x));if(q)return{g:q.g};if(!L.length)return{g:A};
 const vor=L.filter(x=>pkB(x)<=f).pop(),nach=L.find(x=>x.m>f),[a,b]=pkFrei(P,f),von=vor?pkB(vor):null,bis=nach?nach.m:null;if((bis??b)-(von??a)<12)return{g:(vor||nach).g};return{g:von??A,t:[von,bis]}}
// Effekt q nur von t[0] bis t[1]; was dort im selben Clip schon liegt, macht Platz
function pkTeil(P,q,t){const[A]=pkClip(P,q.g),[a,b]=pkFrei(P,q.g),x=t[0]??a,y=t[1]??b;for(const o of pkImClip(P,q.g)){if(o===q||pkB(o)<=x||o.m>=y)continue;const l=o.m<x-8,r=pkB(o)>y+8;
  if(l)o.t=[o.t?o.t[0]:null,x];else if(r){o.t=[y,o.t?o.t[1]:null];o.g=y}else P.p.splice(P.p.indexOf(o),1)}
 q.t=t[0]==null&&t[1]==null?null:t;q.g=t[0]??A;pkOrdne(P,q)}
const pkHalb=(P,g)=>{const[a,b]=pkFrei(P,g),h=(a+b)/2,x=P.beats.reduce((p,x)=>Math.abs(x-h)<Math.abs(p-h)?x:p,1e9);return Math.round(Math.abs(x-h)<=(b-a)*.15?x:h)};
// wie lange ein großer Effekt dauert: Datamosh fließt nach dem Schnitt noch knapp anderthalb Sekunden aus (kurz: gut eine halbe), sonst bis zu einem Schlag nach etwa anderthalb Sekunden
function pkLang(P,m,a,c,s){if(a==='akzente'){const x=P.arten.find(x=>x.a===a&&x.c===c);return x?x.l:20}const bis=P.fremd.find(x=>x>m+8)||P.N;if(a==='mosh')return Math.min(s==='sanft'?19:42,bis-m);
 const z=45,x=[...P.beats,...P.F,P.N].filter(b=>b>=m+26&&b<=m+z+21&&b<=bis),e=x.length?x.reduce((p,b)=>Math.abs(b-m-z)<Math.abs(p-m-z)?b:p):Math.min(bis,m+z);return Math.max(8,(P.N-e<10?P.N:e)-m)}
// q kommt neu dazu oder hat sich geändert: Nachbarn machen Platz
function pkOrdne(P,q){if(q&&q.g==null){for(const x of P.p.filter(x=>x!==q&&x.g==null).sort((x,y)=>x.m-y.m)){if(pkB(x)<=pkF(q)||pkF(x)>=pkB(q))continue;let weg;
   if(x.m>q.m){const r=pkF(x)-q.m;weg=r<8;if(!weg)q.n=r}else{const r=pkF(q)-x.m;weg=r<8;if(!weg)x.n=r}if(weg)P.p.splice(P.p.indexOf(x),1)}}
 for(const x of P.p.filter(x=>x.g!=null)){let[a,b]=pkFrei(P,x.g);if(x.t){a=Math.max(a,x.t[0]??a);b=Math.min(b,x.t[1]??b)}if(b-a<8)P.p.splice(P.p.indexOf(x),1);else{x.m=a;x.n=b-a}}
 P.p.sort((x,y)=>x.m-y.m)}
function pkFang(P,m,r){let b=null;for(const x of P.F)if(Math.abs(x-m)<=r&&(b===null||Math.abs(x-m)<Math.abs(b-m)))b=x;if(b===null)for(const x of P.beats)if(Math.abs(x-m)<=r*.7&&(b===null||Math.abs(x-m)<Math.abs(b-m)))b=x;return b===null?m:b}
const pkKopie=P=>JSON.stringify([P.p,P.ziel]);
function pkMerk(P,s){pkKlar(ER,P);P.zur.push(s||pkKopie(P));if(P.zur.length>60)P.zur.shift()}
function pkZurueck(){const P=ER&&ER.pk;if(!P||!P.zur.length)return;[P.p,P.ziel]=JSON.parse(P.zur.pop());pkSuch(P);pkMal();pkRechne()}
// welcher Effekt sitzt auf dem Ziel?
function pkSuch(P){const z=P.ziel;P.sel=!z?-1:z.e?P.p.findIndex(q=>q.e):z.g!=null?P.p.findIndex(q=>q.g===z.g):P.p.findIndex(q=>q.g==null&&!q.e&&Math.abs(q.m-z.m)<=2)}
async function pkAuf(m){const me=ER;if(!me||me.pkAuf)return;const d=$('wirkSetz'),w=t=>{const x=$('wirkMsg');if(x)x.textContent=t||''};
 if(me.pk){if(!me.pk.zu)return;me.pk.zu=false;pkZeig(true);pkMal();return pkRechne()}
 me.pkAuf=true;$('finMsg').textContent='';w('');if(d){d.disabled=true;d.textContent='Macht auf …'}pkZeig(true);$('pkLeer').textContent='Macht auf …';$('pkLeer').hidden=false;$('pkWahl').hidden=true;$('pkMsg').textContent='';$('pkH').textContent='Effekte';['pkX','pkUeber','pkPlus','pkKraft','pkWeg','pkUndo','pkOk','pkX2','pkCol','pkWarum'].forEach(i=>$(i).hidden=true);
 const fertig=e=>{me.pkAuf=false;if(d){d.disabled=false;d.textContent='Effekte öffnen'}if(ER!==me)return;if(e){w(e);if(!d)$('pkLeer').textContent=e;else pkZeig(false)}};
 let r;try{if(me.tausch.size){const e=await tsNehmen();return fertig(e)}const e=await erBrennen(me);if(e)return fertig(e);r=await api('/api/punkte',{file:me.f})}catch(x){r={error:'Das hat nicht geklappt.'}}
 if(ER!==me)return fertig();if(r.error)return fertig(r.error);
 fertig();tsZu();const zu=$('pkBox').hidden;me.pk=Object.assign(r,{sel:-1,ziel:null,film:new Map(),kach:new Map(),ov:new Map(),zur:[],nr:0,zu});me.pk.war=pkStand(me.pk);ev('punkte_auf',{n:r.p.length});if(zu)return pkZu();
 pkZeig(true);if(m!=null){const q=r.p.find(q=>Math.abs(pkF(q)-m)<=6);if(q)return pkZiel(pkVon(q))}pkMal();pkRechne()}
// Das fertige Video bleibt stehen, bis die Effekte einzeln da sind oder sich etwas ändert; erst dann liegt die kleine Fassung ohne Effekte darunter
function pkKlar(me,P){return P.kl||(P.kl=(async()=>{const weg=()=>ER!==me||me.pk!==P;if(P.text)await erLive().catch(()=>false);if(weg())return;const ok=await erSwap(me,P.klar+'?t='+Date.now());if(weg())return;if(!ok){P.kl=null;$('pkMsg').textContent='Die Vorschau lässt sich nicht öffnen.';return}me.istOhne=P.da=true})())}
const pkVon=q=>q.e?{e:1}:q.g!=null?{g:q.g}:q.m===0?{m:0,a:1}:{m:q.m};
function pkZeig(an){$('pkBox').hidden=!an;$('post').classList.toggle('punkte',an);$('spiel').classList.toggle('punkte',an);if(an)$('post').scrollTop=0;else $('erShots').querySelectorAll('.pk,.pks,.pkc').forEach(x=>x.remove())}
// Reiter verlassen: Offenes bleibt gemerkt und läuft weiter über dem Bild
function pkZu(){const me=ER;if(!me)return;pkZeig(false);const P=me.pk;if(!P)return;P.ziel=null;P.sel=-1;P.nr++;if(pkNeu(me)){P.zu=true;return}
 const war=P.kl;pkRaus();if(!war)return;me.istOhne=false;war.then(()=>{if(ER===me&&!me.pk){me.istOhne=false;return erSwap(me,erUrl(me.f))}}).then(ok=>{if(ok&&ER===me&&me.schmutz)erLive({})}).catch(()=>{})}
function pkRaus(){pkZeig(false);if(ER&&ER.pk){ER.pk.nr++;ER.pk.ov.forEach(x=>x.v.remove());ER.pk=null}}
const pkAb=(P,z)=>Math.max(0,(z.e?P.N-55:z.g==null?z.m-24:(q=>q?q.m-(q.t&&q.t[0]!=null?24:6):z.g-6)(P.p.find(q=>q.g===z.g)))/30);
// hier = der Klick in die Leiste hat die Stelle schon gesetzt
function pkZiel(z,hier){const me=ER,P=me.pk;P.ziel=z;pkSuch(P);$('pkMsg').textContent='';if(z)erAb(hier?null:pkAb(P,z));pkMal();pkRechne()}
// Effekt auf das Ziel legen (a = null: keinen)
function pkNimm(a,c){const me=ER,P=me.pk,z=P.ziel,q=P.p[P.sel];if(!z)return;if(q?q.a===a&&(a!=='akzente'||q.c===c):!a)return erAb(pkAb(P,z));pkMerk(P);$('pkMsg').textContent='';
 if(!a){P.p.splice(P.sel,1);pkOrdne(P);if(z.g!=null)P.ziel=pkHier(P,q.m);ev('punkt_weg',{m:q.m,a:q.a})}
 else{const m=z.e?0:z.g!=null?z.g:q?q.m:z.m,n=q||{m};if(!q)P.p.push(n);delete n.v;ev(q?'punkt_art':'punkt_neu',{m,a,c,ganz:z.g!=null?1:0,von:q?q.a+'/'+q.c:null});Object.assign(n,{a,c:c||null,s:n.s||null,g:z.g!=null?z.g:null});if(!q&&z.t)n.t=z.t;if(z.e){n.e=1;n.n=a==='akzente'?pkLang(P,0,a,c)-1:45;n.m=P.N-n.n}else if(z.g==null)n.n=Math.min(pkLang(P,m,a,c,n.s),P.N-m);pkOrdne(P,n)}
 pkSuch(P);erAb(pkAb(P,P.ziel));pkMal();pkRechne()}
function pkSetz(k,w){const P=ER.pk,q=P.p[P.sel];if(!q||(q[k]||null)===(w||null))return;pkMerk(P);q[k]=w||null;delete q.v;if(k==='s'&&pkFl(q)){q.n=Math.min(pkLang(P,q.m,q.a,q.c,q.s),P.N-q.m);pkOrdne(P,q)}ev('punkt_'+k,{m:q.m,a:q.a,w});pkMal();pkRechne()}
// ---- Rechnen: der gewählte Effekt zuerst, daneben die kleinen Bilder aller Effekte an dieser Stelle
function pkHol(P,me,q){const k=pkKey(q);let x=P.film.get(k);if(!x){x={};P.film.set(k,x);x.p=api('/api/punkt',{file:me.f,schluessel:P.schluessel,p:pkPack(q)}).catch(()=>({error:'Die Vorschau hat nicht geklappt.'})).then(r=>{x.r=r;return r})}return x}
const pkOrt=z=>z.e?'e':z.g!=null?'g'+pkClip(ER.pk,z.g)[0]:'m'+z.m;
function pkRechne(){const me=ER,P=me.pk,nr=++P.nr,q=P.p[P.sel];clearTimeout(P.warte);
 P.warte=setTimeout(()=>{const L=q?[q]:[];P.p.forEach(x=>{if(x!==q)L.push(x)});
  const los=async()=>{while(L.length&&ER===me&&me.pk===P&&P.nr===nr){const x=L.shift(),k=pkKey(x),r=await pkHol(P,me,x).p;if(ER!==me||me.pk!==P)return;if(r.error&&x===P.p[P.sel])$('pkMsg').textContent=r.error;if(P.p.includes(x)&&pkKey(x)===k)pkLeg(P,x,r);if(!P.zu)pkKacheln()}};Promise.all([los(),los()]).then(()=>{if(ER===me&&me.pk===P&&P.nr===nr){if(P.p.length)pkKlar(me,P);pkTipp(me,P)}});pkKlein(me,P)},P.film.size?160:0);if(!P.zu)pkKacheln()}
function pkKlein(me,P){const z=P.ziel;if(!z)return;if(P.mehr&&!P.kach.has(pkOrt(z))){P.mehr=false;pkKlein(me,P);P.mehr=true}const o=pkOrt(z)+(P.mehr?'+':'');if(P.kach.has(o))return;const K={};P.kach.set(o,K);const m=pkWo(z),{L,n}=pkArten(P,z),S=x=>x.a!=='akzente'||x.c==='roehre',Q=x=>PK_PERSON.includes(x.a),A=(P.mehr?L.slice(n):L.slice(0,n)).map(x=>({a:x.a,c:x.c})),T=[...A.filter(x=>!S(x)),...A.filter(x=>S(x)&&!Q(x)),...A.filter(Q)];      // die schnellen zuerst, dann stehen die meisten gleich da
 [0,1,2].forEach(async()=>{while(T.length){const t=T.splice(0,S(T[0])||!T[1]||S(T[1])?1:2);if(ER!==me||me.pk!==P||!P.ziel||pkOrt(P.ziel)!==o.replace('+','')){if(P.kach.get(o)===K)P.kach.delete(o);return}
  const r=await api('/api/kacheln',{file:me.f,schluessel:P.schluessel,m,g:z.g==null?null:m,ende:!!z.e,arten:t}).catch(()=>null);if(r&&r.ohne&&r.ohne.length)(P.ohne=P.ohne||new Set()).add(o.replace('+',''));t.forEach(x=>{const k=x.a+'|'+(x.c||'');K[k]=r&&r.img&&r.img[k]||''});if(ER===me&&me.pk===P&&!P.zu)pkKacheln()}})}
function pkLeg(P,q,r){if(!r.vid)return;if(!q.c&&r.c&&q.a!=='mosh'){const alt=pkKey(q),f=P.film.get(alt),o=P.war===pkStand(P);q.c=r.c;P.film.set(pkKey(q),f);if(o)P.war=pkStand(P);if(!P.zu)pkMal()}
 const k=pkKey(q);if(P.ov.has(k))return;const v=erVideo(r.vid);v.loop=false;v.muted=true;v.style.visibility='hidden';$('erOv').append(v);P.ov.set(k,{v,f:r.f,b:r.b});v.load();
 if(P.ov.size>24){const an=new Set(P.p.map(pkKey));for(const[x,o]of P.ov)if(!an.has(x)){o.v.remove();o.v.removeAttribute('src');P.ov.delete(x);P.film.delete(x);break}}}
// jedes Bild: die Effekte über das Video legen (aufgerufen aus erBild)
function pkBild(me,t){const P=me.pk,v=me.v;
 const an=new Set(P.p.map(pkKey));for(const[k,o]of P.ov){const a=o.f/30,x=t-a,da=P.da&&an.has(k)&&x>=-1e-3&&x<(o.b-o.f)/30-1e-3,w=o.v;if(!da){w.style.visibility='hidden';if(!w.paused)w.pause();if(w.currentTime>.02&&!w.seeking)w.currentTime=0;continue}
  if(Math.abs(w.currentTime-x)>(v.paused?.02:.1)&&!w.seeking)w.currentTime=Math.max(0,Math.min(w.duration-.02||0,x+(v.paused?.005:.03)));if(w.paused!==v.paused)v.paused?w.pause():w.play().catch(()=>{});w.style.visibility=w.readyState>=2?'visible':'hidden'}}
// ---- Anzeige
const pkName=(P,q)=>{const x=pkArt(P,q);return x?x.n:FXCN[q.c]||FXN[q.a]||''};
const pkOrtName=(P,z)=>{if(z.e)return'Ende';if(z.a||z.m===0)return'Anfang';if(z.g!=null){const G=[0,...P.fremd];return P.fremd.length?'Clip '+(G.indexOf(pkClip(P,z.g)[0])+1):'Ganzes Video'}const i=P.fremd.findIndex(m=>Math.abs(m-z.m)<=2);return i>=0?'Übergang zu Clip '+(i+2):'Stelle bei '+erUhr(z.m/30+.05)};
function pkMal(){const me=ER,P=me.pk,z=P.ziel,q=P.p[P.sel],d=$('erShots'),pr=x=>100*x/P.N+'%';d.querySelectorAll('.pk,.pks,.pkc,.fxw').forEach(x=>x.remove());
 if(z&&z.g!=null){const[a,b]=pkClip(P,z.g),c=document.createElement('span');c.className='pkc';c.style.left=pr(a);c.style.width=pr(b-a);d.append(c)}
 P.p.forEach((x,i)=>{const b=document.createElement('button');b.type='button';b.className='pk'+(i===P.sel?' on':'')+(x.g!=null?' ganz':'')+(x.v?' vor':'');b.dataset.i=i;b.style.left=pr(pkF(x));b.style.width=pr(pkB(x)-pkF(x));b.textContent=pkName(P,x);b.title=(x.v?'Vorschlag: ':'')+b.textContent+' · '+pkOrtName(P,pkVon(x));b.setAttribute('aria-label',b.title);if(x.g!=null?(pkB(x)-pkF(x))/P.N*d.clientWidth>34:x.a!=='akzente'&&!x.e){b.append(document.createElement('i'));if(x.g!=null){b.append(document.createElement('u'));if(x.t)b.classList.add('teil')}}d.append(b)});
 const punkt=(z2,an,x,rand)=>{const b=document.createElement('button');b.type='button';b.className='pks'+(an?' on':'')+(x?x.v?' vor':' voll':'')+rand;b.dataset.z=JSON.stringify(z2);b.style.left=pr(z2.e?P.N:z2.m);b.title=pkOrtName(P,z2)+(x?': '+pkName(P,x):'');b.setAttribute('aria-label',b.title);d.append(b)};
 punkt({m:0,a:1},!!z&&!!z.a,P.p.find(x=>x.m===0&&x.g==null&&!x.e),' erst');P.fremd.forEach(m=>punkt({m},!!z&&z.g==null&&!z.e&&!z.a&&Math.abs(z.m-m)<=2,P.p.find(x=>x.g==null&&!x.e&&Math.abs(x.m-m)<=2),''));punkt({e:1},!!z&&!!z.e,P.p.find(x=>x.e),' letzt');
 $('pkH').textContent=z?pkOrtName(P,z):P.p.length?'Deine Effekte':'Noch keine Effekte';$('pkX').hidden=!z;$('pkUeber').hidden=!!z;$('pkLeer').hidden=!!z;$('pkPlus').hidden=!!z;
 $('pkLeer').textContent=P.fremd.length?'Tippe unten auf ein Plus für einen Übergang oder auf einen Clip für einen Effekt in der Szene.':'Tippe unten auf das Plus am Anfang oder Ende oder auf das Video für das ganze Bild.';
 if(!z)pkListe(P);$('pkWahl').hidden=!z;$('pkKraft').hidden=$('pkWeg').hidden=!q;{const r=q&&q.g!=null&&pkFrei(P,q.g),k=$('pkTeil');k.hidden=!r||r[1]-r[0]<30;if(!k.hidden){const h=pkHalb(P,q.g),t=q.t||[null,null],w=t[0]==null&&t[1]==null?'':t[0]==null&&t[1]===h?'1':t[1]==null&&t[0]===h?'2':'x';k.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.t===w))}}const fl=!!q&&pkFl(q);document.querySelectorAll('#pkKraft button').forEach(b=>{b.classList.toggle('on',!!q&&(q.s||'')===b.dataset.s);b.hidden=fl&&b.dataset.s==='krass';$('pkKraft').style.gridTemplateColumns=fl?'1fr 1fr':'';b.textContent=b.dataset.s==='krass'?'Stark':b.dataset.s?fl?'Kurz':'Leicht':fl?'Lang':'Mittel'});
 const w=$('pkWarum');w.textContent=!z?'':q&&q.v?'Vorschlag der App. '+(PK_WARUM[q.c]||''):z.e&&(!q||q.a==='mosh')?'Datamosh fließt hier zurück in den Anfang, dann läuft das Video in der Schleife weiter.':fl&&P.tipp&&(P.tipp.gleich||[]).some(m=>Math.abs(m-q.m)<=2)?'Die beiden Clips sehen sich sehr ähnlich, da sieht man den Übergang kaum.':z.g!=null&&P.ohne&&P.ohne.has(pkOrt(z))?'In diesem Clip ist keine Person zu erkennen. Leuchten, Glitzer und Co. brauchen eine.':'';w.hidden=!w.textContent;
 const f=$('pkCol');f.innerHTML='';f.hidden=!q||q.a==='mosh'||q.a==='akzente'||(FXC[q.a]||[]).length<2;
 if(!f.hidden)FXC[q.a].forEach(([k,g])=>{const b=document.createElement('button');b.type='button';b.className='fxc'+(k===q.c?' on':'');b.title=FXCN[k];b.setAttribute('aria-label',FXCN[k]);b.style.background=g;b.onclick=()=>pkSetz('c',k);f.append(b)});
 const neu=pkNeu(me);$('pkOk').hidden=$('pkX2').hidden=!neu;$('pkUndo').hidden=!P.zur.length;pkKacheln()}
// nichts angetippt: Liste aller Effekte, dazu eine Stelle, an der Datamosh gut passen würde
function pkListe(P){const d=$('pkUeber'),zeile=(z,n,wo,cl)=>{const b=document.createElement('button');b.type='button';b.className='pkZ'+(cl||'');const i=document.createElement('b'),s=document.createElement('small');i.textContent=n;s.textContent=wo;b.append(i,s);b.onclick=()=>pkZiel(z);d.append(b)};d.innerHTML='';
 P.p.forEach(q=>zeile(pkVon(q),pkName(P,q),(q.v?'Vorschlag · ':'')+pkOrtName(P,pkVon(q))+(q.t?', ab '+erUhr(q.m/30+.05):''),q.v?' vor':''));
 if(P.p.length){const b=document.createElement('button');b.type='button';b.className='ghost';b.textContent='Alle entfernen';b.onclick=()=>{pkMerk(P);ev('punkte_leer',{n:P.p.length});P.p=[];pkSuch(P);pkMal();pkRechne()};d.append(b)}
 const t=P.tipp;if(t&&t.m!=null&&!P.p.some(q=>q.a==='mosh'||q.g==null&&!q.e&&Math.abs(q.m-t.m)<30)){const h=document.createElement('h4');h.textContent='Hier würde Datamosh gut passen';d.append(h);zeile({m:t.m},'Ansehen',pkOrtName(P,{m:t.m}))}}
function pkTipp(me,P){if(P.tipp||P.fremd.length<1)return;P.tipp={};api('/api/tipp',{file:me.f,schluessel:P.schluessel}).then(r=>{if(ER===me&&me.pk===P&&r&&!r.error){P.tipp=r;if(!P.zu)pkMal()}}).catch(()=>{})}
function pkKacheln(){const me=ER,P=me&&me.pk,z=P&&P.ziel,q=P&&P.p[P.sel],g=$('pkG');if(!z)return;g.style.setProperty('--ar',Math.max(.8,Math.min(1.78,me.v.videoWidth/me.v.videoHeight||.8)));
 const{L,n}=pkArten(P,z),drin=q&&L.findIndex(x=>x.a===q.a&&(q.a!=='akzente'||x.c===q.c))>=n;if(drin&&!P.mehr){P.mehr=true;pkKlein(me,P)}const A=P.mehr?L:L.slice(0,n),sig=A.map(pkWas).join();$('pkMehr').hidden=!!P.mehr||L.length<=n;
 if(g.dataset.sig!==sig){g.dataset.sig=sig;g.innerHTML='';A.forEach(x=>{const b=document.createElement('button');b.type='button';b.className='ts';const s=document.createElement('span');s.textContent=x.n;b.append(s);b.onclick=()=>pkNimm(x.a,x.c);g.append(b)})}
 const K=Object.assign({},P.kach.get(pkOrt(z)),P.mehr&&P.kach.get(pkOrt(z)+'+'));A.forEach((x,i)=>{const b=g.children[i],an=!!q&&x.a===q.a&&(x.a!=='akzente'||x.c===q.c),k=x.a+'|'+(x.c||''),u=K[k]?'url("'+K[k]+'")':'';b.classList.toggle('on',an);b.classList.toggle('laedt',an&&!P.ov.has(pkKey(q)));b.classList.toggle('leer',!(k in K));b.classList.toggle('ohne',PK_PERSON.includes(x.a)&&!!P.ohne&&P.ohne.has(pkOrt(z)));if(b._u!==u){b._u=u;b.style.backgroundImage=u}})}
async function pkNehmen(){const me=ER,P=me&&me.pk;if(!P||!pkNeu(me))return'';if(me.baut)return me.baut;const auf=!P.zu;
 return me.baut=(async()=>{const m=$('pkMsg'),ok=$('pkOk');$('post').inert=true;$('spiel').inert=true;const frei=()=>{$('post').inert=false;$('spiel').inert=false;me.baut=null;ok.textContent='Einbauen'};
  let s;try{const r=await api('/api/relook',Object.assign({file:me.f},pkDazu()));s=r;
   if(!r.error)for(;;){s=await api('/api/status?id='+r.id);ok.textContent='Baut ein … '+Math.round(s.progress||0)+' %';if(s.state!=='running')break;await new Promise(q=>setTimeout(q,400))}}catch(x){s={error:'Das hat nicht geklappt.'}}
  frei();if(s.error||s.state==='cancelled'){const e=s.error||'Abgebrochen.';if(ER===me)m.textContent=e;return e}
  ev('punkte_fertig',{n:P.p.length,p:P.p.map(pkPack)});sentF.delete(me.f);if(vidFor[me.f])vidFor[s.file]=vidFor[me.f];if(ER===me){const t=me.v.currentTime,p=me.v.paused;pkRaus();show(s.file,t);if(p)ER.v.addEventListener('playing',()=>ER.v.pause(),{once:true})}recent();return''})()}
$('pkPlus').onclick=()=>{const me=ER,P=me&&me.pk;if(!P)return;const m=pkFang(P,Math.min(P.N-12,Math.round(me.v.currentTime*30)),5),q=P.p.find(q=>q.g==null&&m>=pkF(q)&&m<pkB(q));pkZiel(q?pkVon(q):{m})};
{const d=$('wirkSetz');if(d)d.onclick=()=>pkAuf()}
$('pkOk').onclick=()=>pkNehmen();$('pkX').onclick=()=>pkZiel(null);$('pkWeg').onclick=()=>pkNimm(null);$('pkMehr').onclick=()=>{const P=ER&&ER.pk;if(!P)return;P.mehr=true;pkKacheln();pkKlein(ER,P)};$('pkUndo').onclick=()=>pkZurueck();
document.querySelectorAll('#pkTeil button').forEach(b=>b.onclick=()=>{const P=ER.pk,q=P.p[P.sel];if(!q||q.g==null||b.classList.contains('on'))return;const h=pkHalb(P,q.g),w=b.dataset.t;pkMerk(P);delete q.v;pkTeil(P,q,w==='1'?[null,h]:w==='2'?[h,null]:[null,null]);ev('punkt_teil',{m:q.m,n:q.n,a:q.a,w:w||'ganz'});pkZiel(pkVon(q))});
$('pkX2').onclick=()=>{const P=ER&&ER.pk;if(!P)return;pkMerk(P);P.p=JSON.parse(P.war).map(q=>Object.assign({s:null,g:null},q));pkSuch(P);pkMal();pkRechne()};
document.querySelectorAll('#pkKraft button').forEach(b=>b.onclick=()=>pkSetz('s',b.dataset.s));
// Leiste: Schnitt oder Clip antippen = Ziel; ein Effekt lässt sich ziehen (rastet auf Schnitt und Schlag), am Rand länger oder kürzer, im Clip an beiden Seiten
(()=>{const d=$('erShots');let z=null;
 d.addEventListener('pointerdown',e=>{const P=ER&&ER.pk;if(!P||P.zu||e.button||!e.target.closest)return;const s=e.target.closest('.pks');if(s){e.stopPropagation();e.preventDefault();return pkZiel(JSON.parse(s.dataset.z))}
  const b=e.target.closest('.pk');if(!b)return;e.stopPropagation();e.preventDefault();const q=P.p[+b.dataset.i],R=d.getBoundingClientRect(),zi=pkVon(q);if(q.e)return pkZiel(zi);const gz=q.g!=null,Z=gz&&pkFrei(P,q.g),links=e.target.tagName==='U',N=gz?pkImClip(P,q.g).filter(x=>x!==q):[],von=gz?Math.max(Z[0],...N.filter(x=>x.m<q.m).map(x=>x.m+12)):0,bis=gz?Math.min(Z[1],...N.filter(x=>x.m>q.m).map(x=>pkB(x)-12)):0;
  z={q,R,x:e.clientX,m:q.m,n:q.n,rand:e.target.tagName==='I',alt:pkKopie(P)};b.setPointerCapture(e.pointerId);
  const bew=e=>{if(!z||gz&&!z.rand&&!links&&!q.t)return;const dx=e.clientX-z.x;if(!z.zug&&Math.abs(dx)<4)return;if(!z.zug){z.zug=true;ER.zieh=true;z.lief=!ER.v.paused;ER.v.pause()}const df=Math.round(dx/R.width*P.N),fang=e.metaKey||e.altKey?0:Math.max(2,Math.round(7/R.width*P.N));
   if(gz){const E=z.m+z.n,r=x=>pkFang(P,x,fang),g=(x,a,b)=>Math.max(a,Math.min(b,x));if(links){q.m=g(r(z.m+df),von,E-12);q.n=E-q.m}else if(z.rand)q.n=g(r(E+df),z.m+12,bis)-q.m;else q.m=g(r(z.m+df),von,bis-q.n)}
   else if(z.rand)q.n=Math.max(8,Math.min(P.N,pkFang(P,z.m+z.n+df,fang))-q.m);else if(pkFl(q))q.m=P.fremd.reduce((p,x)=>Math.abs(x-z.m-df)<Math.abs(p-z.m-df)?x:p);      // sitzt immer zwischen zwei Clips
   else{q.m=Math.max(0,Math.min(P.N-q.n,pkFang(P,z.m+df,fang)));if(q.a==='akzente'&&q.m<pkVor(q))q.m=0}
   b.style.left=100*pkF(q)/P.N+'%';b.style.width=100*(pkB(q)-pkF(q))/P.N+'%';ER.v.currentTime=Math.min(ER.v.duration-.04,(z.rand&&!links?pkB(q)-1:q.m)/30)};
  const aus=()=>{b.removeEventListener('pointermove',bew);const w=z;z=null;if(!w||!ER||ER.pk!==P)return;ER.zieh=false;if(w.zug&&(q.m!==w.m||q.n!==w.n)){pkMerk(P,w.alt);delete q.v;if(gz)pkTeil(P,q,[q.m<=Z[0]+2?null:q.m,pkB(q)>=Z[1]-2?null:pkB(q)]);else if(!w.rand)q.n=q.a==='akzente'||pkFl(q)?Math.min(pkLang(P,q.m,q.a,q.c,q.s),P.N-q.m):q.n;pkOrdne(P,q);ev('punkt_zieh',{m:q.m,n:q.n,von:w.m})}if(w.lief)ER.still=false;pkZiel(pkVon(q))};
  b.addEventListener('pointermove',bew);b.addEventListener('pointerup',aus,{once:true});b.addEventListener('pointercancel',aus,{once:true})},true)})();
document.addEventListener('keydown',e=>{const P=ER&&ER.pk;if(!P||P.zu||STEP!=='result'||ER.baut||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)||!$('sheet').hidden||!$('modal').hidden)return;const nimm=()=>{e.preventDefault();e.stopImmediatePropagation()};
 if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'&&!e.shiftKey){nimm();pkZurueck()}else if(e.metaKey||e.ctrlKey)return;else if(e.key==='Backspace'||e.key==='Delete'){nimm();pkNimm(null)}else if(e.key==='Escape'&&P.ziel){nimm();pkZiel(null)}},true);
