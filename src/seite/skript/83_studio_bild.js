/* ---------- v2.69: Tech-Video – Daten, Farben, Werkzeug ----------
   Reine Rechnung: stMale(ctx, W, H, t, D, O) malt das Bild zur Zeit t (Sekunden ab Ausschnitt-Anfang). Vorschau und fertiges Video rufen dieselbe
   Funktion auf, deshalb sehen beide gleich aus. Kein Zufall und kein Gedächtnis zwischen den Bildern: gleicher Zeitpunkt = gleiches Bild.
   D = Daten (stDaten), O = {ansicht, farbe, dreh, text, vib, name, titel, zeilen, clip}. Die Stile stehen in 83_studio_mehr.js und 83_studio_wellen.js.
   v2.72: von Grund auf neu – Haarlinien und echte Messwerte statt großer Farbflächen, eine Akzentfarbe, feine Schrift, Körnung. */
// Paletten: Grund, Tinte, Akzent und zwei Nebenfarben. Gezeichnet wird fast alles in Tinte, der Akzent gehört dem, was gerade klingt.
// „Farben tauschen“ dreht Grund und Tinte um (Negativ) und nimmt danach die nächste Akzentfarbe.
const ST_FARBEN={
 papier:{n:'Papier',f:['#ebe9e3','#171614','#e5401a','#a67c1e','#4f7f8f']},
 weiss:{n:'Weiß',f:['#ffffff','#0b0b0b','#0b0b0b','#e0311c','#1f4fe0']},
 nebel:{n:'Nebel',f:['#dde4e4','#10181b','#0b8fb0','#d8503a','#5a55b8']},
 rosa:{n:'Rosa',f:['#f1dcdd','#2b1118','#d11a56','#7a4fc4','#c95f22']},
 nacht:{n:'Nacht',f:['#0c0c0b','#ece7da','#ff5a2b','#4fa3bb','#9a89e6']},
 tinte:{n:'Tinte',f:['#0a1230','#e4eaf6','#7fb2ff','#f3b07c','#a48ff0']},
 glut:{n:'Glut',f:['#170504','#ffdcb4','#ee3f1c','#e79a3c','#7fa9b5']},
 wald:{n:'Wald',f:['#0f1f1a','#e2eadf','#a4d68c','#e0b765','#62b0aa']}};
const ST_ANS={blatt:{n:'Saiten',std:'papier'},wellen:{n:'Wellen',std:'glut'},schrift:{n:'Schrift',std:'papier'},koerper:{n:'Ringe',std:'weiss'},sand:{n:'Sand',std:'nacht'},code:{n:'Code',std:'nacht'}};
const stHell=h=>{const v=[1,3,5].map(i=>{const x=parseInt(h.slice(i,i+2),16)/255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},stKon=(a,b)=>{const x=stHell(a),y=stHell(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const stMisch=(a,b,p)=>'#'+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-p)+parseInt(b.slice(i,i+2),16)*p).toString(16).padStart(2,'0')).join(''),stRgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),stRgba=(h,a)=>'rgba('+stRgb(h).join()+','+a+')';
function stPalette(k,d){d=((d||0)%6+6)%6;const P=(ST_FARBEN[k]||ST_FARBEN.papier).f,um=d&1,z=d>>1,bg=um?P[1]:P[0],ink=um?P[0]:P[1],les=f=>{let g=f;for(let i=0;i<8&&stKon(g,bg)<2.6;i++)g=stMisch(g,ink,.16);return g},N=[2,3,4].map(i=>les(P[2+(i-2+z)%3])),F=[bg,ink,...N],g=p=>stMisch(bg,ink,p);
 return{F,bg,ink,akz:N[0],b:N[1],c:N[2],dunkel:stHell(bg)<.2,g,drums:ink,bass:N[1],akkorde:N[0],melodie:N[2],fx:N[2],stimme:N[2]}}
