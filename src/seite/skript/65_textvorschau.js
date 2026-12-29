// v2.43 – Bericht 19.12.: „das Mitlaufen beim Text funktioniert einfach nicht … der Brick wird angezeigt, aber unten der Rahmen dazu nicht“.
// Ursache: prevShow3 kehrte bei schon geladenem Vorschaubild (seit v2.40 fast immer) VOR der Markierung zurück, und capFollow startete
// das weiche Scrollen in jedem Bild neu (WebKit kam so nie an). Jetzt: Markierung immer zuerst, Scrollen nur beim Zeilenwechsel.
let capNowI=-1,capFolI=-1;
function capMark(i){if(i===capNowI&&document.querySelector('#caps .cap.now'))return;capNowI=i;document.querySelectorAll('#caps .cap').forEach(r=>r.classList.toggle('now',+r.dataset.i===i))}
// Flackern wie burn_captions/flicker_offs: zweimal aus beim Einschalten, danach ab und zu ein Aussetzer
function flickOn(dt,i){if(dt<0)return true;if(dt<0.3)return !((dt>=0.067&&dt<0.133)||(dt>=0.2&&dt<0.27));if(dt<1)return true;
 const k=Math.floor((dt-1)/1.4),h=Math.abs(Math.sin((k+1)*12.9898+i*78.233)*43758.5453)%1,at=1+k*1.4+h*0.9;return h<0.35||!(dt>=at&&dt<at+0.05)}
// v2.26: Text-Profile (wie CAP_PROF). Die Vorschau kommt als Bild vom Server – derselbe Code wie beim Einbrennen,
// damit sie nie anders aussieht als das Video (vorher eine CSS-Nachbildung → Bericht 11.12.: „solche Textfehler darf es nicht geben“).
const NEW3={film:{font:'arimosub'},filmgelb:{font:'garamondi'},filmfein:{font:'cormoranti'},filmclean:{font:'manrope'},filmbox:{font:'arimosub'},filmmono:{font:'courier'},filmvhs:{font:'arimob'},soft:{font:'arimo'},marker:{font:'marker'},copy:{font:'anton'},crt:{font:'shoulders'},plakat:{font:'archivoc'},sticker:{font:'bagel'},gotik:{font:'grenze'},mix:{font:'archivoc'},digital:{font:'doto'},fill:{font:'arimosub'},streu:{font:'archivon'},turm:{font:'tiktok'},stern:{font:'stern'}};
const CPV=new Map();let cpvKey='';
// v2.32 – kein Flackern in der Vorschau: alle Stufen-Bilder vorab dekodieren, gezeigt wird nur, was fertig ist (sonst bleibt das letzte stehen)
function capPre(x,cb){if(!x||!x.steps)return x;Promise.all(x.steps.map(s=>{const im=new Image();im.src=s.img;s.ok=false;s.el=im;
 const d=im.decode?im.decode():new Promise(r=>{im.onload=im.onerror=r});return d.then(()=>{s.ok=true},()=>{s.ok=true})})).then(()=>{if(cb)cb()});return x}
