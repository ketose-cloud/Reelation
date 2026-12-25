
/* ---------- v2.68: Tech-Video – das Bild ----------
   Reine Rechnung: stMale(ctx, W, H, t, D, O) malt das Bild zur Zeit t (Sekunden ab Ausschnitt-Anfang). Vorschau und fertiges Video rufen dieselbe
   Funktion auf, deshalb sehen beide gleich aus. Kein Zufall und kein Gedächtnis zwischen den Bildern: gleicher Zeitpunkt = gleiches Bild.
   D = Daten (stDaten), O = {ansicht, farbe, bunt, text, vib, name, titel, zeilen}. */
const ST_FARBEN={
 papier:{n:'Papier',bg:'#e6e6e3',feld:'#dededb',streif:'#d9d9d6',linie:'#b9b9b6',weich:'#a7a7a4',grau:'#6f6f6d',ink:'#121212',acc:'#d8472a',top:'#ee7a5e',tief:'#a02f18',weiss:'#fbfbf9',schw:'#1b1c1f'},
 nacht:{n:'Nacht',bg:'#0c0d0f',feld:'#141619',streif:'#17191d',linie:'#33363c',weich:'#4a4e55',grau:'#8d929a',ink:'#f1f1ec',acc:'#ff5a2b',top:'#ff9670',tief:'#b83410',weiss:'#e9e9e4',schw:'#1a1c20'},
 blau:{n:'Blaupause',bg:'#1737c4',feld:'#1a3cd0',streif:'#1e41d6',linie:'#4a67e6',weich:'#6f88f0',grau:'#b3c0fa',ink:'#ffffff',acc:'#ffe04a',top:'#fff0a0',tief:'#c9a80f',weiss:'#f4f6ff',schw:'#0d2283'},
 rot:{n:'Signal',bg:'#d23a1e',feld:'#c93519',streif:'#c33217',linie:'#a32a12',weich:'#96260f',grau:'#5e1606',ink:'#160402',acc:'#fff4e4',top:'#ffffff',tief:'#d9bfa4',weiss:'#ffe9d8',schw:'#1d0703'},
 eis:{n:'Eis',bg:'#e3e8e7',feld:'#dbe1e0',streif:'#d5dcdb',linie:'#b4bdbd',weich:'#9fabad',grau:'#66737a',ink:'#111517',acc:'#1f63e6',top:'#7fa9ff',tief:'#1440a0',weiss:'#fafcfc',schw:'#1a1d20'},
 wein:{n:'Bordeaux',bg:'#54101f',feld:'#5e1526',streif:'#651a2c',linie:'#8a3a4c',weich:'#a65c6c',grau:'#dba6b0',ink:'#fff3ee',acc:'#ff7ab8',top:'#ffb3d6',tief:'#b8386f',weiss:'#ffe9e6',schw:'#2a060e'}};
// Eine Farbe je Instrument (Schalter „Bunt“): Mitte, Licht oben, Schatten unten
const ST_BUNT={drums:['#ff6a2b','#ffa27a','#b8430f'],bass:['#2f7bff','#86b1ff','#1750b4'],akkorde:['#10b28b','#6fdcc1','#087459'],melodie:['#a855f7','#cf9dfc','#7128b8'],fx:['#eab308','#f8d766','#a37a00'],stimme:['#ec4899','#f79ac6','#a92567']};
const ST_KURZ={drums:'DR',bass:'BASS',akkorde:'CHORD',melodie:'LEAD',fx:'FX',stimme:'VOX'};
const ST_ANS={alles:'Alles',tafel:'Tafel',band:'Fließband',roll:'Piano Roll',tasten:'Tasten',bahnen:'Bahnen',saiten:'Saiten',akkord:'Akkorde',welle:'Welle',kreis:'Kreis',platte:'Platte',fontaene:'Fontäne',code:'Code',spuren:'Spuren',spektrum:'Spektrum',wechsel:'Wechsel'};
const ST_WECHSEL=['alles','band','akkord','kreis','tasten','welle','saiten','fontaene','bahnen','platte','code','roll','spuren','tafel'];
const stKl=(x,a=0,b=1)=>x<a?a:x>b?b:x,stMix=(a,b,p)=>a+(b-a)*p,stRnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const stTon=(k,o)=>['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'][k%12]+(Math.floor(k/12)-o),stSchw=k=>[1,3,6,8,10].includes(k%12);

/* ---- Daten: Projekt + Song-Stelle → alles in Sekunden ab Ausschnitt-Anfang ---- */
function stDaten(S,start,end,ton,peaks,sdur){
 const L=end-start,pr=S&&S.projekt,lg=S&&S.lage||{off:0,k:1},um=x=>x*lg.k+lg.off-start,D={L,start,sdur:sdur||end,ton,peaks,spuren:[],toene:[],hits:{kick:[],snare:[],hat:[],perc:[]},rollen:[],takte:[],bpm:pr?pr.bpm/lg.k:0,zaehler:pr?pr.takt[0]:4,okt:pr&&pr.app==='FL Studio'?0:2,fft:new Map()};
 if(pr){const vor=8,nach=8;pr.spuren.forEach(s=>{if(s.rolle==='aus')return;const n=s.noten.map(x=>({t:um(x[0]),l:x[1]*lg.k,k:x[2],v:stKl(x[3]/100,.25,1),r:s.rolle,sp:s.id})),clips=s.clips.map(c=>[um(c[0]),um(c[1])]);
   // One-Shots (808, Synth-Samples) liegen oft auf C5, klingen aber tief: Bass-Spuren nach unten schieben, damit sie im Bild unten liegen
   if(s.rolle==='bass'&&n.length){const m=n.map(x=>x.k).sort((a,b)=>a-b)[n.length>>1],d=Math.max(0,Math.ceil((m-40)/12))*12;n.forEach(x=>x.k-=d)}
   const sicht=n.filter(x=>x.t<L+nach&&x.t+x.l>-vor);D.spuren.push({id:s.id,name:s.name,r:s.rolle,art:s.art,n:sicht,clips,midi:!!n.length});
   if(s.rolle==='drums')(D.hits[s.art]||D.hits.perc).push(...sicht);else D.toene.push(...sicht)});
  D.toene.sort((a,b)=>a.t-b.t);for(const k in D.hits)D.hits[k].sort((a,b)=>a.t-b.t);
  D.rollen=['drums','bass','akkorde','melodie','fx','stimme'].filter(r=>D.spuren.some(s=>s.r===r));
  D.takte=pr.takte.map((x,i)=>({t:um(x),n:i+1}));D.takt=pr.takte.length>1?(pr.takte[1]-pr.takte[0])*lg.k:2;
  // vor dem Projekt (Stille am Song-Anfang) laufen die Striche weiter
  for(let i=0;i<4&&D.takte.length&&D.takte[0].t>-4;i++)D.takte.unshift({t:D.takte[0].t-D.takt,n:D.takte[0].n-1})}
 const da=D.toene.filter(n=>n.t<L&&n.t+n.l>0),ks=da.map(n=>n.k);let lo=ks.length?Math.min(...ks):48,hi=ks.length?Math.max(...ks):72;while(hi-lo<23){lo--;hi++}D.lo=lo-1;D.hi=hi+1;D.saiten=[...new Set(ks)].sort((a,b)=>a-b);
 return D}

