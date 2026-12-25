/* ---------- v2.69: Tech-Video – Daten, Farben, Werkzeug ----------
   Reine Rechnung: stMale(ctx, W, H, t, D, O) malt das Bild zur Zeit t (Sekunden ab Ausschnitt-Anfang). Vorschau und fertiges Video rufen dieselbe
   Funktion auf, deshalb sehen beide gleich aus. Kein Zufall und kein Gedächtnis zwischen den Bildern: gleicher Zeitpunkt = gleiches Bild.
   D = Daten (stDaten), O = {ansicht, farbe, dreh, text, vib, name, titel, zeilen, clip}. Die Stile stehen in 83_studio_mehr.js und 83_studio_raum.js. */
// Paletten: fünf Farben, die in jeder Reihenfolge zusammen funktionieren. Die erste ist der Grund, dann Schlagzeug, Bass, Akkorde, Melodie.
// „Farben tauschen“ rückt alle um eins weiter – so ergibt jede Palette fünf Fassungen.
const ST_FARBEN={
 ziegel:{n:'Ziegel',f:['#efe6d6','#d63f28','#1c2b57','#e9a727','#8db8cc']},
 kobalt:{n:'Kobalt',f:['#2142dc','#ffcf33','#0b1440','#f6f0e4','#ff7452']},
 pflaume:{n:'Pflaume',f:['#35102f','#ff5d3b','#f7a8c4','#ffe2c2','#8364ff']},
 wald:{n:'Wald',f:['#0f3a32','#f3e4c4','#ef7d43','#5fc09a','#e2c53d']},
 lachs:{n:'Lachs',f:['#ffb9a0','#c4203b','#123c48','#fff3e4','#f27a1a']},
 minze:{n:'Minze',f:['#bfe3d0','#ff5a4a','#10333f','#f8f4e3','#3f7fe0']},
 nacht:{n:'Nacht',f:['#0b0d14','#ff4b2b','#4d62ff','#f0eadf','#1fc2a0']},
 graphit:{n:'Graphit',f:['#e8e8e4','#ff4418','#17181b','#8e8f92','#c2c3c2']}};
const ST_ANS={partitur:{n:'Partitur',std:'ziegel'},module:{n:'Module',std:'kobalt'},streifen:{n:'Streifen',std:'lachs'},schrift:{n:'Schrift',std:'minze'},glas:{n:'Glas',std:'pflaume'},raum:{n:'Raum',std:'nacht'}};
const stHell=h=>{const v=[1,3,5].map(i=>{const x=parseInt(h.slice(i,i+2),16)/255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},stKon=(a,b)=>{const x=stHell(a),y=stHell(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const stMisch=(a,b,p)=>'#'+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-p)+parseInt(b.slice(i,i+2),16)*p).toString(16).padStart(2,'0')).join('');
// Schriftfarbe auf einem Grund: die kräftigste Farbe der Palette, sonst fast Schwarz oder fast Weiß
function stSchriftF(bg,F){const b=F.slice().sort((x,y)=>stKon(y,bg)-stKon(x,bg))[0];if(stKon(b,bg)>=6)return b;return stKon('#111114',bg)>stKon('#fdfbf6',bg)?'#111114':'#fdfbf6'}
function stPalette(k,d){const P=(ST_FARBEN[k]||ST_FARBEN.ziegel).f,F=P.map((_,i)=>P[(i+(d||0))%5]),bg=F[0],ink=stSchriftF(bg,F);return{F,bg,ink,drums:F[1],bass:F[2],akkorde:F[3],melodie:F[4],fx:F[4],stimme:F[3]}}
const stKl=(x,a=0,b=1)=>x<a?a:x>b?b:x,stMix=(a,b,p)=>a+(b-a)*p,stRnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};

