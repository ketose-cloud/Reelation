// v2.49: alle Textbilder werden vorab geholt (vorher erst, wenn die Zeile dran war – so lange stand das Bild der VORIGEN Zeile da)
function recCapBody(c,st,cs){const body={t:c.t,style:st,pw:Math.round($('recCrop').clientWidth*2),dur:capDur(c,cs?capEnde(c,cs):c.e),ws:capWsRel(c),ar:+recArOut().toFixed(4)};if(c.r2!=null)body.r2=+(c.r2-c.s).toFixed(2);if(capSeiten(st)&&cs&&cs.length)capSeitenBody(body,c,cs.filter(q=>q.t.trim()&&q.e>q.s));return body}
function recCaps(st){return capsEdl(st.pair?pairGroups(st).list:CAPS)}
let recCapGen=0;
function recCapPrefetch(from){const st=capStyle(),gen=++recCapGen,cs=recCaps(st).filter(c=>c.t.trim()&&c.e>c.s),i0=Math.max(0,cs.findIndex(c=>c.e>from)),q=cs.slice(i0).concat(cs.slice(0,i0));
 const next=()=>{if(gen!==recCapGen)return;const c=q.shift();if(!c)return;recCapGet(recCapBody(c,st,cs)).finally(next)};next();next()}
async function recCapGet(body){const key=JSON.stringify(body);if(CPV.has(key))return;CPV.set(key,'…');try{const x=await api('/api/capprev',body);if(!x||x.error)CPV.delete(key);else cpvPut(key,x,()=>{if(!recProbe)recCapStill()})}catch(e){CPV.delete(key)}}
function recCapPaint(c,dt,st,cs){const im=$('recCap');if(!c){im.hidden=true;return}
 const body=recCapBody(c,st,cs),key=JSON.stringify(body),r=CPV.get(key);if(r&&r!=='…'&&capAus(r,dt-c.s)){im.hidden=true;return}const s=r&&r!=='…'&&r.steps&&r.steps.length?capStep(r,dt-c.s):null;
 if(!s){if(im.dataset.key!==key)im.hidden=true;if(!r)recCapGet(body);return}
 if(im.dataset.src!==s.img){im.src=s.img;im.dataset.src=s.img}im.dataset.key=key;im.hidden=false;im.style.left=(s.x*100)+'%';im.style.top=(s.y*100+(r.sway?.45*Math.sin(2*Math.PI*.45*(dt-c.s)):0))+'%';im.style.width=(s.w*100)+'%';im.style.opacity=(r.offs||[]).some(o=>dt-c.s>=o[0]&&dt-c.s<=o[1])?0:1}
// Text an der Timeline-Stelle t (mit eigenem Ton: der Text gehört zur Video-Zeit, Stücke ohne Text zeigen nichts)
function capAtT(cs,t,sh,seiten){let r=null;for(let i=0;i<cs.length;i++){const c=cs[i],n=cs[i+1];if(t>=c.s+sh&&(seiten&&c.t.trim()||t<(n&&n.s-c.e<=CAP_SEAM?Math.max(c.e,n.s):c.e)+sh))r=c}return r}   // seiten: Vollschreiben/Collage stehen auch in der Pause (capAus blendet aus)
//   // überlappen zwei Zeilen, gilt die neuere
function recCapAt(t,cs){const st=capStyle();return capAtT(cs||recCaps(st),t,+$('capShift').value||0,capSeiten(st))}
// Probe. v2.47: zwei Video-Ebenen – die nächste Stelle steht schon bereit und wird am Schnitt umgeschaltet (vorher Ruckler: gleiche Ebene musste springen);
// ein Schnitt, hinter dem es nahtlos weitergeht, springt gar nicht
function recStop(){if(!recProbe)return;const p=recProbe;recProbe=null;(p.srcs||[]).forEach(s=>{try{s.stop()}catch(e){}});cancelAnimationFrame(p.raf);if(p.st){stStopp(p);return}if(p.mm){p.zu();$('recPlay').innerHTML=IC_PLAY;recPhDraw();if(mmAn())mmZeig(recT);recCapStill();return}const A=$('recVid'),B=$('recVid2');A.pause();B.pause();recVidTf(1);
 if(p.cur===B){const s=B.currentTime;A.addEventListener('seeked',()=>{if(!recProbe)B.style.opacity=0},{once:true});try{A.currentTime=s}catch(e){}}else B.style.opacity=0;$('recPlay').innerHTML=IC_PLAY;recPhDraw();recCapStill()}
