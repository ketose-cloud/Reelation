/* ---------- v2.72: Tech-Video – Messblatt, Rauch, Sand ----------
   Messblatt: dein Projekt als technische Zeichnung, jede Tonhöhe ist eine Saite. Rauch: die Intervalle zeichnen Figuren, die aufsteigen und verwehen.
   Sand: Klangfiguren nach Chladni, Körner sammeln sich dort, wo die Platte stillsteht.
   Regeln: ein Motiv, viel leerer Raum, Haarlinien, eine Akzentfarbe, Beschriftung nur mit echten Werten. */

/* ---- Messblatt ---- */
ST_STIL.blatt=m=>{const{c,D,t,W,H,u,P,O}=m,x0=m.rx,x1=W-m.rx,w=x1-x0,g=P.g,y0=m.kopf(),yU=H-m.ru,fu=64*u,quer=m.quer,l=22*u;
 // Fußzeile: der ganze Song, deine Stelle, die Zeit
 {const y=yU-16*u,n=Math.floor((w-250*u)/(5*u)),pk=D.peaks,p=stKl((D.start+t)/(D.sdur||1));m.b(stUhr(D.start+t),x0,y+6*u,P.ink);m.b(stUhr(D.sdur),x1,y+6*u,g(.55),'right');const a=x0+125*u;for(let i=0;i<n;i++){let v=0;if(pk){const j0=Math.floor(i/n*pk.length),j1=Math.floor((i+1)/n*pk.length);for(let j=j0;j<j1;j++)v+=pk[j];v/=j1-j0}const h=Math.max(1.5*u,v*34*u);m.r(a+i*5*u,y-h/2,1.8*u,h,i/n<=p?P.ink:g(.28))}
  const X=a+p*n*5*u;m.linie(X,y-26*u,X,y+26*u,P.akz,2.4)}
 const y9=yU-fu,mt=m.mitText;m.linie(x0,y0+4*u,x1,y0+4*u,g(.9),1.4);const ya=y0+4*u;let R,S,N,T,B;
 if(quer){const wr=w*.62,k=w-wr-36*u,xr=x1-k,h=y9-ya;R=[x0,ya+l,wr,h*.8-l-14*u];B=[x0,ya+h*.8,wr,h*.2-16*u];T=[xr,ya+l,k,mt?h*.3:0];const yb=ya+(mt?h*.36:l*.4),hb=y9-yb-16*u;S=[xr,yb,k,hb*.47];N=[xr,yb+hb*.53,k,hb*.47]}
 else{const h=y9-ya,ht=mt?h*(m.hoch?.155:.17):0,hr=h*(m.hoch?.5:.45)+(mt?0:h*.06),hd=h*(m.hoch?.085:.1),yb=ya+ht+l+hr,hb=y9-yb-hd-(m.hoch?62:44)*u,ws=w*.56;T=[x0,ya+l*1.1,w,ht-l*.6];R=[x0,ya+ht+l*(mt?.6:.8),w,hr-l*1.2];S=[x0,yb+10*u,ws,hb];N=[x0+ws+34*u,yb+10*u,w-ws-34*u,hb];B=[x0,y9-hd-14*u,w,hd]}
 stRolle(m,...R);stGebirge(m,...S);stNetz(m,...N);stSchlagwerk(m,...B);if(mt)m.text(T[0],T[1],T[2],T[3],{max:quer?70:92});m.korn(.035)};
const stUhr=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0')+'.'+Math.floor(s*10%10);