// v2.54 – „ich verlass mich auf die Vorschau“: Vollschreiben und Collage setzen ganze SEITEN aus mehreren Zeilen. Der Server bekommt deshalb immer den
// ganzen Text (seiten) und schickt genau die Seiten, die auch ins Video kommen; bis = so lange steht die Seite (auch in der Pause nach der Zeile).
function capSeiten(st){return st.look==='fill'||st.look==='streu'}
function capSeitenBody(body,c,cs){body.seiten=cs.map(q=>{const o={t:q.t.trim().replace(/\s*\/\s*/g,' / '),s:+(+q.s).toFixed(2),e:+(+q.e).toFixed(2)},w=capWs(q);if(w)o.w=w;return o});body.at=+(+c.s).toFixed(2);delete body.ws;delete body.dur;delete body.r2;return body}
function capAus(r,d){return r&&r.bis!=null&&d<1e8&&(d>=r.bis||!r.steps.length||d<r.steps[0].at-0.02)}
function capStep(r,d){let s=null;if(r.loop&&d>0)d=d<1e8?d%r.loop:0;for(const x of r.steps){if(x.at<=d||!s){if(x.ok||!s)s=x}else break}return s&&s.ok?s:null}
function capPrevImg(){let im=$('capPrevI');if(!im){im=document.createElement('img');im.id='capPrevI';im.alt='';im.hidden=true;$('capPrev').appendChild(im)}return im}
// v2.52: kleine Lücken (die Zeitleiste lässt 0,02–0,03 s) gehören noch zur Zeile davor – sonst blitzt der Text bei jedem Wechsel. Wie clean_caps im Server.
const CAP_SEAM=0.12;
function capEnde(c,cs){const i=cs.indexOf(c),n=i>=0?cs[i+1]:null;return n&&n.s-c.e<=CAP_SEAM&&n.s-c.s>=0.05?n.s:c.e}
function capWs(c){const n=c.t.replace(/\//g,' ').split(/\s+/).filter(Boolean).length;return c.w&&c.w.length===n?c.w.map(x=>+(+x.s).toFixed(2)):null}
// v2.30 – „während der Text läuft, sollen unten die Zeilen mitgehen“: aktuelle Zeile bleibt im Blick – nur die Zeilen-Liste rollt,
// die Seite springt nicht (vorher: Liste ohne eigene Höhe, focus() rollte die ganze Seite)
function capFollow(i,force){if(capSrc&&capFollowOff&&!force)return;if(!force&&i===capFolI)return;const box=$('caps'),r=box&&box.querySelector('.cap[data-i="'+i+'"]');if(!r)return;capFolI=i;if(box.scrollHeight<=box.clientHeight+4)return;
 const top=r.offsetTop,want=Math.max(0,Math.min(box.scrollHeight-box.clientHeight,top-box.clientHeight*0.4+r.offsetHeight/2)),out=top<box.scrollTop+8||top+r.offsetHeight>box.scrollTop+box.clientHeight-8;
 if(out||capSrc&&Math.abs(box.scrollTop-want)>r.offsetHeight)box.scrollTo({top:want,behavior:capSrc?'smooth':'auto'})}
// v2.49 – „an manchen Stellen bleibt der Text hängen und kommt nicht mehr hinterher“: die Vorschau bekam die Wortzeiten ab Ausschnitt-Anfang
// (12,4 s), rechnete aber ab Zeilenanfang → erstes Wort stand, der Rest kam erst ganz am Ende. Jetzt relativ zur Zeile.
function capDur(c,e){return +Math.max(0.1,+(+e).toFixed(2)-+(+c.s).toFixed(2)).toFixed(2)}   // gerundet wie capsOut: Vorschau und Video rechnen mit denselben Zeiten
function capWsRel(c){const w=capWs(c);return w&&w.map(x=>+Math.max(0,x-+(+c.s).toFixed(2)).toFixed(2))}
// Wörter behalten ihre Zeit, wenn du den Text änderst: gleiche Wörter bleiben, neue teilen sich den Platz der ersetzten
function capToks(t){return String(t).replace(/\//g,' ').split(/\s+/).filter(Boolean)}
function capReW(w0,t,s,e){const N=capToks(t);if(!w0||!w0.length||!N.length)return undefined;const A=w0.map(x=>nw(x.w||'')),B=N.map(nw),n=A.length,m=B.length;
 if(n===m)return N.map((x,k)=>{const o=Object.assign({},w0[k],{w:x});if(A[k]!==B[k])delete o.q;return o});
 const L=Array.from({length:n+1},()=>new Array(m+1).fill(0));for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)L[i][j]=A[i]&&A[i]===B[j]?L[i+1][j+1]+1:Math.max(L[i+1][j],L[i][j+1]);
 const hit=new Array(m).fill(-1);for(let i=0,j=0;i<n&&j<m;){if(A[i]&&A[i]===B[j]){hit[j]=i;i++;j++}else if(L[i+1][j]>=L[i][j+1])i++;else j++}
 const out=[];for(let j=0;j<m;){if(hit[j]>=0){out.push(Object.assign({},w0[hit[j]],{w:N[j]}));j++;continue}
  let k=j;while(k<m&&hit[k]<0)k++;const ia=j?hit[j-1]+1:0,ib=k<m?hit[k]:n;let a,b;
  if(ib>ia){a=+w0[ia].s;b=ib<n?+w0[ib].s:Math.max(+(w0[n-1].e||0),a+0.2)}
  else if(j){a=+w0[ia-1].s;b=ib<n?+w0[ib].s:Math.max(e,a+0.3);const d=(b-a)/(k-j+1);out[j-1].e=+(a+d).toFixed(3);a+=d}   // dazugeschrieben: das Wort davor gibt Platz ab
  else{a=s;b=Math.max(+w0[0].s,s+0.05)}
  const tot=N.slice(j,k).reduce((q,x)=>q+x.length+2,0);let t=a;for(;j<k;j++){const d=(b-a)*(N[j].length+2)/tot;out.push({w:N[j],s:+t.toFixed(3),e:+(t+d).toFixed(3)});t+=d}}
 return out}
function capPrevPaint(r,c,i,st){const im=capPrevImg();if(!r||!r.steps||!r.steps.length){im.hidden=true;return}
 const dt=capSrc?capNow-(c.s+(+$('capShift').value||0)):1e9;if(capAus(r,dt)){im.hidden=true;return}const s=capStep(r,dt);if(!s){if(im.dataset.key!==cpvKey)im.hidden=true;return}
 if(im.dataset.src!==s.img){im.src=s.img;im.dataset.src=s.img}im.dataset.key=cpvKey;im.hidden=false;
 im.style.left=(s.x*100)+'%';im.style.top=(s.y*100+(r.sway&&capSrc?.45*Math.sin(2*Math.PI*.45*dt):0))+'%';im.style.width=(s.w*100)+'%';
 im.style.opacity=capSrc&&(r.offs||[]).some(o=>dt>=o[0]&&dt<=o[1])?0:1}
const prevAr=()=>TAB==='mini'?recArOut():TAB==='fertig'?(FV&&FV.ar||16/9):vfAr();
function prevBox(){const cp=$('capPrev'),ar=prevAr(),m=Math.abs(ar-.5625)>.005,B=TAB==='mini'?RECF&&RECS[0]:TAB==='fertig'?FV:null;cp.style.aspectRatio=m?String(ar):'';cp.style.width=m&&ar>=1?'100%':'';cp.style.height=m&&ar>=1?'auto':'';
 cp.style.background=B?'#000 url("/song/'+encodeURIComponent(B.id)+'.thumb.jpg") center/cover no-repeat':''}
function capBody(c,st,pairs){const pw=Math.round(($('capPrev').clientWidth||176)*2);if(st.pair)c=(pairs||pairGroups(st)).map.get(c)||c;
 const body={t:c.t,style:st,pw,dur:capDur(c,capEnde(c,st.pair?(pairs||pairGroups(st)).list:CAPS)),ws:capWsRel(c),ar:prevAr()};if(c.r2!=null)body.r2=+(c.r2-c.s).toFixed(2);
 if(capSeiten(st)&&c.t.trim()&&c.e>c.s&&CAPS.length)capSeitenBody(body,c,pairs?pairs.list:(st.pair?pairGroups(st).list:CAPS.filter(q=>q.t.trim()&&q.e>q.s)));return [c,body]}
function cpvPut(key,x,cb){while(CPV.size>400)CPV.delete(CPV.keys().next().value);CPV.set(key,capPre(x,cb))}
// v2.40 – Bericht 17.12.: „Text hängt beim Abspielen, läuft nur hin und wieder mit“: jede Zeile holte ihr Bild erst, wenn sie dran war
// (0,2–1 s Rechnen + Laden) → die Vorschau kam zu spät oder gar nicht. Jetzt werden die Bilder ab der aktuellen Zeile vorab geholt (2 parallel).
let cpqGen=0,cpqT=0;
function capPrefetch(from){if(TAB==='studio')return;const st=capStyle();if(!NEW3[st.look]||!CAPS.length)return;const gen=++cpqGen,pairs=st.pair?pairGroups(st):null,q=[],seen=new Set();
 const i0=Math.max(0,Math.min(CAPS.length-1,from||0));for(let k=0;k<CAPS.length;k++){const c=CAPS[(i0+k)%CAPS.length];if(!c||!(c.e>c.s)||!c.t.trim())continue;const [,b]=capBody(c,st,pairs),key=JSON.stringify(b);if(!seen.has(key)&&!CPV.has(key)){seen.add(key);q.push([key,b])}}
 const next=()=>{if(gen!==cpqGen)return;const it=q.shift();if(!it)return;const [key,b]=it;if(CPV.has(key)){next();return}CPV.set(key,'…');
  api('/api/capprev',b).then(x=>{if(!x||x.error)CPV.delete(key);else cpvPut(key,x)}).catch(()=>CPV.delete(key)).finally(next)};next();next()}
function capPrefetchSoon(i){clearTimeout(cpqT);cpqT=setTimeout(()=>capPrefetch(i),500)}
function prevShow3(sp,c,i,st){sp.textContent='';prevBox();capFollow(i);capMark(i);if(TAB==='studio')return;
 const cb_=capBody(c,st);c=cb_[0];const body=cb_[1],key=JSON.stringify(body);if(cpvKey!==key&&!capSrc)capPrefetchSoon(i);cpvKey=key;
 const r=CPV.get(key);if(r&&r!=='…'){capPrevPaint(r,c,i,st);return}const im0=capPrevImg();if(im0.dataset.key!==key)im0.hidden=true;if(r==='…')return;
 CPV.set(key,'…');api('/api/capprev',body).then(x=>{if(!x||x.error){CPV.delete(key);return}cpvPut(key,x,()=>{if(cpvKey===key)capPrevPaint(x,c,i,st)})}).catch(()=>CPV.delete(key))}
// v2.54: Kassette gibt es auch in „Video + Text“, die übrigen Untertitel nur im Mini
function nurMini(l){return /^film/.test(l)&&l!=='filmvhs'}
const PRESETS3=[['Untertitel',{font:'arimosub',color:'auto',look:'film',upper:false,anim:'aus',pos:'untertitel'},'Living well.'],
 ['Kursiv gelb',{font:'garamondi',color:'auto',look:'filmgelb',upper:false,anim:'aus',pos:'untertitel'},'the light fades'],['Kursiv fein',{font:'cormoranti',color:'auto',look:'filmfein',upper:false,anim:'aus',pos:'untertitel'},'nur ein Schatten'],
 ['Clean',{font:'manrope',color:'auto',look:'filmclean',upper:false,anim:'aus',pos:'untertitel',pair:true},'His worry was / about tomorrow'],
 ['Kasten',{font:'arimosub',color:'auto',look:'filmbox',upper:false,anim:'aus',pos:'untertitel'},'auf dem Heimweg'],
 ['Schreibmaschine',{font:'courier',color:'auto',look:'filmmono',upper:false,anim:'aus',pos:'untertitel'},'die Muster'],['Kassette',{font:'arimob',color:'auto',look:'filmvhs',upper:false,anim:'aus',pos:'untertitel'},'take a week'],['Vollschreiben',{font:'arimosub',color:'auto',look:'fill',upper:false,anim:'wort'},'und manchmal frag ich mich'],['Collage',{font:'archivon',color:'auto',look:'streu',upper:false,anim:'wort'},'sie sagt jaja'],['Untereinander',{font:'tiktok',color:'auto',look:'turm',upper:false,anim:'wort',pair:true},'the time will'],['Sternchen',{font:'stern',color:'auto',look:'stern',upper:false,anim:'wort'},'real talent'],['Blocksatz',{font:'arimo',color:'auto',look:'soft',upper:false,anim:'wort'},'i need it'],['Plakat',{font:'archivoc',color:'auto',look:'plakat',upper:true,anim:'wort'},'Lucky / Lucky'],['Mix',{font:'archivoc',color:'auto',look:'mix',upper:true,anim:'pop'},'Girls / cry'],['Digital',{font:'doto',color:'auto',look:'digital',upper:true,anim:'tippen'},'2:41 PM'],['Kopierer',{font:'anton',color:'auto',look:'copy',upper:true,anim:'aus'},'Star'],['Gotik',{font:'grenze',color:'auto',look:'gotik',upper:false,anim:'aus'},'Sticky'],['Marker',{font:'marker',color:'auto',look:'marker',upper:false,anim:'pop'},'Lila'],['Röhre',{font:'shoulders',color:'auto',look:'crt',upper:true,anim:'flacker'},'Superstar']];   // v2.38: Sticker raus (Nutzer: „wack“) – alte Videos rendern weiter
const PRESETS_OLD=[['Clean Weiß',{font:'inter',color:'weiss',look:'clean',upper:false,anim:'aus'}],['Clean gesperrt',{font:'inter',color:'weiss',look:'spaced',upper:true,anim:'aus'}],
 ['⚡ Flash',{font:'anton',color:'flash',look:'clean',upper:true,anim:'aus'}],['Neon-Röhre',{font:'bebas',color:'neon',look:'neon',upper:true,anim:'aus'}],
 ['⚡ Neon flackernd',{font:'bebas',color:'neon',look:'neon',upper:true,anim:'flacker'}],['Neon Flash',{font:'anton',color:'flash',look:'neon',upper:true,anim:'flacker'}],
 ['Editorial',{font:'serif',color:'creme',look:'clean',upper:false,anim:'aus'}],
 ['VHS bunt',{font:'anton',color:'bunt',look:'vhs',upper:true,anim:'aus'}],['Schreibmaschine',{font:'mono',color:'weiss',look:'spaced',upper:false,anim:'aus'}],['Kontur',{font:'archivo',color:'weiss',look:'outline',upper:true,anim:'aus'}],
 ['Raster',{font:'archivo',color:'weiss',look:'raster',upper:true,anim:'aus'}]];
const PRESETS=PRESETS3;
const capKey=()=>TAB==='mini'?'capstyle_mini':TAB==='fertig'?'capstyle_fertig':'capstyle',mitUt=()=>TAB==='mini'||TAB==='fertig';   // fertige Videos bekommen auch die Untertitel-Stile
// v2.33 Höhe: drei Regler (Text, Bild, Ergebnis) zeigen denselben Wert; Text/Bild ändern den Stil sofort, Ergebnis rendert neu
function capYUI(){const v=+$('capY').value;document.querySelectorAll('.capYr').forEach(r=>{if(r.id!=='capY')r.value=v});
 document.querySelectorAll('.capYV').forEach(b=>b.textContent=v===0?'±0':(v<0?'▲ ':'▼ ')+Math.abs(v).toFixed(1).replace('.0','')+' %')}
let capYT=0;
document.querySelectorAll('.capYr').forEach(r=>{
 r.addEventListener('input',()=>{$('capY').value=r.value;capYUI();clearTimeout(capYT);capYT=setTimeout(()=>{capSave();if(r.id==='recCapY'){if(!recProbe)recCapStill()}else if(r.id==='capY')prevShow(CAPS[tlSel]||CAPS[0])},60)});
 r.addEventListener('change',()=>{uPush({k:'set',el:'Text-Höhe',v:r.value,where:r.id});if(r.id==='resCapY')resCapY()});
 r.addEventListener('dblclick',()=>{r.value=0;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))})});
async function resCapY(){if(!last)return;const e=await erText({capstyle:capStyle()},$('txtMsg'));if(!e&&curInfo)curInfo.capstyle=capStyle()}
// Bild-Schritt: beim Ziehen der Höhe die erste Zeile im Rahmen zeigen (auch ohne Probe)
function recCapStill(){if(recOffen){$('recCap').hidden=true;return}if(recProbe||!RECC)return;if(mmAn()&&mmTextStand())return;const st=capStyle(),cs=recCaps(st),c=recCapAt(recT,cs)||cs.find(x=>x.e>x.s);if(!c){$('recCap').hidden=true;return}recCapPaint(c,c.e-0.01,st,cs)}
function capSave(){try{localStorage.setItem(capKey(),JSON.stringify(capStyle()))}catch(e){}presetUI()}
// v2.27: Mini-Video hat einen eigenen Stil (Standard: Untertitel unten), Reel behält seinen
function capLoad(){let p=null;try{p=JSON.parse(localStorage.getItem(capKey())||'null')}catch(e){}if(!p&&mitUt())p=Object.assign({size:1},PRESETS3.find(x=>x[1].look==='film')[1]);
 if(!mitUt()&&(!p||nurMini(p.look)))p=Object.assign({size:1,pos:'mitte'},PRESETS3.find(x=>!/^film/.test(x[1].look))[1]);if(p)capApply(p);
 document.querySelectorAll('#presets button').forEach((b,i)=>b.hidden=nurMini(PRESETS[i][1].look)&&!mitUt());const ps=$('presets').querySelector('.psep');if(ps)ps.hidden=!mitUt();presetUI();prevBox()}
function presetUI(){const st=capStyle();document.querySelectorAll('#presets button').forEach((b,i)=>b.classList.toggle('on',PRESETS[i][1].look===st.look));
 document.querySelectorAll('#capColSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===st.color));
 $('capAccBox').hidden=st.look!=='mix';document.querySelectorAll('#capAccSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===st.acc));
 document.querySelectorAll('#capAnimSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===st.anim))}
function capApply(p){if(p.look&&!NEW3[p.look])return;if(p.look&&!/^film/.test(p.look)&&!p.pos&&$('capPos').value==='untertitel')p=Object.assign({},p,{pos:'mitte'});if(p.font&&FONTS[p.font])capFont=p.font;['color','look','pos','contrast','anim'].forEach(k=>{const el=$('cap'+k[0].toUpperCase()+k.slice(1));if(p[k]&&[...el.options].some(o=>o.value===p[k]))el.value=p[k]});
 if(p.acc)capAcc=p.acc;if(p.pair!=null)$('capPair').checked=!!p.pair;if(p.yoff!=null){$('capY').value=Math.round(p.yoff*1000)/10;capYUI()}if(p.custom)$('capCustom').value=p.custom;if(p.size)$('capSize').value=Math.round(p.size*100);if(p.upper!=null)$('capUpper').checked=!!p.upper;$('capCustom').hidden=$('capColor').value!=='eigen';$('capSizeV').textContent=$('capSize').value;fontsUI()}
PRESETS.forEach(([n,p,demo],i)=>{if(i&&/^film/.test(PRESETS[i-1][1].look)&&!/^film/.test(p.look)){const d=document.createElement('div');d.className='psep';d.textContent='Text-Stile';d.hidden=true;$('presets').appendChild(d)}const b=document.createElement('button');b.type='button';
 b.innerHTML='<span class="st3"><img alt=""></span><small></small>';b.querySelector('small').textContent=n;
 api('/api/capprev',{t:demo,style:Object.assign({},p,{size:p.look==='filmvhs'?3.6:/^film/.test(p.look)?2.3:p.look==='fill'?1.2:1,pos:'mitte',anim:'aus',contrast:'aus'},p.look==='streu'?{color:'eigen',custom:'#e0303a'}:{}),pw:220,dur:2,ar:p.look==='streu'||p.look==='fill'?1.7:undefined}).then(r=>{const q=r&&r.steps;if(!q||!q[0])return;const im=b.querySelector('img'),pg=p.look==='fill'||p.look==='streu';im.src=q[pg?q.length-1:0].img;}).catch(()=>{});
 b.onclick=()=>{capApply(Object.assign({pair:false,size:1},p,{color:$('capColor').value}));capSave();uPush({k:'set',el:'Text-Stil',v:n,where:'Schrift'});prevShow(CAPS[0])};$('presets').appendChild(b)});
document.querySelectorAll('#capAnimSeg button').forEach(b=>b.onclick=()=>{$('capAnim').value=b.dataset.v;capSave();uPush({k:'set',el:'Text-Anzeige',v:b.dataset.v,where:'Schrift'});prevShow(CAPS[0]);if(CAPS[0]&&b.dataset.v!=='aus'&&song&&!capSrc)playCaps(CAPS[0].s,CAPS[0].e)});
try{$('capMore').open=localStorage.getItem('capMore')==='1'}catch(e){}$('capMore').addEventListener('toggle',()=>{try{localStorage.setItem('capMore',$('capMore').open?'1':'0')}catch(e){}});
document.querySelectorAll('#capAccSeg button').forEach(b=>b.onclick=()=>{capAcc=b.dataset.v;capSave();uPush({k:'set',el:'Mix-Farbe',v:capAcc,where:'Schrift'});prevShow(CAPS[0])});
document.querySelectorAll('#capColSeg button').forEach(b=>b.onclick=()=>{$('capColor').value=b.dataset.v;capSave();uPush({k:'set',el:'Text-Farbe',v:b.dataset.v,where:'Schrift'});prevShow(CAPS[0])});
capApply(PRESETS[0][1]);capLoad();
['capColor','capLook','capAnim','capSize','capPos','capContrast','capUpper','capCustom','capShift','capPair'].forEach(id=>$(id).addEventListener('input',()=>{capSave();$('capCustom').hidden=$('capColor').value!=='eigen';$('capSizeV').textContent=$('capSize').value;
 const v=+$('capShift').value;$('capShiftV').textContent=(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(2)+' s';prevShow(CAPS[0])}));
let capSrc=null,capRaf=0;
// v2.56 – eine Stelle in Schleife und langsamer hören. Langsamer ohne tiefere Stimme: der Ausschnitt wird aus überlappenden 50-ms-Stücken neu
// zusammengesetzt (WSOLA – jedes Stück dort, wo die Welle am besten anschließt)
let LOOP=false,RATE=1,DEHN={k:''};
function dehnen(rate){const k=regKey()+'|'+rate;if(DEHN.k===k)return DEHN.b;const B=song.buf,sr=B.sampleRate,i0=Math.floor(song.start*sr),n=Math.min(B.length-i0,Math.floor((song.end-song.start)*sr)),C=[];for(let c=0;c<B.numberOfChannels;c++)C.push(B.getChannelData(c).subarray(i0,i0+n));
 const H=Math.round(sr*0.025),N=2*H,S=Math.round(sr*0.012),K=Math.ceil(n/rate/H),out=ac().createBuffer(C.length,(K+2)*H,sr),O=C.map((x,c)=>out.getChannelData(c)),win=Float32Array.from({length:N},(x,i)=>0.5-0.5*Math.cos(2*Math.PI*i/N)),R=C[0];
 const pass=(q,p,st)=>{let s=0,e=1e-6;for(let j=0;j<H;j+=st){const y=R[p+j]||0;s+=(R[q+j]||0)*y;e+=y*y}return s/Math.sqrt(e)};let prev=0;
 for(let i=0;i<K;i++){const z=Math.round(i*H*rate);let p=z;if(i){let b=-1e9;const q=prev+H;for(let d=-S;d<=S;d+=4){if(z+d<0)continue;const v=pass(q,z+d,4);if(v>b){b=v;p=z+d}}const p0=p;for(let d=-3;d<4;d++){if(p0+d<0)continue;const v=pass(q,p0+d,2);if(v>b){b=v;p=p0+d}}}
  for(let c=0;c<C.length;c++){const X=C[c],Y=O[c],o=i*H;for(let j=0;j<N;j++){const g=i||j>=H?win[j]:1;Y[o+j]+=(X[p+j]||0)*g}}prev=p}
 DEHN={k,b:out};return out}
function playCaps(a,b,z){if(!song)return;const nochmal=z&&z.nochmal;if(!nochmal)capFollowOff=false;capFolI=-1;stopSong();try{capSrc&&capSrc.stop()}catch(e){}cancelAnimationFrame(capRaf);const A=ac();A.resume();capSrc=A.createBufferSource();
 const D=song.end-song.start,rate=RATE;let L=z&&z.zeile;if(LOOP&&b==null&&!L&&a>0)L=CAPS.find(c=>a>=c.s-0.02&&a<c.e);if(LOOP&&L&&CAPS.includes(L)){a=Math.max(0,L.s-0.2);b=Math.min(D,L.e+0.15)}
 capSrc.buffer=rate===1?song.buf:dehnen(rate);capSrc.connect(A.destination);if(!nochmal)capPrefetch(Math.max(0,CAPS.findIndex(c=>c.e>(a||0))));const to=b!=null?Math.min(b,D):D;capSrc.start(0,rate===1?song.start+(a||0):(a||0)/rate);const t0=A.currentTime;const me=capSrc;$('capPlay').textContent='■ Stopp';
 capSrc.onended=()=>{if(capSrc===me){capSrc=null;$('capPlay').textContent='▶ Mit Text anhören';prevShow(null);tlDraw()}};
 // v2.22: was du hörst, kommt um die Ausgabe-Verzögerung später (Bluetooth bis 0,3 s) – Text so lange zurückhalten
 const lat=Math.min(0.5,(A.outputLatency||0)+(A.baseLatency||0));if(!window.latLog&&A.currentTime>1){window.latLog=1;ev('ton_versatz',{out:+(A.outputLatency||0).toFixed(3),base:+(A.baseLatency||0).toFixed(3)})}
 const tick=()=>{if(capSrc!==me)return;const el=A.currentTime-t0,t=(a||0)+Math.max(0,el-lat)*rate,sh=+$('capShift').value;capNow=t;
  if((a||0)+el*rate>=to){if(LOOP&&song){playCaps(L?L.s:a,L?null:b,{nochmal:1,zeile:L});return}if(t>=to){try{me.stop()}catch(e){}return}}
  capVidZeit(t,true);prevShow(capAtT(CAPS,t,sh,capSeiten(capStyle())));draw(song.start+t);tlDraw(t);capRaf=requestAnimationFrame(tick)};tick()}
$('capLoop').onclick=()=>{LOOP=!LOOP;$('capLoop').classList.toggle('on',LOOP);$('capLoop').setAttribute('aria-pressed',LOOP);ev('click',{label:'Schleife',v:LOOP});if(LOOP&&capSrc)playCaps(Math.max(0.01,capNow))};
$('capRate').onclick=()=>{RATE=RATE===1?.75:RATE===.75?.5:1;$('capRate').textContent={1:'1×',.75:'¾×',.5:'½×'}[RATE];$('capRate').classList.toggle('on',RATE<1);ev('click',{label:'Tempo',v:RATE});if(capSrc)playCaps(Math.max(0.01,capNow))};
let capNow=0;