const IC_PLAY='<svg class="recSvg" width="14" height="16" viewBox="0 0 14 16"><path d="M1.5 1.2v13.6L13.3 8z" fill="currentColor"/></svg>',IC_STOP='<svg class="recSvg" width="14" height="14" viewBox="0 0 14 14"><rect x="1" y="1" width="12" height="12" rx="2" fill="currentColor"/></svg>';
// Ton starten, zurück kommt die Uhr (Sekunden auf der Timeline – das, was gerade wirklich zu hören ist)
function recTon(A,p0,T,srcs){const lat=Math.min(0.5,(A.outputLatency||0)+(A.baseLatency||0)),tA=A.currentTime+0.02;
 const mk=(when,off,dur)=>{const s=A.createBufferSource();s.buffer=song.buf;s.connect(A.destination);s.start(when,Math.max(0,off),Math.max(0.01,dur));srcs.push(s)};
 if(recOwn()){const sts=recStarts();RECE.forEach((x,i)=>{const b0=sts[i],b1=b0+recLen(x);if(b1<=p0)return;const sk=Math.max(0,p0-b0);mk(tA+Math.max(0,b0-p0),x.a+sk,recLen(x)-sk)})}
 else mk(tA,song.start+p0,T-p0);return()=>p0+Math.max(0,A.currentTime-tA-lat)}
$('recPlay').onclick=async()=>{if(recProbe){recStop();return}if(!song||!recDur||!RECE.length)return;if(recOffen){stSpiel();return}stopSong();try{capSrc&&capSrc.stop()}catch(e){}clearTimeout(recSeekT);
 const A=ac();A.resume();const F=recFlat(),T=recTotal(),p0=recT>=T-0.05?0:recT,st=capStyle(),srcs=[];let v=$('recVid'),w=$('recVid2');w.style.opacity=0;recPhClick=false;
 const fs=k=>srcOf(recObj(F[k])),seam=k=>k>0&&fs(k)===fs(k-1)&&Math.abs(F[k].a-(F[k-1].a+F[k-1].t1-F[k-1].t0))<0.05,ready=k=>{for(let j=k+1;j<F.length;j++)if(!seam(j)){const S=fs(j),ab=()=>{try{w.currentTime=Math.min(F[j].a,S.dur-0.05)}catch(e){}};if(recVidQ(w,S))w.addEventListener('loadedmetadata',ab,{once:true});else ab();return j}return -1};
 const me=recProbe={srcs,raf:0,cur:v};$('recPlay').innerHTML=IC_STOP;ev('mini_probe',{t:p0,n:F.length});
 if(mmAn()){recPhClick=false;mmProbe(me,p0,()=>recTon(A,p0,T,srcs)).catch(e=>{recStop();mmFehler(e,'Abspielen')});return}
 const m=recMap(p0,F);recAktiv(fs(m.k));if(Math.abs(v.currentTime-m.s)>0.04)v.currentTime=Math.min(m.s,recDur-0.05);
 await Promise.race([v.play().catch(()=>{}),new Promise(r=>setTimeout(r,600))]);if(recProbe!==me)return;
 const zeit=recTon(A,p0,T,srcs);
 let k0=m.k,nx=ready(m.k),fixT=performance.now();const capL=recCaps(st);$('recTag').textContent='';$('recFxImg').hidden=true;recFollow(1);
 const tick=()=>{if(!recProbe)return;const t=zeit();if(t>=T){recT=0;recStop();recShowTl(0);return}
  const mm=recMap(t,F),now=performance.now();
  if(mm.k!==k0){let hard=false;for(let j=k0+1;j<=mm.k;j++)if(!seam(j))hard=true;if(hard){if(nx===mm.k&&w.readyState>=2){w.play().catch(()=>{});w.style.opacity=1;v.style.opacity=v===$('recVid')?1:0;v.pause();[v,w]=[w,v];if(v===$('recVid'))w.style.opacity=0;recProbe.cur=v}else{if(recVidQ(v,fs(mm.k)))v.addEventListener('loadedmetadata',()=>{try{v.currentTime=mm.s}catch(e){}v.play().catch(()=>{})},{once:true});else v.currentTime=mm.s}fixT=now;RECF=fs(mm.k);nx=ready(mm.k)}k0=mm.k}
  else if(Math.abs(v.currentTime-mm.s)>0.2&&now-fixT>600&&mm.s<recDur-0.1){v.currentTime=mm.s;fixT=now}
  const zA=({rein:1,raus:-1}[REC.move]||0)*Math.min(0.10,Math.max(0.06,0.0042*T)),zu=Math.min(1,t/T),ze=0.6*zu+0.4*(0.5-0.5*Math.cos(Math.PI*zu)),z=zA>0?1+zA*ze:zA<0?1-zA*(1-ze):1;
  recVidTf(z);
  recT=t;if(!recFollow(1))recPhDraw();const sh=+$('capShift').value||0;recCapPaint(recCapAt(t,capL),t-sh,st,capL);recProbe.raf=requestAnimationFrame(tick)};tick()};
