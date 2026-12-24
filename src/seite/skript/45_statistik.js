/* ---------- Statistik (v2.11): Screenshots → Zahlen → Video, Kurve über den Schnitten ---------- */
const STAT_F=[['views','Aufrufe'],['likes','Likes'],['comments','Kommentare'],['shares','Geteilt'],['saves','Gespeichert']];
const PLAT_N={instagram:'Instagram',tiktok:'TikTok',youtube:'YouTube'},PLAT_C={instagram:'#e23ad8',tiktok:'#1677e8',youtube:'#ff3b30'};
const KEY_N={views:'Aufrufe',reach:'Betrachter',likes:'Likes',comments:'Kommentare',shares:'Geteilt',saves:'Gespeichert',reposts:'Reposts',follows:'Follower',
 avg_watch:'Ø Wiedergabe',total_watch:'Abspielzeit',completion:'ganz angesehen',avg_pct:'Ø angesehen',skip_rate:'übersprungen',share_rate:'Geteilt-Rate',
 like_rate:'Like-Rate',save_rate:'Gespeichert-Rate',repost_rate:'Repost-Rate',comment_rate:'Kommentar-Rate',views7d:'Aufrufe 7 Tage',drop_at:'meiste weg bei',
 src_reels:'Reels-Tab',src_explore:'Explore',src_profile:'Profil',src_feed:'Feed',src_stories:'Stories',src_fyp:'Für dich',src_other:'Andere',src_search:'Suche',src_follow:'Gefolgt',src_dm:'Nachrichten',src_sound:'Sound'};
const KEY_ORDER=['views','reach','skip_rate','avg_watch','avg_pct','completion','likes','like_rate','comments','comment_rate','shares','share_rate','saves','save_rate','reposts','repost_rate','follows','drop_at','views7d','total_watch'];
const de=(v,d)=>Number(v).toLocaleString('de-DE',{maximumFractionDigits:d==null?1:d});
function fmtKey(k,v){if(v==null)return'';if(/_rate$|^completion$|^avg_pct$|^src_/.test(k))return de(v)+' %';if(k==='avg_watch'||k==='drop_at')return de(v)+' s';
 if(k==='total_watch')return v>=3600?de(v/3600)+' h':v>=60?Math.round(v/60)+' min':de(v)+' s';return de(v,0)}
function chips(m,plat,max){const el=document.createElement('div');el.className='ch';KEY_ORDER.filter(k=>m[k]!=null).slice(0,max||9).forEach(k=>{const c=document.createElement('span');
 c.className='chip '+(plat==='instagram'?'ig':plat==='tiktok'?'tt':'');c.textContent=(k==='views'||k==='reach'||k==='follows'?fmtKey(k,m[k])+' '+KEY_N[k]:KEY_N[k]+' '+fmtKey(k,m[k]));el.appendChild(c)});return el}
let STATS=null,REVIEW=null;
function statsDraw(r){STATS=r;$('statsMd').innerHTML=r.md?mdHtml(r.md):'';if(r.inbox)$('shotInboxName').textContent=r.inbox.replace('/',' › ');$('shotInbox').hidden=!r.inbox;
 const L=$('statsList');L.innerHTML='';
 if(!r.videos.length){L.innerHTML='<p class="hint">Noch kein Video gesendet. Sobald du eins mit ☁️ sendest, taucht es hier auf – dann Screenshots der Insights reinziehen.</p>';return}
 r.videos.forEach(v=>L.appendChild(vCard(v)))}
