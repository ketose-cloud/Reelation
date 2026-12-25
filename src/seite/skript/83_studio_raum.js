/* ---------- v2.70: Tech-Video – Stil „Raum“ ----------
   Ein dunkler (oder heller) Raum aus lauter Punkten. Am Horizont schlägt der Song ein: Jede Sechzehntel rollt als Punktkamm über den Boden auf dich zu, hoch dort,
   wo ein Ton lag. In der Mitte schwebt ein Körper aus Staub, der sich beim Klingen ausbeult – oder dein eigener Clip, aus dem die Töne Blöcke herausdrücken.
   Wie überall: alles hängt nur an der Zeit t. Der Clip kommt fertig als Bild herein (O.clip, siehe 84_studio.js). */
const stTextPkt=new Map();
// Punkte je Wort: ein grobes Raster der Buchstaben, einmal gerechnet und gemerkt
function stWortPunkte(x,px,g,b,u){const k=x+'|'+px.toFixed(1)+g+b;let P=stTextPkt.get(k);if(P)return P;const cv=document.createElement('canvas'),q=cv.getContext('2d',{willReadFrequently:true}),f=g+' '+b+' '+px+"px 'rg-archivo','Helvetica Neue',Arial,sans-serif";q.font=f;const w=cv.width=Math.ceil(q.measureText(x).width)+4,h=cv.height=Math.ceil(px*1.3);q.font=f;q.fillText(x,0,px);const d=q.getImageData(0,0,w,h).data,s=Math.max(2,Math.round(px/26));P=[];for(let y=0;y<h;y+=s)for(let X=0;X<w;X+=s)if(d[(y*w+X)*4+3]>128)P.push(X,y-px);if(stTextPkt.size>160)stTextPkt.clear();stTextPkt.set(k,P);return P}
ST_STIL.raum=m=>{const{c,D,t,W,H,u,P}=m,bild=m.O.clip&&m.O.clip.cv?m.O.clip:null,min=Math.min(W,H),hy=H*(m.hoch?.6:m.quer?.6:.6),
  kick=m.letzt(D.hits.kick),ka=kick?t-kick.t:9,ks=m.stoss(ka,.16)*(kick?kick.v:0),sn=m.letzt(D.hits.snare),sa=sn?t-sn.t:9,ss=m.stoss(sa,.14)*(sn?sn.v:0),lo=D.lo,hi=D.hi,xk=k=>(k-lo)/(hi-lo)*2-1,
  // Kamera: schwebt langsam, der Kick stößt sie an
  r0=t+D.start,kx=Math.sin(r0*.23)*.16,cx=W/2-kx*W*.1,f=min*.9,dunkel=stHell(P.bg)<.25,rolle=q=>P[q]||P.melodie,pl={},farbe=(fa,a)=>{const k=fa+Math.round(a*10);return pl[k]||(pl[k]=stMisch(P.bg,fa,Math.round(stKl(a)*10)/10))},
  topf=new Map(),pkt=(x,y,s,fa)=>{if(x<-s||x>W||y<-s||y>H)return;let L=topf.get(fa);if(!L)topf.set(fa,L=[]);L.push(x,y,s)},leer=()=>{topf.forEach((L,fa)=>{c.fillStyle=fa;for(let i=0;i<L.length;i+=3)c.fillRect(L[i],L[i+1],L[i+2],L[i+2])});topf.clear()};
 // Licht am Horizont
 const li=c.createRadialGradient(cx,hy,0,cx,hy,W*.75);li.addColorStop(0,stRgba(stMisch(P.bg,P.drums,.55),.42+.4*ks));li.addColorStop(1,stRgba(P.bg,0));c.save();c.translate(0,hy);c.scale(1,.5);c.translate(0,-hy);c.fillStyle=li;c.fillRect(0,hy-W,W,W*2);c.restore();
 // Boden: Kämme aus Punkten, jeder ist ein Sechzehntel des Songs
 const st=(D.takt||2)/16,t0=D.takte.length?D.takte[0].t:0,n0=Math.floor((t-t0)/st),ph=(t-t0)/st-n0,lauf=m.quer?46:40,vz=.2,hoehe=min*.21,tz=D.toene,px48=bild&&bild.px;
 for(let k=lauf;k>=0;k--){const alt=(k+ph)*st,z=1/(.1+Math.pow((k+ph)/lauf,1.75)*1.9),y0=hy+min*.62/z*1.05,wd=W*.62/z*2.1+W*.32,zeit=t-alt;if(y0>H+hoehe*1.6)continue;
  const T=tz.filter(q=>q.t<zeit+st&&q.t+Math.max(.06,q.l)>zeit),tief=1/z,kk=D.hits.kick.find(q=>q.t>=zeit&&q.t<zeit+st),nah=stKl(k/lauf),n=Math.round(stKl(W/u*(.16+.26*nah),90,620)*(m.quer?1.35:1)),gr=Math.max(1,(1.5+3.4*nah)*u);
  for(let i=0;i<n;i++){const r1=stRnd(i*1.7+(n0-k)*3.1),x=(i+r1)/n*2-1;let h=0,e0=0,fa=P.ink;T.forEach(q=>{const d=(x-xk(q.k)*.8)/(q.r==='bass'?.2:.085),e=q.v*Math.exp(-d*d);h+=e*(q.r==='bass'?.62:.95);if(e>e0){e0=e;fa=rolle(q.r)}});if(kk)h+=.2*kk.v*Math.exp(-x*x*3);h=1.3*Math.tanh(h/1.3);
   const zi=T.length?m.vs*Math.sin(x*26+t*47+n0-k)*.05*h:0,X=cx+x*wd*.5+kx*W*.25*nah,Y=y0-(h+zi)*hoehe*(.28+tief*.62)+(stRnd(i*3.3+(n0-k)*1.7)-.5)*(3+9*nah)*u;let g=fa;if(px48&&e0<.25){const j=(31*48+Math.floor((x+1)/2*47.9))*4;g='#'+[0,1,2].map(v=>(px48[j+v]>>4<<4|8).toString(16).padStart(2,'0')).join('')}
   pkt(X,Y,gr*(1+.7*Math.min(1,h)),farbe(g,stKl(.24+.5*nah+.55*e0)))}}
 leer();
 // Staub in der Luft, zieht an der Kamera vorbei
 for(let i=0;i<(m.quer?900:760);i++){const q=(stRnd(i*7.7)+r0*.035*(1+stRnd(i)))%1,z=1.02-q,s=.32/z,x=cx+(stRnd(i*1.3)-.5)*W*2.3*s,y=hy-(stRnd(i*2.9)*1.15-.08)*H*1.15*s;if(y>hy+min*.02)continue;pkt(x,y,Math.max(1,(1+3.2*q*q)*u*(1+.8*ss)),farbe(i%9?P.ink:P.akkorde,stKl(q*1.4)*.62))}leer();
 const my=H*(m.hoch?(m.mitText?.36:.36):m.mitText?.36:.39),klang=tz.filter(q=>q.t<=t&&t-q.t-q.l<1.1).map(q=>({q,e:m.huelle(q,.26)*(.5+.6*q.v),a:t-q.t})).filter(q=>q.e>.02);
 if(bild)m.wand(bild,my,klang,ks,ka,ss,sa,xk,leer,pkt,farbe);
 else{ // Körper aus Staub: jeder Ton hat seine Stelle auf der Kugel und beult sie dort aus
  const N=m.quer?8200:9600,R=min*(m.hoch?.29:.235)*(1+.09*ks),dr=r0*.32,ce=Math.cos(dr),se=Math.sin(dr),kn=Math.cos(.38),sk=Math.sin(.38),O=klang.map(({q,e,a})=>{const p=xk(q.k)*2.2+(q.r==='bass'?1.4:q.r==='melodie'?-.6:0),b=(q.r==='bass'?-.75:q.r==='akkorde'?-.05:.6)+(q.k*7%12-5.5)*.075;return{x:Math.sin(p-dr)*Math.cos(b),y:Math.sin(b),z:Math.cos(p-dr)*Math.cos(b),e,a,f:rolle(q.r),w:q.r==='bass'?11:30,h:(q.r==='bass'?.42:.5)*e*(1+m.vs*.32*Math.sin(2*Math.PI*9*a)*Math.exp(-a/.3))}});
  for(let i=0;i<N;i++){const y=1-2*(i+.5)/N,rr=Math.sqrt(1-y*y),w=i*2.399963,x=Math.cos(w)*rr,z=Math.sin(w)*rr;let h=0,b=0,fa=P.ink;for(const o of O){const d=x*o.x+y*o.y+z*o.z;if(d<.7)continue;const e=Math.exp((d-1)*o.w);h+=o.h*e;if(o.e*e>b){b=o.e*e;fa=o.f}}h=.52*Math.tanh(h/.52);
   const korn=(stRnd(i)-.5)*(.05+.22*ss+.1*b),q=R*(1+h+korn+.035*Math.sin(x*5+r0*1.1)*Math.sin(y*6-r0*.8)),X=(x*ce+z*se),Z=(z*ce-x*se),Y=y*kn-Z*sk,Z2=Z*kn+y*sk,s=1/(1.0-Z2*.22*(q/R));if(Z2<-.35&&i%2)continue;pkt(cx+X*q*s,my-Y*q*s,Math.max(1,(1.5+1.7*stKl(Z2+.3)+2*b)*u*s),farbe(fa,stKl(.2+.55*stKl(Z2*.6+.5)+.7*b)))}leer();
  // Funken: was gerade anschlägt, wirft Staub nach außen
  O.forEach((o,j)=>{if(o.a>.9)return;const n=70;for(let i=0;i<n;i++){const r1=stRnd(i*3.7+j*11+o.x*99),r2=stRnd(i*9.1+o.y*77),v=(.5+1.5*r1)*o.a*(1.5-o.a*.6),x=o.x+(r2-.5)*.5+o.x*v,y=o.y+(stRnd(i+r1)-.5)*.5+o.y*v-.35*o.a*o.a,z=o.z,X=x*ce+z*se;pkt(cx+X*R*1.12,my-y*R*1.12,(2+3*r2)*u,farbe(o.f,(1-o.a/.9)*.9))}});leer()}
 m.kopf(P.ink);const z=m.zeile();if(!z)return;
 // Text: kommende Wörter sind loser Staub, beim Singen fliegen die Punkte zusammen und werden fest
 const o={g:850,b:'condensed'},w=W-2*m.rx,ho=H*(m.hoch?.24:.3),S=m.satz(z.w.map(q=>q.x),w,ho,(m.quer?150:178)*u,o.g,o.b,.96);if(!S)return;let y=H-m.ru*(m.hoch?1.9:1.25)-S.h+S.la*.84;const sch=c.createLinearGradient(0,y-S.la*1.6,0,H);sch.addColorStop(0,stRgba(P.bg,0));sch.addColorStop(.32,stRgba(P.bg,.72));sch.addColorStop(1,stRgba(P.bg,.86));c.fillStyle=sch;const of=m.offen();c.globalAlpha=of;c.fillRect(0,y-S.la*1.6,W,H);c.globalAlpha=1;
 S.R.forEach(R=>{R.forEach(q=>{const a=t-z.w[q.i].t,zu=m.sanft((a+.1)/.22),x0=m.rx+q.X+m.vib(a,16,.12)*2,y0=y+m.vib(a,13,.15)*4;if(zu<1){const L=stWortPunkte(q.x,S.px,o.g,o.b,u),s=Math.max(1.4,S.px/26*.62),we=(1-zu)*S.px*.2;c.fillStyle=P.ink;c.globalAlpha=.42+.58*zu;for(let i=0;i<L.length;i+=2){if(zu<.02&&i%4)continue;const r1=stRnd(i*1.9+q.i),r2=stRnd(i*4.3+q.i*7);c.fillRect(x0+L[i]+(r1-.5)*we+Math.sin(t*2+i)*2*u*(1-zu),y0+L[i+1]+(r2-.5)*we,s,s)}c.globalAlpha=1}
   if(zu>.6){c.globalAlpha=stKl((zu-.6)/.4);m.schrift(S.px,o.g,o.b);m.s(q.x,x0,y0,P.ink);c.globalAlpha=1}});y+=S.la})};

