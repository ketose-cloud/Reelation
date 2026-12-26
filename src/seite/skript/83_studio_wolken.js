/* ---------- v2.80: Tech-Video – Wolken ----------
   Rechts warten die Töne als Punkte. Trifft einer auf die Linie, blüht er als Farbwolke mit feinem Kreis auf und zieht nach links davon. Die Farben mischen sich wie
   Tinte auf Papier (dunkler Grund: wie Licht). Dein Text steht Wort für Wort untereinander rechts an der Linie, dort, wo das Bild leer ist. */
// Farbton um d Grad drehen: jeder Ton hat seine eigene Farbe in der Nähe der Farbe seiner Spur (Nachbarn im Quintenzirkel liegen nebeneinander)
const stTonM=new Map();
function stTonF(f,d){const k=f+d;let q=stTonM.get(k);if(q)return q;const[r,g,b]=stRgb(f).map(v=>v/255),a=Math.max(r,g,b),i=Math.min(r,g,b),C=a-i,l=(a+i)/2,s=C?C/(1-Math.abs(2*l-1)):0;let h=C?a===r?((g-b)/C+6)%6:a===g?(b-r)/C+2:(r-g)/C+4:0;h=(h*60+d+360)%360;
 const n=j=>{const e=(j+h/30)%12;return Math.round(255*(l-s*Math.min(l,1-l)*Math.max(-1,Math.min(e-3,9-e,1)))).toString(16).padStart(2,'0')};stTonM.set(k,q='#'+n(0)+n(8)+n(4));return q}