function vCard(v){const d=document.createElement('div');d.className='vcard';
 const im=document.createElement(v.thumb?'img':'div');if(v.thumb){im.src=v.thumb;im.loading='lazy'}else im.className='noimg';d.appendChild(im);
 const b=document.createElement('div');const nm=document.createElement('div');nm.className='nm';nm.textContent=v.file;nm.title=v.file;
 const sub=document.createElement('div');sub.className='sub';sub.textContent=(v.label||'')+(v.sent?' · gesendet '+String(v.sent).slice(8,10)+'.'+String(v.sent).slice(5,7)+'.':'')+(v.dur?' · '+de(v.dur)+' s':'')+(v.fp?'':' · ohne Fingerabdruck');
 b.append(nm,sub);
 if(v.score!=null){const s=document.createElement('span');s.className='badge';s.textContent=(v.score>=0.3?'🔥 ':v.score<=-0.3?'🧊 ':'')+'Leistung '+(v.score>0?'+':'')+de(v.score)+' gegen deinen Schnitt';b.appendChild(s)}
 const plats=Object.entries(v.plats||{});
 plats.forEach(([p,x])=>{const row=document.createElement('div');row.className='pl';const t=document.createElement('span');t.className='chip '+(p==='instagram'?'ig':'tt');
  t.textContent=PLAT_N[p]+(x.t?' · '+String(x.t).slice(8,10)+'.'+String(x.t).slice(5,7)+'. '+String(x.t).slice(11,16):'');row.appendChild(t);
  const c=chips(x.m,p,7);c.style.margin='0';row.appendChild(c);b.appendChild(row)});
 const curves=plats.filter(([p,x])=>x.ret&&x.ret.length);
 if(curves.length&&v.dur)b.appendChild(retChart(v,curves));
 curves.forEach(([p,x])=>{const st=x.story;if(!st)return;const e=document.createElement('div');e.className='story';const h=st.hold||{};
  const pc=x=>x==null?'–':de(x,0);
  e.innerHTML='<b style="color:'+PLAT_C[p]+'">'+PLAT_N[p]+'</b>: nach 1 s noch <b>'+pc(h['1'])+' %</b>, nach 3 s <b>'+pc(h['3'])+' %</b>. Größter Absprung: −'+de(st.drop.pct,0)+' % ab '+de(st.drop.at)+' s'+(st.drop.what&&st.drop.what.length?' – '+st.drop.what.map(w=>w.replace(/</g,'&lt;')).join(', '):'');b.appendChild(e)});
 Object.keys(PLAT_N).forEach(p=>{const hs=(v.hist||[]).filter(h=>h.plat===p);if(hs.length<2)return;const e=document.createElement('div');e.className='story';
  e.textContent='Aufrufe '+PLAT_N[p]+': '+hs.map(h=>de(h.views,0)+' ('+String(h.t).slice(8,10)+'.'+String(h.t).slice(5,7)+'.)').join(' → ');b.appendChild(e)});
 const det=document.createElement('details');const sm=document.createElement('summary');sm.textContent='✏️ Zahlen von Hand';det.appendChild(sm);det.appendChild(manualBox(v));b.appendChild(det);
 d.appendChild(b);return d}
function retChart(v,curves){const W=600,H=150,L=34,R=8,T=10,B=24,ns='http://www.w3.org/2000/svg';const sv=document.createElementNS(ns,'svg');sv.setAttribute('viewBox','0 0 '+W+' '+H);sv.setAttribute('class','rc');
 const X=t=>L+(W-L-R)*t/v.dur,Y=p=>T+(H-T-B)*(1-p/100);const el=(n,a)=>{const e=document.createElementNS(ns,n);for(const k in a)e.setAttribute(k,a[k]);sv.appendChild(e);return e};
 if(v.hook&&v.hook[1]>v.hook[0]){el('rect',{x:X(v.hook[0]),y:T,width:X(v.hook[1])-X(v.hook[0]),height:H-T-B,fill:'#ffd60a14'});el('text',{x:X(v.hook[0])+3,y:T+11}).textContent='Hook'}
 (v.caps||[]).forEach(c=>{const r=el('rect',{x:X(c.s),y:H-B+4,width:Math.max(2,X(c.e)-X(c.s)),height:5,rx:2,fill:'#8b7bff88'});const ti=document.createElementNS(ns,'title');ti.textContent=c.t;r.appendChild(ti)});
 [0,50,100].forEach(p=>{el('line',{x1:L,x2:W-R,y1:Y(p),y2:Y(p),stroke:'#ffffff14'});el('text',{x:L-4,y:Y(p)+4,'text-anchor':'end'}).textContent=p+'%'});
 (v.cuts||[]).forEach(c=>el('line',{x1:X(c),x2:X(c),y1:T,y2:H-B,stroke:'#ffffff30','stroke-dasharray':'2 3'}));
 for(let s=0;s<=v.dur;s+=v.dur>30?10:5)el('text',{x:X(s),y:H-4,'text-anchor':'middle'}).textContent=s+' s';
 curves.forEach(([p,x])=>{el('polyline',{points:x.ret.map(([f,q])=>X(f*v.dur)+','+Y(q)).join(' '),fill:'none',stroke:PLAT_C[p],'stroke-width':2.2,'stroke-linejoin':'round'});
  const st=x.story;if(st&&st.drop&&st.drop.pct>=5){const a=st.drop.at,w=Math.min(1,v.dur-a);el('rect',{x:X(a),y:T,width:X(a+w)-X(a),height:H-T-B,fill:'#ff3b3022'});
   el('text',{x:X(a+w)+4,y:T+24,style:'fill:#ff8a80'}).textContent='−'+de(st.drop.pct,0)+' %'}});
 return sv}