/* ---- Daten: Projekt + Song-Stelle → alles in Sekunden ab Ausschnitt-Anfang ---- */
function stDaten(S,start,end,ton,peaks,sdur,an){
 const L=end-start,pr=S&&S.projekt,lg=S&&S.lage||{off:0,k:1},um=x=>x*lg.k+lg.off-start,D={L,start,sdur:sdur||end,ton,peaks,spuren:[],toene:[],hits:{kick:[],snare:[],hat:[],perc:[]},rollen:[],takte:[],bpm:pr?pr.bpm/lg.k:0,zaehler:pr?pr.takt[0]:4,fft:new Map()};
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
 else if(ton)stHoeren(D,an);
 const da=D.toene.filter(n=>n.t<L&&n.t+n.l>0),ks=da.map(n=>n.k);let lo=ks.length?Math.min(...ks):48,hi=ks.length?Math.max(...ks):72;while(hi-lo<23){lo--;hi++}D.lo=lo-1;D.hi=hi+1;D.saiten=[...new Set(ks)].sort((a,b)=>a-b);
 return D}

/* ---- Ohne Projekt: aus dem Ton heraushören, wo etwas anschlägt (Anstieg je Tonbereich) und welche Tonhöhen dabei am stärksten sind ---- */
function stHoeren(D,an){const n=Math.ceil(D.L*30),hz=i=>45*Math.pow(13000/45,i/(ST_B-1)),B={kick:[0,20],snare:[58,92],hat:[108,130],ton:[14,96]},A={};for(const b in B)A[b]=new Float32Array(n);const Z=[];
 for(let z=0;z<n;z++){const r=stZeile(D,z),v=Z[z-1];Z.push(r);if(v)for(const b in B){let s=0;for(let i=B[b][0];i<B[b][1];i++)s+=Math.max(0,r[i]-v[i]);A[b][z]=s/(B[b][1]-B[b][0])}}
 const spitzen=(F,ab,luecke)=>{const o=[];for(let z=2;z<n-2;z++){let m=0,k=0;for(let j=Math.max(0,z-22);j<Math.min(n,z+23);j++){m+=F[j];k++}const l=o[o.length-1];if(F[z]>ab&&F[z]>m/k*2.1&&F[z]>=F[z-1]&&F[z]>F[z+1]&&(!l||z-l[0]>=luecke))o.push([z,F[z]])}const g=Math.max(.001,...o.map(q=>q[1]));return o.map(q=>[q[0],stKl(q[1]/g,.35,1)])};
 for(const b of['kick','snare','hat'])D.hits[b]=spitzen(A[b],.03,b==='hat'?3:5).map(([z,v])=>({t:z/30,l:.06,k:36,v,r:'drums',sp:b}));
 spitzen(A.ton,.018,4).forEach(([z,v])=>{const r=Z[Math.min(n-1,z+1)],K=[];for(let i=B.ton[0];i<B.ton[1];i++)if(r[i]>.42&&r[i]>=r[i-1]&&r[i]>r[i+1])K.push([r[i],i]);K.sort((a,b)=>b[0]-a[0]);
  K.slice(0,4).forEach(([p,i])=>{let e=z+2;while(e<n&&e<z+45&&Z[e][i]>p*.72)e++;const f=hz(i);D.toene.push({t:z/30,l:(e-z)/30,k:Math.round(69+12*Math.log2(f/440)),v:v*(.6+.4*p),r:f<170?'bass':f<560?'akkorde':'melodie',sp:'ton'})})});
 D.toene.sort((a,b)=>a.t-b.t);D.rollen=['drums','bass','akkorde','melodie'];D.bpm=an&&an.bpm||0;const dw=an&&an.downs||[];if(dw.length>1){D.takt=(dw[dw.length-1]-dw[0])/(dw.length-1);D.takte=dw.map((x,i)=>({t:x-D.start,n:i+1}))}else{D.takt=D.bpm?240/D.bpm:2;for(let i=0;i*D.takt<D.start+D.L+4;i++)D.takte.push({t:i*D.takt-D.start,n:i+1})}}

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