// Notenrolle: die Linien sind Saiten. Was klingt, schwingt über die ganze Breite.
function stRolle(m,x,y,w,h){const{c,D,t,u,P}=m,g=P.g,lb=62*u,xa=x+lb,wa=w-lb,lo=D.lo,hi=D.hi,zh=h/(hi-lo+1),Y=k=>y+h-(k-lo+.5)*zh,T=D.takt||2,sek=T*(m.quer?3:2),xj=xa+wa*.3,X=s=>xj+(s-t)*wa*1/sek,ks=new Map();
 D.toene.forEach(n=>{const a=t-n.t;if(a<0||a>n.l+1.6)return;const e=m.huelle(n,.42)*n.v,q=ks.get(n.k);if(!q||e>q.e)ks.set(n.k,{e,a,an:m.klingt(n)})});
 // Takte, Schläge
 D.takte.forEach(q=>{for(let i=0;i<D.zaehler;i++){const X1=X(q.t+i*T/D.zaehler);if(X1<xa||X1>x+w)continue;m.linie(X1,y,X1,y+h,g(i?.1:.3),1);if(!i&&X1<x+w-40*u)m.b(String(Math.max(1,q.n)),X1+7*u,y+15*u,g(.55),'left',16)}});
 // Saiten
 const alle=[];for(let k=Math.ceil(lo);k<=hi;k++)alle.push(k);const S=new Set(D.saiten);
 alle.forEach(k=>{const yk=Y(k),q=ks.get(k);if(q&&q.e>.015){const A=Math.min(zh*2.2,26*u)*q.e*m.vs,f=5+(k%5),ph=Math.cos(2*Math.PI*11*q.a);c.strokeStyle=P.akz;c.globalAlpha=.35+.65*Math.min(1,q.e*1.6);c.lineWidth=Math.max(.8,1.7*u);for(const s of[1,-.55,.2]){c.beginPath();for(let i=0;i<=120;i++){const p=i/120,yy=yk+A*s*Math.sin(Math.PI*p)*Math.sin(Math.PI*f*p)*ph;i?c.lineTo(xa+p*wa,yy):c.moveTo(xa,yy)}c.stroke();c.globalAlpha*=.42}c.globalAlpha=1}
  else m.linie(xa,yk,x+w,yk,g(S.has(k)?.3:k%12===0?.2:.075),1)});
 // Noten
 m.rahmen(xa,y-zh,wa,h+2*zh,()=>D.toene.forEach(n=>{const a=X(n.t),b=X(n.t+n.l)-1.5*u;if(b<xa||a>x+w)return;const an=m.klingt(n),q=ks.get(n.k),hh=stKl(zh*.6,3*u,15*u),dy=an&&q?m.vib(t-n.t,11,.3)*4:0,yy=Y(n.k)-hh/2+dy;if(an){if(b>xj)m.r(xj,yy,b-xj,hh,n.r==='bass'?P.ink:g(.5+.4*n.v));m.r(a,yy,Math.max(3*u,Math.min(b,xj+2*u)-a),hh,P.akz)}else if(n.t<t){m.r(a,yy,Math.max(2*u,b-a),hh,P.bg);m.r(a,yy,Math.max(2*u,b-a),hh,g(.24))}else m.r(a,yy,Math.max(3*u,b-a),hh,n.r==='bass'?P.ink:g(.5+.4*n.v))}));
 // Tonnamen am Rand: C-Linien immer, Klingendes im Akzent
 for(let k=Math.ceil(lo);k<=hi;k++)if(k%12===0&&!(ks.get(k)||{}).an)m.b(stTon(k),x,Y(k)+6*u,g(.45),'left',16);
 let vor=1e9;[...ks].filter(q=>q[1].an).sort((a,b)=>a[0]-b[0]).forEach(([k])=>{const yy=Y(k)+6*u;if(vor-yy<17*u)return;vor=yy;m.r(x-2*u,yy-15*u,lb-6*u,20*u,P.bg);m.b(stTon(k),x,yy,P.akz,'left',18,600)});
 m.linie(xj,y-10*u,xj,y+h+10*u,P.ink,2.2)}

