// v2.25: Stimm-Trennung – Test misst an deinen korrigierten Zeilen, ob sie dir Korrekturen spart
function sepText(r){const t=r.test;let s=(r.active?'Gerade AN':'Gerade AUS')+(r.mode==='auto'?' (automatisch)':'')+'. ';
 if(t)s+='Letzter Test ('+t.date+', '+t.n+' Ausschnitte, '+t.words+' Wörter): ohne Trennung '+t.err_off+' Wörter falsch, mit '+t.err_on+
  ' · Wartezeit '+t.t_off+' s → '+t.t_on+' s'+(t.dt_off!=null&&t.dt_on!=null?' · Zeilenanfang daneben Ø '+t.dt_off+' s → '+t.dt_on+' s':'')+'. '+(t.on?'→ lohnt sich, bleibt an.':'→ bringt bei dir zu wenig, bleibt aus.');
 else s+='Noch nicht getestet – passiert von selbst.';
 const g=r.modell;if(g&&g.words)s+=' Großes Sprachmodell: '+g.err_on+' statt '+g.err_off+' Wörter falsch → '+(g.on?'wird benutzt.':'bleibt aus.');
 if(r.tune&&r.tune.state==='running')s+=' · Läuft gerade im Hintergrund: '+(r.tune.msg||'…');if(r.fail)s+=' · Test ging zuletzt nicht: '+r.fail;return s}
async function sepInfo(){let r;try{r=await api('/api/sep',{})}catch(e){return}$('sepMode').value=r.mode;timUI(r);$('sepInfo').textContent=sepText(r)}
// v2.97: genaues Timing (eigenes Modell) oder der Weg von vorher
function timUI(r){$('timMode').value=r.timing;const w=r.wann;$('timInfo').textContent=r.timing==='alt'?'Wie bis Version 2.96.':w.da?'Bereit.':w.state==='laedt'?'Lädt einmalig 355 MB: '+w.pct+' %. Bis dahin wie bisher.':w.state==='fehler'?'Laden ging nicht, bis dahin wie bisher. Beim nächsten Start versucht er es wieder.':'Lädt einmalig 355 MB, bis dahin wie bisher.'}
$('timMode').onchange=async e=>{timUI(await api('/api/sep',{timing:e.target.value}));ev('click',{label:'Text-Timing',v:e.target.value})};
$('sepMode').onchange=async e=>{const r=await api('/api/sep',{mode:e.target.value});$('sepInfo').textContent=sepText(r);ev('click',{label:'Stimme trennen',v:e.target.value})};
$('sepTest').onclick=async()=>{const b=$('sepTest');b.disabled=true;$('sepMsg').textContent='Startet … (dauert ein paar Minuten)';
 const r=await api('/api/septest',{});if(r.error){$('sepMsg').textContent=r.error;b.disabled=false;return}ev('click',{label:'Stimm-Test'});
 const tp=async()=>{const st=await api('/api/status?id='+r.id);$('sepMsg').textContent=(st.log||[]).slice(-1)[0]||'…';
  if(st.state==='running')return setTimeout(tp,1500);b.disabled=false;if(st.state==='error')$('sepMsg').textContent='⚠ '+st.error;sepInfo()};tp()};
async function appInfo(){storeInfo();sepInfo();let r={};try{r=await api('/api/appinfo')}catch(e){return}
 $('appInfo').textContent=r.installed?('Installiert: '+r.path+(r.running_as_app?' · läuft gerade als App':'')+(r.app_version&&r.app_version!==r.version?' · App-Version '+r.app_version:'')):'Noch nicht installiert.';
 $('appInstall').textContent=r.installed?'🖥 App neu installieren / aktualisieren':'🖥 Als Mac-App installieren';
 $('changelog').innerHTML='';(r.changelog||[]).forEach(([v,items])=>{const b=document.createElement('b');b.textContent='v'+v;const ul=document.createElement('ul');items.forEach(t=>{const li=document.createElement('li');li.textContent=t;ul.appendChild(li)});$('changelog').append(b,ul)})}
