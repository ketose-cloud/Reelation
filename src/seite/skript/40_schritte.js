// v2.8: Leertaste spielt nur, was im aktuellen Schritt zu sehen ist (vorher immer den Song-Ausschnitt)
function toggleVid(v){if(!v)return false;if(v.paused)v.play().catch(()=>{});else v.pause();return true}
function spaceKey(){
 if(!$('modal').hidden){toggleVid($('mBody').querySelector('video'));return}
 if(STEP==='text'){if(srcNode)stopSong();if(song)$('capPlay').click();return}
 if(STEP==='result'){const lp=$('lkPrev');toggleVid((lp&&lp.querySelector('video'))||$('stage').querySelector('video'));return}
 if(STEP==='clips')return;
 if(STEP==='studio'){tvPlay();return}
 if(STEP==='rec'&&TAB==='mini'&&RECF){$('recPlay').click();return}
 if(song)playSong()}

/* ---------- Was machst du? ----------
   v3.1: text = Clips zusammenschneiden (jedes Format, auch „Gestaucht“), fertig = fertiges Video ohne Schnitt, mini, studio = Tech */
const FONTS=__FONTS__;let TAB='text',CAPS=[],WORDS=[],WGEN=1,capsFor='',capFont='anton';
function setTab(t){const was=TAB,k0=capKey();TAB=t;try{localStorage.setItem('tab',t)}catch(e){}if((was==='fertig')!==(t==='fertig')){fvLage(t==='fertig');$('txGo').textContent=txGoN()}if(k0!==capKey())capLoad();
 recapUI();document.body.dataset.tab=t;startUI();mtUI();renderStepper();buildLabel()}
const txGoN=()=>TAB==='fertig'?'Text aus dem Video erkennen':'Text aus dem Ausschnitt erkennen';
/* ---------- Schritte ---------- */
const STEPS=[['format','Format'],['song','Song'],['text','Text'],['clips','Clips'],['result','Video']];let STEP='format';
// v2.27: Mini-Musikvideo = Format → Aufnahme → Text → Video (kein Song, keine Stock-Clips)
// v2.30 – „die Stelle von mir selbst will ich wählen“: Song + Text zuerst, dann im Video die Stelle (Fenster = Länge der Song-Stelle)
const MINI_STEPS=[['format','Format'],['song','Song'],['text','Text'],['rec','Bild'],['result','Video']];
// v2.68: Tech-Video = Format → Song → Text (wenn du willst) → Ansicht → Video
const TECH_STEPS=[['format','Format'],['song','Song'],['text','Text'],['studio','Stil'],['result','Video']];
const FERTIG_STEPS=[['format','Format'],['fv','Dein Video'],['text','Text'],['result','Video']];
const steps=()=>({mini:MINI_STEPS,studio:TECH_STEPS,fertig:FERTIG_STEPS})[TAB]||STEPS;
// „Weiter“ und „Zurück“ überspringen den Text, wenn das Video keinen bekommt. Erreichbar bleibt der Schritt trotzdem
function nachbar(d){const st=steps();let i=st.findIndex(x=>x[0]===STEP)+d;if(st[i]&&st[i][0]==='text'&&!mitText()&&(TAB==='text'||TAB==='fertig'))i+=d;return st[i]}
function goStep(k){if(!steps().some(x=>x[0]===k))k=steps()[1][0];if(k==='result'&&last&&!ER&&!jobRun){show(last);return}   // v2.66: nach einem Abbruch das letzte Video zeigen, nicht „Wird gebaut …“
 if(STEP==='result'&&k!=='result'&&jobRun)jobCancel();if(STEP==='rec'&&k!=='rec'&&typeof recStop==='function')recStop();if(STEP==='studio'&&k!=='studio')tvStop();if(STEP==='text'&&k!=='text'&&typeof memSave==='function')memSave(true);STEP=k;if(k!=='format')wWar=1;if(k!=='fv'&&!$('fvV').paused)$('fvV').pause();if(k==='fv')setTimeout(fvAuf,20);if(k==='format')setTimeout(()=>startUI(true),20);if(k==='text'&&mitText())setTimeout(async()=>{if(TAB==='fertig'&&!await fvTon())return;const z=()=>{if(STEP==='text'&&!capSrc)try{prevBox();prevShow(CAPS[tlSel]||CAPS[0]||{t:'So sieht dein Text aus',s:0,e:2})}catch(e){}};setTimeout(z,70);await memLoad();z()},50);if(k==='result')recapUI();document.querySelectorAll('.pane').forEach(p=>p.hidden=p.id!=='p-'+k);renderStepper();window.scrollTo(0,0);
 if(k==='song'){slOffen=false;songLib()}
 if(k==='song'&&typeof song!=='undefined'&&song)setTimeout(()=>{try{draw()}catch(e){}},30);
 if(k==='text')setTimeout(()=>{try{tlDraw();prevShow(null)}catch(e){}},60);if(k==='rec'&&TAB==='mini')setTimeout(()=>recSetup(),40);if(k==='studio')setTimeout(()=>tvSetup(),40);if(k==='clips'&&typeof ownLoad==='function')ownLoad(true);if(k==='clips'&&typeof showRow==='function'&&Object.keys(pools).length){const n=perPage();if(n!==PER){PER=n;$('rows').style.setProperty('--per',PER);Object.keys(pools).forEach(t=>{pos[t]=Math.floor(pos[t]/PER)*PER;showRow(t)})}}}
