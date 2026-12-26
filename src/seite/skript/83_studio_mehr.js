/* ---------- v2.78: Tech-Video – Saiten, Ringe, Sand ----------
   Ein Motiv je Stil, und der Songtext gehört zum Motiv: Zwischen den Saiten macht er sich Platz, in den Ringen steht er in der Mitte, der Sand formt ihn.
   Alles steht im Feld m.Z (sichere Zone, goldener Schnitt), Name und Titel oben daran. */

/* ---- Saiten: ein Feld aus Saiten, eine je Halbton, tiefe dicker. Töne laufen von rechts zum Anschlag und bringen ihre Saite zum Schwingen.
   Jede Zeile drückt die Saiten an einer anderen Stelle auseinander und steht dazwischen. ---- */
ST_STIL.blatt=m=>{const{c,D,t,u,P}=m,g=P.g,[x,y,w,h]=m.marke('links'),dr=!D.saiten.length,L=dr?['hat','snare','kick'].flatMap((k,i)=>(D.hits[k]||[]).map(n=>({...n,k:[22,13,4][i]}))):D.toene,lo=dr?0:D.lo,n=dr?28:D.hi-D.lo+1,dz=h/n,xa=x+w/ST_PHI,sek=(D.takt||2)*(m.quer?1:.75),ki=m.schlag('kick',.1),z=m.zeile();
 // Platz für die Zeile: wo sie steht, wechselt mit jeder Zeile
 let T=null,auf=0;if(z){const S=m.satzSerif(z.w.map(q=>q.x),w*.72,h*.34,(m.quer?150:138)*u);if(S){T=S;T.yc=y+h*[.382,.66,.5,.3,.618][z.i%5];T.hh=S.h/2+(m.quer?18:38)*u;T.yc=T.hh*5.2>h?y+h/2:stKl(T.yc,y+T.hh*2.6,y+h-T.hh*2.6);T.b=Math.max(...S.R.map(r=>{const q=r[r.length-1];return q.X+q.b}));auf=m.feder(t-z.s+.12,.07,1.3)*m.sanft((z.bis-t)/.14)}}
 const mx=x+w/2,qb=T?Math.pow(stKl(T.b/w,0,.8),3.4):0,bieg=X=>(1-Math.pow(Math.min(1,Math.abs(X-mx)/(w/2)),3.4))/(1-qb*.75),ruhe=(Y,X)=>{if(!T||auf<=0)return Y;const d=Y-T.yc,R=d<0?T.yc-y:y+h-T.yc,k=1-Math.abs(d)/R;return k<=0?Y:Y+(d<0?-1:1)*Math.min(T.hh*auf*bieg(X),R*.47)*k*k};
 for(let i=0;i<n;i++){const k=lo+i,Y=y+h-(i+.5)*dz,tief=1-i/n,dick=1+2.2*tief*tief;let e=0,a=0;for(const q of L){if(q.k!==k)continue;const b=t-q.t;if(b<0)break;if(b>q.l+2.4)continue;const v=m.huelle(q,.55)*q.v;if(v>e){e=v;a=b}}
  const f=1+(i*5+2)%4,A=stKl(dz*1.5,20*u,60*u)*e*(.3+.7*m.vs)*(1+.12*Math.cos(2*Math.PI*6*a)*m.vs)+ki*1.6*m.V*tief,N=80,weg=o=>{for(let j=0;j<=N;j++){const p=j/N,X=x+p*w,yy=ruhe(Y,X)+A*o*Math.sin(Math.PI*f*p);j?c.lineTo(X,yy):c.moveTo(X,yy)}},zug=(o,al,b,fa)=>{c.globalAlpha=al;c.strokeStyle=fa;c.lineWidth=Math.max(.7,b*u);c.beginPath();weg(o);c.stroke()};
  if(e<.03)zug(1,1,dick,g(.3+.25*tief));
  else{const fa=stMisch(g(.5),P.akz,stKl(e*4));for(let j=0;j<9;j++)zug(Math.cos(Math.PI*j/8),.16+.34*stKl(e*1.4),1.1,fa);zug(Math.cos(2*Math.PI*9*a),1,dick+1.6,fa)}c.globalAlpha=1}
 // ankommende Töne gleiten auf ihrer Saite bis zum Anschlag
 for(const q of L){const X=xa+(q.t-t)*(x+w-xa)/sek;if(X>x+w)continue;const X1=Math.min(x+w,xa+(q.t+Math.max(.06,q.l)-t)*(x+w-xa)/sek-4*u),X0=Math.max(xa,X);if(X1<=X0)continue;const i=q.k-lo;if(i<0||i>=n)continue;const Y=y+h-(i+.5)*dz,an=q.t<=t;c.strokeStyle=an?P.akz:P.ink;c.lineWidth=stKl(dz*.36,6*u,11*u);c.lineCap='round';c.globalAlpha=stKl((x+w-X0)/(50*u));c.beginPath();for(let j=0;j<=10;j++){const X=X0+(X1-X0)*j/10;j?c.lineTo(X,ruhe(Y,X)):c.moveTo(X,ruhe(Y,X))}c.stroke();c.globalAlpha=1;c.lineCap='butt'}
 if(T){const aus=m.sanft((z.bis-t)/.12);let Y=T.yc-T.h/2+T.la*.76;T.R.forEach(R=>{const q=R[R.length-1],X=mx-(q.X+q.b)/2;R.forEach(q=>{const a=t-z.w[q.i].t;if(a<-.03)return;c.globalAlpha=m.sanft((a+.03)/.08)*aus;m.serif(T.px);m.s(q.x,X+q.X,Y+m.vib(a,11,.13)*T.px/u*.07,stMisch(P.akz,P.ink,m.sanft((a-.1)/.45)))});Y+=T.la});c.globalAlpha=1}
 m.korn(.035)};