function manualBox(v){const box=document.createElement('div');box.className='stat';const g=document.createElement('div');g.className='g';const ins={};
 STAT_F.forEach(([k,lab])=>{const w=document.createElement('div');const l=document.createElement('label');l.textContent=lab;const i=document.createElement('input');i.type='text';i.inputMode='numeric';i.placeholder='–';
  i.value=v[k]!=null?Number(v[k]).toLocaleString('de-DE'):'';ins[k]=i;w.append(l,i);g.appendChild(w)});
 const pw=document.createElement('div');const pl=document.createElement('label');pl.textContent='Plattform';const ps=document.createElement('select');
 [['instagram','Instagram'],['tiktok','TikTok'],['youtube','YouTube']].forEach(([k,n])=>{const o=document.createElement('option');o.value=k;o.textContent=n;ps.appendChild(o)});ps.value=v.platform||localStorage.getItem('statplat')||'instagram';pw.append(pl,ps);g.appendChild(pw);
 const ft=document.createElement('div');ft.className='ft';const b=document.createElement('button');b.type='button';b.textContent='Speichern';const sc=document.createElement('span');sc.className='sc';
 b.onclick=async()=>{const body={file:v.file,platform:ps.value};STAT_F.forEach(([k])=>body[k]=ins[k].value);localStorage.setItem('statplat',ps.value);b.disabled=true;b.textContent='…';
  const r2=await api('/api/stats',body);b.disabled=false;b.textContent='Speichern';if(r2.error){sc.textContent=r2.error;return}uPush({k:'set',el:'Zahlen',v:v.file,where:'Zahlen'});statsDraw(r2)};
 ft.append(b,sc);box.append(g,ft);return box}
async function statsLoad(){$('statsList').innerHTML='<p class="hint">Lade …</p>';try{statsDraw(await api('/api/stats'))}catch(e){$('statsList').textContent='Ging nicht.'}}
async function shotUpload(files){files=[...files].filter(f=>/^image\//.test(f.type)||/\.(png|jpe?g|heic|webp)$/i.test(f.name));if(!files.length)return;
 const R=$('shotReview');R.hidden=false;R.innerHTML='<h3>Lese '+files.length+' Screenshot'+(files.length>1?'s':'')+' …</h3><p class="hint" id="shotProg"></p>';const ids=[],errs=[];
 for(let i=0;i<files.length;i++){const f=files[i];$('shotProg').textContent=(i+1)+' / '+files.length+': '+f.name;
  try{const r=await fetch('/api/shot',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name||'eingefuegt.png'),'X-Mtime':String(f.lastModified||Date.now())},body:f});const j=await r.json();
   if(j.id)ids.push(j.id);if(j.error)errs.push((f.name||'Bild')+': '+j.error)}catch(e){errs.push((f.name||'Bild')+': '+e)}}
 ev('shots_upload',{n:files.length,ok:ids.length,errs:errs.length});await shotReview(ids,errs)}
async function shotReview(ids,errs){const R=$('shotReview');if(!ids.length){R.innerHTML='<h3>Nichts erkannt</h3>'+(errs||[]).map(e=>'<p class="hint warn">'+e.replace(/</g,'&lt;')+'</p>').join('');return}
 R.innerHTML='<h3>Ordne zu …</h3>';const r=await api('/api/shots/review',{ids});if(r.error){R.innerHTML='<h3>'+r.error+'</h3>';return}REVIEW=r.items;drawReview(errs)}