function recSegs(){[['recFmt','fmt'],['recGrade','grade'],['recMove','move']].forEach(([id,k])=>document.querySelectorAll('#'+id+' button').forEach(b=>{b.classList.toggle('on',b.dataset.v===REC[k]);
 b.onclick=()=>{REC[k]=b.dataset.v;try{localStorage.setItem('rec',JSON.stringify(REC))}catch(e){}uPush({k:'set',el:'Mini '+k,v:b.dataset.v,where:'Bild'});recSegs();if(k==='fmt'&&RECC){if(b.dataset.v!=='frei')cropAlle();recLayout()}renderStepper();prevBox();recSetup();uSync('rec')}}))}
$('recGrid').onclick=e=>{e.stopPropagation();const b=$('recBox').classList.toggle('nogrid');$('recGrid').classList.toggle('on',!b);try{localStorage.setItem('recGrid',b?'0':'1')}catch(x){}};
try{if(localStorage.getItem('recGrid')==='0')$('recBox').classList.add('nogrid')}catch(e){}$('recGrid').classList.toggle('on',!$('recBox').classList.contains('nogrid'));
$('fRec').onchange=$('fRec2').onchange=async e=>{const el=e.target,f=[...el.files],n=RECS.length;if(!f.length)return;await loadRecs(f);el.value='';recNeuDa(n)};
// ein einzelner neuer Clip geht gleich auf – Stellen raussuchen
function recNeuDa(n){if(n&&RECS.length===n+1&&STEP==='rec'&&!recProbe)recOeffne(RECS[n])}
$('recLib').onchange=e=>{const x=RECLIB[+e.target.value];const n=RECS.length;e.target.value='';if(x)useRec(x,x.name).then(()=>recNeuDa(n))};recLib();recSegs();
// v2.38 – „immer läuft direkt das letzte Video, das erschreckt mich“: nicht mehr von selbst laden – Knopf „Letztes Video“ statt dessen
function recLastUI(){let r=null;try{r=JSON.parse(localStorage.getItem('recLast')||'null')}catch(e){}const b=$('recLastB');
 const ok=r&&r.id&&RECLIB.some(x=>x.id===r.id);b.hidden=!ok;if(ok){b.textContent='↺ Letztes Video: '+(r.name||'').replace(/\.[a-z0-9]+$/i,'').slice(0,40)+(r.clips&&r.clips.length>1?' + '+(r.clips.length-1):'');b.onclick=()=>recHol(r)}}
setTimeout(recLastUI,900);
// v2.38 – „Bildschirmaufnahme mit Facecam, schon fertig, Ton ist dabei – nur noch Text drüber“: Ton aus dem Video = Song
let OWNSND=false;const ownSound=()=>OWNSND&&song&&RECF&&RECS.some(s=>s.id===song.id);
async function recAsSong(j,name){const w=$('songWait');w.textContent='Hole den Ton aus „'+name+'“ …';
 let r={};try{r=await api('/api/recaudio',{id:j.id})}catch(e){r={error:String(e)}}
 if(!r||r.error){w.textContent=(r&&r.error)||'Ging nicht.';return}
 if(TAB==='mini'){if(!RECS.some(s=>s.id===j.id))await useRec(j,name);OWNSND=true}await useSong({id:r.id,preview:r.preview},name);ev('own_sound',{name});}