$('appInstall').onclick=async()=>{$('appInstall').disabled=true;$('appInfo').textContent='Installiere …';const r=await api('/api/install',{});$('appInstall').disabled=false;
 if(r.error){$('appInfo').textContent=r.error;return}$('appInfo').textContent='✓ Installiert: '+r.path+'. Ab jetzt einfach „Reelation“ in Programme / Spotlight öffnen.';ev('app_install',{path:r.path})};
$('appQuit').onclick=async()=>{if(!confirm('Reelation beenden?'))return;try{await api('/api/quit',{})}catch(e){}document.body.innerHTML='<div style="padding:80px;text-align:center;font:20px -apple-system,sans-serif;color:#9aa1bd">Reelation ist beendet. Du kannst das Fenster schließen.</div>'};
let UPD={};
function updUI(r){if(r)UPD=r;const ready=UPD.state==='ready'&&UPD.version;$('updBtn').hidden=!ready;$('updGo').hidden=!ready;
 if(ready)$('updBtn').textContent='⬆ Update '+UPD.version;
 const when=UPD.checked?' · zuletzt geschaut '+new Date(UPD.checked*1000).toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'}):'';
 $('updInfo').textContent=ready?('Version '+UPD.version+' ist bereit.')
  :UPD.state==='checking'?'Schaue auf GitHub nach …':UPD.state==='current'?('Du hast die neueste Version (v'+(UPD.current||'__VERSION__')+')'+when+'.')
  :UPD.state==='error'?('Konnte gerade nicht nachschauen ('+UPD.error+'). Ich probier es beim nächsten Start wieder.')
  :(UPD.auto===false?'Im Terminal keine Auto-Updates.':'Kommen automatisch.');
 const ul=$('updNews');ul.innerHTML='';(ready?UPD.news||[]:[]).forEach(t=>{const li=document.createElement('li');li.textContent=t;ul.appendChild(li)})}
async function updLoad(){try{updUI(await api('/api/update'))}catch(e){}}
$('updBtn').onclick=()=>{openSheet('settings');updLoad()};
$('updCheck').onclick=async()=>{$('updCheck').disabled=true;updUI({state:'checking'});try{updUI(await api('/api/update_check',{}))}catch(e){}$('updCheck').disabled=false};
$('updGo').onclick=async()=>{const r=await api('/api/restart',{});if(r.error){alert(r.error);return}ev('update_restart',{to:UPD.version});
 document.body.innerHTML='<div style="padding:80px;text-align:center;font:20px -apple-system,sans-serif;color:#9aa1bd">Starte neu mit Version '+UPD.version+' …</div>';
 const want=UPD.version;let n=0;const t=setInterval(async()=>{n++;try{const p=await(await fetch('/api/ping')).json();if(p.version===want){clearInterval(t);location.reload()}}catch(e){}if(n>90)clearInterval(t)},1000)};
function ping(){fetch('/api/ping').then(r=>r.json()).then(d=>{if((d.update||'')!==(UPD.state==='ready'?UPD.version:''))updLoad()}).catch(()=>{})}
setInterval(ping,20000);setTimeout(ping,8000);updLoad();
$('btnRecent').onclick=()=>openSheet('recent');$('btnSettings').onclick=()=>openSheet('settings');$('sheetClose').onclick=closeSheet;$('sheet').onclick=e=>{if(e.target.id==='sheet')closeSheet()};
// v2.38 – Größen für „Video + Text“ (wie bei CharlieScreen): Chip in der Kachel wählt die Größe und startet
const VFMTS=[['reel','9:16',9/16,'Reel'],['p45','4:5',0.8,'Feed'],['square','1:1',1,'Quadrat'],['l54','5:4',1.25,'Quer'],['landscape','16:9',16/9,'Breit'],['l43','4:3',4/3,'Retro'],['w219','21:9',21/9,'Kino']];
let VFMT='reel';try{const v=localStorage.getItem('vfmt');if(VFMTS.some(x=>x[0]===v))VFMT=v}catch(e){}
const vfAr=()=>(VFMTS.find(x=>x[0]===VFMT)||VFMTS[0])[2],vfName=()=>(VFMTS.find(x=>x[0]===VFMT)||VFMTS[0])[1];
function vfIcon(k){const x=VFMTS.find(v=>v[0]===k)||VFMTS[0],ar=x[2],ic=$('vfIcon'),cap=$('vfCap');if(!ic)return;
 const M=174,w=ar>=1?M:Math.round(M*ar),h=ar>=1?Math.round(M/ar):M;ic.style.setProperty('--w',w+'px');ic.style.setProperty('--h',h+'px');if(cap)cap.textContent=x[3]+' · '+x[1]}
