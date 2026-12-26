// v2.35 – Bericht 15.12. 18:54: „es gibt keine Schritt-zurück-Taste – ⌘Z macht nichts. Welche App hat kein Zurück?“
// Rückgängig/Wiederholen je Schritt (Text, Song-Ausschnitt, Clip-Auswahl, Bild): ⌘Z / ⇧⌘Z (Strg+Z / Strg+Y) und ↶ ↷ oben.
// Prinzip: je Bereich der zuletzt bestätigte Stand (last). Jede Änderung meldet sich per uSync → der alte Stand kommt auf den Stapel.
// Getippt, aber noch nicht bestätigt (Feld hat noch den Fokus) → ⌘Z holt den Stand vor dem Tippen. Anderer Song/Ausschnitt (key) = neuer Verlauf.
var UNDO={},UCL=new Map();
const UDOM={
 studio:{key:()=>tvKey,snap:()=>song&&tvBereit()?JSON.stringify([TV.ansicht,TV.je,TV.text,TV.vib,VFMT,tvNamen(),TV.clip,TV.mo,TV.moAus,TV.mst]):null,
  load:s=>{const a=JSON.parse(s);[TV.ansicht,TV.je,TV.text,TV.vib,VFMT]=a;TVN[song.name]=a[5];TV.clip=a[6];TV.mo=a[7]||{};TV.moAus=a[8]||0;TV.mst=a[9]||{};document.activeElement.blur();vfUI();tvMerk();tvUI();tvBilder()}},
 text:{key:()=>capsFor||'',snap:()=>JSON.stringify(CAPS.map(c=>({t:c.t,s:c.s,e:c.e,w:c.w,m:c.m,k:c.k,a:c.a}))),
  load:s=>{const fi=[...$('caps').querySelectorAll('input[type=text]')].indexOf(document.activeElement);CAPS=JSON.parse(s);CAPS.forEach(c=>c.a=c.a||2);CAPS_EDITED=true;capsUI();
   memDirty=true;clearTimeout(memTimer);memTimer=setTimeout(()=>memSave(false),1500);
   const ins=$('caps').querySelectorAll('input[type=text]'),el=ins[Math.min(fi,ins.length-1)];if(fi>=0&&el){el.focus({preventScroll:true});el.setSelectionRange(el.value.length,el.value.length);capFollow(Math.min(fi,ins.length-1))}}},
 song:{key:()=>song?song.id:'',snap:()=>song?JSON.stringify([+song.start.toFixed(3),+song.end.toFixed(3),$('drop').value]):null,
  load:s=>{const o=JSON.parse(s);stopSong();song.start=o[0];song.end=o[1];$('drop').value=o[2];info();draw()}},
 clips:{key:()=>TAB,snap:()=>{const a=[...sel.values()];a.forEach(c=>UCL.set(c.id,c));return JSON.stringify(a.map(c=>c.id+(c.from0?'^':'')))},
  load:s=>{sel.clear();JSON.parse(s).forEach(k=>{const f0=k.endsWith('^'),id=f0?k.slice(0,-1):k,c=UCL.get(id);if(c){c.from0=f0;sel.set(id,c)}});upd();renderTray(true)}},
 rec:{key:()=>RECS.length&&song?RECS[0].id+'|'+song.id+'|'+song.start.toFixed(2)+'|'+song.end.toFixed(2):'',
  snap:()=>RECF&&song&&RECC&&RECE.length?JSON.stringify({S:RECS.map(s=>[s.id,s.crop]),E:RECE,V:RECV,X:RECX,o:recOutL,y:recSyncAt,f:REC.fmt,m:REC.move,g:REC.grade}):null,
  load:s=>{const o=JSON.parse(s);recStop();RECE=o.E;RECV=o.V;RECX=o.X;recOutL=o.o;recSel=null;stSel=null;RECS=o.S.map(([id,c])=>{const s=RECALL.get(id);if(c)s.crop=c;return s});if(!RECS.includes(RECF)){recOffen=false;RECF=RECS[0]}mmStart();recSyncAt=o.y;REC.fmt=o.f;REC.move=o.m;REC.grade=o.g;
   recAt=RECE.length?RECE[0].a:0;recEdited=true;try{localStorage.setItem('rec',JSON.stringify(REC))}catch(e){}
   recSegs();cropAlle();recLayout();recKlips();recMerken();recT=Math.min(recT,recTotal());recDraw();prevBox();renderStepper();recMsg('');recShowTl(recT)}}};
