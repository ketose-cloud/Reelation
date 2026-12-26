/* ---------- v2.78: Tech-Video – Saiten, Ringe ----------
   Ein Motiv je Stil, und der Songtext gehört zum Motiv: Zwischen den Saiten macht er sich Platz, in den Ringen steht er in der Mitte.
   Alles steht im Feld m.Z (sichere Zone, goldener Schnitt), Name und Titel oben daran. */

/* ---- Saiten: ein Feld aus Saiten, eine je Halbton, tiefe dicker. Töne laufen von rechts zum Anschlag und bringen ihre Saite zum Schwingen.
   Jede Zeile drückt die Saiten an einer anderen Stelle auseinander und steht dazwischen. ---- */
ST_STIL.blatt=m=>{const{c,D,t,u,P,W,H}=m,g=P.g,[x,y,w,h]=m.marke('links'),dr=!D.saiten.length,L=dr?['hat','snare','kick'].flatMap((k,i)=>(D.hits[k]||[]).map(n=>({...n,k:[22,13,4][i]}))):D.toene,lo=dr?0:D.lo,n=dr?28:D.hi-D.lo+1,dz=h/n,xa=x+w/ST_PHI,sek=(D.takt||2)*(m.quer?1:.75),z=m.zeile();
 // Platz für die Zeile: wo sie steht, wechselt mit jeder Zeile. Folgt eine Zeile gleich auf die andere, wandert die Lücke weich dorthin, statt zuzuschnappen und wieder aufzugehen
 const eng=!!m.O.motiv&&!m.hoch,platz=(Z,i)=>{const S=m.satzSerif(Z.w.map(q=>q.x),w*(eng&&m.quer?.58:.72),h*(eng?.25:.34),(eng&&!m.quer?116:m.quer?150:138)*u);if(!S)return null;const hh=S.h/2+(m.quer?18:38)*u,yc=y+h*(m.O.motiv?[.36,.7,.33,.68,.38]:[.382,.66,.5,.3,.618])[i%5];return Object.assign(S,{hh,yc:hh*(eng?4.2:5.2)>h?y+h/2:stKl(yc,y+hh*(eng?2.1:2.6),y+h-hh*(eng?2.1:2.6)),b:Math.max(...S.R.map(r=>{const q=r[r.length-1];return q.X+q.b}))})};
 let T=null,auf=0;if(z&&(T=platz(z,z.i))){const A=m.O.zeilen,v=A[z.i-1],n=A[z.i+1],an=z.s-.12,V=v&&Math.min(v.bis,an)>an-.02?platz(v,z.i-1):null;if(V){const p=m.sanft((t-an)/.34);for(const k of['hh','yc','b'])T[k]=stMix(V[k],T[k],p)}auf=(V?1:m.sanft((t-an)/.3))*(n&&z.bis>n.s-.14?1:m.sanft((z.bis-t)/.25))}
 // v2.82: Die Saiten laufen durch das ganze Bild, nur Töne, Name und Text bleiben im sicheren Feld. Vorher hörten sie mitten im Bild auf
 const mx=x+w/2,qb=T?Math.pow(stKl(T.b/W,0,.8),3.4):0,bieg=X=>(1-Math.pow(Math.min(1,Math.abs(X-mx)/(W/2)),3.4))/(1-qb*.75),ruhe=(Y,X)=>{if(!T||auf<=0)return Y;const d=Y-T.yc,R=d<0?T.yc-y:y+h-T.yc,k=1-Math.abs(d)/R;return k<=0?Y:Y+(d<0?-1:1)*Math.min(T.hh*auf*bieg(X),R*.47)*k*k};
 // v2.81: Eine Saite schwingt gut zweimal je Sekunde sichtbar hin und her. Schneller springt sie von Bild zu Bild, das sah aus wie ein Ruckler. lage(i, X) = wo die Saite gerade ist
 const aus=[],lage=(i,X)=>{const s=aus[i],Y=y+h-(i+.5)*dz;return ruhe(Y,X)+(s?s.A*s.o*Math.sin(Math.PI*s.f*X/W):0)};
 {const G=c.createLinearGradient(0,y,0,H),l=T?T.hh*auf:0,q=p=>(p-y)/(H-y);G.addColorStop(0,stRgba(P.ink,0));G.addColorStop(.12,stRgba(P.ink,.3));G.addColorStop(.7,stRgba(P.ink,.3));G.addColorStop(1,stRgba(P.ink,0));c.fillStyle=G;if(T&&auf>.02){c.fillRect(xa-.75*u,y,1.5*u,T.yc-l-y);c.fillRect(xa-.75*u,T.yc+l,1.5*u,H-T.yc-l)}else c.fillRect(xa-.75*u,y,1.5*u,H-y)}
 // Saiten ohne Töne darüber und darunter, bis zum Bildrand immer blasser; hinter dem Namen bleibt es frei
 const nah=dz*1.5,frei=m.Z.y-14*u;for(let i=-60;i<n+60;i++){if(i>=0&&i<n)continue;const Y=y+h-(i+.5)*dz;if(Y<0||Y>H||(Y<y&&Y>frei))continue;const p=Y<y?Y/Math.max(1,frei):(H-Y)/(H-y-h);m.r(0,Y,W,(i<0?2.6:1)*u,g(.3*m.sanft(p*.9)+.02))}
 for(let i=0;i<n;i++){const k=lo+i,Y=y+h-(i+.5)*dz,tief=1-i/n,dick=1+2.2*tief*tief;let e=0,a=0;for(const q of L){if(q.k!==k)continue;const b=t-q.t;if(b<0)break;if(b>q.l+2.4)continue;const v=m.huelle(q,.55)*q.v*(1-Math.exp(-b/.05));if(v>e){e=v;a=b}}
  const f=1+(i*5+2)%4,A=stKl(dz*1.3,18*u,48*u)*e*(.3+.7*m.vs),N=80,weg=o=>{for(let j=0;j<=N;j++){const p=j/N,X=p*W,yy=ruhe(Y,X)+A*o*Math.sin(Math.PI*f*p);j?c.lineTo(X,yy):c.moveTo(X,yy)}},zug=(o,al,b,fa)=>{c.globalAlpha=al;c.strokeStyle=fa;c.lineWidth=Math.max(.7,b*u);c.beginPath();weg(o);c.stroke()};
  if(e<.03)zug(1,1,dick,g(.3+.25*tief));
  else{const fa=stMisch(g(.5),P.akz,stKl(e*4));for(let j=0;j<9;j++)zug(Math.cos(Math.PI*j/8),.16+.34*stKl(e*1.4),1.1,fa);const o=Math.sin(2*Math.PI*2.3*a)*(m.vs?1:0);aus[i]={A,o,f};zug(o,1,dick+1.6,fa)}c.globalAlpha=1}
 // ankommende Töne gleiten auf ihrer Saite bis zum Anschlag
 // v2.82: Ein Ton ist vorn dick und läuft nach hinten in seine Saite aus, statt als Balken abzubrechen
 const DI=stKl(dz*.42,7*u,13*u),px1=(x+w-xa)/sek;for(const q of L){const X=xa+(q.t-t)*px1,lang=Math.max(26*u,q.l*px1),X1=Math.min(W+20*u,X+lang),X0=Math.max(xa,X),i=q.k-lo;if(X>W+20*u||X1<=X0||i<0||i>=n)continue;const st=Math.max(3,Math.ceil((X1-X0)/(16*u))),ob=[],un=[];
  for(let j=0;j<=st;j++){const Q=X0+(X1-X0)*j/st,p=(Q-X)/lang,b=DI/2*Math.pow(stKl(1-p),.75)+.4*u,Y=lage(i,Q);ob.push([Q,Y-b]);un.push([Q,Y+b])}
  c.fillStyle=q.t<=t?P.akz:P.ink;c.beginPath();ob.forEach((p,j)=>j?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]));un.reverse().forEach(p=>c.lineTo(p[0],p[1]));c.closePath();c.fill();c.beginPath();c.arc(X0,lage(i,X0),un[un.length-1][1]-lage(i,X0),0,7);c.fill()}
 // Figur links, wo die Töne schon vorbei sind, immer auf der Seite, auf der gerade kein Text steht
 if(m.O.motiv){const[i,p]=m.stand(.7),wo=i=>i<0?.81:[.81,.2,.8,.2,.82][i%5];m.motiv(x+w*(m.quer?.09:.3),y+h*(m.quer?stMix(.5,wo(p<.5?i-1:i),.8):wo(p<.5?i-1:i)),Math.min(w*(m.quer?.105:.2),h*(m.quer?.22:.165))*Math.sqrt(Math.abs(2*p-1)))}
 if(T){const weg=m.sanft((z.bis-t)/.12);let Y=T.yc-T.h/2+T.la*.76;T.R.forEach(R=>{const q=R[R.length-1],X=mx-(q.X+q.b)/2;R.forEach(q=>{const a=t-z.w[q.i].t;m.serif(T.px);if(a<.09){c.globalAlpha=.13*m.sanft((t-z.s+.12)/.3)*weg;m.s(q.x,X+q.X,Y,P.ink)}if(a<-.03)return;c.globalAlpha=m.sanft((a+.03)/.12)*weg;m.s(q.x,X+q.X,Y,stMisch(P.akz,P.ink,m.sanft((a-.1)/.45)))});Y+=T.la});c.globalAlpha=1}
 m.korn(.035)};