/* ---- Ton: Spektrum-Zeilen und Stereo-Fenster (gemerkt, weil sich die Zeilen über viele Bilder wiederholen) ---- */
const ST_N=4096,ST_B=132;let stFen=null,stCos=null,stSin=null,stRev=null;
function stFft(re,im){const n=re.length;if(!stRev){stRev=new Uint16Array(n);const b=Math.log2(n);for(let i=0;i<n;i++){let r=0;for(let j=0;j<b;j++)r|=(i>>j&1)<<(b-1-j);stRev[i]=r}stCos=new Float32Array(n/2);stSin=new Float32Array(n/2);for(let i=0;i<n/2;i++){stCos[i]=Math.cos(2*Math.PI*i/n);stSin[i]=Math.sin(2*Math.PI*i/n)}}
 for(let i=0;i<n;i++){const j=stRev[i];if(j>i){let x=re[i];re[i]=re[j];re[j]=x;x=im[i];im[i]=im[j];im[j]=x}}
 for(let s=2;s<=n;s<<=1){const h=s>>1,q=n/s;for(let i=0;i<n;i+=s)for(let j=0,k=0;j<h;j++,k+=q){const a=i+j,b=a+h,c=stCos[k],d=stSin[k],x=re[b]*c+im[b]*d,y=im[b]*c-re[b]*d;re[b]=re[a]-x;im[b]=im[a]-y;re[a]+=x;im[a]+=y}}}
// Zeile z = Zeitpunkt z/30 s → ST_B Werte 0…1 von 45 Hz bis 13 kHz (gleich breite Schritte im Gehör)
function stZeile(D,z){let r=D.fft.get(z);if(r)return r;r=new Float32Array(ST_B);const T=D.ton;if(T){if(!stFen){stFen=new Float32Array(ST_N);for(let i=0;i<ST_N;i++)stFen[i]=.5-.5*Math.cos(2*Math.PI*i/ST_N)}
  const re=new Float32Array(ST_N),im=new Float32Array(ST_N),m=Math.round((z/30+T.vor)*T.sr)-ST_N/2;for(let i=0;i<ST_N;i++){const j=m+i;if(j>=0&&j<T.l.length)re[i]=(T.l[j]+T.r[j])*.5*stFen[i]}stFft(re,im);
  const hz=T.sr/ST_N,f=i=>45*Math.pow(13000/45,i/(ST_B-1));for(let i=0;i<ST_B;i++){const a=f(i-.5)/hz,b=f(i+.5)/hz;let p=0;if(b-a<1.5){const c=(a+b)/2,j=Math.floor(c),q=c-j,g=k=>Math.hypot(re[k],im[k]);p=g(j)*(1-q)+g(j+1)*q}else for(let k=Math.floor(a);k<=b;k++)p=Math.max(p,Math.hypot(re[k],im[k]));
   const db=20*Math.log10(p/(ST_N/4)+1e-7)+3.2*Math.log2(f(i)/200)*.9;r[i]=stKl((db+56)/54)}
  for(let q=0;q<2;q++){let v=r[0];for(let i=1;i<ST_B-1;i++){const x=r[i];r[i]=(v+2*x+r[i+1])/4;v=x}}}
 for(let i=0;i<7;i++){const q=(i/7)**2*(3-2*i/7);r[i]*=q;r[ST_B-1-i]*=q}
 if(D.fft.size>900)D.fft.delete(D.fft.keys().next().value);D.fft.set(z,r);return r}

/* ---- Zeichen-Helfer ---- */
class StMal{
 constructor(c,W,H,t,D,O){Object.assign(this,{c,W,H,t,D,O});this.F=ST_FARBEN[O.farbe]||ST_FARBEN.papier;this.u=Math.min(W,H)/1080;this.V=[0,.55,1][O.vib==null?2:O.vib]*this.u;this.lw=Math.max(1,1.6*this.u)}
 farb(r){return this.O.bunt&&ST_BUNT[r]||[this.F.acc,this.F.top,this.F.tief]}
 // Nachschwingen: gedämpfte Schwingung seit dem Anschlag (a = Sekunden danach)
 vib(a,f=13,d=.24){return a<0||a>d*6?0:Math.sin(2*Math.PI*f*a)*Math.exp(-a/d)*this.V}
 stoss(a,d=.13){return a<0||a>d*8?0:Math.exp(-a/d)}
 mono(px,g=500){this.c.font=g+' '+px*this.u+"px 'rg-jbmono',ui-monospace,Menlo,monospace"}
 grot(px,g=700){this.c.font=g+' '+px+"px 'rg-arimob',Helvetica,Arial,sans-serif"}
 s(x,X,Y,f,al='left'){const c=this.c;c.fillStyle=f;c.textAlign=al;c.fillText(x,X,Y)}
 r(x,y,w,h,f){this.c.fillStyle=f;this.c.fillRect(x,y,w,h)}
 l(x0,y0,x1,y1,f,w){const c=this.c;c.strokeStyle=f;c.lineWidth=w||this.lw;c.beginPath();c.moveTo(x0,y0);c.lineTo(x1,y1);c.stroke()}
 viel(p,f){const c=this.c;c.fillStyle=f;c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.fill()}
 rahmen(B,fn){const c=this.c;c.save();c.beginPath();c.rect(B.x,B.y,B.w,B.h);c.clip();fn();c.restore()}
 kopf(B,name,rechts){const u=this.u;this.mono(17.5,800);this.s((B.nr?String(B.nr).padStart(2,'0')+' ':'')+name,B.x+B.pad,B.y+33*u,this.F.ink);if(rechts){this.mono(14.5);this.s(rechts,B.x+B.w-B.pad,B.y+33*u,this.F.grau,'right')}}
 // letzter Anschlag ≤ t (Liste nach Zeit sortiert)
 letzt(L){let a=0,b=L.length;while(a<b){const m=a+b>>1;L[m].t<=this.t?a=m+1:b=m}return a?L[a-1]:null}
 klingt(n){return n.t<=this.t&&n.t+Math.max(.09,n.l)>this.t}
 // Erhabener Balken wie im Vorbild: Schatten, Vorderseite, helle Oberkante
 block(x,y,w,h,f,hoch){const d=hoch;this.r(x+d*.9,y+h*.35,w,h,this.c.globalAlpha<1?this.F.linie:this.F.weich);this.viel([[x,y-d+h],[x+w,y-d+h],[x+w,y-d],[x,y-d]],f[0]);const k=Math.min(d*.8,w*.4);this.viel([[x,y-d],[x+k,y-d-d*.55],[x+w+k*.0,y-d-d*.55],[x+w,y-d]],f[1]);this.r(x,y-d+h,w,Math.max(1,d*.45),f[2])}
}

