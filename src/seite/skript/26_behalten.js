/* ---------- v3.1: Behalten, Neu mischen, eine Zeile ändern ----------
   Clips mit „Behalten“ bleiben beim Mischen genau an ihrer Stelle, mit ihren Effekten; alles andere wird neu verteilt. */
const PIN=new Map(),pinSet=()=>PIN.get(last)||new Set();
function pinStart(me){if(!PIN.has(me.f))PIN.set(me.f,new Set(me.shots.filter(s=>s.keep).map(s=>s.k)))}
let mixAlt='',mixFx=false;   // Datei, zu der „Alten Schnitt zurückholen“ gehört
function pinWeiter(alt,neu,was){const p=PIN.get(alt);PIN.delete(alt);PIN.delete(neu);if(/mischt|Schnitt/i.test(was))mixAlt=neu;else{mixAlt='';if(p&&!/frühere/.test(was))PIN.set(neu,p)}}
function pinUI(){const me=ER;if(!me||me.k<0)return;const an=pinSet().has(me.k),b=$('tsPin');b.classList.toggle('on',an);b.setAttribute('aria-pressed',an);b.textContent=an?'✓ Bleibt so':'Behalten';$('tsPinH').textContent=an?'„Neu mischen“ lässt diesen Clip in Ruhe.':''}
$('tsPin').onclick=()=>{const me=ER;if(!me||me.k<0)return;const p=pinSet();p.has(me.k)?p.delete(me.k):p.add(me.k);PIN.set(last,p);ev('behalten',{k:me.k,an:p.has(me.k)});pinUI();erLeiste();mixUI()};
function mixUI(){const me=ER,r=curInfo,z=$('mixZ');z.hidden=!me||!r||!r.looks||!r.looks.length||!r.ganz&&r.mode!=='eins'&&!me.shots.length;if(z.hidden)return;const n=pinSet().size,alle=me.shots.length>0&&n>=me.shots.length,h=(r.hist||[])[0],war=mixAlt===last&&h;
 $('remix').hidden=r.ganz;$('remix').disabled=alle;$('remix').textContent=n?'Rest neu mischen':'Neu mischen';$('mixAlt').hidden=!war;
 $('mixH').textContent=r.schnitt?'':r.ganz?'Dein Video bleibt ungeschnitten.':alle?'Du behältst alle Clips.':war?'Neuer Schnitt.'+(mixFx?' Effekte bleiben nur auf Clips, die du behalten hast.':''):n?(n===1?'1 Clip bleibt':n+' Clips bleiben')+', der Rest wird neu gemischt.':''}