// Clip aus der Liste. Im Mini kommt auch das Bild mit: Liegt schon ein unbearbeiteter anderer Clip da, ersetzt er ihn, sonst kommt er dazu.
// In „Video + Text“ und „Squash“ zählt nur der Ton, die Bilder kommen dort aus den Clips
async function tonVon(j,name){if(TAB==='mini'&&RECS.length&&!RECS.some(s=>s.id===j.id)&&!recEdited&&!RECX.some(x=>x.p)){recNeu();await recAsSong(j,name);if(j.neuGeladen)recPutzen(3000);return}await recAsSong(j,name)}
$('fRecA').onchange=async e=>{const el=e.target,f=el.files[0];if(!f)return;el.value='';stopSong();const j=await loadRec(f,$('songWait'),true);if(j&&j.id)tonVon({...j,neuGeladen:1},f.name)};
// Mit Ton aus dem Video gehört der Text zur Video-Zeit: jede Zeile wandert dorthin, wo ihre Stelle in der Timeline liegt
// (erste Stelle, falls doppelt); Zeilen in rausgenommenen Stellen fallen weg. Mit Song bleibt der Text, wie er ist.
function capsEdl(cs){if(!recOwn()||!RECE.length||!song)return cs;const st=recStarts();
 const map=x=>{const a=song.start+x;for(let i=0;i<RECE.length;i++){const b=RECE[i];if(a>=b.a-1e-3&&a<=b.b+1e-3)return st[i]+(a-b.a)}return null};
 const out=[];for(const o of cs){const mid=(o.s+o.e)/2,m=map(mid);if(m==null)continue;const d=m-mid,f=x=>+(x+d).toFixed(2);
  out.push(Object.assign({},o,{s:Math.max(0,f(o.s)),e:f(o.e)},o.w?{w:o.w.map(x=>typeof x==='number'?f(x):Object.assign({},x,{s:f(+x.s)},x.e!=null?{e:f(+x.e)}:{}))}:{},o.r2!=null?{r2:f(o.r2)}:{}))}
 return out.sort((a,b)=>a.s-b.s)}
async function miniGo(){if(!RECF){goStep('rec');return}if(!song){goStep('song');return}recStop();if(recOffen)recZu();if(regKey()!==capsFor)await memLoad();$('navNext').disabled=true;await timingReady();$('navNext').disabled=false;memSave(true);if(!RECE.length)recDefault();
 const F=recFlat(),T=recTotal(),own=recOwn();if(T<2){goStep('rec');recMsg('Zu kurz – mindestens 2 Sekunden');return}
 const c=capsEdl(capsOut()).filter(x=>x.s<T-0.1).map(x=>x.e>T?Object.assign({},x,{e:+T.toFixed(2)}):x);if(!c.length&&!confirm('Noch kein Text da. Trotzdem ohne Untertitel machen?'))return;
 const vor=last?{von:last,vonfx:ER&&ER.f===last?pkDazu():null}:{};       // v3.13: Effekte vom letzten Bauen kommen auf unveränderten Schnitten wieder mit
 $('log').textContent='';$('barI').style.width='0';busyUI('Baut dein Video …');const sync=!own&&F.every(x=>recInSync(x,x.t0)),r3=x=>+x.toFixed(3),A=nahClips();
 const o=Object.assign(vor,{rec:RECS[0].id,clips:A.clips,song:{id:song.id,start:song.start,end:own?song.end:r3(song.start+T),name:song.name},captions:c,capstyle:capStyle(),fmt:REC.fmt,grade:REC.grade,move:REC.move,
  at:F[0].a,sync:sync||own,crop:RECS[0].crop,edl:F.map(x=>[r3(x.a),r3(x.a+x.t1-x.t0),recObj(x).fx||null,A.nr(recObj(x))]),aud:own?RECE.map(x=>[r3(x.a),r3(x.b)]):null});
 if(mmAn()){let z='';try{o.motor=await mmExport((t,p)=>{if(t!==z){z=t;$('log').textContent=t}$('barI').style.width=p+'%'});if(!o.motor)return}catch(e){mmFehler(e,'Export');if(!jobRun)return;$('log').textContent='Nehme den bisherigen Weg …'}}
 const r=await api('/api/mini',o);
 if(r.error)return jobNein(r.error);
 ev('mini_go',{fmt:REC.fmt,n:F.length,clips:new Set(F.map(x=>srcOf(recObj(x)).id)).size,v2:RECV.length,L:+T.toFixed(1),sync,lines:c.length,style:capStyle().look,nah:F.filter(x=>nahVon(recObj(x))).length,fx:o.edl.map(x=>(x[2]||{}).m).filter(Boolean).join(',')});jobGo(r.id)}