/* ---- Werkzeug ---- */
class StMal{
 constructor(c,W,H,t,D,O){Object.assign(this,{c,W,H,t,D,O});this.P=stPalette(O.farbe,O.dreh);this.u=Math.min(W,H)/1080;this.vs=[0,.55,1][O.vib==null?2:O.vib];this.V=this.vs*this.u;this.hoch=W/H<.7;this.quer=W>H*1.05;
  // Satzspiegel wie bei den anderen Texten: seitlich Luft für die Knöpfe von Instagram und TikTok, oben und unten knapp
  this.rx=W*(this.hoch?.085:this.quer?.05:.065);this.ro=H*(this.hoch?.06:.055);this.ru=H*(this.hoch?.075:.055);this.mitText=!!(O.text&&O.zeilen&&O.zeilen.length)}
 // Nachschwingen: gedämpfte Schwingung seit dem Anschlag (a = Sekunden danach), in Pixeln
 vib(a,f=13,d=.24){return a<0||a>d*6?0:Math.sin(2*Math.PI*f*a)*Math.exp(-a/d)*this.V}
 stoss(a,d=.13){return a<0||a>d*8?0:Math.exp(-a/d)}
 // weicher Verlauf 0…1 und Drehung mit Überschwingen
 sanft(x){x=stKl(x);return x*x*(3-2*x)}
 feder(a,d=.09,f=2.6){return a<=0?0:1-Math.exp(-a/d)*Math.cos(2*Math.PI*f*a*(this.vs?1:0))}
 schrift(px,g=700,b='extra-condensed'){this.c.font=g+' '+b+' '+px+"px 'rg-archivo','Helvetica Neue',Arial,sans-serif"}
 s(x,X,Y,f,al='left'){const c=this.c;c.fillStyle=f;c.textAlign=al;c.fillText(x,X,Y)}
 r(x,y,w,h,f){this.c.fillStyle=f;this.c.fillRect(x,y,w,h)}
 rahmen(x,y,w,h,fn){const c=this.c;c.save();c.beginPath();c.rect(x,y,w,h);c.clip();fn();c.restore()}
 // letzter Anschlag ≤ t (Liste nach Zeit sortiert)
 letzt(L){let a=0,b=L.length;while(a<b){const m=a+b>>1;L[m].t<=this.t?a=m+1:b=m}return a?L[a-1]:null}
 klingt(n){return n.t<=this.t&&n.t+Math.max(.09,n.l)>this.t}
 // Lautstärke-Verlauf eines Tons: schneller Anschlag, trägt solange er klingt, klingt aus
 huelle(n,aus=.28){const a=this.t-n.t,l=Math.max(.09,n.l);return a<0?0:(1-Math.exp(-a/.018))*(a<l?.62+.38*Math.exp(-a/.16):(.62+.38*Math.exp(-l/.16))*Math.exp(-(a-l)/aus))}
 schlag(k,d=.13){const q=this.letzt(this.D.hits[k]||[]);return q?q.v*this.stoss(this.t-q.t,d):0}
 takt(){const{D,t}=this;let q=null;for(const x of D.takte){if(x.t<=t+.0005)q=x;else break}return q||{t:0,n:1}}
 // Abschnitte zu vier Takten, immer auf der Eins: {i, t}
 abschnitt(){const{D,t}=this,T=D.takt||2,q=this.takt(),k=Math.floor((q.n-1)/4),e=D.takte.find(x=>x.n===k*4+1);return{i:k,t:e?e.t:q.t-((q.n-1)%4)*T}}