$('remix').onclick=()=>{if(!curInfo||!ER||ER.baut)return;tsZu();zlZu();if(EB==='effekte')EB='schnitt';mixFx=(curInfo.mosh||'aus')!=='aus'||pkNeu(ER);relook({remix:1})};
$('mixAlt').onclick=()=>{const h=curInfo&&(curInfo.hist||[])[0];if(!h||!ER||ER.baut)return;tsZu();relook({restore:h.id})};
// Leiste antippen: ein Clip öffnet immer „Schnitt“, egal welche Ebene gerade offen ist
function erClip(k){if(!curInfo||curInfo.ganz)return;if(EB!=='schnitt'){ebGeh('schnitt');if(EB!=='schnitt')return}tsAuf(k)}
$('tsFx').onclick=()=>{const k=ER&&ER.k;if(k==null||k<0)return;ebGeh('effekte');const m=Math.round(ER.shots[k].a*30)+1;pkWennAuf(()=>pkZiel(pkHier(ER.pk,m)))};
function pkWennAuf(f){let n=0;const t=setInterval(()=>{if(ER&&ER.pk&&!ER.pk.zu){clearInterval(t);f()}else if(++n>600||!ER)clearInterval(t)},100)}
/* Eine Zeile ändern: hat der Text-Schritt dieselben Zeilen offen, ändert sich dort mit, sonst nur dieses Video */
const zlMitCaps=()=>mitText()&&!!song&&vidFor[last]===regKey()&&capsFor===regKey()&&CAPS.length>0;
function zlZu(){if(ER)ER.zl=null;$('zlBox').hidden=true;$('zlTipp').hidden=false;$('post').classList.remove('zeile');document.querySelectorAll('#erZl .on').forEach(b=>b.classList.remove('on'))}
function zlAuf(i){const me=ER,Z=curInfo&&curInfo.zl;if(!me||!Z||!Z[i])return;if(EB!=='text'){ebGeh('text');if(EB!=='text')return}me.zl=i;document.querySelectorAll('#erZl button').forEach(b=>b.classList.toggle('on',+b.dataset.i===i));$('zlH').textContent='Zeile '+(i+1)+' von '+Z.length;$('zlBox').hidden=false;$('zlTipp').hidden=true;$('post').scrollTop=0;
 const z=Z[i],q=zlMitCaps()?CAPS.filter(c=>c.t.trim()&&(c.s+c.e)/2>z.s-.02&&(c.s+c.e)/2<z.e+.02):[],F=$('zlF');F.innerHTML='';(q.length?q:[z]).forEach((c,n)=>{const t=noFix(document.createElement('input'));t.type='text';t.value=c.t;t.setAttribute('aria-label','Text der Zeile');let war=c.t;
  const w0=()=>c.w&&c.w.map((x,k,a)=>typeof x==='number'?{w:capToks(war)[k]||'',s:x,e:k+1<a.length?a[k+1]:c.e}:x);
  const ok=()=>{const x=t.value.trim();if(!x){t.value=war;return}if(x===war)return;const w=capReW(w0(),x,c.s,c.e);uPush({k:'set',el:'Textzeile '+(i+1),v:war+' → '+x,where:'Ergebnis'});c.t=x;war=x;
   if(q.length){c.w=w;if(c.k0)c.k=1;capsUI();memSoon(true);const C=capsOut();if(C.length===Z.length)curInfo.zl=C;erText({captions:C},$('txtMsg'))}else{if(w)c.w=w.map(x=>x.s);else delete c.w;erText({captions:Z},$('txtMsg'))}
   const b=$('erZl').querySelector('[data-i="'+i+'"]');if(b)b.textContent=b.title=curInfo.zl[i].t};
  t.onchange=ok;t.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();ok()}else if(e.key==='Escape'){t.value=war;t.blur();zlZu()}};F.append(t);if(!n)setTimeout(()=>t.focus({preventScroll:true}),30)})}
$('zlX').onclick=zlZu;
function txtAnUI(){const r=curInfo,an=!$('txtBox').hidden,kann=!!(r&&r.looks&&r.looks.length);$('txtAus').hidden=!an||!kann;$('txtLeer').hidden=an||!kann;$('txtAn').textContent=r&&(r.zl||[]).length?'Text einschalten':'Text schreiben';$('txtAn').hidden=!(r&&(r.zl||[]).length)&&!(song&&vidFor[last]===regKey());$('zlTipp').hidden=!!(ER&&ER.zl!=null)||!(r&&(r.zl||[]).length)}
$('txtAus').onclick=async()=>{if(!curInfo||!ER)return;zlZu();ev('click',{label:'Text ausschalten'});const e=await erText({captions:[]},$('txtMsg'));if(e||!curInfo)return;curInfo.caps=false;$('txtBox').hidden=true;ebZeilen([]);ebUI()};
$('txtAn').onclick=async()=>{const r=curInfo;if(!r||!ER)return;if(!(r.zl||[]).length){MT[mtArt()]=1;mtUI();goStep('text');return}ev('click',{label:'Text einschalten'});r.caps=true;$('txtBox').hidden=false;if(!r.capstyle||!r.capstyle.look)r.capstyle=capStyle();txtUI(r.capstyle);ebZeilen(r.zl);ebUI();await erText({captions:r.zl,capstyle:r.capstyle},$('txtMsg'))};
