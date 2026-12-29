/* ---------- Song: laden, analysieren, Ausschnitt wählen ---------- */
let song=null,AC=null,srcNode=null,playT0=0,raf=0;
const fmt=t=>Math.floor(t/60)+':'+(t%60).toFixed(1).padStart(4,'0');
function ac(){if(!AC){const C=window.AudioContext||window.webkitAudioContext;AC=new C()}return AC}
function analyze(buf){const sr=buf.sampleRate,hop=512,n=Math.floor(buf.length/hop),A=buf.getChannelData(0),B=buf.numberOfChannels>1?buf.getChannelData(1):A;
 const low=new Float32Array(n),full=new Float32Array(n),k=Math.exp(-2*Math.PI*160/sr);let lp=0;
 for(let i=0;i<n;i++){let sl=0,sf=0;const o=i*hop;for(let j=0;j<hop;j++){const x=(A[o+j]+B[o+j])*.5;lp=k*lp+(1-k)*x;sl+=lp*lp;sf+=x*x}low[i]=Math.sqrt(sl/hop);full[i]=Math.sqrt(sf/hop)}
 const fps=sr/hop,on=new Float32Array(n);for(let i=1;i<n;i++)on[i]=Math.max(0,Math.log1p(low[i]*60)-Math.log1p(low[i-1]*60))*1.5+Math.max(0,Math.log1p(full[i]*60)-Math.log1p(full[i-1]*60));
 const P=new Float64Array(n+1);for(let i=0;i<n;i++)P[i+1]=P[i]+on[i];const o2=new Float32Array(n),W=8;for(let i=0;i<n;i++){const a=Math.max(0,i-W),b=Math.min(n,i+W+1);o2[i]=Math.max(0,on[i]-(P[b]-P[a])/(b-a))}
 const minL=Math.floor(60*fps/200),maxL=Math.ceil(60*fps/60),N=Math.min(n,Math.floor(fps*90)),st=Math.max(0,Math.floor(n/2-N/2)),sc=new Float32Array(maxL+2);let best=0,bl=Math.round(fps/2);
 for(let l=minL;l<=maxL;l++){let s=0;for(let i=st;i<st+N-l;i++)s+=o2[i]*o2[i+l];const bpm=60*fps/l;sc[l]=s*Math.exp(-.5*Math.pow(Math.log2(bpm/120),2));if(sc[l]>best){best=sc[l];bl=l}}
 let lag=bl;if(bl>minL&&bl<maxL){const y0=sc[bl-1],y1=sc[bl],y2=sc[bl+1],d=y0-2*y1+y2;if(d<0)lag=bl+.5*(y0-y2)/d}
 let bpm=60*fps/lag;while(bpm<70){bpm*=2;lag/=2}while(bpm>180){bpm/=2;lag*=2}
 let bp=0,bs=-1;for(let p=0;p<lag;p+=.5){let s=0;for(let x=p;x<n;x+=lag)s+=o2[Math.round(x)]||0;if(s>bs){bs=s;bp=p}}
 const beats=[];for(let x=bp;x<n;x+=lag)beats.push(x/fps);
 const kick=i=>{let m=0;for(let j=-2;j<=2;j++){const q=i+j;if(q>0&&q<n)m=Math.max(m,Math.log1p(low[q]*60)-Math.log1p(low[q-1]*60))}return m};
 const ph=[0,0,0,0];beats.forEach((b,i)=>{ph[i%4]+=kick(Math.round(b*fps))});const k0=ph.indexOf(Math.max(...ph));
 return{bpm,period:lag/fps,beats,bar0:beats[k0]||0,full,fps,dur:buf.duration}}
