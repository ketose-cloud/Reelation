/* ---------- Mini-Schnittplatz auf dem neuen Bildmotor (v2.51): was du siehst, wird genau so gespeichert ----------
   MM.an = läuft; sonst arbeitet alles wie bis v2.50 (zwei <video>, ffmpeg). Geht unterwegs etwas schief → mmFehler() schaltet zurück. */
// v2.55 – mehrere Clips: eine Bildnummer gilt über alle Clips, G = Clip-Nummer (S.nr) · 1e6 + Bild im Clip. S.mm = {q: MotorQuelle, fps, vrot, sw, sh}
const MG=1e6,mmNr=G=>Math.floor(G/MG);
const MM={an:false,bu:null,plan:null,sig:'',wunsch:null,laeuft:false,mk:null,tx:null,txBau:0,seed:1+Math.floor(Math.random()*9e4),bilder:new Map(),laden:new Map()};
const mmAn=()=>MM.an&&TAB==='mini',mmGewollt=()=>localStorage.getItem('motorAus')!=='1';
const MM_GR={'45':[1080,1350],'54':[1350,1080],'169':[1920,1080],'239':[1920,804],'11':[1080,1080],'916':[1080,1920]};
function mmFehler(e,wo){const m=(wo?wo+': ':'')+((e&&e.message)||e);console.warn('Motor',m);MM.an=false;MM.aus=true;$('recBox').classList.remove('mot');$('recMot').innerHTML='';if(MM.bu){try{MM.bu.weg()}catch(x){}MM.bu=null}api('/api/motor/log',{m:'zurück auf den alten Weg – '+m}).catch(()=>{});if(!recProbe&&STEP==='rec'&&RECE.length)recShowTl(recT)}
async function mmLade(S){if(!mmGewollt()||!window.VideoDecoder||!window.VideoEncoder||!window.DecompressionStream)return;
 try{if(!S.mm){const r=await api('/api/motor/aufnahme',{id:S.id});if(r.error)throw Error(r.error);const q=new MotorQuelle('/song/'+encodeURIComponent(S.id)+'?v='+r.ix.w,r.ix);if(!await q.geht())throw Error('Video-Art '+r.ix.codec+' geht hier nicht');
   S.mm={q,fps:r.fps,fpsT:r.fpsT,vrot:r.ix.rot,sw:r.ix.rot%180?r.ix.h:r.ix.w,sh:r.ix.rot%180?r.ix.w:r.ix.h}}
  if(RECS.includes(S))mmStart()}catch(e){if(RECS.includes(S))mmFehler(e,'Laden')}}
// läuft nur, wenn der Motor ALLE geladenen Clips lesen kann – sonst zeigt die Vorschau (wie bis v2.50) die Videos selbst
function mmStart(){const an=mmGewollt()&&!MM.aus&&RECS.length>0&&RECS.every(x=>x.mm);if(an&&MM.an){MM.plan=null;if(!recProbe&&STEP==='rec'&&RECE.length)recShowTl(recT);return}if(an===MM.an)return;MM.an=an;MM.plan=null;MM.sig='';$('recBox').classList.toggle('mot',an);if(an)recLayout();if(!recProbe&&STEP==='rec'&&RECE.length)recShowTl(recT)}
// Maße wie mini_rahmen()/mini_groesse() im Server – die Masken müssen Pixel für Pixel passen
function mmRahmen(S){const c=S.crop||{x:0,y:0,w:1,h:1},{sw,sh}=S.mm,k=v=>Math.max(0,Math.min(1,v)),x=k(c.x),y=k(c.y),w=k(c.w),h=k(c.h),e=v=>Math.floor(Math.trunc(v)/2)*2;return[e(Math.min(w,1-x)*sw),e(Math.min(h,1-y)*sh),Math.trunc(x*sw),Math.trunc(y*sh)]}
function mmGroesse(r){if(MM_GR[REC.fmt])return MM_GR[REC.fmt];const a=r[0]/r[1];let[w,h]=a>=1?[1080*a,1080]:[1080,1080/a];const k=Math.min(1,1920/Math.max(w,h)),e=v=>Math.floor(Math.trunc(v)/2)*2;return[e(w*k),e(h*k)]}
// Der Bauplan: für jedes fertige Bild steht fest, welches Bild der Aufnahme es zeigt und welcher Effekt gilt (wie mini_frames/fx_plan)
const mmClip=S=>({S,rahmen:mmRahmen(S),neigung:S.crop&&S.crop.r||0,sw:S.mm.sw,sh:S.mm.sh,vrot:S.mm.vrot});
// v2.71 – Datamosh: der Server lässt das Stück zerfließen und legt es als kleine Videodatei ab; hier ist sie eine Aufnahme wie jede andere (eigene Clip-Nummer).
const MO={da:new Map(),nr:0,t:0};
// Schläge des Songs in diesem Stück, in Bildern ab seinem Anfang (einer davor und dahinter, damit er weiß, wo im Schlag es losgeht)
function mmTakt(f0,n,fps){const b=!recOwn()&&song&&song.an&&song.an.beats||[],o=b.map(t=>Math.round((t-song.start)*fps)-f0),i=o.findIndex(t=>t>0),j=o.findIndex(t=>t>=n);return i<0?[]:o.slice(Math.max(0,i-1),j<0?o.length:j+1)}
// v3.7 – Datamosh mit Maske: woraus gemalt wird. Der Clip davor, sonst ein anderer geladener, sonst eine weit entfernte Stelle derselben Aufnahme
function mmAndere(S,p,t0,fps,x){const r4=v=>+Math.max(0,v).toFixed(4),V=p&&srcOf(recObj(p)),G=RECS.find(r=>r!==S);if(p&&V!==S)return{rec:V.id,crop:nahCrop(V,recObj(p)),a:r4(p.a+p.t1-p.t0-1/fps)};
 if(G)return{rec:G.id,crop:G.crop,a:r4((G.dur||6)/2-1.5)};const d=S.dur||6;return{rec:S.id,crop:nahCrop(S,x),a:r4((t0+d/2)%d)}}