/* ---- Ringe: vierzehnmal je Sekunde entsteht in der Mitte ein Ring und läuft nach außen, wie Jahresringe eines Baums. Stille = Kreis. Jeder Ton biegt ihn:
   je reiner das Intervall zum Grundton, desto weniger Bögen (Quinte drei, Quarte vier, große Terz fünf …), der Bass drückt ihn oval. ---- */
const ST_IV=[2,11,9,6,5,4,10,3,8,6,7,9],ST_RT=14;
function stGrundton(D){if(D.grund==null){const z=new Float32Array(12);D.toene.forEach(n=>z[n.k%12]+=n.l*(n.r==='bass'?2:1));let b=0;for(let i=1;i<12;i++)if(z[i]>z[b])b=i;D.grund=b}return D.grund}
// Form eines Rings, der zur Zeit s/ST_RT entstanden ist: [[Bögen, Stärke, Drehung], …] und wie laut es dabei war
function stRing(D,s){const M=D.rin||(D.rin=new Map());let r=M.get(s);if(r)return r;const T=s/ST_RT,g=stGrundton(D),Z=new Map();let la=0;for(const n of D.toene){const a=T-n.t;if(a<0)break;if(a>n.l+1.2)continue;const e=(1-Math.exp(-a/.07))*(a<n.l?.55+.45*Math.exp(-a/.3):(.55+.45*Math.exp(-n.l/.3))*Math.exp(-(a-n.l)/.22))*n.v;if(e<.01)continue;const b=n.r==='bass',f=b?2:ST_IV[((n.k-g)%12+12)%12];Z.set(f,Math.max(Z.get(f)||0,e*(b?.8:1)));la=Math.max(la,e)}
 let ki=0;for(const h of D.hits.kick){const a=T-h.t;if(a<-.5/ST_RT)continue;if(a>=.5/ST_RT)break;ki=Math.max(ki,h.v)}
 const L=[...Z].sort((a,b)=>b[1]-a[1]).slice(0,3),su=L.reduce((a,q)=>a+q[1],0);r={f:L.map(([n,e])=>[n,.2*e/Math.max(1,su)*Math.pow(3/Math.max(3,n),.55),(T+D.start)*.5+n]),la,ki};if(M.size>900)M.delete(M.keys().next().value);M.set(s,r);return r}
