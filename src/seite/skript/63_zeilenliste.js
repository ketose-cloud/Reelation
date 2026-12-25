// v2.37 – „Autocorrection muss unbedingt off sein, der ändert mir Slang-Wörter“: macOS-Autokorrektur, Großschreibung, Rechtschreib-
// prüfung und „intelligente“ Anführungszeichen aus – in allen Textfeldern, in die du Songtext schreibst.
function noFix(el){if(!el)return el;el.setAttribute('autocorrect','off');el.setAttribute('autocapitalize','off');el.setAttribute('autocomplete','off');el.spellcheck=false;el.setAttribute('spellcheck','false');return el}
['lyrics','terms'].forEach(id=>noFix($(id)));
// v2.37 – „wenn ich während des Laufens eingreife, muss dieses Runterlaufen stoppen, erst wenn ich neu starte, wieder weiter“
let capFollowOff=false;
['wheel','pointerdown','keydown','touchstart'].forEach(k=>$('caps').addEventListener(k,()=>{if(capSrc)capFollowOff=true},{passive:true}));
// v2.38 – „ich unterbreche, und an der Stelle, wo ich schreibe, soll es stehen bleiben“: Tippen oder Klicken in eine Zeile hält an
['keydown','pointerdown'].forEach(k=>$('caps').addEventListener(k,e=>{if(capSrc&&!LOOP&&e.target&&e.target.tagName==='INPUT'&&e.key!=='Escape'){try{capSrc.stop()}catch(x){}}},true));
function capsUI(){const box=$('caps');box.innerHTML='';tlSel=-1;capNowI=-1;capFolI=-1;
 if(!CAPS.length){box.innerHTML='<p class="hint">Noch kein Text.</p>';tlDraw();return}
 const focusRow=(i,pos)=>{const el=$('caps').querySelectorAll('input[type=text]')[i];if(el){el.focus({preventScroll:true});capFollow(i,1);if(pos!=null)el.setSelectionRange(pos,pos)}};
 CAPS.forEach((c,i)=>{const r=document.createElement('div');r.className='cap';r.dataset.i=i;
  const pl=document.createElement('button');pl.textContent='▶';pl.title='Ab dieser Zeile abspielen (läuft bis zum Ende durch)';pl.setAttribute('aria-label','Zeile '+(i+1)+' anhören');pl.onclick=()=>playCaps(c.s,null,{zeile:c});
  const s=document.createElement('input');s.type='number';s.step='0.05';s.value=c.s;s.title='Start (s)';s.onchange=()=>{UNDO.text.lab='Zeit';c.s=+s.value;c.m=1;retimeSoon(c);prevShow();tlDraw();memSoon(true)};
  const e=document.createElement('input');e.type='number';e.step='0.05';e.value=c.e;e.title='Ende (s)';e.onchange=()=>{UNDO.text.lab='Zeit';c.e=+e.value;c.m=1;retimeSoon(c);tlDraw();memSoon(true)};
  const t=document.createElement('input');t.type='text';noFix(t);t.value=c.t;t.setAttribute('aria-label','Textzeile '+(i+1));let before=c.t,w0=c.w;
  t.oninput=()=>{if(Date.now()-(t._ut||0)>1200)uSync('text','Text in Zeile '+(i+1));t._ut=Date.now();c.t=t.value;UNDO.text.lab='Text in Zeile '+(i+1);uBtns();c.w=capReW(w0,c.t,c.s,c.e);unsicher();if(c.k0)c.k=1;retimeSoon(c);prevShow(c)};t.onfocus=()=>{before=c.t;w0=c.w;prevShow(c)};
  t.onchange=()=>{if(c.t!==before){uPush({k:'set',el:'Textzeile '+(i+1),v:before+' → '+c.t,where:'Text erkennen'});before=c.t;memSoon(true)}};
  t.onkeydown=ev2=>{if(ev2.altKey&&!ev2.metaKey&&!ev2.ctrlKey&&(ev2.key==='ArrowUp'||ev2.key==='ArrowDown')){ev2.preventDefault();capWordMove(i,ev2.key==='ArrowUp'?-1:1,focusRow);return}
   if(ev2.key==='Backspace'&&i>0&&t.selectionStart===0&&t.selectionEnd===0){ev2.preventDefault();uSync('text','Text in Zeile '+(i+1));const p=CAPS[i-1],pl=p.t.length;
    uPush({k:'set',el:'Zeilen verbunden',v:p.t+' + '+c.t,where:'Text erkennen'});
    p.t=(p.t+' '+c.t).trim();p.w=p.w&&c.w?p.w.concat(c.w):undefined;p.e=c.e;p.m=p.m&&c.m?1:undefined;p.a=p.a&&c.a;CAPS.splice(i,1);capsUI();focusRow(i-1,pl);memSoon(true);return}
   if(ev2.key!=='Enter')return;ev2.preventDefault();const pos=t.selectionStart;
   const a=c.t.slice(0,pos).trim(),b=c.t.slice(pos).trim();if(!a||!b)return;uSync('text','Text in Zeile '+(i+1));
   const na=a.replace(/\//g,' ').split(/\s+/).filter(Boolean).length;let mid,wa,wb;
   if(c.w&&na<c.w.length){mid=c.w[na].s;wa=c.w.slice(0,na);wb=c.w.slice(na)}else mid=c.s+(c.e-c.s)*a.length/(a.length+b.length);
   mid=+mid.toFixed(2);uPush({k:'set',el:'Zeile geteilt',v:a+' | '+b,where:'Text erkennen'});
   CAPS.splice(i+1,0,{t:b,s:mid,e:c.e,w:wb,m:c.m,a:c.a,k:c.k,k0:c.k0});c.t=a;c.w=wa;c.e=+Math.max(c.s+0.1,mid-0.02).toFixed(2);capsUI();focusRow(i+1,0);memSoon(true)};
  const x=document.createElement('button');x.textContent='×';x.title='Zeile löschen';x.setAttribute('aria-label','Zeile '+(i+1)+' löschen');x.onclick=()=>{uPush({k:'set',el:'Zeile gelöscht',v:c.t,where:'Text erkennen'});CAPS.splice(i,1);capsUI();memSoon(true)};
  const tm=document.createElement('div');tm.className='tm';tm.append(s,e);
  // v2.49 – „meistens ist das letzte Wort oder das erste vom nächsten Vers zu früh oder zu spät“: ein Griff statt teilen + verbinden
  const mv=document.createElement('span');mv.className='mv';[[-1,'↑','Erstes Wort in die Zeile davor (⌥↑)',i>0],[1,'↓','Letztes Wort in die nächste Zeile (⌥↓)',i+1<CAPS.length]].forEach(([d,g,tt,ok])=>{const b=document.createElement('button');b.type='button';b.textContent=g;b.title=tt;b.setAttribute('aria-label',tt);b.disabled=!ok;
   b.onmousedown=e2=>e2.preventDefault();b.onclick=()=>capWordMove(i,d,focusRow);mv.appendChild(b)});
  const uq=document.createElement('span');uq.className='uq';uq.setAttribute('aria-hidden','true');
  // v2.56: Wörter, bei denen sich die Erkennung unsicher war, sind unterstrichen – bis du sie änderst
  const unsicher=()=>{uq.textContent='';if(!c.w||!c.w.some(w=>w.q))return;let k=0;t.value.split(/(\s+)/).forEach(p=>{if(!p.trim()||p==='/'){uq.append(p);return}const w=c.w[k++];if(w&&w.q){const b=document.createElement('b');b.textContent=p;uq.append(b)}else uq.append(p)});uq.scrollLeft=t.scrollLeft};
  t.addEventListener('scroll',()=>{uq.scrollLeft=t.scrollLeft});unsicher();r.append(pl,t,mv,x,tm,uq);box.appendChild(r)});tlDraw()}
function capWordMove(i,d,focusRow){const c=CAPS[i],o=CAPS[i+d];if(!c||!o)return;const T=c.t.trim().split(/\s+/).filter(x=>x!=='/'),n=T.length;if(n<2){uToast('Die Zeile hat nur ein Wort');return}
 uSync('text');const cw=c.w&&c.w.length===n?c.w:capReW([{w:'',s:c.s,e:c.e}],T.join(' '),c.s,c.e),oT=capToks(o.t),ow=o.w&&o.w.length===oT.length?o.w:capReW([{w:'',s:o.s,e:o.e}],o.t,o.s,o.e)||[];
 const k=d<0?0:n-1,wd=T[k],wt=cw[k];T.splice(k,1);c.t=T.join(' ');c.w=cw.filter((x,j)=>j!==k);
 if(d<0){o.t=(o.t.trim()+' '+wd).trim();o.w=ow.concat([wt]);c.s=+(+c.w[0].s).toFixed(2);o.e=+Math.max(o.s+0.1,c.s-0.02).toFixed(2)}
 else{o.t=(wd+' '+o.t.trim()).trim();o.w=[wt].concat(ow);o.s=+Math.min(+wt.s,o.e-0.1).toFixed(2);c.e=+Math.max(c.s+0.1,o.s-0.02).toFixed(2)}
 uPush({k:'set',el:'Wort verschoben',v:wd+(d<0?' ↑':' ↓'),where:'Text erkennen'});UNDO.text.lab='„'+wd+'“ verschoben';capsUI();focusRow(i,d<0?0:c.t.length);prevShow(c);memSoon(true)}