function mmMoshTeile(F,fps,N,W,H){const o=[];F.forEach((x,k)=>{const ob=recObj(x);if(!ob.fx||!FXS.has(ob.fx.m))return;const wi=ob.fx.m!=='mosh';const f0=Math.round(x.t0*fps),n=Math.min(N,Math.round(x.t1*fps))-f0;if(n<1)return;const S=srcOf(ob),p=F[k-1],r4=v=>+Math.max(0,v).toFixed(4);let vor=null;
  const mk=!wi&&['umher','innen'].includes(ob.fx.c);if(!wi&&!mk&&p&&!(srcOf(recObj(p))===S&&Math.abs(p.a+p.t1-p.t0-x.a)<.02)){const j=o.findIndex(y=>y.k===k-1);vor=j>=0?j:{rec:srcOf(recObj(p)).id,crop:nahCrop(srcOf(recObj(p)),recObj(p)),a:r4(p.a-p.t0+(f0-1)/fps)}}
  const t={rec:S.id,crop:nahCrop(S,ob),a:r4(x.a+f0/fps-x.t0),n,art:ob.fx.c||'beides',vor};if(mk){t.glas=mmAndere(S,p,t.a,fps,ob);t.takt=mmTakt(f0,n,fps)}if(wi){t.art=null;t.wirk={a:ob.fx.m,c:ob.fx.c||null};t.takt=mmTakt(f0,n,fps);if(ob.fx.m==='zeichen')t.text=fxWorte();if(ob.fx.m==='brechung'){const G=RECS.find(r=>r!==S);t.glas=G?{rec:G.id,crop:G.crop,a:r4(Math.max(0,(G.dur||6)/2-1.5))}:null}}o.push({k,t,key:JSON.stringify([t,typeof vor==='number'?o[vor].key:0,W,H,fps])})});return o}
async function mmMoshHol(P,neu){const r=await api('/api/motor/mosh',{w:P.W,h:P.H,fpsT:RECS[0].mm.fpsT,teile:P.mosh.map(x=>x.t),neu:neu?1:0});if(r.error)throw Error(r.error);
 r.teile.forEach((x,j)=>{const k=P.mosh[j].key;if(!x.ix||MO.da.has(k))return;MO.da.set(k,{id:x.datei,nr:1000+MO.nr++%1000,crop:null,mm:{q:new MotorQuelle('/motor/'+x.datei,x.ix),fps:P.fps,vrot:0,sw:P.W,sh:P.H}});while(MO.da.size>70)MO.da.delete(MO.da.keys().next().value)});
 return{da:P.mosh.filter(x=>MO.da.has(x.key)).length,von:P.mosh.length,fehler:r.fehler}}
function mmMoshWach(P){clearTimeout(MO.t);if(P.mosh.every(x=>MO.da.has(x.key)))return;const f=async neu=>{if(!mmAn()||MM.plan!==P||MM.ex)return;let r;try{r=await mmMoshHol(P,neu)}catch(e){recMsg('Effekt: '+e.message);return}if(MM.plan!==P||MM.ex)return;
  if(r.fehler){recMsg('Der Effekt ging nicht: '+r.fehler);return}if(r.da<r.von){recMsg('✨ Effekt rechnet … '+(r.von>1?r.da+' von '+r.von:'gleich da'));MO.t=setTimeout(f,500);return}recMsg('');if(!recProbe)mmZeig(recT);else if(recProbe.neu)recProbe.neu()};MO.t=setTimeout(()=>f(true),300)}
function mmPlan(){const F=recFlat(),T=recTotal(),qs=new Map(),[W,H]=mmGroesse(mmRahmen(RECS[0]));F.forEach(x=>{const S=srcOf(recObj(x));if(!qs.has(S.nr))qs.set(S.nr,mmClip(S))});
 const mosh=mmMoshTeile(F,RECS[0].mm.fps,Math.max(1,Math.round(T*RECS[0].mm.fps)),W,H),sig=JSON.stringify([mosh.map(x=>MO.da.has(x.key)?1:0),F.map(x=>[srcOf(recObj(x)).nr,x.a.toFixed(4),x.t0.toFixed(4),x.t1.toFixed(4),recObj(x).fx||0,nahKey(recObj(x))]),[...qs].map(([k,q])=>[k,q.S.id,q.rahmen,q.neigung]),W,H,REC.grade,REC.move]);
 if(MM.plan&&MM.sig===sig)return MM.plan;MM.sig=sig;const fps=MM.fps=RECS[0].mm.fps,N=Math.max(1,Math.round(T*fps)),src=new Int32Array(N),st=[];let i=0;
 F.forEach((x,k)=>{const f0=Math.round(x.t0*fps),f1=Math.min(N,Math.round(x.t1*fps));if(f1<=f0)return;const p=F[k-1],a=Math.max(0,x.a+f0/fps-x.t0),S=srcOf(recObj(x)),Z=S.mm.q.zeit,g0=S.nr*MG,mo=mosh.find(y=>y.k===k),D=mo&&MO.da.get(mo.key);if(i>=Z.length)i=0;
  if(D){qs.set(D.nr,{S:D,rahmen:[W,H,0,0],neigung:0,sw:W,sh:H,vrot:0});for(let n=f0;n<f1;n++)src[n]=D.nr*MG+Math.min(n-f0,D.mm.q.zeit.length-1)}
  else for(let n=f0;n<f1;n++){const t=(a+(n-f0+.5)/fps)*1e6-200;if(i>=Z.length||Z[i][0]>t){let lo=0,hi=Z.length-1;while(lo<hi){const m=(lo+hi+1)>>1;if(Z[m][0]<=t)lo=m;else hi=m-1}i=lo}else while(i+1<Z.length&&Z[i+1][0]<=t)i++;src[n]=g0+i}
  st.push({f0,f1,mosh:!!mo,offen:!!mo&&!D&&recObj(x).fx.m!=='mosh',fx:mo?null:recObj(x).fx||null,nah:D?null:nahVon(recObj(x)),cont:!!p&&srcOf(recObj(p))===S&&Math.abs(p.a+p.t1-p.t0-x.a)<.02&&nahKey(recObj(p))===nahKey(recObj(x))})});
 const win=mfPlan(st,fps).filter(w=>!st.some(x=>x.mosh&&w.von<x.f1&&w.bis>x.f0)),P=MM.plan={sig,mosh,N,fps,src,st,win,W,H,qs,L:T,start:new Int32Array(N).fill(-1),runs:[],kino:REC.grade==='kino',move:REC.move};
 const echt=new Set(st.filter(x=>!x.cont).map(x=>x.f0));let s=-1;for(let n=0;n<N;n++){const h=mmWie(P,n);if(!h.fa&&!h.fb){s=-1;continue}if(s<0||echt.has(n)){s=n;P.runs.push([])}P.start[n]=s;const R=P.runs[P.runs.length-1];if(R[R.length-1]!==src[n])R.push(src[n])}
 return P}