function vfUI(){const box=$('vfmts');if(!box)return;box.innerHTML='';VFMTS.forEach(([k,l,ar,n])=>{const c=document.createElement('span');c.className='vf'+(k===VFMT?' on':'');c.dataset.f=k;c.title=n+' '+l;
  const M=26,w=ar>=1?M:Math.round(M*ar),h=ar>=1?Math.round(M/ar):M;c.innerHTML='<span class="bx"><i style="width:'+w+'px;height:'+h+'px"></i></span><b>'+n+'</b><small>'+l+'</small>';
  c.onmouseenter=()=>vfIcon(k);c.onmouseleave=()=>vfIcon(VFMT);box.appendChild(c)});vfIcon(VFMT)}
vfUI();
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=e=>{const vc=e.target&&e.target.closest&&e.target.closest('.vf'),f=vc&&vc.dataset.f;
 if(f){VFMT=f;try{localStorage.setItem('vfmt',f)}catch(x){}vfUI();uPush({k:'set',el:'Format',v:f,where:'Start'})}
 setTab(b.dataset.t);ev('tab',{tab:b.dataset.t,fmt:b.dataset.t==='text'?VFMT:undefined});goStep('song')});
(()=>{const st=document.createElement('style');st.textContent=Object.keys(FONTS).map(k=>"@font-face{font-family:'rg-"+k+"';src:url('/font/"+k+"')}").join('');document.head.appendChild(st);
 Object.entries(FONTS).forEach(([k,v])=>{const b=document.createElement('button');b.type='button';b.dataset.f=k;b.style.fontFamily="'rg-"+k+"',Impact,sans-serif";
  b.innerHTML='<span style="display:inline-block;transform:scaleY('+Math.min(1.4,v[2])+');font-size:'+Math.round(22*v[4])+'px;font-weight:'+(v[3]||400)+'">MOVE OUT</span><small></small>';b.querySelector('small').textContent=v[0];b.onclick=()=>{capFont=k;fontsUI();capSave();prevShow(CAPS[0])};$('fonts').appendChild(b)});fontsUI()})();
function fontsUI(){document.querySelectorAll('#fonts button').forEach(b=>b.classList.toggle('on',b.dataset.f===capFont))}
let capAcc='rot';
function capStyle(){return{acc:capAcc,font:capFont,color:$('capColor').value,custom:$('capCustom').value,look:$('capLook').value,anim:$('capAnim').value,size:(+$('capSize').value)/100,pos:$('capPos').value,contrast:$('capContrast').value,upper:$('capUpper').checked,shift:+$('capShift').value,pair:$('capPair').checked,yoff:+(+$('capY').value/100).toFixed(3)}}
function capsClean(){return CAPS.filter(c=>c.t.trim()&&c.e>c.s).map(c=>{const o={t:c.t.trim().replace(/\s*\/\s*/g,' / '),s:+(+c.s).toFixed(2),e:+(+c.e).toFixed(2)},ws=capWs(c);if(ws)o.w=ws;if(c.m)o.m=1;if(c.a&&ws)o.a=c.a;if(c.k0)o.u=1;const q=ws&&c.w.map((w,i)=>w.q?i:-1).filter(i=>i>=0);if(q&&q.length)o.q=q;return o})}