// Spektrum der letzten Sekunden als Gebirge aus Haarlinien, vorn ist jetzt
function stGebirge(m,x,y,w,h){const{c,D,t,u,P}=m,g=P.g,n=Math.round(stKl(h/u/11,16,40)),st=2,z0=Math.floor(t*30/st),ph=t*30/st-z0;m.b('Spektrum',x,y+8*u,P.ink,'left',17,500);m.b('45 Hz–13 kHz',x+w,y+8*u,g(.5),'right',16);const oy=y+h*.3,hh=h*.7;
 m.rahmen(x-2,y+18*u,w+4,h-10*u,()=>{for(let i=n;i>=0;i--){const q=(i+ph)/n,z=(z0-i)*st,r=stZeile(D,z),b=w*(1-.26*q),X=x+w*.26*q,Y=oy+hh*(1-q)-8*u,A=h*.36*(1-.45*q);c.beginPath();for(let j=0;j<ST_B;j++){const v=r[j],yy=Y-A*v*v;j?c.lineTo(X+j/(ST_B-1)*b,yy):c.moveTo(X,yy)}c.lineWidth=Math.max(.7,(i?1.15:2.2)*u);c.strokeStyle=i?g(.95-.7*q):P.akz;c.save();c.lineTo(X+b,Y+2);c.lineTo(X,Y+2);c.closePath();c.fillStyle=P.bg;c.fill();c.restore();c.beginPath();for(let j=0;j<ST_B;j++){const v=r[j],yy=Y-A*v*v;j?c.lineTo(X+j/(ST_B-1)*b,yy):c.moveTo(X,yy)}c.stroke()}})}

// Tonnetz (Euler): waagrecht Quinten, schräg Terzen. Klingende Akkorde werden zu Dreiecken.
function stNetz(m,x,y,w,h){const{c,D,t,u,P}=m,g=P.g,E=new Float32Array(12);D.toene.forEach(n=>{if(t-n.t>=0&&t-n.t<n.l+1)E[n.k%12]=Math.max(E[n.k%12],m.huelle(n,.3)*(.5+.5*n.v))});m.b('Tonnetz',x,y+8*u,P.ink,'left',17,500);
 const an=[...E].map((e,i)=>[e,i]).filter(q=>q[0]>.3).map(q=>ST_TON[q[1]]).slice(0,4).join(' ');m.b(an,x+w,y+8*u,P.akz,'right',17,500);
 const Z=5,ya=y+42*u,ha=h-52*u,dy=ha/(Z-1),dx=Math.min(dy*1.1547*1.02,w/3.6),S=Math.floor(w/dx+.01),rx=(w-S*dx)/2,pk=(i,j)=>[x+rx+i*dx+(j%2?dx/2:0),ya+j*dy],ok=(i,j)=>i>=0&&j>=0&&j<Z&&pk(i,j)[0]<=x+w+1,r=Math.min(15*u,dy*.2),K=(a,b,f,l)=>{const[p,q]=pk(...a),[s,v]=pk(...b);m.linie(p,q,s,v,f,l)};
 // unter Reihe j liegt die große Terz: gerade Reihen +4 nach rechts unten, ungerade Reihen −3 nach links unten
 const n0=stGrundton(D)-7*Math.floor(S/2)-1,pcs=(i,j)=>{let b=0;for(let q=0;q<j;q++)b+=q%2?-3:4;return((n0+i*7+b)%12+12)%12};
 for(let j=0;j<Z;j++)for(let i=0;ok(i,j);i++){const o=j%2;for(const[a,b]of[[[i,j],[i+1,j]],[[i,j],[i+o,j+1]],[[i,j],[i-1+o,j+1]]])if(ok(...b)){const e=Math.min(E[pcs(...a)],E[pcs(...b)]);K(a,b,e>.1?stMisch(g(.22),P.akz,stKl(e*1.5)):g(.22),e>.1?1+2.4*e:1)}
  for(const T of[[[i,j],[i+1,j],[i+o,j+1]],[[i,j],[i+o,j+1],[i-1+o,j+1]]])if(T.every(q=>ok(...q))){const e=Math.min(...T.map(q=>E[pcs(...q)]));if(e>.05){c.globalAlpha=stKl(e*.85);c.fillStyle=P.akz;c.beginPath();T.forEach((q,k)=>{const[a,b]=pk(...q);k?c.lineTo(a,b):c.moveTo(a,b)});c.fill();c.globalAlpha=1}}}
 for(let j=0;j<Z;j++)for(let i=0;ok(i,j);i++){const[a,b]=pk(i,j),k=pcs(i,j),e=E[k];c.beginPath();c.arc(a,b,r*(1+.35*e),0,7);c.fillStyle=e>.08?stMisch(P.bg,P.akz,stKl(e*1.6)):P.bg;c.fill();m.b(ST_TON[k],a,b+5.5*u,e>.35?P.bg:g(.75),'center',15,500)}}