function mmWie(P,n){const w=P.win.find(x=>n>=x.von&&n<x.bis);if(w)return{fa:w.fa,fb:w.fb,art:w.art,p:(n-w.von+1)/(w.bis-w.von+1)};const s=P.st.find(x=>n>=x.f0&&n<x.f1)||P.st[P.st.length-1];return{fa:s.fx,fb:s.fx,art:'',p:1}}
function mmZoom(P,n){const A=({rein:1,raus:-1}[P.move]||0)*Math.min(.10,Math.max(.06,.0042*P.L)),u=Math.min(1,n/(Math.max(.5,P.L)*P.fps)),e=.6*u+.4*(.5-.5*Math.cos(Math.PI*u));return A>0?1+A*e:A<0?1-A*(1-e):1}
const mmNah=(P,n)=>{const s=P.st.find(x=>n>=x.f0&&n<x.f1);return s&&s.nah};   // v3.15 „Näher ran“: liegt auf dem Kamera-Zoom, Masken bleiben dieselben
// ---- Masken: der Server rechnet sie einmal im Hintergrund, hier werden sie geholt und ausgepackt
function mmMaskenAuftrag(P,neu){if(!P.runs.length){MM.mk=null;return Promise.resolve(null)}const n=Math.min(P.N-1,Math.floor(recT*P.fps)),i=P.src[n],R=P.runs.slice().sort((a,b)=>(b.includes(i)?1:0)-(a.includes(i)?1:0));
 const nrs=[...new Set(R.map(r=>mmNr(r[0])))],teile=nrs.map(k=>({rec:P.qs.get(k).S.id,crop:P.qs.get(k).S.crop,runs:R.filter(r=>mmNr(r[0])===k).map(r=>r.map(g=>g%MG))}));
 return api('/api/motor/maske',{w:P.W,h:P.H,teile,neu:neu?1:0}).then(r=>{if(r.error)throw Error(r.error);if(!MM.mk)MM.mk={keys:new Map(),roh:new Map(),auf:new Map()};const M=MM.mk;
  nrs.forEach((k,j)=>{if(M.keys.get(k)===r.keys[j])return;M.keys.set(k,r.keys[j]);[M.roh,M.auf].forEach(m=>[...m.keys()].forEach(g=>{if(mmNr(g)===k)m.delete(g)}));if(MM.bu)[...MM.bu.mk].forEach(([g,t])=>{if(mmNr(g)===k){MM.bu.g.deleteTexture(t);MM.bu.mk.delete(g)}})});
  Object.assign(M,{sig:P.sig,da:r.da,von:r.von,fehler:r.fehler});return r})}
let mmMkT=0;
function mmMaskenWach(P){clearTimeout(mmMkT);if(!P.runs.length)return;const f=async(neu)=>{if(!mmAn()||MM.plan!==P)return;let r;try{r=await mmMaskenAuftrag(P,neu)}catch(e){recMsg('Person: '+e.message);return}if(MM.plan!==P)return;
  if(r.fehler){recMsg('Personen-Erkennung ging nicht: '+r.fehler);return}const war=MM.mkText;if(r.da<r.von){MM.mkText=true;recMsg('✨ Findet dich im Bild … '+Math.floor(100*r.da/r.von)+' %');if(!recProbe&&MM.fehlt)mmZeig(recT);mmMkT=setTimeout(f,700)}
  else{if(war){MM.mkText=false;recMsg('')}if(!recProbe)mmZeig(recT);mmTextWach()}};mmMkT=setTimeout(()=>f(true),250)}
async function mmHolen(idx){const M=MM.mk;if(!M)return;const nach=new Map();for(const g of idx)if(!M.roh.has(g)){const k=mmNr(g);nach.set(k,(nach.get(k)||[]).concat(g%MG))}
 for(const[nr,w]of nach){const key=M.keys.get(nr);if(!key)continue;const r=await fetch('/motor/maske?key='+key+'&i='+w.slice(0,48).join(','));if(!r.ok||M.keys.get(nr)!==key)continue;const b=await r.arrayBuffer(),n=new DataView(b).getUint32(0),k=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));let p=4+n;for(const[i,l,info]of k){M.roh.set(nr*MG+i,{z:new Uint8Array(b,p,l),info});p+=l}}}
