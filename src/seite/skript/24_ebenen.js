/* ---------- v2.97: Ebenen im Ergebnis ----------
   Nach dem Bauen liegt ein sauberer Schnitt da. Darüber drei Ebenen: Effekte, Look, Text. Es ist immer nur eine offen, und die Leiste unter dem Bild
   tut, was zur offenen Ebene gehört. Neu rechnen passiert an Ort und Stelle: das Video bleibt stehen, die Stelle auch. */
let EB='schnitt',ebVon='';
// v3.13: Video aus dem Schnittstudio, der Schnitt dazu ist noch offen → „Schnitt“ führt dorthin zurück
const ebStudio=()=>!!(curInfo&&curInfo.schnitt&&TAB==='mini'&&RECF&&(curInfo.clips||[]).some(id=>RECS.some(s=>s.id===id)));
const ebDa=k=>k==='text'?!$('txtBox').hidden||!$('recap').hidden||!!(curInfo&&curInfo.looks&&curInfo.looks.length):k==='schnitt'&&curInfo&&curInfo.ganz?ebStudio():!$('post').classList.contains('tech')&&(k==='look'||!!(curInfo&&curInfo.looks&&curInfo.looks.length));
function ebZeig(){$('post').dataset.eb=EB;document.querySelectorAll('#ebTabs button').forEach(b=>{const an=b.dataset.e===EB;b.classList.toggle('on',an);b.setAttribute('aria-selected',an);b.hidden=!ebDa(b.dataset.e)})}
// aufgerufen, wenn die Angaben zum Video da sind (nach jedem show())
function ebUI(){if(last!==ebVon){ebVon=last;EB=curInfo&&curInfo.schnitt?'effekte':'schnitt'}if(!ebDa(EB))EB=['schnitt','text','look'].find(ebDa)||'look';ebZeig();$('ebTabs').hidden=$('post').classList.contains('tech');
 $('ebTipp').hidden=!(ER&&ER.shots.length);$('ebZeilen').hidden=!(mitText()&&song&&vidFor[last]===regKey());txtAnUI();ebAuf()}
function ebAuf(){if(EB==='effekte'&&ER&&(!ER.pk||ER.pk.zu))pkAuf();if(EB==='look')ebBilder()}
function ebGeh(k){if(!ER||k===EB||ER.baut||!ebDa(k))return;if(k==='schnitt'&&ebStudio()){ev('ebene',{k,studio:1});goStep('rec');return}const war=EB;EB=k;ev('ebene',{k});lookPrevClose();if(war==='schnitt')tsZu();if(war==='text')zlZu();ebZeig();$('post').scrollTop=0;if(war==='effekte'&&ER.pk)pkZu();ebAuf()}
document.querySelectorAll('#ebTabs button').forEach(b=>b.onclick=()=>ebGeh(b.dataset.e));
$('ebZeilen').onclick=()=>goStep('text');
// Vorschauen der Looks erst rechnen, wenn man sie sehen will
async function ebBilder(){const f=last,r=curInfo;if(!r||!r.looks||r.bilder||!r.looks.length||r.looks.every(l=>l.vid))return;r.bilder=1;let n;try{n=await api('/api/lookprev?file='+encodeURIComponent(f))}catch(e){}if(curInfo!==r)return;if(!n||!n.looks){r.bilder=0;return}r.looks=n.looks;lookKacheln(r)}
// Textspur unter den Einstellungen: antippen = hinspringen und die Zeile ändern
function ebZeilen(Z){const me=ER,d=$('erZl');d.innerHTML='';d.hidden=!Z.length;if(!me||!Z.length)return;const mal=()=>{if(ER!==me||!me.v.duration)return;const D=me.v.duration;Z.forEach(({s:a,e:b,t},i)=>{const x=document.createElement('button');x.type='button';x.style.left=100*a/D+'%';x.style.width=100*Math.max(.05,Math.min(b,D)-a)/D+'%';x.textContent=t;x.title=t;x.dataset.i=i;x.classList.toggle('on',me.zl===i);x.onclick=()=>{if(!ER||ER.baut)return;ER.v.currentTime=a+.02;zlAuf(i)};d.append(x)})};me.v.readyState>=1?mal():me.v.addEventListener('loadedmetadata',mal,{once:true})}
// neu rechnen, ohne das Video wegzunehmen
async function ebBau(id,was){const me=ER;if(!me)return;jobRun=true;jobFrom='result';cur=id;lastFor=vidFor[me.f]||'';let frei;me.baut=new Promise(q=>frei=q);$('post').inert=true;$('exportBtn').disabled=true;$('barI').style.width='0';$('erMsg').textContent='';
 const w=document.createElement('div');w.id='ebWart';w.setAttribute('role','status');w.innerHTML='<span></span><i><u></u></i><button type="button">Abbrechen</button>';w.querySelector('button').onclick=()=>jobCancel();$('stage').append(w);
 let s,fehl=0;for(;;){try{s=await api('/api/status?id='+id);fehl=0}catch(e){if(++fehl>8){s={state:'error',error:'Die Verbindung zur App ist weg.'}}}if(cur!==id)break;if(!s){await new Promise(q=>setTimeout(q,400));continue}const p=Math.round(s.progress||0);w.querySelector('span').textContent=was+' … '+p+' %';w.querySelector('u').style.width=$('barI').style.width=p+'%';$('log').textContent=(s.log||[]).join('\n');if(s.state!=='running')break;await new Promise(q=>setTimeout(q,400))}
 w.remove();me.baut=null;frei('');$('post').inert=false;const weg=cur!==id;if(!weg){jobRun=false;lbJobEnde(s.state==='done')}if(ER!==me)return;exportUI();
 if(weg||s.state==='cancelled')return;if(s.state==='error'){erMsg(s.error||'Das hat nicht geklappt.');return}
 if(lastFor)vidFor[s.file]=lastFor;if(ebVon===me.f)ebVon=s.file;pinWeiter(me.f,s.file,was);const t=me.v.currentTime,p=me.v.paused;show(s.file,t);if(p)ER.v.addEventListener('playing',()=>ER.v.pause(),{once:true});recent()}
// Einstellung mit der Nachbarin tauschen: beide Stellen zeigen den Inhalt der anderen, die Schnitte bleiben im Takt
async function tsRuck(d){const me=ER;if(!me||me.k<0||me.ruckt)return;const k=me.k,j=k+d,A=me.shots[k],B=me.shots[j];if(!B)return;const a=me.tausch.get(k)||A,b=me.tausch.get(j)||B;
 if(A.weg*.7>b.dur||B.weg*.7>a.dur){$('tsMsg').textContent='Einer der beiden Clips ist für die andere Stelle zu kurz.';return}
 const neu=(x,s)=>({c:x.c,start:+Math.max(0,Math.min(x.start,x.dur-s.weg)).toFixed(2),dur:x.dur,term:x.term,img:x.img});ev('ruck',{k,j});$('tsL').disabled=$('tsR').disabled=true;
 // immer beide Hälften, auch wenn inzwischen eine andere Ebene offen ist – sonst stünde ein Clip doppelt da
 await(me.ruckt=(async()=>{await tsNimm(neu(b,A),k);if(ER!==me)return;await tsNimm(neu(a,B),j)})());me.ruckt=null;if(ER===me&&me.k===k)tsAuf(j)}
$('tsL').onclick=()=>tsRuck(-1);$('tsR').onclick=()=>tsRuck(1);