ST_STIL.koerper=m=>{const{c,D,t,u,P,O,Z}=m,rx=Math.min(Z.w,Z.h)/2-(m.quer?0:0)*u,ry=m.hoch?rx*1.3:rx,mx=Z.x+Z.w/2,my=Z.y+(m.hoch?Z.h*.47:Z.h/2),dau=5.2,G=m.gruppe(9),auf=m.offen(.35),rand=.85,R0=.07+auf*.36,s1=Math.floor(t*ST_RT),n=Math.floor(dau*ST_RT),N=260,Li=-2.2;
 for(let i=n;i>=0;i--){const s=s1-i,a=t-s/ST_RT,p=a/dau;if(p>=1)continue;const r=stRing(D,s),R=R0+(rand-R0)*Math.pow(p,.86),nah=(.25+.75*m.sanft((R-R0)/.22))*(1-.5*m.sanft((R-.5)/.35)),vi=m.vs*.05*Math.exp(-a/.35)*Math.sin(2*Math.PI*6*a)*r.la,jung=Math.exp(-((a/.8)**2))*stKl(r.la*2),dick=(r.ki?6.4:3.3)*u,A=[],B=[];
  // wie graviert: Der Strich wird dick, wo die Flanke vom Licht weg zeigt, und dünn, wo sie im Licht liegt
  for(let k=0;k<N;k++){const w=k/N*2*Math.PI;let v=1+vi*nah,dv=0;for(const[f,e,ph]of r.f){v+=.62*nah*e*Math.cos(f*w+ph);dv-=.62*nah*e*f*Math.sin(f*w+ph)}const li=.5-.5*Math.cos(w-Li-Math.atan(dv*1.6)),d=dick*(.24+.95*li*li),ax=Math.cos(w),ay=Math.sin(w),X=ax*R*v*rx,Y=ay*R*v*ry;A.push([mx+X+ax*d/2,my+Y+ay*d/2]);B.push([mx+X-ax*d/2,my+Y-ay*d/2])}
  c.globalAlpha=m.sanft(a*ST_RT*1.2)*m.sanft((1-p)/.12)*(r.ki?1:.6+.4*stKl(r.la));c.fillStyle=stMisch(P.ink,P.akz,jung);c.beginPath();for(const L of[A,B]){L.forEach((q,k)=>k?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath()}c.fill('evenodd')}
 c.globalAlpha=1;
 // Name und Titel liegen als Bogen oben auf dem äußersten Ring, wie auf dem Etikett einer Platte
 const px=36*u,ein=[[O.name||'',0],[O.titel||'',1]].filter(q=>q[0]);if(ein.length){const RX=rx-px*.8,RY=ry-px*.8,M=720,W=[0];for(let i=1;i<=M;i++){const a=2*Math.PI*(i-1)/M,b=2*Math.PI*i/M;W.push(W[i-1]+Math.hypot(RX*(Math.cos(b)-Math.cos(a)),RY*(Math.sin(b)-Math.sin(a))))}const U=W[M],F=q=>q?m.serif(px*1.16):m.schrift(px,600),sp=3*u,br=ein.map(([x,q])=>{F(q);return[...x].map(b=>c.measureText(b).width+sp)}),lang=br.reduce((a,b)=>a+b.reduce((p,q)=>p+q,0),0),lu=px*.5;
  let s=U-(lang+lu*(ein.length-1))/2,j=0;c.textAlign='center';ein.forEach(([x,q],e)=>{F(q);c.fillStyle=q?P.g(.72):P.ink;[...x].forEach((b,i)=>{const l=(s+br[e][i]/2)%U;j=0;let h=M;while(h-j>1){const o=j+h>>1;W[o]<=l?j=o:h=o}const w=2*Math.PI*(j+(l-W[j])/(W[j+1]-W[j]))/M-Math.PI/2,X=RX*Math.cos(w),Y=RY*Math.sin(w);c.save();c.translate(mx+X,my+Y);c.rotate(Math.atan2(RY*Math.cos(w),-RX*Math.sin(w)));c.fillText(b,0,px*.35);c.restore();s+=br[e][i]});s+=lu})}
 // das gesungene Wort in der Mitte
 if(G){const ww=2*rx*R0*.8,S=m.satz(G.ws.map(q=>q.x),ww,2*ry*R0*.62,150*u,600,.98);if(S){const aus=m.sanft((G.bis-t)/.05);let Y=my-S.h/2+S.la*.82;S.R.forEach(R=>{const e=R[R.length-1],X=mx-(e.X+e.b)/2;R.forEach(q=>{const a=t-G.ws[q.i].t;if(a<-.02)return;m.schrift(S.px,600);c.globalAlpha=m.sanft((a+.02)/.06)*aus;m.s(q.x,X+q.X,Y+m.vib(a,13,.11)*S.px/u*.05,P.ink)});Y+=S.la});c.globalAlpha=1}}
 m.korn(.035)};

/* ---- Sand: Klangfiguren. Jeder Ton regt die Platte mit seinem Muster an, die Körner wandern dorthin, wo sie ruhig ist; Schläge werfen sie hoch.
   Wird gesungen, rieseln Körner zu den Buchstaben des Worts zusammen und danach zurück in die Figur. ---- */
// nur gerade Zahlen: dann ist jede Figur und jede Mischung um die Mitte gespiegelt, ein Ornament statt eines Labyrinths
const stModen=(()=>{const L=[];for(let a=2;a<14;a+=2)for(let b=a+2;b<16;b+=2)L.push([a,b]);return L.sort((p,q)=>p[0]**2+p[1]**2-q[0]**2-q[1]**2)})(),ST_SG=288;let stSF=null,stSB={};
ST_STIL.sand=m=>{const{c,D,t,W,H,u,P}=m,g=P.g,quer=m.quer,N=ST_SG,f=stSF||(stSF={f:new Float32Array(N*N),c:new Float32Array(N*16)});if(!stSF.ok){for(let k=0;k<16;k++)for(let i=0;i<N;i++)f.c[k*N+i]=Math.cos(Math.PI*k*(i+.5)/N);stSF.ok=1}
 const TE=m.marke('weit'),[X0,Y0,gb,gh]=TE,gr=Math.max(gb,gh/(m.hoch?1.62:1)),vx=(gr-gb)/2,vy=(gh-gr)/2,z=m.zeile(),
 // klingende Töne mit langem Nachhall, damit die Figuren ineinander übergehen
 A=new Map();D.toene.forEach(n=>{const a=t-n.t;if(a<0||a>n.l+3)return;const e=(1-Math.exp(-a/.05))*(a<n.l?1:Math.exp(-(a-n.l)/.5))*n.v*(n.r==='bass'?.8:1);if(e>.01)A.set(n.k,Math.max(A.get(n.k)||0,e))});
 const L=[...A].sort((a,b)=>b[1]-a[1]).slice(0,3).map(q=>[q[0],q[1]**2]);let su=0;L.forEach(q=>su+=q[1]*q[1]);su=Math.sqrt(su);const G=f.f,sp=stKl((D.hi-D.lo)/1,24,60),grund=.06/(su+.06);G.fill(0);
 const dazu=(a,b,s,v)=>{const Ca=a*N,Cb=b*N,q=f.c;for(let j=0;j<N;j++){const cb=q[Cb+j]*v,ca=q[Ca+j]*v*s,o=j*N;for(let i=0;i<N;i++)G[o+i]+=q[Ca+i]*cb+q[Cb+i]*ca}};
 L.forEach(([k,e])=>{const i=Math.round(stKl((k-D.lo)/sp)*12),M=stModen[i];dazu(M[0],M[1],k%2?1:-1,e/(su+.06))});dazu(2,4,1,grund);
 // Buchstaben: Punkte in der Tinte jedes Worts, je Zeile einmal gerechnet und gemerkt
 let B=null;if(z){const k=z.i+'/'+W+'x'+H+'/'+z.w.map(q=>q.x).join(' ');if(stSB.k!==k){stSB={k,p:null};const S=m.satz(z.w.map(q=>q.x),gb*.86,gh*.42,(quer?210:190)*u,800,.94);if(S){const cv=stLein(stSB.cv=document.createElement('canvas'),W,H),q=cv.getContext('2d',{willReadFrequently:true}),yc=Y0+gh*[.5,.382,.618][z.i%3],O=[],K=[];let Y=yc-S.h/2+S.la*.8;S.R.forEach(R=>{const e=R[R.length-1],X=X0+(gb-e.X-e.b)/2;R.forEach(w=>{q.clearRect(0,0,W,H);q.font=c.font;q.fillStyle='#000';q.font='800 '+S.px+"px 'rgt-text','Helvetica Neue',Arial,sans-serif";q.fillText(w.x,X+w.X,Y);const ax=Math.max(0,X+w.X-4|0),ay=Math.max(0,Y-S.px|0),bw=Math.min(W-ax,w.b+8|0),bh=Math.min(H-ay,S.px*1.3|0),I=q.getImageData(ax,ay,bw,bh).data;for(let j=0;j<bh;j++)for(let i=0;i<bw;i++)if(I[(j*bw+i)*4+3]>120)O.push(ax+i,ay+j,w.i)});K.push([X+(e.X+e.b)/2,Y-S.px*.3,(e.X+e.b)/2,S.px*.36,z.w[R[0].i].t]);Y+=S.la});stSB.p=Float32Array.from(O);stSB.K=K}}if(stSB.p&&stSB.p.length)B=stSB}
 const nB=B?B.p.length/3:0,TB=B?z.w.map(q=>q.t):[],ausB=B?m.sanft((z.bis-t)/.16):0,zNr=B?z.i*331:0,KZ=B?B.K.map(k=>[...k.slice(0,4),m.sanft((t-k[4]+.12)/.22)*ausB]).filter(k=>k[4]>0):[],s2=95*u;
 const F=stStaub(W,H,true),anz=quer?130000:150000,ink=stRgb(P.ink),ak=stRgb(P.akz),ki=m.letzt(D.hits.kick),sn=m.letzt(D.hits.snare),wurf=(ki?ki.v*m.stoss(t-ki.t,.11):0)*.035+(sn?sn.v*m.stoss(t-sn.t,.09):0)*.02,un=.0032+.004*stKl(su)*m.vs,takt60=Math.floor((t+D.start)*60),Zt=(takt60*7919)&262143,s=gr/N,k0=.62*(gb*gh/(810*1230*u*u))*u*u*(150000/anz);
 for(let i=0;i<anz;i++){const u0=stZ[i],v0=stZ[(i*3+77777)&262143];let x=(vx+u0*gb)/s,y=(v0*gh-vy)/s;const ky=y<0?-1:y>N?1:0;if(ky<0)y=-y;else if(ky>0)y=2*N-y;const x00=x,y00=y;
  for(let r=0;r<7;r++){let a=x|0,b=y|0;if(a<1)a=1;else if(a>N-2)a=N-2;if(b<1)b=1;else if(b>N-2)b=N-2;const o=b*N+a,v=G[o]+(x-a)*(G[o+1]-G[o])+(y-b)*(G[o+N]-G[o]),dx=(G[o+1]-G[o-1])*.5,dy=(G[o+N]-G[o-N])*.5,n=dx*dx+dy*dy+4e-5;let q=v/n*.55;const l=q*Math.sqrt(n);if(l>5)q*=5/l;else if(l<-5)q*=-5/l;x-=dx*q;y-=dy*q}
  if(x<0)x=-x;if(y<0)y=-y;if(x>N)x=2*N-x;if(y>N)y=2*N-y;if(ky<0)y=-y;else if(ky>0)y=2*N-y;
  // Reste, die liegen bleiben, und das Zittern der Körner
  const z=stZ[(i*5+13)&262143];if(z>.93){x=x*.25+x00*.75;y=y*.25+(ky<0?-y00:ky>0?2*N-y00:y00)*.75}const a=stZ[(i+Zt)&262143]*6.2832,b=stZ[(i*11+5)&262143],w=stZ[(i*13+9)&262143],e=(un*(.35+1.5*b*b)+wurf*w*w*2.4)*N,h=wurf*w*w*N*1.3;x+=Math.cos(a)*e*b+(z-.5)*1.5;y+=Math.sin(a)*e*b+(w-.5)*1.5-h;
  let PX=X0-vx+x*s,PY=Y0+vy+y*s,ge=1;const akz=i%23===0;
  if(B){const o=((i*7+zNr)%5<2)?((stZ[(i*17+5)&262143]*nB)|0)*3:-1;let p=0;if(o>=0){const a1=t-TB[B.p[o+2]]+.08-stZ[(i*19+3)&262143]*.1;p=m.sanft(a1/.2)*ausB}
   if(p>0){const zi=(.8+wurf*60*w*w)*u;PX+=(B.p[o]+Math.cos(a)*zi-PX)*p;PY+=(B.p[o+1]+Math.sin(a)*zi-h*s*.5-PY)*p;ge=1+p*.9}
   if(p<1){let f=1;for(const k of KZ){const dx=Math.max(0,Math.abs(PX-k[0])-k[2]),dy=Math.max(0,Math.abs(PY-k[1])-k[3]),d=dx*dx+dy*dy;if(d<s2*s2)f=Math.min(f,1-k[4]*m.sanft(1.18-Math.sqrt(d)/s2))}ge*=1-(1-p)*(1-f)}}
  const S1=m.saum(PX,PY,TE,18*u);if(S1<=0||ge<.03)continue;const q=akz?ak:ink;F.pf(PX,PY,k0*ge*S1*(akz?1.5:.55+.9*b),q[0],q[1],q[2])}
 F.fertig(c,P.ink,P.dunkel?2.9:2.1);
 m.korn(.04)};