// Schlagzeug: ein Takt als Raster, Treffer an ihrer echten Stelle
function stSchlagwerk(m,x,y,w,h){const{c,D,t,u,P}=m,g=P.g,Z=[['kick','Kick'],['snare','Snare'],['hat','Hat'],['perc','Perc']].filter(q=>D.hits[q[0]].length),n=Z.length||1,zh=h/n,q=m.takt(),T=D.takt||2,xa=x+96*u,wa=w-96*u,st=16;
 Z.forEach(([k,na],i)=>{const Y=y+zh*(i+.5);m.b(na,x,Y+6*u,P.ink,'left',17,500);for(let s=0;s<=st;s++)m.linie(xa+s/st*wa,Y-(s%4?3:7)*u,xa+s/st*wa,Y+(s%4?3:7)*u,g(s%4?.3:.6),1);m.linie(xa,Y,xa+wa,Y,g(.22),1);
  D.hits[k].forEach(e=>{const p=(e.t-q.t)/T;if(p<-.005||p>=.995)return;const a=t-e.t,s=zh*(.36+.26*e.v),X=xa+p*wa,f=a<0?g(.38):stMisch(P.ink,P.akz,m.stoss(a,.16));const kk=1+.5*m.stoss(a,.07);m.r(X-2*u,Y-s*kk/2,(k==='hat'?3:7)*u*(a<0?1:kk),s*kk,f)})});
 const X=xa+stKl((t-q.t)/T)*wa;m.linie(X,y-4*u,X,y+h+4*u,P.akz,2)}

/* ---- Rauch: jeder klingende Ton ist ein Zeiger, der sich im Verhältnis seines Intervalls zum Grundton dreht (Quinte 3:2, große Terz 5:4 …). Ihre Summe zeichnet
   60-mal je Sekunde eine Figur; alles, was geklungen hat, steigt Scheibe für Scheibe auf und verweht. Pausen werden zum Hals, der Kick zum Teller. ---- */
const ST_IV=[1,16/15,9/8,6/5,5/4,4/3,7/5,3/2,8/5,5/3,9/5,15/8];
function stGrundton(D){if(D.grund==null){const z=new Float32Array(12);D.toene.forEach(n=>z[n.k%12]+=n.l*(n.r==='bass'?2:1));let b=0;for(let i=1;i<12;i++)if(z[i]>z[b])b=i;D.grund=b}return D.grund}
// Zeiger einer Scheibe (Zeitpunkt s/60): [Drehzahl, Länge, Lage]
function stScheibe(D,s,vs){const M=D.sch&&D.schV===vs?D.sch:(D.schV=vs,D.sch=new Map());let r=M.get(s);if(r)return r;const T=s/60,g=stGrundton(D),Z=new Map();for(const n of D.toene){const a=T-n.t;if(a<0)break;if(a>n.l+.9)continue;const e=(1-Math.exp(-a/.025))*(a<n.l?.6+.4*Math.exp(-a/.25):(.6+.4*Math.exp(-n.l/.25))*Math.exp(-(a-n.l)/.16))*n.v*(1+vs*.3*Math.cos(2*Math.PI*7*a)*Math.exp(-a/.35));if(e<.012)continue;const i=((n.k-g)%12+12)%12,b=n.r==='bass',dz=(b?1:n.r==='melodie'?2:-1)*ST_IV[i],q=Z.get(dz);if(!q||e>q)Z.set(dz,e)}
 let k=0;for(const h of D.hits.kick){const a=T-h.t;if(a<0)break;if(a<.4)k=Math.max(k,h.v*Math.exp(-a/.05))}let su=.12;Z.forEach(e=>su+=e);const f=Math.min(1,.42+.2*su)/Math.max(.55,su);r=[[1,.05+.5*k,0]];Z.forEach((e,dz)=>r.push([dz,e*f,dz*T*.55]));if(M.size>900)M.delete(M.keys().next().value);M.set(s,r);return r}