ST_STIL.wolken=m=>{const{c,D,t,u,P,W:BW,H:BH}=m,[x,y,w,h]=m.marke('links'),xs=x+w/ST_PHI,v=(xs-x)/((D.takt||2)*(m.quer?2.4:1.7)),links=xs+w*.12,dau=links/v,L=D.toene.length?D.toene:['hat','snare','kick'].flatMap((k,i)=>(D.hits[k]||[]).map(n=>({...n,k:[70,58,42][i],r:['melodie','akkorde','bass'][i]}))),lo=D.toene.length?D.lo:36,hi=D.toene.length?D.hi:76,min=Math.min(w,h),oben=y+h*.15,hoch=h*.62,Y=k=>oben+hoch*(1-(k-lo)/(hi-lo)),F=n=>stTonF(P[n.r]||P.akz,((n.k*7)%12-5.5)*6.5),misch=P.dunkel?'screen':'multiply',ki=m.schlag('kick',.12),z=m.zeile(),
 gr=n=>min*(n.r==='bass'?.3:n.r==='akkorde'?.17:.13)*(.75+.25*n.v)*(.8+.2*stKl(n.l/.8)),auf=a=>1-Math.exp(-a/.09),
 // Farbsaum wie bei einer Linse: dieselbe Linie dreimal, leicht versetzt
 saum=(fn,al,b=2.1)=>{c.globalCompositeOperation=misch;(P.dunkel?['#ff3030','#30ff60','#4060ff']:['#ffe500','#ff2fd0','#19d3ff']).forEach((f,i)=>{c.save();c.translate((i-1)*b*u,0);c.globalAlpha=al*.8;c.strokeStyle=c.fillStyle=f;fn();c.restore()});c.globalCompositeOperation='source-over';c.globalAlpha=al;c.strokeStyle=c.fillStyle=P.ink;fn();c.globalAlpha=1};
 const da=[];for(const n of L){const a=t-n.t;if(a<0)break;const X=xs-a*v;if(a<dau)da.push({n,a,X,Y:Y(n.k),R:gr(n),al:m.sanft((X+w*.12)/(links*.42))})}
 // Farbe: weiche Wolken, laut und satt beim Anschlag, danach größer und blasser
 const voll=stKl(Math.pow(9/Math.max(1,da.reduce((a,q)=>a+q.al*(.4+q.n.v),0)),.45),.45,1);c.globalCompositeOperation=misch;for(const q of da.slice(-70)){const R=q.R*(1.1+.75*(1-Math.exp(-q.a/1.1)))*auf(q.a)*(1+.05*m.vs*Math.sin(2*Math.PI*2.5*q.a)*Math.exp(-q.a/.5)),al=q.al*voll*(.42+.5*Math.exp(-q.a/.7))*(.55+.45*q.n.v);if(R<1||al<.01)continue;const RX=Math.min(R*1.5,q.Y-y+45*u),f=F(q.n),G=c.createRadialGradient(q.X,q.Y,0,q.X,q.Y,RX);for(const[p,s]of[[0,1],[.25,.86],[.45,.56],[.65,.25],[.83,.07],[1,0]])G.addColorStop(p,stRgba(f,al*s));c.fillStyle=G;c.fillRect(q.X-RX,q.Y-RX,2*RX,2*RX)}
 c.globalCompositeOperation='source-over';
 // Zeichnung: Kreis und Mittelpunkt je Ton, ein Strich, solange er klingt, und die Verbindung zum nächsten Ton derselben Spur
 const vor={};for(const q of da){const R=q.R*auf(q.a*.8),jung=Math.exp(-q.a/.5),al=q.al*(.3+.7*jung),bass=q.n.r==='bass',X1=Math.min(xs,q.X+q.n.l*v);
  {c.globalAlpha=al;c.strokeStyle=stMisch(F(q.n),P.ink,bass?.9:.35);c.lineWidth=(bass?4.2:1.6)*u*(.7+.6*jung);c.beginPath();c.arc(q.X,q.Y,R,0,7);c.stroke()}
  c.globalAlpha=q.al*(.4+.6*jung);c.strokeStyle=c.fillStyle=P.ink;c.lineWidth=(bass?3.2:1.8)*u;c.beginPath();for(let j=0,N=24;j<=N;j++){const X=q.X+(X1-q.X)*j/N,yy=q.Y+(m.klingt(q.n)?m.V*11*Math.sin(Math.PI*j/N)*Math.sin(2*Math.PI*2.8*q.a)*Math.exp(-q.a/.7):0);j?c.lineTo(X,yy):c.moveTo(X,yy)}c.stroke();c.beginPath();c.arc(q.X,q.Y,(bass?7:4.6)*u,0,7);c.fill();
  const p=vor[q.n.sp];if(p&&q.n.t-p.n.t>.02&&q.n.t-p.n.t<1.2){c.globalAlpha=q.al*p.al*.38;c.lineWidth=1.1*u;c.beginPath();c.moveTo(p.X,p.Y);c.lineTo(q.X,q.Y);c.stroke()}vor[q.n.sp]=q}
 c.globalAlpha=1;
 // Linie: läuft oben und unten spitz aus, auf der Kick wird sie dick
 const d=(2.2+7*ki)*u;saum(()=>{c.beginPath();c.moveTo(xs,y);c.quadraticCurveTo(xs+d,y+h*.55,xs,BH);c.quadraticCurveTo(xs-d,y+h*.55,xs,y);c.fill()},1,1.6+2.5*ki);
 if(m.O.motiv)m.motiv(x+(xs-x)*.4,y+h*.86,Math.min(w*.2,h*.17));
 // Text rechts der Linie, jede Zeile an einer anderen Höhe
 let T=null;if(z){const X=xs+30*u,W=x+w-X;T=m.satz(z.w.map(q=>q.x),W,h*.62,(m.quer?104:86)*u,600,1.0);if(T){T.X=X;T.y=y+(h-T.h)*[.2,.62,.4,.8,.1][z.i%5]}}
 // wartende Töne
 for(const n of L){const a=n.t-t;if(a<=0)continue;const X=xs+a*v*(m.quer?.7:.62);if(X>BW+10*u)break;const yy=Y(n.k);if(T&&yy>T.y-14*u&&yy<T.y+T.h+14*u)continue;const R=(n.r==='bass'?7:4.6)*u;saum(()=>{c.beginPath();c.arc(X,yy,R,0,7);c.fill()},1,2.4)}
 if(T){const aus=m.sanft((z.bis-t)/.12);let yy=T.y+T.la*.8;T.R.forEach(R=>{R.forEach(q=>{const a=t-z.w[q.i].t;if(a<-.02)return;const e=m.feder(a+.03,.06,1.8),X=T.X+q.X-(1-e)*26*u,al=m.sanft((a+.02)/.06)*aus;m.schrift(T.px,600);c.textAlign='left';const f=Math.exp(-Math.max(0,a)/.16)*6;f>.4?saum(()=>c.fillText(q.x,X,yy),al,f):(c.globalAlpha=al,m.s(q.x,X,yy,P.ink))});yy+=T.la});c.globalAlpha=1}
 m.korn(.05)};