/* ---- Felder ---- */
const ST_FELD={
 vektor(m,B){const{c,D,t,F,u}=m;m.kopf(B,'VECTOR');const T=D.ton,gross=B.h>560*u&&B.w>560*u,fuss=62*u,cx=B.x+B.w/2,cy=B.y+(B.h-fuss+44*u)/2,R=Math.min(B.w*.42,(B.h-fuss-50*u)*.47);
  c.setLineDash([5*u,6*u]);m.l(cx-R*.8,cy-R*.8,cx+R*.8,cy+R*.8,F.linie);m.l(cx+R*.8,cy-R*.8,cx-R*.8,cy+R*.8,F.linie);c.setLineDash([]);m.mono(15);m.s('L',cx-R*.8-6*u,cy-R*.8-4*u,F.grau,'right');m.s('R',cx+R*.8+6*u,cy-R*.8-4*u,F.grau);
  let ll=0,rr=0,lr=0,mm=0,ss=0;if(T){const a=Math.round((t+T.vor)*T.sr),n=Math.round(T.sr*.034),st=gross?2:3;let spitze=.12;for(let i=a-n*4;i<a;i+=7)if(i>=0&&i<T.l.length)spitze=Math.max(spitze,Math.abs(T.l[i]),Math.abs(T.r[i]));const g=R*.98/spitze;
   for(let q=0;q<4;q++){c.strokeStyle=F.ink;c.globalAlpha=[.18,.35,.65,1][q];c.lineWidth=Math.max(1,(gross?2:1.5)*u);c.beginPath();let erst=1;for(let i=a-n+n*q/4|0;i<=a-n+n*(q+1)/4;i+=st){if(i<0||i>=T.l.length)continue;const l=T.l[i],r=T.r[i],x=cx+(r-l)*.7071*g*1.15,y=cy-(l+r)*.7071*g;erst?c.moveTo(x,y):c.lineTo(x,y);erst=0}c.stroke()}c.globalAlpha=1;
   for(let i=a-13000;i<a;i+=5)if(i>=0&&i<T.l.length){const l=T.l[i],r=T.r[i];ll+=l*l;rr+=r*r;lr+=l*r;mm+=(l+r)**2;ss+=(l-r)**2}}
  const corr=ll*rr>0?lr/Math.sqrt(ll*rr):0,breit=mm+ss>0?Math.sqrt(ss/(mm+ss)):0,bal=ll+rr>1e-6?10*Math.log10((rr+1e-9)/(ll+1e-9)):0,y=B.y+B.h-16*u,W=B.w-2*B.pad;
  [['CORR',(corr<0?'−':'+')+Math.abs(corr).toFixed(2),0,'left'],['WIDTH',Math.round(breit*100)+'%',.52,'center'],['BAL',(Math.abs(bal)<.05?'C':bal<0?'L':'R')+' '+Math.min(9.9,Math.abs(bal)).toFixed(1),1,'right']].forEach(([k,v,p,al])=>{m.mono(13);m.s(k,B.x+B.pad+W*p,y-21*u,F.grau,al);m.mono(16.5,700);m.s(v,B.x+B.pad+W*p,y,F.ink,al)})},
 spektrum(m,B){const{c,D,t,F,u}=m,gross=B.h>700*u;m.kopf(B,'SPECTRUM','45 Hz – 13 kHz');
  const N=gross?64:34,kx=gross?.34:.3,x1=B.x+B.w-B.pad*1.2,bw=(B.w-2*B.pad)*(1-kx),y0=B.y+B.h-(gross?.05*B.h:26*u),hoch=(B.h-60*u)*(gross?.4:.62),auf=(B.h-70*u)*(gross?.58:.46),zt=t*30,z0=Math.floor(zt),q=zt-z0,sch=ST_B>100&&B.w<500*u?2:1;
  for(let i=N;i>=0;i--){const p=(i+q)/N;if(p>1.02)continue;const Z=stZeile(D,z0-i),xr=x1-(B.w-2*B.pad)*kx*Math.pow(p,1.15),yb=y0-auf*Math.pow(p,.82),sk=1-.34*p,w=bw*(1-.1*p),a=hoch*sk,an=i===0?.6+.4*q:1;c.beginPath();c.moveTo(xr-w,yb);
   for(let b=0;b<ST_B;b+=sch){const x=xr-w+w*b/(ST_B-1),v=Z[b];c.lineTo(x,yb-a*Math.pow(v,1.8)*(i===0?an:1)+(i===0?m.V*.6*Math.sin(b*.9+t*70)*v:0))}c.lineTo(xr,yb);c.fillStyle=F.bg;c.globalAlpha=1;c.fill();
   c.strokeStyle=i===0?F.acc:F.ink;c.globalAlpha=i===0?1:Math.max(.1,(1-p)**.8*.95);c.lineWidth=(i===0?2.6:1.5)*u*(gross?1.25:1);c.beginPath();for(let b=0;b<ST_B;b+=sch){const x=xr-w+w*b/(ST_B-1),v=Z[b],y=yb-a*Math.pow(v,1.8)*(i===0?an:1)+(i===0?m.V*.6*Math.sin(b*.9+t*70)*v:0);b?c.lineTo(x,y):c.moveTo(x,y)}c.stroke()}
  c.globalAlpha=1;if(gross){m.mono(14);[[50,'50'],[100,'100'],[250,'250'],[500,'500'],[1000,'1k'],[2500,'2.5k'],[5000,'5k'],[10000,'10k']].forEach(([f,n])=>{const x=x1-bw+bw*Math.log(f/45)/Math.log(13000/45);m.l(x,y0+7*u,x,y0+15*u,F.weich);m.s(n,x,y0+33*u,F.grau,'center')})}},
 roll(m,B){const{c,D,t,F,u}=m,gross=B.h>1000*u;m.kopf(B,'ROLL');
  const art=['kick','snare','hat','perc'].filter(a=>D.hits[a].length),dz=(gross?30:23)*u,links=B.x+B.pad+52*u,oben=B.y+(gross?86:64)*u,unten=B.y+B.h-art.length*dz-14*u,n=D.hi-D.lo+1,zh=(unten-oben)/n,xp=links+(B.x+B.w-links)*.38,sek=stKl(D.takt*(B.w>B.h*1.2?2.6:1.9),2.4,6),pps=(B.x+B.w-links)/sek,X=q=>xp+(q-t)*pps,Y=k=>oben+(D.hi-k)*zh,bis=t+(B.x+B.w-xp)/pps,von=t-(xp-links)/pps;
  for(let k=D.lo;k<=D.hi;k++){if(stSchw(k))m.r(links,Y(k)+zh*.12,B.w,zh*.76,F.streif);if(k%12===0){m.l(links,Y(k)+zh,B.x+B.w,Y(k)+zh,F.linie);m.mono(15);m.s(stTon(k,D.okt),B.x+B.pad,Y(k)+zh*.5+5*u,F.grau)}}
  m.rahmen({x:links-8*u,y:B.y,w:B.x+B.w-links+8*u,h:B.h},()=>{
   D.takte.forEach(q=>{const x=X(q.t);if(x<links-60||x>B.x+B.w+5)return;m.l(x,oben-22*u,x,B.y+B.h-10*u,F.linie);m.mono(14);if(q.n>0)m.s(q.n,x+8*u,oben-10*u,F.grau)});
   // Saiten: die Zeile eines angeschlagenen Tons schwingt mit
   const wer=D.toene.filter(q=>q.t<bis&&q.t+q.l>von-.2),sw=new Map();wer.forEach(q=>{const a=t-q.t;if(a>=0&&a<1.3)sw.set(q.k,q)});
   sw.forEach(q=>{const a=t-q.t,y=Y(q.k)+zh/2;c.strokeStyle=m.farb(q.r)[0];c.globalAlpha=.75*Math.exp(-a/.4);c.lineWidth=2*u;c.beginPath();const w=B.x+B.w-links;for(let i=0;i<=60;i++){const x=links+w*i/60,am=zh*.85*Math.exp(-a/.34)*Math.sin(Math.PI*i/60*3)*Math.sin(2*Math.PI*11*a)*(m.V?m.V/u:0);i?c.lineTo(x,y+am):c.moveTo(x,y+am)}c.stroke();c.globalAlpha=1});
   wer.forEach(q=>{const x=X(q.t),w=Math.max(4*u,q.l*pps-2*u),y=Y(q.k)+zh*.14,h=zh*.72,a=t-q.t,e=t-q.t-Math.max(.09,q.l);if(a<0)m.r(x,y,w,h,F.ink);else if(e>.22)m.r(x,y,w,h,F.weich)});
   wer.forEach(q=>{const a=t-q.t,e=a-Math.max(.09,q.l);if(a<0||e>.22)return;const x=X(q.t),w=Math.max(6*u,q.l*pps-2*u),h=zh*.8,y=Y(q.k)+zh*.1,f=m.farb(q.r),an=1-Math.exp(-a/.028),weg=e>0?1-e/.22:1,d=Math.min(zh*.62,11*u)*an*weg*(1+.35*Math.exp(-a/.08));c.globalAlpha=e>0?weg:1;if(e>0){c.globalAlpha=1;m.r(x,y,w,h*.9,F.weich);c.globalAlpha=weg}m.block(x+m.vib(a,15)*1.2,y+m.vib(a,12)*3.4*q.v,w,h,f,d);c.globalAlpha=1})
   art.forEach((k,i)=>{const y=unten+14*u+dz*i+dz*.5,L=m.letzt(D.hits[k]),al=L?t-L.t:9,z=m.vib(al,16,.12)*4;if(al<.5){c.strokeStyle=m.farb('drums')[0];c.globalAlpha=Math.exp(-al/.12);c.lineWidth=1.6*u;c.beginPath();for(let j=0;j<=40;j++){const x=links+(B.x+B.w-links)*j/40;j?c.lineTo(x,y+z*Math.sin(j*.9)):c.moveTo(x,y)}c.stroke();c.globalAlpha=1}
    D.hits[k].forEach(q=>{const x=X(q.t);if(x<links-20||x>B.x+B.w+20)return;const a=t-q.t,s=(gross?13:10)*u*(1+.9*m.stoss(a,.09));m.r(x,y-s/2-(a>=0?m.stoss(a,.08)*4*u:0),s*.92,s,a<0?F.ink:a<.16?m.farb('drums')[0]:F.weich)})})});
  art.forEach((k,i)=>{const L=m.letzt(D.hits[k]),an=L&&t-L.t<.12;m.mono(14.5,an?800:500);m.s(k.toUpperCase(),B.x+B.pad,unten+14*u+dz*i+dz*.5+5*u,an?m.farb('drums')[0]:F.grau)});
  m.l(links-8*u,unten+4*u,B.x+B.w,unten+4*u,F.linie);const st=m.letzt(D.hits.kick.length?D.hits.kick:D.toene),sx=st?m.vib(t-st.t,18,.08)*1.6:0;m.l(xp+sx,oben-26*u,xp+sx,B.y+B.h-6*u,F.ink,2.6*u)},
 info(m,B){const{D,t,F,u}=m,y1=B.y+26*u,y2=B.y+54*u,schmal=B.w<760*u;let x=B.x+B.pad;const spalte=(k,v,w)=>{m.mono(13.5);m.s(k,x,y1,F.grau);m.mono(20.5,500);m.s(v,x,y2,F.ink);x+=w*u};
  const i=D.takte.findLastIndex?D.takte.findLastIndex(q=>q.t<=t+.001):D.takte.reduce((a,q,j)=>q.t<=t+.001?j:a,-1),q=D.takte[i];spalte('BAR',q?Math.max(1,q.n)+'.'+(1+Math.min(D.zaehler-1,Math.floor((t-q.t)/D.takt*D.zaehler+.001))):'–',schmal?86:124);spalte('TEMPO',D.bpm?(+D.bpm.toFixed(1))+' BPM':'–',schmal?122:166);
  const R=D.rollen.filter(r=>r!=='stimme'),mw=(schmal?76:96)*u;R.forEach(r=>{const p=m.pegel(r),an=p>.12,f=m.farb(r)[0],h=m.vib(m.alter(r),14,.1)*2;m.r(x,y1-10.5*u,11*u,11*u,an?f:F.weich);m.mono(13.5);m.s(ST_KURZ[r],x+17*u,y1,an?F.ink:F.grau);m.r(x,y2-11*u,mw*.82,6*u,F.streif);m.r(x,y2-11*u+h,mw*.82*p,6*u,F.ink);x+=mw});
  const kl=[...new Set(D.toene.filter(n=>m.klingt(n)).map(n=>n.k))].sort((a,b)=>a-b);x+=(schmal?4:22)*u;const max=Math.max(1,Math.floor((B.x+B.w-x)/(43*u)));m.mono(13.5);m.s('SOUNDING',x,y1,F.grau);m.mono(20.5,500);m.s(kl.slice(0,max).map(k=>stTon(k,D.okt)).join(' ')||'–',x,y2,F.ink)},
 aux(m,B){const{c,D,t,F,u}=m;m.kopf(B,'SONG');const x0=B.x+B.pad+58*u,w=B.x+B.w-B.pad-x0,G=D.sdur,R=D.rollen,rh=Math.min(36*u,(B.h-60*u)*.62/Math.max(1,R.length)),yR=B.y+B.h-16*u-rh*R.length,wh=yR-14*u-(B.y+48*u),ym=B.y+48*u+wh/2,p=D.start+t,X=q=>x0+w*q/G,P=D.peaks;
  if(P){const n=Math.floor(w/(2.6*u));for(let i=0;i<n;i++){const a=Math.floor(i/n*P.length),b=Math.max(a+1,Math.floor((i+1)/n*P.length));let v=0;for(let j=a;j<b;j++)v=Math.max(v,P[j]);const q=i/n*G,nah=Math.abs(q-p)<G/n*1.5,h=Math.max(1.5*u,v*wh*.96);m.r(x0+w*i/n,ym-h/2,1.7*u,h,q<=p?F.ink:q<D.start+D.L&&q>D.start?F.weich:F.linie)}}
  R.forEach((r,i)=>{const y=yR+rh*i,an=m.pegel(r)>.12,wk=m.vib(m.alter(r),14,.1)*1.8;m.mono(14.5,an?800:600);m.s(ST_KURZ[r],B.x+B.pad,y+rh*.5+5*u,an?m.farb(r)[0]:F.grau);const iv=D.iv||(D.iv={}),V=iv[r]||(iv[r]=stVereint(D.spuren.filter(s=>s.r===r).flatMap(s=>s.clips.map(q=>[q[0]+D.start,q[1]+D.start]))));
   V.forEach(([a,b])=>{const xa=X(a),xb=Math.max(xa+1.5*u,X(b)-1.6*u);if(p>=b)m.r(xa,y+3*u,xb-xa,rh-7*u,F.ink);else if(p<=a)m.r(xa,y+3*u,xb-xa,rh-7*u,F.weich);else{m.r(xa,y+3*u,xb-xa,rh-7*u,F.weich);m.r(xa,y+3*u+wk,Math.max(2*u,X(p)-xa),rh-7*u,m.farb(r)[0])}})});
  m.l(X(p),B.y+42*u,X(p),B.y+B.h-10*u,F.ink,2.4*u)},
 bahnen(m,B){const{c,D,t,F,u}=m,gross=B.h>800*u;m.kopf(B,'LANES');const A=[['kick','KICK','drums'],['snare','SNR','drums'],['hat','HAT','drums'],['perc','PERC','drums']].filter(a=>D.hits[a[0]].length).map(a=>[a[1],a[2],D.hits[a[0]]]);
  ['bass','akkorde','melodie'].forEach(r=>{const L=D.toene.filter(n=>n.r===r);if(L.length)A.push([ST_KURZ[r],r,L])});['fx','stimme'].forEach(r=>{const V=stVereint(D.spuren.filter(s=>s.r===r).flatMap(s=>s.clips)).filter(q=>q[0]<D.L+8&&q[1]>-2);if(V.length)A.push([ST_KURZ[r],r,V.map(q=>({t:q[0],l:q[1]-q[0],v:.7,k:0}))])});
  if(!A.length)return;const n=A.length,tz=gross?3.1:2.3,kn=(gross?64:38)*u,yb=B.y+B.h-kn-(gross?44:20)*u,yh=B.y+(gross?.1*B.h:46*u),w=B.w-2*B.pad*(gross?1.4:1),cx=B.x+B.w/2,tief=gross?3.4:2.7,sh=1/(1+tief),P=(l,q)=>{const s=1/(1+tief*Math.max(-.08,q)),k=(s-sh)/(1-sh);return[cx+(l/n-.5)*w*stMix(.2,1,k),yh+(yb-yh)*k]};
  const L=(l,q)=>P(l,q);for(let i=0;i<n;i++){m.viel([L(i+.03,0),L(i+.97,0),L(i+.97,1),L(i+.03,1)],i%2?F.feld:F.streif)}
  D.takte.forEach(q=>{for(let s=0;s<D.zaehler;s++){const z=(q.t+D.takt*s/D.zaehler-t)/tz;if(z<0||z>1)continue;const a=L(0,z),b=L(n,z);c.globalAlpha=1-z*.6;m.l(a[0],a[1],b[0],b[1],F.linie,(s?1:2.4)*u);c.globalAlpha=1}});
  A.forEach(([,r,N],i)=>{const g=m.letzt(N),a=g?t-g.t:9;// Bahnrand schwingt wie eine gezupfte Saite
   for(const e of[i,i+1]){c.strokeStyle=a<.7?m.farb(r)[0]:F.linie;c.globalAlpha=a<.7?Math.max(.35,Math.exp(-a/.3)):1;c.lineWidth=(a<.7?2.2:1.2)*u;c.beginPath();for(let j=0;j<=26;j++){const z=1-(j/26)**.6,p=L(e,z),x=p[0]+m.vib(a,12,.2)*7*Math.sin(Math.PI*Math.min(1,z*1.6))*(1-z*.7);j?c.lineTo(x,p[1]):c.moveTo(x,p[1])}c.stroke();c.globalAlpha=1}});
  A.forEach(([,r,N],i)=>{for(let j=N.length-1;j>=0;j--){const q=N[j],lang=r!=='drums',l=lang?Math.max(.07,q.l-.03):.075,z0=(q.t-t)/tz,z1=(q.t+l-t)/tz;if(z0>1||z1<0)continue;const an=z0<=0,za=Math.max(0,z0),zb=Math.min(1,z1),f=an?m.farb(r):[F.ink,F.grau,F.ink],a=t-q.t,x=an?m.vib(a,14)*4:0,A0=L(i+.12,za),A1=L(i+.88,za),B1=L(i+.88,zb),B0=L(i+.12,zb),d=(gross?20:12)*u*(1-za*.8)*(an?1+.5*m.stoss(a,.07):1);[A0,A1,B1,B0].forEach(p=>p[0]+=x);
    m.viel([[A0[0],A0[1]-d],[A1[0],A1[1]-d],[B1[0],B1[1]-d*.4],[B0[0],B0[1]-d*.4]],f[0]);m.viel([[A0[0],A0[1]-d],[A1[0],A1[1]-d],A1,A0],an?f[2]:F.schw)}});
  const l0=L(0,0),l1=L(n,0);m.l(l0[0],l0[1],l1[0],l1[1],F.ink,3*u);const bw=w/n;
  A.forEach(([k,r,N],i)=>{const g=m.letzt(N),a=g?t-g.t:9,an=g&&(r==='drums'?a<.14:m.klingt(g)),tz2=m.stoss(a,.07)*6*u,x=cx-w/2+bw*i+3*u,y=yb+(gross?18:11)*u+tz2+m.vib(a,15,.12)*2.5;m.r(x,y,bw-6*u,kn,an?m.farb(r)[0]:F.feld);c.strokeStyle=an?m.farb(r)[0]:F.linie;c.lineWidth=1.5*u;c.strokeRect(x,y,bw-6*u,kn);let px=gross?19:13.5;m.mono(px,700);const tw=c.measureText(k).width;if(tw>bw-10*u)m.mono(px*(bw-10*u)/tw,700);m.s(k,x+(bw-6*u)/2,y+kn/2+5*u,an?(m.O.farbe==='nacht'||m.O.farbe==='papier'||m.O.farbe==='eis'||m.O.bunt?'#fff':F.schw):F.grau,'center')});
  if(gross)m.funken(A.flatMap(([,r,N],i)=>N.filter(q=>t-q.t>=0&&t-q.t<.6).map(q=>({x:cx-w/2+bw*(i+.5),y:yb,a:t-q.t,s:q.t*37+i*7,f:m.farb(r)[0],b:bw*.4}))),1)},
 tasten(m,B){const{c,D,t,F,u}=m,gross=B.h>800*u;let lo=Math.floor(D.lo/12)*12,hi=Math.ceil((D.hi+1)/12)*12;while(hi-lo<36)(D.lo-lo<hi-D.hi)?lo-=12:hi+=12;
  const wn=(hi-lo)/12*7+1,ww=B.w/wn,wi=k=>Math.floor((k-lo)/12)*7+[0,0,1,1,2,3,3,4,4,5,5,6][k%12],kh=Math.min(B.h*(gross?.3:.58),ww*(gross?6.6:7)),yk=B.y+B.h-kh,X=k=>stSchw(k)?B.x+(wi(k)+1)*ww-ww*.31:B.x+wi(k)*ww,Wk=k=>stSchw(k)?ww*.62:ww,sek=gross?stKl(D.takt*1.6,1.8,4.2):1.5,pps=(yk-B.y)/sek;
  for(let k=lo;k<=hi;k+=12){m.l(B.x+wi(k)*ww,B.y,B.x+wi(k)*ww,yk,F.linie)}if(gross)D.takte.forEach(q=>{const y=yk-(q.t-t)*pps;if(y>B.y&&y<yk){m.l(B.x,y,B.x+B.w,y,F.linie);m.mono(14);if(q.n>0)m.s(q.n,B.x+B.pad,y-8*u,F.grau)}});
  const da=D.toene.filter(q=>q.t<t+sek&&q.t+Math.max(.09,q.l)>t-1.4),an=new Map();da.forEach(q=>{if(q.t<=t){const e=an.get(q.k);if(!e||q.t>=e.t)an.set(q.k,q)}});
  m.rahmen({x:B.x,y:B.y,w:B.w,h:yk-B.y},()=>da.forEach(q=>{const u1=yk-(q.t-t)*pps,o=yk-(q.t+Math.max(.05,q.l)-t)*pps;if(o>yk)return;const kl=q.t<=t,a=t-q.t,f=m.farb(q.r),w=Math.min(ww*.78,Wk(q.k)*1.1)*(q.r==='akkorde'||q.r==='bass'?1:.86),x=X(q.k)+Wk(q.k)/2-w/2+(kl?m.vib(a,14)*4.5:0);
    if(kl){m.r(x+5*u,o+5*u,w,Math.min(yk,u1)-o,F.streif);m.r(x,o,w,Math.min(yk,u1)-o,f[0]);m.r(x,o,Math.max(2,w*.16),Math.min(yk,u1)-o,f[1])}else m.r(x,o,w,u1-o-2*u,F.ink)}));
  m.kopf(B,'KEYS');const druck=k=>{const q=an.get(k);if(!q)return[0,null];const a=t-q.t,l=Math.max(.09,q.l);return[a<l?1-Math.exp(-a/.02):Math.exp(-(a-l)/.05),a<l?q:null,a]};
  for(let k=lo;k<=hi;k++){if(stSchw(k))continue;const[d,q,a]=druck(k),x=X(k),dy=d*kh*.028;m.r(x+.8*u,yk+dy,ww-1.6*u,kh-kh*.045,q?m.farb(q.r)[0]:F.weiss);m.r(x+.8*u,yk+kh-kh*.045+dy,ww-1.6*u,kh*.045-dy,q?m.farb(q.r)[2]:F.weich);if(k%12===0&&ww>19*u){m.mono(Math.min(14,ww/u*.42));m.s(stTon(k,D.okt),x+ww/2,yk+kh*.88+dy,q?F.weiss:F.grau,'center')}m.l(x,yk,x,yk+kh,F.linie,1.2*u)}
  for(let k=lo;k<hi;k++){if(!stSchw(k))continue;const[d,q]=druck(k),x=X(k),w=Wk(k),h=kh*.62,dy=d*kh*.02;m.r(x+2*u,yk+4*u,w,h+kh*.022,'rgba(0,0,0,.22)');m.r(x,yk,w,h+dy,q?m.farb(q.r)[2]:F.schw);m.r(x+w*.1,yk,w*.8,h-kh*.05+dy,q?m.farb(q.r)[0]:F.schw==='#1a1c20'?'#2c2f35':'#2c2d31')}
  // Filz-Linie: schwingt an der Stelle der angeschlagenen Taste
  c.strokeStyle=F.acc;c.lineWidth=3*u;c.beginPath();const fr=[...an.values()].filter(q=>t-q.t<1.2);for(let i=0;i<=120;i++){const x=B.x+B.w*i/120;let y=0;fr.forEach(q=>{const a=t-q.t,d=(x-X(q.k)-Wk(q.k)/2)/(ww*2.4);y+=m.vib(a,11,.26)*(gross?13:8)*q.v*Math.exp(-d*d)});i?c.lineTo(x,yk+y):c.moveTo(x,yk+y)}c.stroke();
  if(gross)m.funken(da.filter(q=>q.t<=t&&t-q.t<.7).map(q=>({x:X(q.k)+Wk(q.k)/2,y:yk,a:t-q.t,s:q.k*31+q.t*17,f:m.farb(q.r)[0],b:ww*.7})),1)},
 saiten(m,B){const{c,D,t,F,u}=m,gross=B.h>560*u;m.kopf(B,'STRINGS',D.saiten.length+' NOTES');const S=D.saiten.length?D.saiten:[48,52,55,60],art=['kick','snare','hat','perc'].filter(a=>D.hits[a].length),dh=art.length?Math.min(B.h*.2,(gross?48:26)*u*art.length):0,x0=B.x+B.pad+58*u,x1=B.x+B.w-B.pad-26*u,w=x1-x0,yo=B.y+(gross?92:62)*u,yu=B.y+B.h-dh-(gross?46:24)*u,ab=(yu-yo)/Math.max(1,S.length-1),Y=i=>yu-ab*i;
  const jetzt=D.takte.reduce((a,q)=>q.t<=t+.0005?q:a,null),ph=q=>{const k=D.takte.reduce((a,z)=>z.t<=q+.0005?z:a,null);return k?stKl((q-k.t)/D.takt):.5};
  // Takt läuft als feiner Strich über die Saiten – wo er ist, wird gezupft
  for(let i=0;i<=D.zaehler;i++){const x=x0+w*i/D.zaehler;m.l(x,yo-16*u,x,yu+10*u,F.streif,1.4*u)}if(jetzt){const x=x0+w*ph(t);m.l(x,yo-20*u,x,B.y+B.h-14*u,F.linie,2*u)}
  m.l(x0,yo-22*u,x0,yu+16*u,F.ink,4*u);m.l(x1,yo-22*u,x1,yu+16*u,F.ink,4*u);
  S.forEach((k,i)=>{const y=Y(i),L=D.toene.filter(q=>q.k===k&&q.t<=t&&t-q.t<3.2).slice(-4),dick=stMix(5,1.7,S.length>1?i/(S.length-1):.5)*u,kl=L.find(q=>m.klingt(q)),n=96;let hell=0,far=null;L.forEach(q=>{const h=(m.klingt(q)?1:0)+Math.exp(-(t-q.t)/.5);if(h>=hell){hell=h;far=m.farb(q.r)[0]}});
   const amp=Math.min(ab*1.5,54*u)*(m.V?m.V/u:0),f=7+i/S.length*7,mo=1+i%3;const pfad=q0=>{c.beginPath();for(let j=0;j<=n;j++){const p=j/n;let y1=0;L.forEach(q=>{const a=t-q.t,x=ph(q.t),d=Math.exp(-a/(.34+.5*(m.klingt(q)?1:0)))*(1-Math.exp(-a/.012));y1+=d*q.v*(Math.sin(Math.PI*p*mo)*Math.cos(2*Math.PI*f*a)*.75+Math.exp(-Math.pow((p-x-a*1.6)*9,2))*Math.exp(-a/.16)*.8-Math.exp(-Math.pow((p-x+a*1.6)*9,2))*Math.exp(-a/.16)*.8)});const X=x0+w*p,yy=y+y1*amp*q0*Math.sin(Math.PI*p)**.35;j?c.lineTo(X,yy):c.moveTo(X,yy)}};
   if(hell>.03&&far){c.strokeStyle=far;c.lineWidth=dick*.6;c.globalAlpha=.28*Math.min(1,hell);pfad(-1);c.stroke();c.globalAlpha=.16*Math.min(1,hell);pfad(.5);c.stroke();c.globalAlpha=1}
   c.strokeStyle=hell>.12&&far?far:F.ink;c.lineWidth=dick*(1+.5*Math.min(1,hell));pfad(1);c.stroke();
   if(ab>13*u||i%2===0){m.mono(Math.min(15,ab/u*.95),kl?800:500);m.s(stTon(k,D.okt),x0-14*u,y+5*u,kl?far:F.grau,'right')}
   L.forEach(q=>{const a=t-q.t;if(a>.5)return;const x=x0+w*ph(q.t),r=(gross?9:6)*u*(1+a*3.4);c.strokeStyle=m.farb(q.r)[0];c.lineWidth=2.4*u;c.globalAlpha=(1-a/.5)**1.5;c.beginPath();c.arc(x,y,r+4*u,0,7);c.stroke();c.fillStyle=m.farb(q.r)[0];c.beginPath();c.arc(x,y,Math.max(0,(gross?8:5)*u*(1-a*2)),0,7);c.fill();c.globalAlpha=1})});
  // Schlagzeug: Felle, die sich beim Schlag durchbiegen
  art.forEach((k,i)=>{const h=dh/art.length,y=B.y+B.h-dh+h*(i+.5)-10*u,q=m.letzt(D.hits[k]),a=q?t-q.t:9,an=a<.13,f=k==='kick'?9:k==='snare'?15:22,am=h*.62*(q?q.v:0);m.mono(14.5,an?800:500);m.s(k.toUpperCase(),B.x+B.pad,y+5*u,an?m.farb('drums')[0]:F.grau);c.strokeStyle=a<.4?m.farb('drums')[0]:F.weich;c.lineWidth=(k==='kick'?5:k==='snare'?3.4:2)*u;c.beginPath();
   for(let j=0;j<=80;j++){const p=j/80,z=k==='kick'?Math.sin(Math.PI*p):k==='snare'?Math.sin(Math.PI*p*9):Math.sin(Math.PI*p*31);const yy=y+m.vib(a,f,k==='kick'?.17:.09)/(u||1)*am*z*Math.sin(Math.PI*p);j?c.lineTo(x0+w*p,yy):c.moveTo(x0+w*p,yy)}c.stroke()})},
 spuren(m,B){const{c,D,t,F,u}=m;m.kopf(B,'ARRANGEMENT',D.spuren.length+' TRACKS');const S=D.spuren.filter(s=>s.n.length||s.clips.some(q=>q[1]>-8&&q[0]<D.L+8)),breit=B.w>B.h,lw=(breit?250:212)*u,x0=B.x+B.pad+lw,yo=B.y+88*u,ph=(B.y+B.h-14*u-yo)/Math.max(1,S.length),sek=D.takt*(breit?5:3.2)||8,pps=(B.x+B.w-x0)/sek,xp=x0+(B.x+B.w-x0)*.36,X=q=>xp+(q-t)*pps;
  D.takte.forEach(q=>{const x=X(q.t);if(x>=x0&&x<=B.x+B.w){m.l(x,yo-24*u,x,B.y+B.h-14*u,F.linie);m.mono(14);if(q.n>0)m.s(q.n,x+7*u,yo-10*u,F.grau)}});
  S.forEach((s,i)=>{const y=yo+ph*i,h=ph-5*u,g=s.n.length?m.letzt(s.n):null,a=g?t-g.t:9,clip=s.clips.find(q=>q[0]<=t&&q[1]>t),an=s.n.length?g&&(m.klingt(g)||a<.12):!!clip,f=m.farb(s.r),dy=m.vib(a,14,.14)*Math.min(5,h/u*.09);
   m.r(B.x+B.pad-4*u,y,6*u,h,an?f[0]:F.weich);let nm=s.name.toUpperCase();const px=Math.min(16,ph/u*.42);m.mono(px,an?800:500);while(nm.length>3&&c.measureText(nm).width>lw-24*u)nm=nm.slice(0,-1);m.s(nm,B.x+B.pad+12*u,y+h/2+px*.35*u+dy,an?F.ink:F.grau);m.l(x0,y+h+2.5*u,B.x+B.w,y+h+2.5*u,F.streif);
   m.rahmen({x:x0,y:y-8*u,w:B.x+B.w-x0,h:h+16*u},()=>{s.clips.forEach(([ca,cb])=>{const xa=X(ca),xb=X(cb)-3*u;if(xb<x0||xa>B.x+B.w)return;const akt=ca<=t&&cb>t;m.r(xa,y+(akt?dy:0),xb-xa,h,akt?F.feld:F.streif);m.r(xa,y+(akt?dy:0),xb-xa,Math.min(5*u,h*.14),akt?f[0]:F.weich);
      if(!s.midi&&D.peaks){const n=Math.max(1,Math.floor((xb-xa)/(5*u)));for(let j=0;j<n;j++){const q=ca+(cb-ca)*(j+.5)/n;const x=xa+(xb-xa)*(j+.5)/n;if(x<x0-9||x>B.x+B.w+9)continue;const P=D.peaks,v=P[Math.min(P.length-1,Math.max(0,Math.floor((q+D.start)/D.sdur*P.length)))]||0,hh=Math.max(2*u,(h-10*u)*stKl(v*(.45+.55*stRnd(Math.round(q*37)))));const nah=Math.abs(q-t)<.12?1.15:1;m.r(x-1.3*u,y+h/2+3*u-hh*nah/2+(akt?dy:0),2.6*u,hh*nah,q<=t?(akt?f[0]:F.weich):F.grau)}}});
     if(s.n.length){const ks=s.ks||(s.ks=[...new Set(s.n.map(q=>q.k))].sort((p,q)=>p-q)),z=ks.length,drum=s.r==='drums';s.n.forEach(q=>{const x=X(q.t),w=Math.max(4*u,(drum?.05:q.l)*pps-1.5*u);if(x+w<x0||x>B.x+B.w)return;const p=z>1?ks.indexOf(q.k)/(z-1):.5,nh=drum&&z<3?h*.46:Math.max(3*u,Math.min(h*.24,(h-12*u)/z)),b=t-q.t,kl=b>=0&&(m.klingt(q)||b<.1),yy=y+7*u+(h-11*u-nh)*(1-p),e=kl?m.stoss(b,.08)*4*u:0;m.r(x-e/2+(kl?m.vib(b,16)*1.5:0),yy-e/2+dy,w+e,nh+e,b<0?F.ink:kl?f[0]:F.weich)})}})});
  m.l(xp,yo-26*u,xp,B.y+B.h-8*u,F.ink,2.8*u)},
 text(m,B){const{c,t,F,u,O}=m,Z=O.zeilen||[];m.kopf(B,'LYRICS');let i=Z.findIndex((z,j)=>t<z.bis);if(i<0)return;const z=Z[i];if(t<z.s-.02&&i&&z.s-t>.9)return;
  const oben=B.y+48*u,H=B.h-64*u,W=B.w-2*B.pad,naechste=Z[i+1]&&Z[i+1].s-z.e<3?Z[i+1]:null,platz=naechste?H*.74:H;let px=Math.min(H*.62,150*u),R;for(;px>18*u;px*=.93){m.grot(px);R=m.umbruch(z.w.map(q=>q.x),W,px);if(R&&R.length*px*1.08<=platz)break}if(!R)return;
  const la=px*1.08,y0=oben+(platz-R.length*la)/2+px*.86;let q=0;R.forEach((r,ri)=>r.forEach(([x,X])=>{const w=z.w[q],a=t-w.t,b=(z.w[q+1]?z.w[q+1].t:z.e),jetzt=a>=0&&t<b,an=1-Math.exp(-Math.max(0,a)/.03),y=y0+la*ri;q++;if(a<0){c.globalAlpha=.42;m.s(x,B.x+B.pad+X,y,F.grau);c.globalAlpha=1;return}
    const dy=-px*.07*m.stoss(a,.07)+m.vib(a,13,.16)*px/u*.022;m.s(x,B.x+B.pad+X+m.vib(a,17,.1)*px/u*.012,y+dy,jetzt?F.acc:F.ink);if(jetzt){c.globalAlpha=an;m.r(B.x+B.pad+X,y+px*.13,c.measureText(x).width*stKl(a/Math.max(.12,b-w.t)),Math.max(2*u,px*.045),F.acc);c.globalAlpha=1}}));
  if(naechste){const n=Math.min(px*.42,26*u);m.mono(n/u,500);let s=naechste.w.map(q=>q.x).join(' ');while(s.length>4&&c.measureText(s).width>W)s=s.slice(0,-2);m.s(s,B.x+B.pad,B.y+B.h-20*u,F.grau)}},
 fuss(m,B){const{c,D,t,F,u,O}=m,y=B.y+B.h/2,z=x=>Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0');m.mono(18.5);const zt=z(t)+' / '+z(D.L),zw=c.measureText(zt).width;m.s(zt,B.x+B.w-B.pad,y+6*u,F.grau,'right');let x=B.x+B.pad;
  let px=31*u;const nm=(O.name||'').toUpperCase(),ti=O.titel||'';if(nm){m.grot(px,800);const mw=(B.w-zw)*.5;while(c.measureText(nm).width>mw&&px>14*u){px*=.95;m.grot(px,800)}m.s(nm,x,y+px*.36,F.ink);x+=c.measureText(nm).width+20*u}
  if(ti){m.mono(18);let s=ti;const mw=(B.x+B.w-B.pad-zw-x)*.62;while(s.length>3&&c.measureText(s).width>mw)s=s.slice(0,-1);m.s(s,x,y+6*u,nm?F.grau:F.ink);x+=c.measureText(s).width+22*u}
  const xe=B.x+B.w-B.pad-zw-22*u;if(xe-x>40*u){const kn=m.letzt(D.hits.kick.length?D.hits.kick:D.toene),a=kn?t-kn.t:9,p=x+(xe-x)*stKl(t/D.L);c.strokeStyle=F.weich;c.lineWidth=2*u;c.beginPath();for(let i=0;i<=50;i++){const X=x+(xe-x)*i/50,yy=y+m.vib(a,13,.15)*4*Math.sin(Math.PI*i/50*5)*Math.sin(Math.PI*i/50);i?c.lineTo(X,yy):c.moveTo(X,yy)}c.stroke();m.r(x,y-2.6*u,p-x,5.2*u,F.ink);m.r(p-3*u,y-8*u,6*u,16*u,F.acc)}}
};
function stVereint(V){const o=[];V.slice().sort((a,b)=>a[0]-b[0]).forEach(([a,b])=>{const l=o[o.length-1];if(l&&a<l[1]-.01)l[1]=Math.max(l[1],b);else o.push([a,b])});return o}
Object.assign(StMal.prototype,{
 alter(r){const L=r==='drums'?this.dr||(this.dr=[].concat(...Object.values(this.D.hits)).filter(q=>q.t<=this.t&&q.t>this.t-2).sort((a,b)=>a.t-b.t)):this.D.toene.filter(q=>q.r===r&&q.t<=this.t);return L.length?this.t-L[L.length-1].t:9},
 pegel(r){const k='p_'+r;if(this[k]!=null)return this[k];const{D,t}=this;let v=0;if(r==='drums')for(const a in D.hits)D.hits[a].forEach(q=>{const x=t-q.t;if(x>=0&&x<.7)v+=(a==='kick'?1:a==='hat'?.45:.85)*q.v*Math.exp(-x/(a==='kick'?.16:.08))});
  else{D.toene.forEach(q=>{if(q.r!==r)return;const x=t-q.t;if(x>=0&&x<q.l+.5)v+=q.v*(r==='akkorde'?.4:.8)*Math.exp(-x/1.1)*(x>q.l?Math.exp(-(x-q.l)/.08):1)});if(!v&&(r==='fx'||r==='stimme')&&D.spuren.some(s=>s.r===r&&!s.midi&&s.clips.some(q=>q[0]<=t&&q[1]>t)))v=.55+.25*Math.sin(t*9)*Math.sin(t*5.3)}
  return this[k]=1-Math.exp(-v*1.5)},
 // kleine Quadrate, die beim Anschlag wegspringen (immer dieselben beim selben Ton)
 funken(L){const{c,u,V}=this;if(!V)return;L.forEach(q=>{const n=7;for(let i=0;i<n;i++){const r=stRnd(q.s+i*3.1),r2=stRnd(q.s*1.7+i*5.3),l=.28+.4*r2;if(q.a>l)continue;const x=q.x+(r-.5)*2*(q.b+q.a*230*u),y=q.y-(260+430*r2)*u*q.a+820*u*q.a*q.a,s=(4+7*stRnd(q.s+i))*u*(1-q.a/l*.6);c.globalAlpha=1-(q.a/l)**2;this.r(x-s/2,y-s/2,s,s,q.f)}});c.globalAlpha=1},
 umbruch(ws,W,px){const c=this.c,sp=px*.26,R=[[]];let x=0;for(const w of ws){const b=c.measureText(w).width;if(b>W)return null;if(x&&x+b>W){R.push([]);x=0}R[R.length-1].push([w,x]);x+=b+sp}return R}});