ST_STIL.koerper=m=>{const{c,D,t,W,H,u,P}=m,g=P.g,min=Math.min(W,H),quer=m.quer;const F=stStaub(W,H);
 if(F){const dau=4.6,ab=m.abschnitt(),wi=i=>.34+.62*stRnd(i*5.3+1),nei=stMix(wi(ab.i-1),wi(ab.i),m.sanft((t-ab.t)/2.4)),ct=Math.cos(nei),stt=Math.sin(nei),R=min*(quer?.29:.37),ax=quer?W*.24:W*.5,ay=quer?H*.52:H*(m.mitText?.67:.76),v=(quer?W*.66:H*.6)/dau,dreh=(t+D.start)*.11,ck=Math.cos(dreh),sk=Math.sin(dreh),Tz=t+D.start;
  // Luftströmung: glatt über Höhe und Zeit, wächst mit dem Alter
  const TB=512,wx=new Float32Array(TB+1),wy=new Float32Array(TB+1),wr=new Float32Array(TB+1),ge=new Float32Array(TB+1);for(let i=0;i<=TB;i++){const a=i/TB*dau,s=Tz-a,p=Math.pow(a/dau,1.5);wx[i]=p*min*.13*(Math.sin(a*1.9-Tz*.55)+.6*Math.sin(a*3.7+Tz*.31+1)+.3*Math.sin(s*5.1));wy[i]=p*min*.1*(Math.sin(a*2.3+Tz*.43+2)+.5*Math.sin(s*3.3));wr[i]=.9+.13*a;ge[i]=Math.exp(-a/2.8)*stKl((dau-a)/1.2)}
  const s1=Math.floor(t*60),s0=s1-Math.floor(dau*60),np=Math.round(stKl(760*Math.sqrt(min/1080),380,760)),wg=760/np*u*u,UM=4;
  for(let s=s0;s<=s1;s++){const a=t-s/60,f=stKl(a/dau)*TB,i=Math.min(TB-1,f|0),b=f-i,Z=stScheibe(D,s,m.vs),nz=Z.length,r=R*wr[i],w0=wx[i]*(1-b)+wx[i+1]*b,h0=wy[i],hub=a*v,g0=ge[i]*wg*.5,st=min*.05*Math.pow(a/dau,2.2),cx=[],cy=[],dc=[],ds=[];let ra=0;
   for(const[dz,l,ph]of Z){const w=dz*2*Math.PI*UM/np,p=ph+dz*2*Math.PI*UM*stZ[(s*37)&262143]/np;cx.push(l*Math.cos(p));cy.push(l*Math.sin(p));dc.push(Math.cos(w));ds.push(Math.sin(w));ra+=l}
   const g1=g0*stKl(ra*1.6,.05,1);for(let k=0;k<np;k++){let X=0,Y=0;for(let j=0;j<nz;j++){const p=cx[j],q=cy[j];X+=p;Y+=q;cx[j]=p*dc[j]-q*ds[j];cy[j]=p*ds[j]+q*dc[j]}
    const x=X*ck-Y*sk,y=X*sk+Y*ck,z=stZ[(k*131+s*7)&262143]-.5,z2=stZ[(k*17+s*991+3)&262143]-.5,qx=x*r+w0+z*z2*st*4,qy=y*r*stt,p2=z2*z*st*3;if(quer)F.p(ax+hub*ct*.98+qy+p2,ay+qx,g1*1.1);else F.p(ax+qx,ay-hub*(.35+.65*ct)+qy+h0+p2,g1)}}
  F.fertig(c,P.ink,P.dunkel?2.3:2);
  // Jetzt: die Figur dieses Augenblicks als Haarlinie im Akzent
  {const Z=stScheibe(D,s1,m.vs),n=720;c.strokeStyle=P.akz;c.lineWidth=Math.max(1,1.7*u);c.beginPath();for(let k=0;k<=n;k++){let X=0,Y=0;for(const[dz,l,ph]of Z){const p=ph+dz*2*Math.PI*UM*k/n;X+=l*Math.cos(p);Y+=l*Math.sin(p)}const x=(X*ck-Y*sk)*R*.9,y=(X*sk+Y*ck)*R*.9*stt,px=quer?ax+y:ax+x,py=quer?ay+x:ay+y;k?c.lineTo(px,py):c.moveTo(px,py)}c.stroke()}
  // Beschriftung: Tonnamen wandern mit ihrem Moment nach oben
  let zu=-1e9;const L=D.toene.filter(n=>n.t<=t&&t-n.t<3.6).sort((a,b)=>b.t-a.t),ges=new Set();for(const n of L){const s=Math.round(n.t*20);if(ges.has(s))continue;const a=t-n.t,hub=a*v*(quer?ct*.98:.35+.65*ct),po=quer?ax+hub:ay-hub;if(Math.abs(po-zu)<(quer?120:84)*u)continue;ges.add(s);zu=po;const na=[...new Set(D.toene.filter(q=>Math.abs(q.t-n.t)<.03).map(q=>q.k))].sort((a,b)=>a-b).slice(0,4).map(stTon).join(' '),al=m.sanft(a/.12)*stKl((3.6-a)/.8);c.globalAlpha=al;if(quer){m.linie(po,H*.83,po,H*.83+16*u,g(.5),1);m.b(na.split(' ')[0],po+6*u,H*.83+18*u,g(.75),'left',17)}else{m.mono(17*u);const nx=W-m.rx-c.measureText(na).width-12*u;m.linie(nx-24*u,po,nx,po,g(.6),1);m.b(na,W-m.rx,po+6*u,a<.25?P.akz:g(.75),'right',17)}c.globalAlpha=1}}
 m.kopf();if(m.mitText)quer?m.text(m.rx,m.ro+70*u,W*.42,H*.24,{max:78}):m.text(m.rx,H*(m.hoch?.79:.76),W-2*m.rx,H-m.ru-H*(m.hoch?.79:.76),{max:96,unten:1});m.korn(.03)};