 /* Text: aktuelle Zeile, und wie weit ihr Platz im Bild offen ist (0…1; kurze Pausen halten ihn offen) */
 zeile(){if(!this.mitText)return null;const Z=this.O.zeilen,t=this.t;let i=-1;for(let j=0;j<Z.length;j++)if(Z[j].s-.12<=t)i=j;else break;if(i<0||t>=Z[i].bis+.0)return null;return Object.assign({i},Z[i])}
 offen(auf=.32){if(!this.mitText)return 0;const t=this.t;let a=null,b=null;for(const z of this.O.zeilen){if(b!=null&&z.s-b<1.3)b=Math.max(b,z.bis);else{if(b!=null&&t<=b+auf)break;a=z.s-.12;b=z.bis}}return a==null?0:this.sanft((t-a+auf)/auf)*this.sanft((b+auf-t)/auf)}
 // größter Satz, der in w × h passt: {px, R: [[{x, i, X, b}]], h}
 satz(ws,w,h,max,g=800,b='extra-condensed',zab=.92){const c=this.c;for(let px=max;px>8*this.u;px*=.94){this.schrift(px,g,b);const sp=px*.2,R=[[]];let X=0,ok=1;ws.forEach((x,i)=>{const bw=c.measureText(x).width;if(bw>w)ok=0;if(X&&X+bw>w){R.push([]);X=0}R[R.length-1].push({x,i,X,b:bw});X+=bw+sp});if(ok&&R.length*px*zab<=h)return{px,R,h:R.length*px*zab,la:px*zab}}return null}
 // Zeile Wort für Wort: kommende Wörter blass, das gesungene springt an und zittert nach
 wortweise(z,x,y,w,h,o){const S=this.satz(z.w.map(q=>o.gross?q.x.toUpperCase():q.x),w,h,o.max,o.g,o.b,o.zab),{c,t}=this;if(!S)return null;let Y=y+(o.unten?h-S.h:o.mitte?(h-S.h)/2:0)+S.la*.84;S.R.forEach(R=>{const e=R[R.length-1],vx=o.zentr?(w-e.X-e.b)/2:0;R.forEach(q=>{const W=z.w[q.i],a=t-W.t,bis=z.w[q.i+1]?z.w[q.i+1].t:z.e,jetzt=a>=0&&t<bis,k=S.px/(100*this.u);this.schrift(S.px,o.g,o.b);
   c.globalAlpha=a<0?(o.blass==null?.26:o.blass):1;this.s(q.x,x+vx+q.X+this.vib(a,17,.1)*k*1.4,Y-S.px*.06*this.stoss(a,.07)+this.vib(a,13,.15)*k*2.4,jetzt&&o.jetzt?o.jetzt:o.f)});Y+=S.la});c.globalAlpha=1;return S}
 // kleine Kopfzeile: Name, Titel, Tempo und Takt
 kopf(f,y=this.ro){const{D,O,u}=this,px=(this.hoch?30:25)*u,x0=this.rx,x1=this.W-this.rx,q=this.takt(),re=(D.bpm?Math.round(D.bpm)+' BPM':'')+'   '+Math.max(1,q.n)+'.'+(1+stKl(Math.floor((this.t-q.t)/(D.takt||2)*D.zaehler+.001),0,D.zaehler-1));this.schrift(px,600,'normal');const c=this.c;this.s(re,x1,y+px*.8,f,'right');const platz=x1-x0-c.measureText('000 BPM   000.0').width-30*u;
  let a=O.name||'',b=O.titel||'';this.schrift(px,800,'normal');const wa=a?c.measureText(a).width+px*.55:0;this.schrift(px,500,'normal');while(b.length>2&&wa+c.measureText(b).width>platz)b=b.slice(0,-1);this.s(b,x0+wa,y+px*.8,f);this.schrift(px,800,'normal');this.s(a,x0,y+px*.8,f);return y+px*1.5}
}
const ST_STIL={};
function stMale(c,W,H,t,D,O){const m=new StMal(c,W,H,t,D,O);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.textBaseline='alphabetic';c.lineJoin='round';c.lineCap='butt';m.r(0,0,W,H,m.P.bg);c.save();(ST_STIL[O.ansicht]||ST_STIL.partitur)(m);c.restore()}