/* ---- Ringe: zehnmal je Sekunde entsteht in der Mitte ein Ring und läuft nach außen, wie Jahresringe eines Baums. Stille = Kreis. Jeder Ton biegt ihn:
   je reiner das Intervall zum Grundton, desto weniger Bögen (Quinte drei, Quarte vier, große Terz fünf …), der Bass drückt ihn oval. ---- */
const ST_IV=[2,11,9,6,5,4,10,3,8,6,7,9],ST_RT=10;
function stGrundton(D){if(D.grund==null){const z=new Float32Array(12);D.toene.forEach(n=>z[n.k%12]+=n.l*(n.r==='bass'?2:1));let b=0;for(let i=1;i<12;i++)if(z[i]>z[b])b=i;D.grund=b}return D.grund}
// Form eines Rings, der zur Zeit s/ST_RT entstanden ist: [[Bögen, Stärke, Drehung], …] und wie laut es dabei war
function stRing(D,s){const M=D.rin||(D.rin=new Map());let r=M.get(s);if(r)return r;const T=s/ST_RT,g=stGrundton(D),Z=new Map();let la=0;for(const n of D.toene){const a=T-n.t;if(a<0)break;if(a>n.l+1.2)continue;const e=(1-Math.exp(-a/.07))*(a<n.l?.55+.45*Math.exp(-a/.3):(.55+.45*Math.exp(-n.l/.3))*Math.exp(-(a-n.l)/.22))*n.v;if(e<.01)continue;const b=n.r==='bass',f=b?2:ST_IV[((n.k-g)%12+12)%12];Z.set(f,Math.max(Z.get(f)||0,e*(b?.8:1)));la=Math.max(la,e)}
 let ki=0;for(const h of D.hits.kick){const a=T-h.t;if(a<-.5/ST_RT)continue;if(a>=.5/ST_RT)break;ki=Math.max(ki,h.v)}
 const L=[...Z].sort((a,b)=>b[1]-a[1]).slice(0,3),su=L.reduce((a,q)=>a+q[1],0);r={f:L.map(([n,e])=>[n,.2*e/Math.max(1,su)*Math.pow(3/Math.max(3,n),.55),(T+D.start)*.5+n]),la,ki};if(M.size>900)M.delete(M.keys().next().value);M.set(s,r);return r}