function snapBeat(t){const b=song.an.beats;let m=b[0]||0;for(const x of b)if(Math.abs(x-t)<Math.abs(m-t))m=x;return m}
function curBpm(){const v=parseFloat($('bpm').value);return v>0?v:song.an.bpm}
function phraseLen(len){const p=32*60/curBpm();return Math.max(p,Math.round(len/p)*p)}
function loudest(len){const an=song.an,w=Math.max(1,Math.floor(len*an.fps)),f=an.full;if(w>=f.length)return 0;let s=0;for(let i=0;i<w;i++)s+=f[i];let best=s,bi=0;for(let i=w;i<f.length;i++){s+=f[i]-f[i-w];if(s>best){best=s;bi=i-w+1}}return snapBeat(bi/an.fps)}
function barLen(){return 4*60/curBpm()}
function useDowns(){return !!(song&&song.an.downs&&song.an.downs.length>1&&$('bpm').dataset.auto)}
function nearDown(t){const D=downsAll();let m=D[0];for(const x of D)if(Math.abs(x-t)<Math.abs(m-t))m=x;return m}
function downsAll(){const D=song.an.downs;return D[0]>0.05?[0].concat(D):D}   // v2.15: Songanfang geht immer
async function beatsAI(id,retry){const w=$('songWait');for(let k=0;k<600;k++){if(!song||song.id!==id)return;let r;
  try{r=await api('/api/beats?id='+encodeURIComponent(id)+(retry&&!k?'&retry=1':''))}catch(e){return}
  if(!song||song.id!==id)return;
  if(r.state==='done'){const an=song.an;an.beats=r.beats;an.downs=r.downbeats;an.ai=1;an.bpm=r.bpm;if(r.downbeats.length)an.bar0=r.downbeats[0];
   if($('bpm').dataset.auto)$('bpm').value=Math.round(r.bpm);
   w.textContent='';if(song.fest){info();draw()}else setRegion(song.start,song.end);uBase('song');ev('beats_ai',{bpm:r.bpm,beats:r.beats.length});return}
  if(r.state==='error'||r.state==='unavailable'){w.textContent=(r.msg||'Takt-KI nicht verfügbar')+' – ich nutze die einfache Takt-Erkennung.';ev('beats_ai_fail',{msg:r.msg});return}
  if(r.msg)w.textContent=r.msg;await new Promise(z=>setTimeout(z,1500))}}
function snapBar(t,fine){if(fine)return snapBeat(t);if(useDowns())return nearDown(t);const b=barLen(),z=song.an.bar0||0;let v=z+Math.round((t-z)/b)*b;while(v<0)v+=b;return v}
function snapLen(len){const bar=barLen();return Math.max(bar,Math.round(len/bar)*bar)}
function setRegion(a,b,free){if(free){song.start=Math.max(0,a);song.end=Math.min(song.an.dur,b);info();draw();return}
 if(useDowns()){const D=downsAll(),d=song.an.dur;let i=D.indexOf(nearDown(Math.max(0,a)));if(i>=D.length-1)i=Math.max(0,D.length-2);
  const s0=D[i],want=Math.max(0.5,b-a);let j=i+1;while(j+1<D.length&&Math.abs(D[j+1]-s0-want)<Math.abs(D[j]-s0-want))j++;
  song.start=s0;song.end=Math.min(d,D[j]);info();draw();return}
 const d=song.an.dur,bar=barLen();a=Math.max(0,Math.min(a,d-bar));song.start=snapBar(a);if(song.start>d-bar)song.start-=bar;let len=snapLen(Math.max(bar,b-a));
 while(song.start+len>d+0.05&&len>bar)len-=bar;song.end=Math.min(d,song.start+len);
 info();draw()}
// v2.97 – „wenn ich irgendwo hinklicke, soll der ganze Kasten dahin“: neuer Anfang, die Länge bleibt immer gleich
function moveRegion(a,free){const d=song.an.dur,len=Math.min(d,song.end-song.start),max=d-len;a=Math.max(0,Math.min(max,a));
 if(!free&&max>0){if(useDowns()){let m=0;for(const x of downsAll())if(x<=max+0.02&&Math.abs(x-a)<Math.abs(m-a))m=x;a=m}else{a=snapBar(a);while(a>max+0.02)a-=barLen()}}
 song.start=Math.max(0,Math.min(max,a));song.end=song.start+len;info();draw()}
function info(){const len=song.end-song.start;$('songInfo').textContent=fmt(song.start).replace('.',',')+' – '+fmt(song.end).replace('.',',')+' · '+len.toFixed(1).replace('.',',')+' s · '+Math.round(curBpm())+' BPM';
 $('length').disabled=true;$('length').title='Länge kommt aus dem Song-Ausschnitt'}