/* Dein Clip als Wand aus Blöcken: Töne drücken Säulen heraus, der Kick läuft als Ring durch, die Snare reißt einzelne Blöcke los. Am Rand löst er sich in Staub auf. */
StMal.prototype.wand=function(bild,my,klang,ks,ka,ss,sa,xk,leer,pkt,farbe){const m=this,{c,W,H,t,u,P}=m,cv=bild.cv,ar=stKl(cv.width/cv.height,.8,m.hoch?1.2:1.9),bw=m.hoch?W*.9:Math.min(W*.74,H*.56*ar),bh=Math.min(bw/ar,H*(m.hoch?.46:.6)),q=bw/bh,ca=cv.width/cv.height,sw=ca>q?cv.height*q:cv.width,sh=ca>q?cv.height:cv.width/q,sx=(cv.width-sw)/2,sy=(cv.height-sh)/2,nx=Math.round(m.quer?40:32),ny=Math.max(8,Math.round(nx/q)),g=bw/nx,gh=bh/ny,cx=W/2,x0=cx-bw/2,y0=my-bh/2,B=[],
  hell=(i,j)=>{const a=((Math.min(31,Math.floor((sy+(j+.5)/ny*sh)/cv.height*32))*48+Math.min(47,Math.floor((sx+(i+.5)/nx*sw)/cv.width*48)))*4);return[bild.px[a],bild.px[a+1],bild.px[a+2]]},sno=Math.floor((t-sa)*50);
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const X=(i+.5)/nx*2-1,Y=(j+.5)/ny*2-1,r=stRnd(i*7.3+j*3.9),rand=Math.max(Math.abs(X)*1.0,Math.abs(Y)*.98);let z=0;
  klang.forEach(({q:n,e,a})=>{const dx=(X-xk(n.k)*.86)/(n.r==='bass'?.13:.045),y=n.r==='bass'?.62:n.r==='akkorde'?.05:-.5,dy=(Y-y)/(n.r==='bass'?.34:.3);z+=e*Math.exp(-dx*dx-dy*dy)*(.75+.5*r)*(1+m.vs*.35*Math.sin(2*Math.PI*9*a)*Math.exp(-a/.3))});
  z=.62*Math.tanh(z*.8/.62);const ab=Math.hypot(X*q,Y),ring=(ab-ka*3.4)/.2;z+=.34*Math.exp(-ka/.32)*Math.exp(-ring*ring)*(ka<1.4?1:0);let dx=0,dy=0,al=1;const los=stRnd(i*1.31+j*8.7+sno*.77);if(sa<.9&&los>.955){const w=m.sanft(sa/.08)*Math.exp(-sa/.34);z+=1.05*w;dy=-w*26*u*(los-.955)*22;dx=X*w*30*u}
  // ausgefranster Rand
  if(rand>.86&&r<(rand-.86)*4.6*(1+.5*ss)){const F=hell(i,j),fa='#'+F.map(v=>(v>>4<<4|8).toString(16).padStart(2,'0')).join('');for(let k=0;k<5;k++){const a1=stRnd(i*3.1+j*5.7+k),a2=stRnd(i*9.7+j*1.1+k*3),w=(t*.16*(1+a1)+a2)%1;pkt(cx+X*bw/2*(1+w*.5)+(a1-.5)*g,my+Y*bh/2*(1+w*.42)+(a2-.5)*gh,(2+3*a1)*u,farbe(fa,(1-w)*.95))}continue}
  B.push([z,i,j,dx,dy])}
 leer();B.sort((a,b)=>a[0]-b[0]);const fx=cx,fy=my;
 B.forEach(([z,i,j,dx,dy])=>{const s=1/(1-Math.min(.62,z*.27)),x=fx+(x0+i*g-fx)*s+dx,y=fy+(y0+j*gh-fy)*s+dy,w=g*s,h=gh*s;
  if(z>.05){ // Seiten des Blocks: von der Wand bis zur Vorderseite
   const F=hell(i,j),bx=x0+i*g,by=y0+j*gh,sei=k=>'rgb('+F.map(v=>Math.round(v*k)).join()+')',L=x+w/2>fx,U=y+h/2>fy;c.fillStyle=sei(.42);c.beginPath();if(L){c.moveTo(x,y);c.lineTo(bx,by);c.lineTo(bx,by+gh);c.lineTo(x,y+h)}else{c.moveTo(x+w,y);c.lineTo(bx+g,by);c.lineTo(bx+g,by+gh);c.lineTo(x+w,y+h)}c.fill();
   c.fillStyle=sei(.62);c.beginPath();if(U){c.moveTo(x,y);c.lineTo(bx,by);c.lineTo(bx+g,by);c.lineTo(x+w,y)}else{c.moveTo(x,y+h);c.lineTo(bx,by+gh);c.lineTo(bx+g,by+gh);c.lineTo(x+w,y+h)}c.fill()}
  c.drawImage(cv,sx+i/nx*sw,sy+j/ny*sh,sw/nx,sh/ny,x,y,w+(z>.05?0:.6),h+(z>.05?0:.6));
  if(z>.12){c.strokeStyle=stRgba(P.ink,Math.min(.5,z*.3));c.lineWidth=Math.max(1,1.2*u);c.strokeRect(x,y,w,h)}})};