const ST_PHI=1.618034,stKl=(x,a=0,b=1)=>x<a?a:x>b?b:x,stMix=(a,b,p)=>a+(b-a)*p,stRnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};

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
  this.rx=W*(this.hoch?.085:this.quer?.05:.065);this.ro=H*(this.hoch?.06:.055);this.ru=H*(this.hoch?.075:.055);this.mitText=!!(O.text&&O.zeilen&&O.zeilen.length);
  // v2.77: Feld, in dem alles steht. Hochkant ist es ein goldenes Rechteck (1 : 1,618) zwischen den Knöpfen und Texten von Instagram und TikTok, in den anderen Formaten ein ruhiger Rand
  const w=W*(this.hoch?.75:this.quer?.84:.8),h=this.hoch?Math.min(w*ST_PHI,H*.69):H*(this.quer?.78:.8);this.Z={x:(W-w)/2,y:this.hoch?H*.12:(H-h)/2,w,h}}
 // Aufteilung im goldenen Schnitt: das Motiv bekommt den großen Teil, der Songtext den kleinen. quadrat = Motiv ist so breit wie hoch
 teile(quadrat){const{Z,u,quer,mitText:T}=this,lb=58*u;let a,b;if(quer){const w=T?Z.w/ST_PHI:Z.w,q=Math.min(w,Z.h);a=quadrat?[T?Z.x+Z.w-q:Z.x+(Z.w-q)/2,Z.y+(Z.h-q)/2,q,q]:[Z.x+Z.w-w,Z.y,w,T?Z.h:Z.h-lb];b=[Z.x,Z.y,(quadrat?Z.w-q:Z.w-w)-56*u,Z.h-lb]}
  else{const h=T?Z.h/ST_PHI:Z.h-lb,q=Math.min(Z.w,h);a=quadrat?[Z.x+(T?0:(Z.w-q)/2),T?Z.y:Z.y+(h-q)/2,q,q]:[Z.x,Z.y,Z.w,h];b=[Z.x,Z.y+h+44*u,Z.w,Z.h-h-44*u-lb]}return{m:a,t:b}}
 // Songtext in seinem Teil und darunter, klein wie ein Schild im Museum, Name und Titel
 schild(b){const{O,u,P,c,Z}=this,px=23*u,Y=Z.y+Z.h;if(this.mitText&&b)this.text(b[0],b[1],b[2],b[3],{max:this.quer?78:68,unten:this.quer,g:500});let t=O.titel||'';this.schrift(px,500);const n=O.name||'',w=n?c.measureText(n).width+px*.6:0;this.s(n,Z.x,Y,P.ink);this.schrift(px,400);while(t.length>2&&w+c.measureText(t).width>Z.w)t=t.slice(0,-1);this.s(t,Z.x+w,Y,P.g(.55))}
 // Deckkraft, die zum Rand eines Rechtecks weich auf 0 läuft
 saum(x,y,R,b){const d=Math.min(x-R[0],R[0]+R[2]-x,y-R[1],R[1]+R[3]-y)/b;return d<=0?0:d>=1?1:d*d*(3-2*d)}
 // Nachschwingen: gedämpfte Schwingung seit dem Anschlag (a = Sekunden danach), in Pixeln
 vib(a,f=13,d=.24){return a<0||a>d*6?0:Math.sin(2*Math.PI*f*a)*Math.exp(-a/d)*this.V}
 stoss(a,d=.13){return a<0||a>d*8?0:Math.exp(-a/d)}
 // weicher Verlauf 0…1 und Drehung mit Überschwingen
 sanft(x){x=stKl(x);return x*x*(3-2*x)}
 feder(a,d=.09,f=2.6){return a<=0?0:1-Math.exp(-a/d)*Math.cos(2*Math.PI*f*a*(this.vs?1:0))}
 schrift(px,g=500){this.c.font=g+' '+px+"px 'rgt-text','Helvetica Neue',Arial,sans-serif"}
 mono(px,g=400){this.c.font=g+' '+px+"px 'rgt-mono',Menlo,monospace"}
 // Beschriftung (px in 1080er-Einheiten) und Haarlinie
 b(x,X,Y,f,al,px=19,g=400){this.mono(px*this.u,g);this.s(x,X,Y,f,al)}
 linie(x0,y0,x1,y1,f,w=1.2){const c=this.c;c.strokeStyle=f;c.lineWidth=Math.max(.7,w*this.u);c.beginPath();c.moveTo(x0,y0);c.lineTo(x1,y1);c.stroke()}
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
 // größter Satz, der in w × h passt: {px, R: [[{x, i, X, b}]], h, la}
 satz(ws,w,h,max,g=500,zab=1.02){const c=this.c;for(let px=max;px>8*this.u;px*=.95){this.schrift(px,g);const sp=c.measureText('n n').width-c.measureText('nn').width,R=[[]];let X=0,ok=1;ws.forEach((x,i)=>{const bw=c.measureText(x).width;if(bw>w)ok=0;if(X&&X+bw>w){R.push([]);X=0}R[R.length-1].push({x,i,X,b:bw});X+=bw+sp});if(ok&&R.length*px*zab<=h)return{px,R,h:R.length*px*zab,la:px*zab}}return null}
 // Songtext: jedes Wort erscheint, wenn es gesungen wird, an seinem festen Platz. Es schwingt kurz nach wie eine Saite, mehr nicht.
 text(x,y,w,h,o={}){const z=this.zeile();if(!z)return null;const S=this.satz(z.w.map(q=>q.x),w,h,(o.max||84)*this.u,o.g),{c,t,u}=this;if(!S)return null;let Y=y+(o.unten?h-S.h:0)+S.la*.8;const aus=this.sanft((z.bis-t)/.1);
  S.R.forEach(R=>{R.forEach(q=>{const a=t-z.w[q.i].t;if(a<-.02)return;this.schrift(S.px,o.g||500);c.globalAlpha=this.sanft((a+.02)/.07)*aus;this.s(q.x,x+q.X,Y+this.vib(a,15,.1)*S.px/u*.035,o.f||this.P.ink)});Y+=S.la});c.globalAlpha=1;return S}
 // Kopfzeile: Name, Titel, Tempo und Takt – klein, alle Stile gleich
 kopf(y=this.ro){const{D,O,u,P,c}=this,px=25*u,x0=this.rx,x1=this.W-this.rx,q=this.takt(),re=(D.bpm?Math.round(D.bpm)+' BPM  ':'')+String(Math.max(1,q.n)).padStart(2,'0')+'.'+(1+stKl(Math.floor((this.t-q.t)/(D.takt||2)*D.zaehler+.001),0,D.zaehler-1)),Y=y+px*.8;this.mono(21*u);this.s(re,x1,Y,P.g(.62),'right');const platz=x1-x0-c.measureText(re).width-40*u;
  let a=O.name||'',b=O.titel||'';this.schrift(px,600);const wa=a?c.measureText(a).width+px*.5:0;this.schrift(px,400);while(b.length>2&&wa+c.measureText(b).width>platz)b=b.slice(0,-1);this.s(b,x0+wa,Y,P.g(.62));this.schrift(px,600);this.s(a,x0,Y,P.ink);return y+px*1.6}
 // Filmkorn: hält weiche Verläufe streifenfrei und nimmt dem Bild das Glatte
 korn(st=.06){const c=this.c,n=Math.floor((this.t+this.D.start)*24),k=Math.max(1,this.u),g=stKorn(),s=g.width*k;c.save();c.globalAlpha=st*Math.min(1,.4+.6*this.u);c.imageSmoothingEnabled=k>1;const x0=-stRnd(n)*s,y0=-stRnd(n+.5)*s;for(let y=y0;y<this.H;y+=s)for(let x=x0;x<this.W;x+=s)c.drawImage(g,x,y,s,s);c.restore()}
}
let stKornB=null;function stKorn(){if(stKornB)return stKornB;const n=384,cv=stKornB=document.createElement('canvas');cv.width=cv.height=n;const g=cv.getContext('2d'),I=g.createImageData(n,n),d=I.data;for(let i=0;i<n*n;i++){const v=stRnd(i*.731)+stRnd(i*1.317+9)-1,j=i*4;d[j]=d[j+1]=d[j+2]=v>0?255:0;d[j+3]=Math.abs(v)*255}g.putImageData(I,0,0);return cv}
// Leinwand auf Größe bringen und leeren
function stLein(cv,w,h){if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}else cv.getContext('2d').clearRect(0,0,w,h);return cv}
const ST_TON=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],stTon=k=>ST_TON[(k%12+12)%12]+(Math.floor(k/12)-1);