function drawReview(errs){const R=$('shotReview');R.innerHTML='';const h=document.createElement('h3');const nq=REVIEW.filter(x=>!x.sure).length;
 h.textContent='Erkannt: '+REVIEW.length+' Eintr'+(REVIEW.length===1?'ag':'äge')+(nq?' – '+nq+' bitte kurz prüfen':' – alles klar zugeordnet');R.appendChild(h);
 (errs||[]).forEach(e=>{const p=document.createElement('p');p.className='hint warn';p.textContent=e;R.appendChild(p)});
 const vids=(STATS&&STATS.videos)||[];
 REVIEW.forEach(it=>{const row=document.createElement('div');row.className='rv';const im=document.createElement('img');im.src=it.thumb||('/shot/'+it.shots[0]+'.jpg');row.appendChild(im);
  const mid=document.createElement('div');const k=document.createElement('div');k.className='k';k.textContent=(PLAT_N[it.plat]||'?')+' · '+(it.kind==='list'?'Liste'+(it.title?' „'+it.title+'“':''):'Detailansicht'+(it.shots.length>1?' ('+it.shots.length+' Bilder)':''))+(it.ret?' · mit Kurve':'');
  mid.append(k,chips(it.m,it.plat,8));row.appendChild(mid);
  const right=document.createElement('div');const sel=document.createElement('select');const add=(v,t)=>{const o=document.createElement('option');o.value=v;o.textContent=t;sel.appendChild(o)};
  add('','— nicht speichern —');const seen=new Set();(it.cands||[]).forEach(c=>{seen.add(c.file);add(c.file,c.file.replace(/\.mp4$/,'')+'  ('+c.why+')')});
  vids.filter(x=>!seen.has(x.file)).forEach(x=>add(x.file,x.file.replace(/\.mp4$/,'')));sel.value=it.pick||'';
  const ok=document.createElement('div');const upd=()=>{it.file=sel.value;ok.className='ok '+(sel.value?(it.sure&&sel.value===it.pick?'y':'q'):'');ok.textContent=!sel.value?'wird nicht gespeichert':it.sure&&sel.value===it.pick?'✓ sicher erkannt':sel.value===it.pick?'? wahrscheinlich – kurz prüfen':'von dir gewählt'};
  sel.onchange=()=>{upd();uPush({k:'set',el:'Zuordnung',v:sel.value,where:'Statistik'})};upd();right.append(sel,ok);row.appendChild(right);R.appendChild(row)});
 const ft=document.createElement('div');ft.className='rvft';const sv=document.createElement('button');sv.type='button';sv.className='pri';const no=document.createElement('button');no.type='button';no.textContent='Verwerfen';
 const n=()=>REVIEW.filter(x=>x.file).length;sv.textContent='✓ Speichern';sv.onclick=async()=>{const items=REVIEW.filter(x=>x.file).map(x=>({file:x.file,plat:x.plat,m:x.m,ret:x.ret,t:x.t,shots:x.shots}));
  if(!items.length){R.hidden=true;return}sv.disabled=true;sv.textContent='Speichere …';const r=await api('/api/shots/save',{items});
  ev('shots_save',{n:items.length,auto:REVIEW.filter(x=>x.file&&x.sure&&x.file===x.pick).length,changed:REVIEW.filter(x=>x.file&&x.file!==x.pick).length});
  R.innerHTML='<h3>✓ '+(r.saved||0)+' gespeichert</h3><p class="hint">Auswertung aktualisiert.</p>';REVIEW=null;if(!r.error)statsDraw(r)};
 no.onclick=()=>{R.hidden=true;REVIEW=null};ft.append(sv,no);R.appendChild(ft)}
$('shotPick').onclick=()=>$('shotFile').click();$('shotFile').onchange=e=>{shotUpload(e.target.files);e.target.value=''};
$('shotInbox').onclick=async()=>{const R=$('shotReview');R.hidden=false;R.innerHTML='<h3>Schaue im iCloud-Ordner nach …</h3>';const r=await api('/api/shots/inbox',{});
 if(r.error){R.innerHTML='<h3>'+r.error+'</h3>';return}if(!r.ids.length){R.innerHTML='<h3>Keine neuen Screenshots im Ordner</h3><p class="hint">Leg sie vom iPhone in iCloud Drive › '+($('shotInboxName').textContent||'clip transfer › Zahlen')+'.</p>';return}
 ev('shots_inbox',{n:r.ids.length});await shotReview(r.ids,[])};
{const dz=$('sheetStats');['dragenter','dragover'].forEach(t=>dz.addEventListener(t,e=>{e.preventDefault();$('shotDrop').classList.add('over')}));
 ['dragleave','drop'].forEach(t=>dz.addEventListener(t,e=>{if(t==='dragleave'&&dz.contains(e.relatedTarget))return;$('shotDrop').classList.remove('over')}));
 dz.addEventListener('drop',e=>{e.preventDefault();shotUpload(e.dataTransfer.files)});
 document.addEventListener('paste',e=>{if($('sheet').hidden||$('sheetStats').hidden)return;const fs=[...(e.clipboardData||{}).items||[]].filter(i=>i.kind==='file').map(i=>i.getAsFile()).filter(Boolean);if(fs.length){e.preventDefault();shotUpload(fs)}})}
function mdHtml(t){const esc=x=>x.replace(/&/g,'&amp;').replace(/</g,'&lt;');return t.split('\n').map(l=>{l=esc(l).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/`(.+?)`/g,'<code>$1</code>').replace(/^_(.+)_$/,'<i>$1</i>');
 return l.startsWith('# ')?'':l.startsWith('## ')?'<h3>'+l.slice(3)+'</h3>':l.startsWith('- ')?'<div class="li">'+l.slice(2)+'</div>':l?'<p class="hint">'+l+'</p>':''}).join('')}
async function learn(){$('learnBody').innerHTML='<p class="hint">Werte aus …</p>';try{const r=await api('/api/insights');$('learnBody').innerHTML=mdHtml(r.md||'')}catch(e){$('learnBody').textContent='Auswertung ging nicht.'}}
$('btnLearn').onclick=()=>openSheet('learn');$('btnStats').onclick=()=>openSheet('stats');$('lRefresh').onclick=learn;
$('lReport').onclick=async()=>{uFlush();$('lMsg').textContent='Schreibe Bericht …';const r=await api('/api/report',{});$('lMsg').textContent=r.error||('Gespeichert – liegt markiert im Finder.')};