function draw(ph){const cv=$('wave'),W=cv.clientWidth,H=cv.clientHeight;if(!W)return;cv.width=W*devicePixelRatio;cv.height=H*devicePixelRatio;const c=cv.getContext('2d');c.scale(devicePixelRatio,devicePixelRatio);
 const an=song.an,d=an.dur,x=t=>t/d*W;c.fillStyle='rgba(255,214,10,.14)';c.fillRect(x(song.start),0,x(song.end)-x(song.start),H);
 const per=an.full.length/W;let mx=0;for(const v of an.full)if(v>mx)mx=v;
 for(let i=0;i<W;i++){let m=0;for(let j=Math.floor(i*per);j<Math.floor((i+1)*per);j++)m=Math.max(m,an.full[j]||0);const h=Math.max(1,m/mx*H*.9);const inR=i>=x(song.start)&&i<=x(song.end);c.fillStyle=inR?'#ffd60a':'#4a5070';c.fillRect(i,(H-h)/2,1,h)}
 const bar=barLen(),z=song.an.bar0||0;const line=(t,big)=>{c.fillStyle=big?'rgba(255,255,255,.45)':'rgba(255,255,255,.14)';c.fillRect(x(t),big?0:H*.78,1,big?H:H*.22)};
 if(useDowns())song.an.downs.forEach((t,i)=>line(t,i%4===0));else{let bi=Math.ceil(-z/bar);for(let t=z+bi*bar;t<d;t+=bar,bi++)line(t,bi%4===0)}
 // Griffe: hier (und nur hier) ändert Ziehen die Länge
 [x(song.start)+1,x(song.end)-1].forEach(X=>{c.fillStyle='#ffd60a';c.fillRect(X-1.5,0,3,H);c.beginPath();c.roundRect(X-5,H/2-17,10,34,5);c.fill();c.strokeStyle='#0d0f19';c.lineWidth=2;c.stroke();c.fillStyle='#14121f';c.fillRect(X-.75,H/2-7,1.5,14)});
 (song.lyr||[]).forEach(([a,b])=>{c.fillStyle='#4ade80';c.fillRect(x(a),2,Math.max(2,x(b)-x(a)-1),5)});
 if(song.lyr&&song.lyr.length){c.fillStyle='rgba(74,222,128,.9)';c.font='600 11px system-ui,sans-serif';c.textAlign='right';c.strokeStyle='rgba(11,12,18,.85)';c.lineWidth=3;c.strokeText('schon Text',W-6,22);c.fillText('schon Text',W-6,22);c.textAlign='left'}
 if(ph!=null){c.fillStyle='#fff';c.fillRect(x(ph),0,2,H)}}
async function loadSong(f){stopSong();const w=$('songWait');w.textContent='Lade Song hoch …';let j;
 try{const r=await fetch('/api/song',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name)},body:f});j=await r.json()}
 catch(e){w.textContent='Hochladen hat nicht geklappt. Läuft das Programm im Terminal noch?';return}
 if(j.error){w.textContent=j.error;return}
 await useSong(j,f.name)}
// v2.15 – „man sieht nicht, welcher Teil vom Song schon Text hat“: gespeicherte Zeilen als Balken über der Welle
async function songLyr(){if(!song)return;const id=song.id;try{const r=await api('/api/lyrics?id='+encodeURIComponent(id)+'&start=0&end='+song.an.dur);
 if(song&&song.id===id){song.lyr=(r.lines||[]).map(l=>[+l.s,+l.e]);song.stimme=r.stimme||null;stimmeUI();draw()}}catch(e){}}
async function useSong(j,name){stopSong();const w=$('songWait');w.textContent='Song wird analysiert …';
 try{const ab=await (await fetch(j.preview)).arrayBuffer();const buf=await new Promise((res,rej)=>{const p=ac().decodeAudioData(ab,res,rej);if(p&&p.then)p.then(res,rej)});
  song={buf,an:analyze(buf),name,id:j.id,start:0,end:0};$('bpm').value=Math.round(song.an.bpm);$('bpm').dataset.auto='1';slOffen=false;$('slSuch').value='';songListe();
  setRegion(0,Math.min(song.an.dur,20));uBase('song');w.textContent='';   // v2.97: ohne Grundstand gab es bis zur Takt-KI kein Zurück
  $('stMsg').textContent='';stimmeUI();beatsAI(j.id);songLyr();api('/api/song_benutzt',{id:j.id}).then(songLib).catch(()=>{});
  ev('song',{name,bpm:Math.round(song.an.bpm),dur:Math.round(song.an.dur)})}
 catch(e){w.textContent='Analyse fehlgeschlagen ('+(e&&e.message||e)+'). Schick mir den Log.';ev('song_error',{name,err:String(e&&e.message||e)})}}