ST_STIL.koerper=m=>{const{c,D,t,u,P,O,Z}=m,rx=Math.min(Z.w,Z.h)/2,ry=m.hoch?rx*1.3:rx,mx=Z.x+Z.w/2,my=Z.y+(m.hoch?Z.h*.47:Z.h/2),dau=13,G=m.gruppe(9),auf=m.offen(.35),rand=2.15,MO=!!O.motiv,R0=MO?.55:.07+auf*.36,s1=Math.floor(t*ST_RT),n=Math.floor(dau*ST_RT),N=u<.6?160:260,Li=-2.2;
 for(let i=n;i>=0;i--){const s=s1-i,a=t-s/ST_RT,p=a/dau;if(p>=1)continue;const r=stRing(D,s),R=R0+(rand-R0)*Math.pow(p,.9),nah=(.25+.75*m.sanft((R-R0)/.22))*(1-.72*m.sanft((R-.5)/.9)),vi=m.vs*.05*Math.exp(-a/.5)*Math.sin(2*Math.PI*2.5*a)*r.la,jung=Math.exp(-((a/.8)**2))*stKl(r.la*2),dick=(r.ki?7.2:4)*u*(1-.55*m.sanft((R-.6)/1.1)),A=[],B=[];
  // wie graviert: Der Strich wird dick, wo die Flanke vom Licht weg zeigt, und dünn, wo sie im Licht liegt
  for(let k=0;k<N;k++){const w=k/N*2*Math.PI;let v=1+vi*nah,dv=0;for(const[f,e,ph]of r.f){v+=.62*nah*e*Math.cos(f*w+ph);dv-=.62*nah*e*f*Math.sin(f*w+ph)}const li=.5-.5*Math.cos(w-Li-Math.atan(dv*1.6)),d=dick*(.24+.95*li*li),ax=Math.cos(w),ay=Math.sin(w),X=ax*R*v*rx,Y=ay*R*v*ry;A.push([mx+X+ax*d/2,my+Y+ay*d/2]);B.push([mx+X-ax*d/2,my+Y-ay*d/2])}
  c.globalAlpha=m.sanft(a*ST_RT*1.2)*Math.pow(1-m.sanft((R-.62)/(m.hoch?1.45:1.2)),1.5)*(r.ki?1:.6+.4*stKl(r.la));c.fillStyle=stMisch(P.ink,P.akz,jung);c.beginPath();for(const L of[A,B]){L.forEach((q,k)=>k?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath()}c.fill('evenodd')}
 c.globalAlpha=1;
 // Name und Titel liegen als Bogen oben auf dem äußersten Ring, wie auf dem Etikett einer Platte
 const px=36*u,ein=[[O.name||'',0],[O.titel||'',1]].filter(q=>q[0]);if(ein.length){const RX=rx-px*.8,RY=ry-px*.8,M=720,W=[0];for(let i=1;i<=M;i++){const a=2*Math.PI*(i-1)/M,b=2*Math.PI*i/M;W.push(W[i-1]+Math.hypot(RX*(Math.cos(b)-Math.cos(a)),RY*(Math.sin(b)-Math.sin(a))))}const U=W[M],F=q=>q?m.serif(px*1.16):m.schrift(px,600),sp=3*u,br=ein.map(([x,q])=>{F(q);return[...x].map(b=>c.measureText(b).width+sp)}),lang=br.reduce((a,b)=>a+b.reduce((p,q)=>p+q,0),0),lu=px*.5;
  // ein Stück Ring bleibt frei, darin steht der Name
  let s=U-(lang+lu*(ein.length-1))/2;const wo=l=>{l=(l%U+U)%U;let j=0,h=M;while(h-j>1){const o=j+h>>1;W[o]<=l?j=o:h=o}return 2*Math.PI*(j+(l-W[j])/(W[j+1]-W[j]))/M-Math.PI/2};let a0=wo(s-px*.2),a1=wo(U-s+px*.2);if(a1<a0)a1+=2*Math.PI;c.strokeStyle=P.bg;c.lineWidth=px*1.75;c.lineCap='round';c.beginPath();for(let i=0;i<=40;i++){const w=a0+(a1-a0)*i/40;c.lineTo(mx+RX*Math.cos(w),my+RY*Math.sin(w))}c.stroke();c.lineCap='butt';
  c.textAlign='center';ein.forEach(([x,q],e)=>{F(q);c.fillStyle=q?P.g(.72):P.ink;[...x].forEach((b,i)=>{const w=wo(s+br[e][i]/2),X=RX*Math.cos(w),Y=RY*Math.sin(w);c.save();c.translate(mx+X,my+Y);c.rotate(Math.atan2(RY*Math.cos(w),-RX*Math.sin(w)));c.fillText(b,0,px*.35);c.restore();s+=br[e][i]});s+=lu})}
 // das gesungene Wort in der Mitte
 if(MO)m.motiv(mx,my-ry*R0*.27*auf,Math.min(rx,ry)*R0*(m.hoch?.72:.56));
 if(G){const ww=2*rx*R0*(MO?.74:.8),S=m.satz(G.ws.map(q=>q.x),ww,2*ry*R0*(MO?.27:.62),(MO?110:150)*u,600,.98);if(S){const aus=m.sanft((G.bis-t)/.05);let Y=my+(MO?ry*R0*.58:0)-S.h/2+S.la*.82;S.R.forEach(R=>{const e=R[R.length-1],X=mx-(e.X+e.b)/2;R.forEach(q=>{const a=t-G.ws[q.i].t;if(a<-.02)return;m.schrift(S.px,600);c.globalAlpha=m.sanft((a+.02)/.08)*aus;m.s(q.x,X+q.X,Y+(1-m.sanft((a+.02)/.18))*S.px*.1,P.ink)});Y+=S.la});c.globalAlpha=1}}
 m.korn(.035)};