/* ---- Sand: Klangfiguren. Jeder Ton regt die Platte mit seinem Muster an, die Körner wandern dorthin, wo sie ruhig ist; Schläge werfen sie hoch. ---- */
const stModen=(()=>{const L=[];for(let a=1;a<11;a++)for(let b=a+1;b<12;b++)L.push([a,b]);return L.sort((p,q)=>p[0]**2+p[1]**2-q[0]**2-q[1]**2).slice(1)})(),ST_SG=288;let stSF=null;
ST_STIL.sand=m=>{const{c,D,t,W,H,u,P}=m,g=P.g,quer=m.quer,N=ST_SG,f=stSF||(stSF={f:new Float32Array(N*N),c:new Float32Array(N*12)});if(!stSF.ok){for(let k=0;k<12;k++)for(let i=0;i<N;i++)f.c[k*N+i]=Math.cos(Math.PI*k*(i+.5)/N);stSF.ok=1}
 const gr=quer?Math.min(H-m.ro-m.ru-90*u,W*.5):Math.min(W-2*m.rx,H*(m.hoch?.5:m.mitText?.62:.74)),X0=quer?W-m.rx-gr:m.hoch?m.rx:(W-gr)/2,Y0=quer?(H-gr)/2+20*u:m.hoch?H*(m.mitText?.17:.23):m.ro+66*u,
 // klingende Töne mit langem Nachhall, damit die Figuren ineinander übergehen
 A=new Map();D.toene.forEach(n=>{const a=t-n.t;if(a<0||a>n.l+3)return;const e=(1-Math.exp(-a/.05))*(a<n.l?1:Math.exp(-(a-n.l)/.5))*n.v*(n.r==='bass'?.8:1);if(e>.01)A.set(n.k,Math.max(A.get(n.k)||0,e))});
 const L=[...A].sort((a,b)=>b[1]-a[1]).slice(0,5);let su=0;L.forEach(q=>su+=q[1]*q[1]);su=Math.sqrt(su);const G=f.f,sp=stKl((D.hi-D.lo)/1,24,60),grund=.06/(su+.06);G.fill(0);
 const dazu=(a,b,s,v)=>{const Ca=a*N,Cb=b*N,q=f.c;for(let j=0;j<N;j++){const cb=q[Cb+j]*v,ca=q[Ca+j]*v*s,o=j*N;for(let i=0;i<N;i++)G[o+i]+=q[Ca+i]*cb+q[Cb+i]*ca}};
 L.forEach(([k,e])=>{const i=Math.round(stKl((k-D.lo)/sp)*34),M=stModen[i];dazu(M[0],M[1],k%2?1:-1,e/(su+.06))});dazu(2,3,1,grund);
 const F=stStaub(W,H,true),anz=Math.round(105000*(quer?.8:1)),ink=stRgb(P.ink),ak=stRgb(P.akz),ki=m.letzt(D.hits.kick),sn=m.letzt(D.hits.snare),wurf=(ki?ki.v*m.stoss(t-ki.t,.11):0)*.035+(sn?sn.v*m.stoss(t-sn.t,.09):0)*.02,un=.0032+.004*stKl(su)*m.vs,takt60=Math.floor((t+D.start)*60),Zt=(takt60*7919)&262143,s=gr/N,k0=.5*(gr/(900*u))**2*u*u;
 for(let i=0;i<anz;i++){let x=stZ[i]*N,y=stZ[(i*3+77777)&262143]*N;const x00=x,y00=y;
  for(let r=0;r<7;r++){let a=x|0,b=y|0;if(a<1)a=1;else if(a>N-2)a=N-2;if(b<1)b=1;else if(b>N-2)b=N-2;const o=b*N+a,v=G[o]+(x-a)*(G[o+1]-G[o])+(y-b)*(G[o+N]-G[o]),dx=(G[o+1]-G[o-1])*.5,dy=(G[o+N]-G[o-N])*.5,n=dx*dx+dy*dy+4e-5;let q=v/n*.55;const l=q*Math.sqrt(n);if(l>5)q*=5/l;else if(l<-5)q*=-5/l;x-=dx*q;y-=dy*q}
  if(x<0)x=-x;if(y<0)y=-y;if(x>N)x=2*N-x;if(y>N)y=2*N-y;
  // Reste, die liegen bleiben, und das Zittern der Körner
  const z=stZ[(i*5+13)&262143];if(z>.93){x=x*.25+x00*.75;y=y*.25+y00*.75}const a=stZ[(i+Zt)&262143]*6.2832,b=stZ[(i*11+5)&262143],w=stZ[(i*13+9)&262143],e=(un*(.35+1.5*b*b)+wurf*w*w*2.4)*N,h=wurf*w*w*N*1.3;x+=Math.cos(a)*e*b+(z-.5)*1.5;y+=Math.sin(a)*e*b+(w-.5)*1.5-h;
  const akz=i%23===0,q=akz?ak:ink;F.pf(X0+x*s,Y0+y*s,k0*(akz?1.5:.55+.9*b),q[0],q[1],q[2])}
 F.fertig(c,P.ink,P.dunkel?1.9:1.6);
 // Rand der Platte: nur die Ecken und ein feines Maß
 const e=26*u,xx=X0-10*u,yy=Y0-10*u,gg=gr+20*u;[[xx,yy,1,1],[xx+gg,yy,-1,1],[xx,yy+gg,1,-1],[xx+gg,yy+gg,-1,-1]].forEach(([a,b,p,q])=>{m.linie(a,b,a+e*p,b,g(.6),1.3);m.linie(a,b,a,b+e*q,g(.6),1.3)});
 const kl=L.filter(q=>q[1]>.2).sort((a,b)=>a[0]-b[0]).slice(0,m.hoch?4:3),yl=quer?H-m.ru:Y0+gr+44*u;kl.forEach(([k,v],i)=>{const x=(quer?m.rx:X0)+i*(m.hoch?gr/4:quer?150*u:gr/3.2);c.globalAlpha=stKl(v*1.6);m.b(stTon(k),x,yl-(quer?26*u:0),P.akz,'left',20,600);m.b(Math.round(440*2**((k-69)/12))+' Hz',x,yl+(quer?0:26*u),g(.6),'left',17);c.globalAlpha=1});
 m.kopf();if(m.mitText){if(quer)m.text(m.rx,H*.3,W-2*m.rx-gr-60*u,H*.42,{max:92});else{const y=yl+(m.hoch?70:44)*u;m.text(m.rx,y,W-2*m.rx,H-m.ru-y,{max:92,unten:!m.hoch})}}m.korn(.045)};