/* ---- Aufteilung je Ansicht und Format ---- */
function stPlan(an,W,H,text,D){const u=Math.min(W,H)/1080,q=W/H,F=[],pad=18*u,hoch=q<.7,quer=q>1.05,rand=hoch?.036*H:quer?0:.012*H,fu=(hoch?92:quer?62:68)*u,unten=hoch?.034*H:0,B=(p,x,y,w,h,nr)=>F.push({p,x,y,w,h,nr,pad}),y0=rand,y1=H-unten-fu,G=y1-y0;let n=1;B('fuss',0,y1,W,fu);
 const tx=text?1:0;if(!D.spuren.length&&an!=='spektrum')an='spektrum';
 if(an==='alles'){
  if(quer){const l=W*(q>1.6?.29:.31),r=W-l,k=[.27,.36,.37],inf=74*u,tz=text?G*.17:0,un=G*.3;let y=y0;B('vektor',0,y,l,G*k[0],1);y+=G*k[0];B('spektrum',0,y,l,G*k[1],2);y+=G*k[1];B('aux',0,y,l,y1-y,3);
   y=y0;const rh=G-inf-tz-un;B('roll',l,y,r,rh,4);y+=rh;B('info',l,y,r,inf);y+=inf;if(text){B('text',l,y,r,tz,5);y+=tz}const kb=r*.56;B('tasten',l,y,kb,un,5+tx);B('bahnen',l+kb,y,r-kb,un,6+tx)}
  else{const inf=70*u,a=G*(hoch?.145:.17),t2=text?G*(hoch?.105:.12):0,b=G*(hoch?.17:.2),k=G*(hoch?.18:.14),rr=G-a-t2-b-k-inf;let y=y0;B('vektor',0,y,W*.3,a,1);B('spektrum',W*.3,y,W*.7,a,2);y+=a;B('roll',0,y,W,rr,3);y+=rr;B('info',0,y,W,inf);y+=inf;if(text){B('text',0,y,W,t2,4);y+=t2}B('aux',0,y,W*.57,b,4+tx);B('bahnen',W*.57,y,W*.43,b,5+tx);y+=b;B('tasten',0,y,W,k,6+tx)}
  return F}
 if(an==='tafel'){let y=y0;const inf=70*u;
  if(quer){const a=W*.33,b=W*.34,d=W-a-b,tz=text?G*.17:0;B('fontaene',0,y0,a,G*.5,1);B('platte',0,y0+G*.5,a,G*.5,2);B('welle',a,y0,b,G*.52-inf,3);B('info',a,y0+G*.52-inf,b,inf);if(text)B('text',a,y0+G*.52,b,tz,4);B('akkord',a,y0+G*.52+tz,b,G*.48-tz,4+tx);B('kreis',a+b,y0,d,G*.55,5+tx);B('bahnen',a+b,y0+G*.55,d,G*.45,6+tx);return F}
  const tz=text?G*(hoch?.105:.12):0,a=G*(hoch?.235:.27),d=G*(hoch?.235:.26),k=hoch?G*.13:0,w=G-a-d-k-tz-inf;B('fontaene',0,y,W*.5,a,1);B('kreis',W*.5,y,W*.5,a,2);y+=a;B('welle',0,y,W,w,3);y+=w;B('info',0,y,W,inf);y+=inf;if(text){B('text',0,y,W,tz,4);y+=tz}B('platte',0,y,W*.45,d,4+tx);B('akkord',W*.45,y,W*.55,d,5+tx);y+=d;if(k)B('tasten',0,y,W,k,6+tx);return F}
 if(an==='code'){B('code',0,y0,W,G-72*u,1);B('info',0,y1-72*u,W,72*u);return F}
 const tz=text?G*(hoch?.15:quer?.21:.17):0,inf=an==='spektrum'&&!D.spuren.length?0:72*u;let y=y0;
 if(an==='spektrum'){if(quer){const v=W*.3;B('vektor',0,y,v,G-tz-inf,1);B('spektrum',v,y,W-v,G-tz-inf,2)}else{const v=(G-tz-inf)*(hoch?.36:.38);B('vektor',0,y,W,v,1);B('spektrum',0,y+v,W,G-tz-inf-v,2)}y+=G-tz-inf;n=3}
 else{B(an,0,y,W,G-tz-inf,1);y+=G-tz-inf;n=2}
 if(inf){B('info',0,y,W,inf);y+=inf}if(text)B('text',0,y,W,tz,n);return F}