function renderStepper(){const st=steps(),i=st.findIndex(x=>x[0]===STEP),nav=$('stepper');nav.innerHTML='';
 st.forEach(([k,l],j)=>{const b=document.createElement('button');b.type='button';b.className='st'+(j===i?' on':j<i?' done':'');b.innerHTML='<i>'+(j<i?'✓':j+1)+'</i>';b.append(k==='format'&&STEP!=='format'?fmtName():l);if(k==='format')b.title='Format wechseln';
  b.disabled=k==='result'&&!last&&!cur||TAB==='fertig'&&k==='text'&&!FV;b.onclick=()=>goStep(k);nav.appendChild(b)});
 const nx=nachbar(1);$('navBack').style.visibility=i>0?'visible':'hidden';
 const showNext=nx&&!(STEP==='fv'&&!FV)&&!(STEP==='rec'&&!(RECF&&song))&&!(STEP==='studio'&&(!song||$('p-studio').classList.contains('leer')));$('navNext').hidden=!showNext;$('navNext').disabled=false;$('navrow').hidden=STEP==='format';if(nx)$('navNext').textContent=TAB==='mini'&&STEP==='rec'||STEP==='studio'?'Video machen':TAB==='fertig'&&nx[0]==='result'?'Fertig machen':'Weiter: '+nx[1]+' →';
 if(STEP==='clips')navBuild();navTxtUI();
 if(window.UNDO&&UNDO.text)uEnter();
 $('navHint').textContent=''}
$('navBack').onclick=()=>{const v=nachbar(-1);if(v)goStep(v[0])};
// v2.52 – „mehrmals probiert“: Nach jeder Text-Korrektur wurde das ganze Video neu gebaut (andere Schnitte, Minuten). Gibt es schon ein Video zu
// genau dieser Song-Stelle, setzt „Text ins Video“ nur den Text neu – Sekunden, gleiche Schnitte
let lastFor='',vidFor={};
// v2.56: Senden und Neues Video sitzen im letzten Schritt da, wo sonst „Weiter“ ist – immer zu sehen, ohne Scrollen
function navRes(){const on=STEP==='result'&&!!last&&!$('post').hidden;$('exportBtn').hidden=$('newVid').hidden=!on;$('navFx').hidden=STEP!=='clips';sqUI()}
new MutationObserver(()=>navRes()).observe($('post'),{attributes:true,attributeFilter:['hidden']});
function navTxtUI(){navRes();const on=STEP==='text'&&mitText()&&!!last&&!!song&&vidFor[last]===regKey();$('navTxt').hidden=!on;$('navNext').classList.toggle('pri',!on);capVid(on)}
$('navTxt').onclick=()=>{goStep('result');$('recap').click()};
// v2.33 – ein Hauptknopf je Schritt, immer unten rechts: in „Clips“ baut er das Video (vorher zwei gelbe Knöpfe: „bauen“ + „Weiter“)
function navBuild(){if(STEP!=='clips')return;const b=$('build'),n=$('navNext');n.hidden=false;n.textContent=b.textContent;n.disabled=b.disabled}
new MutationObserver(navBuild).observe($('build'),{attributes:true,childList:true,characterData:true,subtree:true});
// Text: „Erkennen“ ist nur der Hauptknopf (gelb), solange es noch keine Zeilen gibt – sonst wäre es ein zweiter gelber Knopf neben „Weiter“
new MutationObserver(()=>{const has=!!$('caps').children.length;$('txGo').classList.toggle('pri',!has);$('txGo').classList.toggle('pri2',has)}).observe($('caps'),{childList:true});
$('navNext').onclick=()=>{if(STEP==='clips'){if(!$('build').disabled)$('build').click();return}if(TAB==='mini'&&STEP==='rec'){miniGo();return}if(STEP==='studio'){tvGo();return}const n=nachbar(1);if(TAB==='fertig'&&n&&n[0]==='result'){fertigGo();return}if(n)goStep(n[0])};
function openSheet(w){$('sheet').hidden=false;$('sheetRecent').hidden=w!=='recent';$('sheetSettings').hidden=w!=='settings';$('sheetLearn').hidden=w!=='learn';$('sheetStats').hidden=w!=='stats';
 $('sheetTitle').textContent=w==='recent'?'Deine letzten Videos':w==='learn'?'Was ich über dich gelernt habe':w==='stats'?'Statistik':'Einstellungen';$('sheet').querySelector('.sbox').classList.toggle('wide',w==='stats');if(w==='recent')recent();else if(w==='learn')learn();else if(w==='stats')statsLoad();else appInfo()}