/* ---- Staub: zehntausende Punkte werden zu Dichte zusammengezählt und erst am Ende in Farbe übersetzt. So entstehen echte Grauwerte aus feinem Korn statt
   einzelner Kreise. Gewicht 1 = ein Punkt in 1080er-Größe; kleinere Leinwände bekommen dieselbe Helligkeit. ---- */
class StStaub{
 constructor(w,h){this.w=w;this.h=h;this.d=new Float32Array(w*h);this.F=null;this.cv=document.createElement('canvas');this.cv.width=w;this.cv.height=h;this.g=this.cv.getContext('2d');this.I=this.g.createImageData(w,h)}
 leer(farbig){this.d.fill(0);if(farbig){if(!this.F)this.F=new Float32Array(this.w*this.h*3);else this.F.fill(0)}this.farbig=farbig;return this}
 p(x,y,k){const X=x|0,Y=y|0,w=this.w;if(x<0||y<0||X>=w-1||Y>=this.h-1)return;const a=x-X,b=y-Y,i=Y*w+X,d=this.d,q=k*b,o=k-q;d[i]+=o*(1-a);d[i+1]+=o*a;d[i+w]+=q*(1-a);d[i+w+1]+=q*a}
 pf(x,y,k,r,g,b){const X=x|0,Y=y|0,w=this.w;if(x<0||y<0||X>=w-1||Y>=this.h-1)return;const a=x-X,e=y-Y,i=Y*w+X,d=this.d,F=this.F,q=k*e,o=k-q;for(let n=0;n<4;n++){const j=i+(n&1)+(n>1?w:0),v=(n>1?q:o)*(n&1?a:1-a),z=j*3;d[j]+=v;F[z]+=v*r;F[z+1]+=v*g;F[z+2]+=v*b}}
 // fertig(Tinte, Stärke): legt den Staub auf c; hell = dichte Stellen laufen Richtung dieser Farbe
 fertig(c,f,st=1,hell){const{d,F,w,h}=this,D=this.I.data,[r,g,b]=stRgb(f),H=hell?stRgb(hell):null,T=stExp;for(let i=0,j=0,n=w*h;i<n;i++,j+=4){const v=d[i]*st;if(v<.002){D[j+3]=0;continue}const a=v>=7.99?1:T[v*128|0];D[j+3]=a*255;if(this.farbig&&F){const q=d[i],z=i*3;let R=F[z]/q,G=F[z+1]/q,B=F[z+2]/q;if(H){const m=v>1?Math.min(.85,(v-1)*.22):0;R+=(H[0]-R)*m;G+=(H[1]-G)*m;B+=(H[2]-B)*m}D[j]=R;D[j+1]=G;D[j+2]=B}else{D[j]=r;D[j+1]=g;D[j+2]=b}}this.g.putImageData(this.I,0,0);c.drawImage(this.cv,0,0)}
}
const stExp=new Float32Array(1024).map((_,i)=>1-Math.exp(-(i+.5)/128)),stStaubM=new Map();
function stStaub(w,h,farbig){const k=w+'x'+h;let S=stStaubM.get(k);if(!S){if(stStaubM.size>3)stStaubM.delete(stStaubM.keys().next().value);stStaubM.set(k,S=new StStaub(w,h))}return S.leer(farbig)}
// Zufallstabelle: für viele Punkte schneller als stRnd
const stZ=new Float32Array(1<<18).map((_,i)=>stRnd(i*.6180339+i%977*.137));
const ST_STIL={};
function stMale(c,W,H,t,D,O){const m=new StMal(c,W,H,t,D,O);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.textBaseline='alphabetic';c.lineJoin='round';c.lineCap='butt';m.r(0,0,W,H,m.P.bg);c.save();(ST_STIL[O.ansicht]||ST_STIL.blatt)(m);c.restore()}