// „Wechsel“: alle vier Takte eine andere Ansicht, immer genau auf der Eins
function stAnsicht(an,t,D){if(an!=='wechsel')return an;if(!D.takte.length)return'spektrum';const T=D.takte.filter(q=>q.t>.35&&q.t<D.L-.6),z=T.filter((q,i)=>(q.n-1)%4===0),k=z.length?z:T.filter((q,i)=>i%4===0);return ST_WECHSEL[k.filter(q=>q.t<=t+.001).length%ST_WECHSEL.length]}
function stMale(c,W,H,t,D,O){const an=stAnsicht(O.ansicht,t,D),m=new StMal(c,W,H,t,D,O),F=m.F,u=m.u,P=stPlan(an,W,H,!!(O.text&&O.zeilen&&O.zeilen.length),D);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.textBaseline='alphabetic';c.lineJoin='round';m.r(0,0,W,H,F.bg);
 // Kick stößt das ganze Bild ganz leicht an
 const k=m.letzt(D.hits.kick.length?D.hits.kick:D.toene.filter(q=>q.r==='bass')),st=k?m.vib(t-k.t,12,.09)*2.2:0;c.save();c.translate(0,st);
 P.forEach(B=>m.rahmen(B,()=>ST_FELD[B.p](m,B)));
 P.forEach(B=>{if(B.p==='info')return;m.l(0+B.x,B.y,B.x+B.w,B.y,F.linie,1.8*u);if(B.x>1)m.l(B.x,B.y,B.x,B.y+B.h,F.linie,1.8*u)});c.restore()}