async function mmAuspacken(i){const M=MM.mk;let d=M.auf.get(i);if(d)return d;const x=M.roh.get(i);if(!x)return null;d=new Uint8Array(await new Response(new Blob([x.z]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());M.auf.set(i,d);while(M.auf.size>40)M.auf.delete(M.auf.keys().next().value);return d}
const mmEcho=(P,n)=>{const o=[];for(let q=1;q<=6;q++){const m=n-MF_GAP*q;if(m>=P.start[n])o.push(P.src[m])}return o};
// alles bereitlegen, was Bild n an Masken braucht; false = noch nicht da
async function mmMasken(P,n){const h=mmWie(P,n);if(!h.fa&&!h.fb)return true;if(!MM.mk)return false;const e=[h.fa,h.fb].some(f=>f&&f.m==='echo'),i=[P.src[n]].concat(e?mmEcho(P,n):[]);
 if(i.some(x=>!MM.mk.roh.has(x))){const v=[];for(let m=n;m<Math.min(P.N,n+30)&&P.start[m]>=0;m++)v.push(P.src[m]);await mmHolen([...new Set(i.concat(v))])}
 if(!MM.mk||!MM.mk.roh.has(P.src[n]))return false;await Promise.all(i.map(mmAuspacken));return true}
function mmPal(P,n){const s=P.start[n];let p=null;for(let m=Math.max(s,n-(n%3)-36);m<=n;m++){if(m!==s&&m%3)continue;const x=MM.mk.roh.get(P.src[m]);if(!x)continue;p=p?p.map((z,a)=>z.map((v,b)=>.85*v+.15*x.info.pal[a][b])):x.info.pal}return p}
function mmBuehne(P){if(MM.bu&&(MM.bu.tot||MM.bu.w!==P.W||MM.bu.h!==P.H)){if(!MM.bu.tot)MM.bu.weg();MM.bu=null}
 if(!MM.bu){MM.bu=new MiniBuehne(P.W,P.H);const d=$('recMot');d.innerHTML='';d.appendChild(MM.bu.cv)}const bu=MM.bu;
 // Farbtabelle „Kino“ und Nebelwolken einmal holen; bis sie da sind, wartet das Bild darauf (mmBereit)
 if(P.kino&&!bu.lutDa&&!bu.lutP)bu.lutP=mmHolRoh('/motor/kino.lut').then(b=>bu.setLut(b));
 if(!bu.wo&&!bu.woP&&P.st.some(x=>x.fx&&x.fx.m==='partikel'))bu.woP=mmHolRoh('/motor/wolken').then(b=>bu.setWolken(b));return bu}
const mmHolRoh=u=>fetch(u).then(r=>{if(!r.ok)throw Error(u+' fehlt');return r.arrayBuffer()}),mmBereit=bu=>Promise.all([bu.lutP,bu.woP]);
// Wächter: bleibt etwas ohne Fehlermeldung stehen, gilt es nach ms als kaputt → alter Weg
const mmFrist=(p,ms,was)=>{let t;return Promise.race([p,new Promise((_,x)=>{t=setTimeout(()=>x(Error(was+' bleibt stehen')),ms)})]).finally(()=>clearTimeout(t))};
// Bild n rechnen (das Video-Bild liegt schon auf dem Chip)
function mmMale(P,n){const bu=MM.bu,h=mmWie(P,n),fx=h.fa||h.fb,i=P.src[n],d=fx&&MM.mk&&MM.mk.auf.get(i);let echo=[];if(d&&[h.fa,h.fb].some(f=>f&&f.m==='echo'))echo=mmEcho(P,n).map(x=>{const y=MM.mk.auf.get(x);return y&&bu.maske(x,y)}).filter(Boolean);
 const q=P.qs.get(mmNr(i)),g=mmNah(P,n);bu.male({mitte:g?[g.x-.5,g.y-.5]:[0,0],rahmen:q.rahmen,neigung:q.neigung,zoom:mmZoom(P,n)*(g?g.z:1),sw:q.sw,sh:q.sh,vrot:q.vrot,kino:P.kino,how:h,k:n,maske:d?bu.maske(i,d):null,info:d?MM.mk.roh.get(i).info:null,echo,pal:d?mmPal(P,n):null});return !fx||!!d}
// ---- Bilder der Aufnahme in der Reihenfolge des Bauplans; der nächste Schnitt wird schon vorher aufgemacht
async function *mmFluss(P,von=0,bis=P.N){const S=[],s=P.src;for(let n=von;n<bis;n++){const l=S[S.length-1];if(l&&s[n]-s[n-1]>=0&&s[n]-s[n-1]<=15)l.e=n;else S.push({s:n,e:n})}
 const auf=[],mach=k=>{if(k<S.length&&!auf[k]){const g=s[S[k].s],it=P.qs.get(mmNr(g)).S.mm.q.bilder(g%MG,s[S[k].e]%MG+1);auf[k]={it,nx:it.next()};auf[k].nx.catch(()=>{})}};let cur=null;
 try{for(let k=0;k<S.length;k++){mach(k);mach(k+1);const g=auf[k];let i=s[S[k].s]-1;
   for(let n=S[k].s;n<=S[k].e;n++){while(i<s[n]){const r=await g.nx;if(r.done)break;if(cur)cur.close();cur=r.value;i++;g.nx=i<s[S[k].e]?g.it.next():Promise.resolve({done:true})}
    const w=n<S[k].e&&s[n+1]===i;const f=cur?(w?cur.clone():cur):null;if(!w)cur=null;yield{n,f}}
   g.it.return();auf[k]=null}}
 finally{if(cur)cur.close();auf.forEach(g=>{if(g){g.nx.then(r=>{if(r&&r.value)r.value.close()}).catch(()=>{});g.it.return()}})}}
// Das ganze (dunkle) Bild rund um den Rahmen
function mmRund(f,S){if(recNurBild()||S!==RECF)return;const c=$('recAll'),b=$('recBox'),dp=Math.min(2,devicePixelRatio||1),w=Math.round(b.clientWidth*dp),h=Math.round(b.clientHeight*dp);if(!w||!h)return;if(c.width!==w||c.height!==h){c.width=w;c.height=h}const x=c.getContext('2d'),r=S.mm.vrot;x.setTransform(1,0,0,1,0,0);
 if(r){x.translate(w/2,h/2);x.rotate(r*Math.PI/180);const[a,d]=r%180?[h,w]:[w,h];x.drawImage(f,-a/2,-d/2,a,d)}else x.drawImage(f,0,0,w,h)}
// ---- Standbild an der Timeline-Stelle t: genau das fertige Bild. Beim schnellen Ziehen zählt immer nur die letzte Stelle.
function mmZeig(t,quelle){if(recOffen&&quelle==null)quelle=RECF.t;MM.wunsch={t,quelle};if(MM.laeuft)return;MM.laeuft=true;(async()=>{try{while(MM.wunsch&&mmAn()&&!recProbe&&!MM.ex){const w=MM.wunsch;MM.wunsch=null;if(!RECE.length||!song||!RECC||RECS.some(x=>!x.mm))break;let P=mmPlan(),n=Math.max(0,Math.min(P.N-1,Math.floor(w.t*P.fps+.02)));
   const bu=mmBuehne(P);await mmFrist(mmBereit(bu),15000,'Farbtabelle');if(MM.bu!==bu)continue;if(P!==MM.letzter){MM.letzter=P;mmMaskenWach(P);mmMoshWach(P);mmTextWach()}
   if(w.quelle!=null){const S=RECF,Z=S.mm.q.zeit,q=mmClip(S);let i=Z.findIndex(z=>z[0]>w.quelle*1e6+500);i=Math.max(0,(i<0?Z.length:i)-1);await mmFrist(mmBildHolen(S,i),12000,'Video lesen');if(MM.bu!==bu)continue;bu.male(Object.assign({zoom:1,kino:P.kino,how:null,k:0},q));recVidTf(1);bu.zeig(bu.ohne);$('recMot').dataset.q=S.nr+':'+i;continue}
   await mmFrist(mmBildHolen(P.qs.get(mmNr(P.src[n])).S,P.src[n]%MG),12000,'Video lesen');const da=await mmMasken(P,n)&&!P.st.some(x=>x.offen&&n>=x.f0&&n<x.f1);if(MM.wunsch&&MM.wunsch.quelle==null&&Math.abs(MM.wunsch.t-w.t)<1e-6)MM.wunsch=null;if(recProbe||MM.ex||MM.plan!==P||MM.bu!==bu)continue;
   const L=await mmTextAn(n/P.fps);if(recProbe||MM.ex||MM.bu!==bu||MM.plan!==P)continue;if(bu.vidNr!==P.src[n]){MM.wunsch=MM.wunsch||w;continue}
   mmMale(P,n);MM.fehlt=!da;bu.texte(L);bu.zeig(bu.mit);if(!$('recBox').classList.contains('drag'))recVidTf(mmZoom(P,n));$('recMot').dataset.n=n;$('recMot').dataset.q=mmNr(P.src[n])+':'+P.src[n]%MG;
   const im=$('recFxImg');if(da)im.hidden=true;else if(MM.stillN!==n){im.hidden=true;MM.stillN=n;clearTimeout(fxT);fxT=setTimeout(()=>{if(mmAn()&&MM.fehlt)fxPrev(false)},250)}if(da)MM.stillN=-1}}catch(e){mmFehler(e,'Vorschau')}finally{MM.laeuft=false;if(MM.wunsch&&mmAn()&&!recProbe&&!MM.ex)mmZeig(MM.wunsch.t,MM.wunsch.quelle)}})()}
async function mmBildHolen(S,i){const g=S.nr*MG+i;if(MM.bu.vidNr===g&&(recNurBild()||MM.rund===g))return;const f=await S.mm.q.einzel(i);if(f){MM.bu.setVideo(f,g);mmRund(f,S);MM.rund=g;f.close()}}
// ---- Text: der Server liefert alle Zeilen als fertige Bilder (derselbe Code wie beim Einbrennen)
function mmCaps(){return capsEdl(capsOut()).filter(x=>x.s<MM.plan.L-.1).map(x=>x.e>MM.plan.L?Object.assign({},x,{e:+MM.plan.L.toFixed(2)}):x)}
const mmTextSig=(P,c)=>JSON.stringify([P.sig,c,capStyle()]);
// Bild-Schritt will Text zeigen: true = steht schon im gerechneten Bild; sonst zeigt #recCap ihn, bis die Ebenen da sind
function mmTextStand(){if(mmTextDa()){$('recCap').hidden=true;if(!MM.mitText&&MM.bu&&MM.tx.eb.length)mmZeig(recT);return true}if(MM.mitText)mmZeig(recT);mmTextWach();return false}
function mmTextDa(){if(!mmAn()||!MM.tx||!MM.plan||typeof CAPS==='undefined')return false;return MM.tx.sig===mmTextSig(MM.plan,mmCaps())}
let mmTxT=0;
function mmTextWach(){clearTimeout(mmTxT);if(!mmAn())return;mmTxT=setTimeout(async()=>{if(!mmAn()||STEP!=='rec'||recProbe||MM.ex||!MM.plan||mmTextDa())return;const P=MM.plan;if(P.runs.length&&!(MM.mk&&MM.mk.sig===P.sig&&MM.mk.da>=MM.mk.von))return;
  try{if(await mmTextBau(P,()=>MM.plan!==P||recProbe||MM.ex||MM.wunsch||MM.laeuft))mmZeig(recT);else if(MM.plan===P&&!recProbe)mmTextWach()}catch(e){console.warn('Text',e);api('/api/motor/log',{m:'Text-Ebenen: '+(e.message||e)}).catch(()=>{})}},900)}
// kleine Bilder (3/s, 54 px breit) des fertigen Videos → der Server wählt danach Farbe und Schatten jeder Zeile
async function mmKlein(P,stopp,say){if(MM.kl&&MM.kl.sig===P.sig)return MM.kl;const w=54,h=Math.max(8,Math.round(54*P.H/P.W)),K=Math.max(1,Math.round(P.N/P.fps*3)),soll=new Map(),o=new Uint8Array(K*w*h*3),bu=MM.bu;for(let k=0;k<K;k++){const n=Math.min(P.N-1,Math.round(k/3*P.fps));soll.set(n,(soll.get(n)||[]).concat(k))}
 for await(const{n,f}of mmFluss(P)){if(stopp()){if(f)f.close();return null}const ks=soll.get(n);if(ks){await mmMasken(P,n);if(stopp()){if(f)f.close();return null}if(f)bu.setVideo(f,P.src[n]);mmMale(P,n);const d=bu.klein(bu.ohne,w,h);ks.forEach(k=>{for(let i=0,j=k*w*h*3;i<w*h;i++){o[j++]=d[i*4];o[j++]=d[i*4+1];o[j++]=d[i*4+2]}});if(say)say(n/P.N)}if(f)f.close()}
 return MM.kl={sig:P.sig,o,w,h}}
async function mmTextBau(P,stopp,say){const c=mmCaps(),sig=mmTextSig(P,c),st=capStyle();if(MM.tx&&MM.tx.sig===sig)return true;if(!c.length){MM.tx={sig,eb:[]};return true}const K=await mmKlein(P,stopp,say);if(!K)return false;let b='';for(let i=0;i<K.o.length;i+=32768)b+=String.fromCharCode.apply(null,K.o.subarray(i,i+32768));
 const r=await api('/api/motor/text',{w:P.W,h:P.H,seed:MM.seed,captions:c,style:st,bg:btoa(b),bw:K.w,bh:K.h});if(r.error)throw Error(r.error);if(MM.plan!==P)return false;MM.tx={sig,eb:r.eb};return true}
function mmBild(u){let p=MM.laden.get(u);if(!p){const im=new Image();im.src=u;p=im.decode().then(()=>{MM.bilder.set(u,im);if(MM.bilder.size>90){const k=MM.bilder.keys().next().value;MM.bilder.delete(k);MM.laden.delete(k)}return im});p.catch(()=>MM.laden.delete(u));MM.laden.set(u,p)}return p}
function mmStufe(x,t){const d=t-x.a+.008;let r=x.st[0];for(const s of x.st)if(s[0]<=d)r=s;else break;return r}
const mmAktiv=t=>MM.tx?MM.tx.eb.filter(x=>t>=x.a-5e-4&&t<x.b-5e-4&&!x.offs.some(o=>t>=o[0]&&t<=o[1])):[];
function mmTextLade(t,v){if(!MM.tx)return;for(const x of MM.tx.eb)if(x.b>=t&&x.a<=t+v){const j0=x.st.indexOf(mmStufe(x,Math.max(t,x.a)));for(let j=j0;j<x.st.length&&x.a+x.st[j][0]<=t+v;j++)mmBild(x.st[j][1]).catch(()=>{})}}
function mmEbenen(t){return mmAktiv(t).map(x=>{const s=mmStufe(x,t),im=MM.bilder.get(s[1]);let X=x.x+s[2],Y=x.y+s[3];if(x.sway)Y+=MM.plan.H*.0045*Math.sin(2*Math.PI*.45*(t-x.a));if(x.jit){const r=mfRnd(Math.round(t*1000));if(r()>.75)X+=(r()-.5)*8}return im&&{im,url:s[1],x:Math.trunc(X),y:Math.trunc(Y),w:s[4],h:s[5],hue:x.flash==null?null:137.5*Math.floor((t-x.a)/.34+x.flash)}}).filter(Boolean)}
async function mmTextAn(t){MM.mitText=mmTextDa();if(!MM.mitText)return[];$('recCap').hidden=true;await Promise.all(mmAktiv(t).map(x=>mmBild(mmStufe(x,t)[1])));return mmEbenen(t)}
// ---- Abspielen: der Ton gibt die Zeit vor, Bilder liegen ein paar im Voraus bereit
// me.neu() (v2.55): während es läuft, hat sich der Schnitt geändert (Taste 1–9) → der Ton läuft weiter, nur der Bild-Nachschub wird neu gelegt
async function mmProbe(me,p0,ton,bis=1e9){let P=mmPlan(),q=[],ende=false,wach=null,letzt=-1,mitText=mmTextDa(),capL=null,cst=null,gen=0;const bu=mmBuehne(P),st={gemalt:0,weg:0,leer:0,ohne:0,neu:0};me.mm=true;
 const leer=()=>{q.forEach(x=>x.f&&x.f.close());q=[]};me.zu=()=>{gen++;leer();if(wach)wach()};
 const text=()=>{mitText=mmTextDa();if(mitText){$('recCap').hidden=true;capL=null}else if(!capL){capL=recCaps(cst=capStyle())}};
 const nachschub=n0=>{const g=++gen,pl=P,da=()=>recProbe===me&&g===gen;ende=false;MM.letzter=MM.letzter===pl?pl:(mmMaskenWach(pl),mmMoshWach(pl),pl);
  (async()=>{for await(const x of mmFluss(pl,n0)){if(!da()){if(x.f)x.f.close();return}await mmMasken(pl,x.n);if(mitText)mmTextLade(x.n/pl.fps,1.2);if(!da()){if(x.f)x.f.close();return}q.push(x);while(q.length>=8&&da())await new Promise(r=>{wach=r;setTimeout(r,60)})}if(da())ende=true})().catch(e=>{if(da()){recStop();mmFehler(e,'Abspielen')}})};
 const n0=Math.min(P.N-1,Math.floor(p0*P.fps+.02));text();$('recFxImg').hidden=true;nachschub(n0);
 await mmBereit(bu);const w0=performance.now();while(q.length<5&&!ende&&recProbe===me&&performance.now()-w0<4000)await mWarte(8);if(recProbe!==me)return;if(mitText)await Promise.race([Promise.all(mmAktiv(n0/P.fps).map(x=>mmBild(mmStufe(x,n0/P.fps)[1]))),mWarte(800)]);if(recProbe!==me)return;
 const zeit=ton();$('recTag').textContent='';recFollow(1);
 me.neu=()=>{const alt=P;P=mmPlan();if(P===alt)return;if(P.W!==alt.W||P.H!==alt.H){recStop();return}leer();letzt=-1;st.neu++;text();if(wach){wach();wach=null}nachschub(Math.min(P.N-1,Math.floor(zeit()*P.fps+.02)))};
 const tick=()=>{if(recProbe!==me)return;const t=zeit();if(t>=Math.min(P.L,bis)){if(bis<1e9){recStop();recShowTl(me.zurueck);return}MM.letzteProbe=st;ev('mini_motor',st);recT=0;recStop();recShowTl(0);return}
  try{const n=Math.min(P.N-1,Math.floor(t*P.fps+.02));let x=null;while(q.length&&q[0].n<=n){if(x){if(x.f)x.f.close();st.weg++}x=q.shift()}if(wach){wach();wach=null}
   if(x&&n-x.n>P.fps/4){if(x.f)x.f.close();x=null;st.weg++;letzt=n}   // schon zu alt: nicht mehr rechnen, der Nachschub braucht die Zeit und holt den Ton so wieder ein
   if(x){if(x.f){bu.setVideo(x.f,P.src[x.n]);mmRund(x.f,P.qs.get(mmNr(P.src[x.n])).S);x.f.close()}if(!mmMale(P,x.n))st.ohne++;bu.texte(mitText?mmEbenen(x.n/P.fps):[]);bu.zeig(bu.mit);recVidTf(mmZoom(P,x.n));st.gemalt++;letzt=x.n;$('recMot').dataset.n=x.n;$('recMot').dataset.q=mmNr(P.src[x.n])+':'+P.src[x.n]%MG}else if(n>letzt+1&&!ende)st.leer++;
   recT=t;if(!recFollow(1))recPhDraw();if(capL){const sh=+$('capShift').value||0;recCapPaint(recCapAt(t,capL),t-sh,cst,capL)}}catch(e){recStop();mmFehler(e,'Abspielen');return}
  me.raf=requestAnimationFrame(tick)};tick()}
// Übergang kurz vorspielen (ohne Ton): 0,4 s davor bis 0,5 s danach. false = Masken noch nicht da
function mmVorspiel(s){const P=mmPlan();if(!MM.mk||MM.mk.sig!==P.sig||MM.mk.da<MM.mk.von||recProbe)return false;const n=Math.round(recPos(s)*P.fps),w=P.win.find(x=>x.bis>=n-1&&x.von<=n+1)||P.win.find(x=>x.von>=n);if(!w)return false;
 const a=Math.max(0,w.von/P.fps-.4),me=recProbe={srcs:[],raf:0,cur:$('recVid'),zurueck:recT};$('recPlay').innerHTML=IC_STOP;mmProbe(me,a,()=>{const t0=performance.now();return()=>a+(performance.now()-t0)/1000},w.bis/P.fps+.5).catch(e=>{recStop();mmFehler(e,'Vorspiel')});return true}
// ---- Export: dieselbe Rechnung in eine Datei. Zwei Fassungen auf einmal (ohne/mit Text), damit du den Text danach noch ändern kannst.
class MotorKodierer{
 constructor(w,h,fps,cfg){Object.assign(this,{w,h,fps,teile:[],desc:null,letzte:-1,um:0,fehler:null,farbraum:''});this.enc=new VideoEncoder({output:(c,m)=>{const d=new Uint8Array(c.byteLength);c.copyTo(d);if(c.timestamp<this.letzte)this.um++;this.letzte=c.timestamp;const z=m&&m.decoderConfig;
   if(z&&z.colorSpace&&!this.farbraum)this.farbraum=z.colorSpace.fullRange?'voll':'begrenzt';if(z&&z.description){const x=z.description;this.desc=x instanceof ArrayBuffer?new Uint8Array(x):new Uint8Array(x.buffer,x.byteOffset,x.byteLength)}
   if(this.desc)mAnnexB(d,c.type==='key'?this.desc:null).forEach(x=>this.teile.push(x instanceof Uint8Array?x:new Uint8Array(x)));else this.teile.push(d)},error:e=>this.fehler=e});this.enc.configure(cfg)}
 static async cfg(w,h,fps){for(const codec of['avc1.640033','avc1.64002a','avc1.4d0033','avc1.42e033'])for(const avc of[{format:'annexb'},undefined]){const c={codec,width:w,height:h,bitrate:Math.round(w*h*fps*.7),framerate:fps,latencyMode:'quality',avc};try{if((await VideoEncoder.isConfigSupported(c)).supported)return c}catch(e){}}throw Error('Kein H.264-Export möglich')}
 async rein(f,i){if(this.fehler)throw this.fehler;this.enc.encode(f,{keyFrame:i%Math.round(this.fps*2)===0});f.close();while(this.enc.encodeQueueSize>4&&!this.fehler)await mWarte(2)}
 async fertig(){await this.enc.flush();if(this.fehler)throw this.fehler;this.enc.close();if(this.um)throw Error('Bilder in falscher Reihenfolge');const r=await(await fetch('/api/motor/roh',{method:'POST',body:new Blob(this.teile)})).json();if(r.error)throw Error(r.error);return r.id}
 weg(){try{if(this.enc.state!=='closed')this.enc.close()}catch(e){}}}
const mmZeiten=(i,fps)=>({timestamp:Math.round(i*1e6/fps),duration:Math.round(1e6/fps)});
// v2.78: Safari überliest „layout“ (Zeilen mit Füllbytes) → das Bild wurde bei Breiten, die nicht durch 8 gehen (1350 = 5:4), schräg. Deshalb immer ohne Füllbytes übergeben.
function mmDicht(d,s,w,h){const c=w/2;if(s===w)return d;const z=new Uint8Array(w*h*1.5);for(let y=0;y<h;y++)z.set(d.subarray(y*s,y*s+w),y*w);for(let y=0;y<h;y++)z.set(d.subarray(s*h+y*s/2,s*h+y*s/2+c),w*h+y*c);return z}
function mmI420(d,s,w,h,i,fps){return new VideoFrame(mmDicht(d,s,w,h),Object.assign({format:'I420',codedWidth:w,codedHeight:h,colorSpace:{primaries:'bt709',transfer:'bt709',matrix:'bt709',fullRange:false}},mmZeiten(i,fps)))}
function mmYuvBild(bu,z,i,fps){const{d,s}=bu.yuv(z);return mmI420(d,s,bu.w,bu.h,i,fps)}
// Einmal je Version prüfen (mit einer krummen Breite und Füllbytes, wie bei 5:4): kommen die Farben so in der Datei an, wie Instagram & Co. sie erwarten (Rec. 709, begrenzter Bereich)?
async function mmFarbWeg(){const k='motorFarbe',v='2 '+navigator.userAgent;try{const a=JSON.parse(localStorage.getItem(k)||'null');if(a&&a.v===v)return a.w}catch(e){}let w='voll';
 try{const W=326,H=160,Z=328,F=[[200,30,30],[30,180,40],[40,60,210],[235,235,235],[16,16,16],[128,128,128],[220,170,130],[250,210,20]],cfg=await MotorKodierer.cfg(W,H,30),e=new MotorKodierer(W,H,30,cfg),d=new Uint8Array(Z*H*1.5),soll=[];
  F.forEach((c,i)=>{const[r,g,b]=c.map(x=>x/255),l=.2126*r+.7152*g+.0722*b,y=16+219*l,u=128+224*(b-l)/1.8556,x=128+224*(r-l)/1.5748,X=i%4*80,Y=i<4?0:80;soll.push([y,u,x]);for(let j=0;j<80;j++)d.fill(y+.5,(Y+j)*Z+X,(Y+j)*Z+X+80);for(let j=0;j<40;j++)for(const[o,z]of[[Z*H,u],[Z*H*1.25,x]])d.fill(z+.5,o+(Y/2+j)*Z/2+X/2,o+(Y/2+j)*Z/2+X/2+40)});
  for(let i=0;i<8;i++)await e.rein(mmI420(d,Z,W,H,i,30),i);
  const r=await api('/api/motor/farbe',{id:await e.fertig(),soll});if(r.ok)w='begrenzt';api('/api/motor/log',{m:'Farb-Weg '+w+', Abweichung '+r.ab}).catch(()=>{})}catch(e){api('/api/motor/log',{m:'Farb-Weg voll ('+(e.message||e)+')'}).catch(()=>{})}
 try{localStorage.setItem(k,JSON.stringify({v,w}))}catch(e){}return w}
// gibt {ohne, mit, n, seed, voll, info} für /api/mini zurück; null = abgebrochen
async function mmExport(say){const me=MM.ex={z:performance.now()},w=setInterval(()=>{if(performance.now()-me.z>30000)me.fest(Error('Export bleibt stehen'))},1000);try{return await Promise.race([mmExportLauf(me,(t,p)=>{me.z=performance.now();say(t,p)}),new Promise((_,x)=>me.fest=x)])}finally{clearInterval(w);if(MM.ex===me)MM.ex=null}}
async function mmExportLauf(me,say){let e1=null,e2=null;const stopp=()=>MM.ex!==me;clearTimeout(mmMkT);clearTimeout(mmTxT);
 try{while(MM.laeuft)await mWarte(10);let P=mmPlan();const t0=performance.now();clearTimeout(MO.t);
  for(let k=0;P.mosh.some(x=>!MO.da.has(x.key));k++){const r=await mmMoshHol(P,!k);if(stopp())return null;if(r.fehler)throw Error('Effekt: '+r.fehler);if(r.da>=r.von)break;say('Effekt rechnet … '+r.da+' von '+r.von,2);await mWarte(400)}
  P=mmPlan();const info={bilder:P.N,groesse:P.W+'×'+P.H,fps:+P.fps.toFixed(3)};let bu=mmBuehne(P);await mmBereit(bu);
  if(P.runs.length)for(;;){const r=await mmMaskenAuftrag(P);if(stopp())return null;if(r.fehler)throw Error('Masken: '+r.fehler);if(r.da>=r.von)break;say('Findet dich im Bild … '+r.da+' von '+r.von+' Bildern',2+48*r.da/r.von);await mWarte(500)}
  info.maskenS=+((performance.now()-t0)/1000).toFixed(1);const b0=P.runs.length?50:4,t1=performance.now();
  if(mmCaps().length){say('Setzt den Text …',b0);if(!await mmTextBau(P,stopp,p=>say('Setzt den Text …',b0+12*p)))return null}info.textS=+((performance.now()-t1)/1000).toFixed(1);
  const mit=!!(MM.tx&&MM.tx.sig===mmTextSig(P,mmCaps())&&MM.tx.eb.length),weg=await mmFarbWeg(),cfg=await MotorKodierer.cfg(P.W,P.H,P.fps),t2=performance.now();if(stopp())return null;
  e1=new MotorKodierer(P.W,P.H,P.fps,cfg);if(mit)e2=new MotorKodierer(P.W,P.H,P.fps,cfg);const bild=(z,i)=>{if(weg==='begrenzt')return mmYuvBild(bu,z,i,P.fps);bu.zeig(z);return new VideoFrame(bu.cv,mmZeiten(i,P.fps))};let ohneMaske=0;const pn=[.1,.5,.9].map(x=>Math.floor(x*(P.N-1))),probe=[],ph=Math.max(8,Math.round(54*P.H/P.W));
  for await(const{n,f}of mmFluss(P)){if(stopp()){if(f)f.close();return null}if(f){bu.setVideo(f,P.src[n]);f.close()}if(!await mmMasken(P,n))ohneMaske++;if(bu.tot)throw Error('Grafikchip weg');mmMale(P,n);const y=bu.ohne;if(pn.includes(n)){const k=bu.klein(y,54,ph);probe.push([n,btoa(String.fromCharCode(...k.filter((v,i)=>i%4<3)))])}await e1.rein(bild(y,n),n);
   if(e2){const t=n/P.fps;mmTextLade(t,1);await Promise.all(mmAktiv(t).map(x=>mmBild(mmStufe(x,t)[1])));bu.ohne=y;bu.texte(mmEbenen(t));await e2.rein(bild(bu.mit,n),n)}me.z=performance.now();if(n%5===0)say('Rechnet die Bilder … '+(n+1)+' von '+P.N,b0+12+(88-b0-12)*n/P.N)}
  if(ohneMaske)throw Error(ohneMaske+' Bilder ohne Maske');say('Speichert …',90);const ohne=await e1.fertig(),mitId=e2?await e2.fertig():'';if(stopp())return null;
  info.bilderS=+((performance.now()-t2)/1000).toFixed(1);info.malEchtzeit=+(P.L/info.bilderS).toFixed(1);info.farben=weg;return{ohne,mit:mitId,n:P.N,seed:MM.seed,voll:weg==='begrenzt'?0:e1.farbraum==='begrenzt'?0:1,info,probe:{w:54,h:ph,b:probe}}}
 finally{if(e1)e1.weg();if(e2)e2.weg();if(MM.ex===me)MM.ex=null}}
// Schalter in den Einstellungen: aus = alles läuft wie bis v2.50
$('motAn').checked=mmGewollt();$('motAn').onchange=()=>{const an=$('motAn').checked;try{an?localStorage.removeItem('motorAus'):localStorage.setItem('motorAus','1')}catch(e){}ev('set',{el:'Neuer Bildmotor',v:an?'an':'aus'});recStop();if(!RECF)return;MM.aus=false;if(an)RECS.forEach(mmLade);else{MM.an=false;$('recBox').classList.remove('mot');if(RECE.length&&STEP==='rec')recShowTl(recT)}};