// v2.96 – „die Song-Auswahl nervt mich schon lange“: Liste statt Auswahlfeld. Zuletzt benutzt oben, dazu wie viele Stellen schon Text haben.
// Der Balken ist der ganze Song, grün = hat Text. Ist ein Song gewählt, klappt die Liste zu
// „einen Clip nehmen, wo die Musik schon drin ist, da ist es abgefuckt“: Songs und Clips mit Ton stehen in EINER Liste, Clips haben ein Bild
let LIB=[],slOffen=false;
async function songLib(){const[a]=await Promise.all([api('/api/songs').catch(()=>[]),recLib()]);LIB=a;songListe();songGleich()}
// v3.3: Vergleicht er im Hintergrund noch, welche Songs gleich sind? Dann die Liste danach neu holen
let sgT=0,sgNr=null;async function songGleich(){clearTimeout(sgT);let r;try{r=await api('/api/gleich')}catch(e){return}
 if(sgNr!==null&&r.nr!==sgNr){sgNr=r.nr;songLib();songLyr();return}sgNr=r.nr;if(r.rechnet)sgT=setTimeout(songGleich,3000)}
const songVid=id=>RECLIB.some(x=>x.id===id);
function songWann(t){const d=new Date(t*1000),h=new Date(),tag=x=>new Date(x.getFullYear(),x.getMonth(),x.getDate()),n=Math.round((tag(h)-tag(d))/864e5);
 return n<=0?'heute':n===1?'gestern':n<7?'vor '+n+' Tagen':d.toLocaleDateString('de-DE',{day:'numeric',month:'short',...(d.getFullYear()!==h.getFullYear()?{year:'numeric'}:{})})}
function songListe(){const zu=!!song&&!slOffen,tech=TAB==='studio',A=tech?LIB:LIB.concat(RECLIB.map(x=>({...x,vid:1}))).sort((a,b)=>b.t-a.t),w=$('songLib');
 $('songWahl').hidden=zu;$('songUI').hidden=!zu;$('slKopf').hidden=!song;if(song)$('slName').textContent=songKurz(song.name);$('slVon').hidden=!song||!songVid(song.id);$('sClear').hidden=zu;$('slAuf').textContent=zu?'Wechseln':'Schließen';
 $('slNeuV').hidden=tech;
 $('slSuch').hidden=A.length<8;const q=$('slSuch').hidden?'':$('slSuch').value.trim().toLowerCase(),da=x=>x.name.toLowerCase().includes(q);w.innerHTML='';
 // v3.3: ein Eintrag je Song. Andere Fassungen (zu, ohne Bild) stecken im neuesten, Clips mit dem Song stehen eingerückt darunter
 const id=new Set(A.map(x=>x.id)),frei=x=>!x.zu||!id.has(x.zu),L=[];A.filter(frei).forEach(k=>{const G=A.filter(x=>!frei(x)&&x.zu===k.id);if([k,...G].some(da)){k.mit=G.filter(x=>!x.vid).map(x=>x.id);L.push(k,...G.filter(x=>x.vid).map(x=>({...x,ein:1,stellen:[]})))}});
 L.forEach(x=>{const b=document.createElement('button'),st=x.stellen||[],n=st.length+(x.mehr||0);b.type='button';b.className='sl'+(x.ein?' ein':'')+(song&&(song.id===x.id||(x.mit||[]).includes(song.id))?' on':'');b.title=x.name;
  b.innerHTML='<b></b><i class="slB" aria-hidden="true"></i><span class="slN"></span><span class="slT"></span>';const[nm,ba,tx,wa]=b.children;nm.innerHTML='<span></span>';nm.firstChild.textContent=songKurz(x.name);wa.textContent=x.t?songWann(x.t):'';
  tx.textContent=n?n+(n===1?' Textstelle':' Textstellen'):'';
  if(x.dur)st.forEach(([a,e])=>{const s=document.createElement('s');s.style.left=Math.min(99,a/x.dur*100)+'%';s.style.width=Math.max(.8,Math.min(100,e/x.dur*100)-a/x.dur*100)+'%';ba.appendChild(s)});
  if(x.vid){const im=new Image();im.loading='lazy';im.alt='';im.src=recUrl(x.id+'.thumb.jpg');im.onerror=()=>{im.style.visibility='hidden'};nm.prepend(im)}
  b.onclick=()=>{if(song&&song.id===x.id){slOffen=false;songListe();draw();return}if(x.vid){tonVon(x,x.name);return}$('fSong').value='';useSong(x,x.name)};w.appendChild(b)});
 if(!L.length){const p=document.createElement('p');p.className='hint';p.textContent=q?'Nichts mit „'+$('slSuch').value.trim()+'“ gefunden.':'Noch keine Songs.';w.appendChild(p)}}
function songKurz(n){return n.replace(/\.(mp3|wav|m4a|aac|flac|aiff?|ogg|mov|mp4|m4v)$/i,'')}
const REC={fmt:'54',grade:'original',move:'rein'};try{Object.assign(REC,JSON.parse(localStorage.getItem('rec')||'{}'))}catch(e){}