Object.keys(UDOM).forEach(d=>UNDO[d]={u:[],r:[],last:null,lx:null,key:null,lab:''});
const uDom=()=>({text:'text',song:'song',clips:'clips',rec:'rec',studio:'studio'})[STEP]||null;
function uFresh(d){const D=UNDO[d],k=UDOM[d].key();if(D.key!==k){D.key=k;D.u=[];D.r=[];D.last=null;D.lab=''}return D}
function uSync(d,lab){const U=UDOM[d],D=uFresh(d),s=U.snap();if(s==null)return;
 if(D.last==null||s===D.last){if(D.last==null||U.extra)D.lx=U.extra?U.extra():null;D.last=s;D.lab='';uBtns();return}
 D.u.push({s:D.last,x:D.lx,lab:lab||D.lab||'Änderung'});if(D.u.length>150)D.u.shift();D.r=[];D.last=s;D.lx=U.extra?U.extra():null;D.lab='';uBtns()}
function uBase(d){try{const U=UDOM[d],D=uFresh(d);D.last=U.snap();D.lx=U.extra?U.extra():null;D.lab='';uBtns()}catch(e){}}
function uEnter(){try{const d=uDom();if(d){const D=uFresh(d);if(D.last==null)uBase(d);else uSync(d)}uBtns()}catch(e){}}
function uToast(t){let el=$('uToast');if(!el){el=document.createElement('div');el.id='uToast';el.setAttribute('role','status');document.body.appendChild(el)}
 el.textContent=t;el.classList.add('on');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('on'),1600)}
function uDo(redo){const d=uDom();if(!d)return;const U=UDOM[d],D=uFresh(d),cur=U.snap();if(cur==null)return;
 if(!redo&&D.last!=null&&cur!==D.last){D.r.push({s:cur,x:U.extra?U.extra():null,lab:D.lab||'Tippen'});const lab=D.lab||'Tippen';D.lab='';U.load(D.last,D.lx);uToast('↶ Rückgängig: '+lab);uPush({k:'set',el:'Rückgängig',v:lab,where:d});uBtns();return}
 const A=redo?D.r:D.u,B=redo?D.u:D.r;if(!A.length){uToast(redo?'Nichts zum Wiederholen':'Nichts mehr rückgängig zu machen');return}
 const e=A.pop();B.push({s:cur,x:U.extra?U.extra():null,lab:e.lab});D.last=e.s;D.lx=e.x;D.lab='';U.load(e.s,e.x);
 if(d==='rec')D.key=U.key();uToast((redo?'↷ Wiederholt: ':'↶ Rückgängig: ')+e.lab);uPush({k:'set',el:redo?'Wiederholen':'Rückgängig',v:e.lab,where:d});uBtns()}
function uBtns(){const d=uDom(),ub=$('undoB'),rb=$('redoB');if(!ub)return;if(!d){ub.disabled=rb.disabled=true;return}
 const D=UNDO[d],k=UDOM[d].key();if(D.key!==k){ub.disabled=rb.disabled=true;return}let s=null;try{s=UDOM[d].snap()}catch(e){}
 ub.disabled=!(D.u.length||(D.last!=null&&s!=null&&s!==D.last));rb.disabled=!D.r.length}
$('undoB').onclick=()=>uDo(false);$('redoB').onclick=()=>uDo(true);
['undoB','redoB'].forEach(id=>$(id).addEventListener('mousedown',e=>e.preventDefault()));   // Fokus bleibt im Textfeld
document.addEventListener('keydown',e=>{if(!(e.metaKey||e.ctrlKey)||e.altKey)return;const k=(e.key||'').toLowerCase();
 const redo=(k==='z'&&e.shiftKey)||(k==='y'&&e.ctrlKey&&!e.metaKey);if(k!=='z'&&!redo)return;
 const a=document.activeElement;if(a&&/^(INPUT|TEXTAREA)$/.test(a.tagName)&&!a.closest('#caps')&&!/^(range|checkbox|radio|button)$/.test(a.type))return;  // andere Felder: eigenes Rückgängig des Felds
 if(!$('sheet').hidden||($('modal')&&!$('modal').hidden)||!uDom())return;e.preventDefault();e.stopPropagation();uDo(redo)},true);
