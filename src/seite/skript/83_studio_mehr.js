/* ---------- v2.77: Tech-Video – Saiten, Ringe, Sand ----------
   Ein Motiv je Stil, sonst nichts: Was man in der ersten Sekunde sieht, ist der ganze Stil. Alles steht im Feld m.Z (sichere Zone, goldener Schnitt).
   Saiten: die Töne kommen von rechts, treffen auf den Steg und bringen ihre Saite zum Schwingen. Ringe: der Song wächst als Jahresringe aus der Mitte.
   Sand: Klangfiguren nach Chladni, Körner sammeln sich dort, wo die Platte stillsteht. */

/* ---- Saiten: je vorkommender Tonhöhe eine. Links vom Steg schwingt sie, rechts kommen die Töne an ---- */
ST_STIL.blatt=m=>{const{c,D,t,u,P}=m,g=P.g,{m:[x,y,w,h],t:tb}=m.teile(),dr=!D.saiten.length,L=dr?['hat','snare','kick'].flatMap((k,i)=>(D.hits[k]||[]).map(n=>({...n,k:9-i}))):D.toene,S=dr?[7,8,9]:D.saiten,n=S.length,dz=h/n,xs=x+w/ST_PHI,sek=(D.takt||2)*(m.quer?1:.75),X=s=>xs+(s-t)*(x+w-xs)/sek,ki=m.schlag('kick',.1);
 S.forEach((k,i)=>{const Y=y+h-(i+.5)*dz;let e=0,a=0;for(const q of L){if(q.k!==k)continue;const b=t-q.t;if(b<0)break;if(b>q.l+2.4)continue;const v=m.huelle(q,.55)*q.v;if(v>e){e=v;a=b}}
  // Ruhelage, rechts vom Steg ganz leise
  m.linie(xs,Y,x+w,Y,g(.16),1);
  const f=1+(i*5+2)%4,A=stKl(dz*.9,16*u,74*u)*e*(.35+.65*m.vs)*(1+.12*Math.cos(2*Math.PI*6*a)*m.vs)+(dr?0:ki*2*m.V);
  if(A<.6*u)m.linie(x,Y,xs,Y,g(.38),1.2);
  else{ // stehende Welle wie unter dem Stroboskop: Bauch und Knoten, elf Lagen
   const N=11,zug=(o,al,b)=>{c.globalAlpha=al;c.lineWidth=Math.max(.7,b*u);c.beginPath();for(let j=0;j<=96;j++){const p=j/96,s=Math.sin(Math.PI*f*p),yy=Y+A*o*s;j?c.lineTo(x+p*(xs-x),yy):c.moveTo(x,yy)}c.stroke()};c.strokeStyle=e>.04?stMisch(g(.38),P.akz,stKl(e*3)):g(.38);for(let j=0;j<N;j++)zug(Math.cos(Math.PI*j/(N-1)),.2+.4*stKl(e*1.4),1.1);zug(Math.cos(2*Math.PI*9*a),.95,2.2);c.globalAlpha=1}});
 // ankommende Töne, am rechten Rand blenden sie ein; was klingt, liegt obenauf
 for(const an of[0,1])for(const q of L){if((q.t<=t?1:0)!==an)continue;const a=Math.max(xs,X(q.t)),b=Math.min(x+w,X(q.t+Math.max(.05,q.l))-3*u);if(b<=a||q.t>t+sek)continue;const i=S.indexOf(q.k);if(i<0)continue;const Y=y+h-(i+.5)*dz,hh=stKl(dz*.2,4*u,9*u);c.globalAlpha=stKl((x+w-a)/(60*u));m.r(a,Y-hh/2,b-a,hh,q.t<=t?P.akz:P.ink);c.globalAlpha=1}
 m.linie(xs,y,xs,y+h,P.ink,2+3*ki);m.schild(tb);m.korn(.03)};

/* ---- Ringe: vierzehnmal je Sekunde entsteht in der Mitte ein Ring und läuft nach außen, wie Jahresringe eines Baums. Stille = Kreis. Jeder Ton biegt ihn:
   je reiner das Intervall zum Grundton, desto weniger Bögen (Quinte drei, Quarte vier, große Terz fünf …), der Bass drückt ihn oval. ---- */
const ST_IV=[2,11,9,6,5,4,10,3,8,6,7,9],ST_RT=14;
function stGrundton(D){if(D.grund==null){const z=new Float32Array(12);D.toene.forEach(n=>z[n.k%12]+=n.l*(n.r==='bass'?2:1));let b=0;for(let i=1;i<12;i++)if(z[i]>z[b])b=i;D.grund=b}return D.grund}
// Form eines Rings, der zur Zeit s/ST_RT entstanden ist: [[Bögen, Stärke, Drehung], …] und wie laut es dabei war
function stRing(D,s){const M=D.rin||(D.rin=new Map());let r=M.get(s);if(r)return r;const T=s/ST_RT,g=stGrundton(D),Z=new Map();let la=0;for(const n of D.toene){const a=T-n.t;if(a<0)break;if(a>n.l+1.2)continue;const e=(1-Math.exp(-a/.07))*(a<n.l?.55+.45*Math.exp(-a/.3):(.55+.45*Math.exp(-n.l/.3))*Math.exp(-(a-n.l)/.22))*n.v;if(e<.01)continue;const b=n.r==='bass',f=b?2:ST_IV[((n.k-g)%12+12)%12];Z.set(f,Math.max(Z.get(f)||0,e*(b?.8:1)));la=Math.max(la,e)}
 let ki=0;for(const h of D.hits.kick){const a=T-h.t;if(a<-.5/ST_RT)continue;if(a>=.5/ST_RT)break;ki=Math.max(ki,h.v)}
 const L=[...Z].sort((a,b)=>b[1]-a[1]).slice(0,3),su=L.reduce((a,q)=>a+q[1],0);r={f:L.map(([n,e])=>[n,.2*e/Math.max(1,su)*Math.pow(3/Math.max(3,n),.55),(T+D.start)*.5+n]),la,ki};if(M.size>900)M.delete(M.keys().next().value);M.set(s,r);return r}
ST_STIL.koerper=m=>{const{c,D,t,u,P}=m,{m:[X,Y,q],t:tb}=m.teile(true),mx=X+q/2,my=Y+q/2,dau=4.6,R1=q*.455,R0=q*.045,s1=Math.floor(t*ST_RT),n=Math.floor(dau*ST_RT),N=300;
 for(let i=n;i>=0;i--){const s=s1-i,a=t-s/ST_RT,p=a/dau;if(p>=1)continue;const r=stRing(D,s),R=R0+(R1-R0)*Math.pow(p,.86),vi=m.vs*.05*Math.exp(-a/.35)*Math.sin(2*Math.PI*6*a)*r.la,jung=Math.exp(-((a/.75)**2))*stKl(r.la*2);
  c.beginPath();for(let k=0;k<N;k++){const w=k/N*2*Math.PI;let v=1+vi;for(const[f,e,ph]of r.f)v+=e*Math.cos(f*w+ph);const x=mx+Math.cos(w)*R*v,y=my+Math.sin(w)*R*v;k?c.lineTo(x,y):c.moveTo(x,y)}c.closePath();
  c.globalAlpha=m.sanft(a*ST_RT*1.2)*m.sanft((1-p)/.3)*(r.ki?1:.45+.5*stKl(r.la));c.strokeStyle=stMisch(P.ink,P.akz,jung);c.lineWidth=Math.max(.8,(r.ki?3.4:1.5)*u);c.stroke()}
 c.globalAlpha=1;m.schild(tb);m.korn(.03)};

/* ---- Sand: Klangfiguren. Jeder Ton regt die Platte mit seinem Muster an, die Körner wandern dorthin, wo sie ruhig ist; Schläge werfen sie hoch. ---- */
// nur gerade Zahlen: dann ist jede Figur und jede Mischung um die Mitte gespiegelt, ein Ornament statt eines Labyrinths
const stModen=(()=>{const L=[];for(let a=2;a<14;a+=2)for(let b=a+2;b<16;b+=2)L.push([a,b]);return L.sort((p,q)=>p[0]**2+p[1]**2-q[0]**2-q[1]**2)})(),ST_SG=288;let stSF=null;
ST_STIL.sand=m=>{const{c,D,t,W,H,u,P}=m,g=P.g,quer=m.quer,N=ST_SG,f=stSF||(stSF={f:new Float32Array(N*N),c:new Float32Array(N*16)});if(!stSF.ok){for(let k=0;k<16;k++)for(let i=0;i<N;i++)f.c[k*N+i]=Math.cos(Math.PI*k*(i+.5)/N);stSF.ok=1}
 const TE=m.teile(true),[X0,Y0,gr]=TE.m,
 // klingende Töne mit langem Nachhall, damit die Figuren ineinander übergehen
 A=new Map();D.toene.forEach(n=>{const a=t-n.t;if(a<0||a>n.l+3)return;const e=(1-Math.exp(-a/.05))*(a<n.l?1:Math.exp(-(a-n.l)/.5))*n.v*(n.r==='bass'?.8:1);if(e>.01)A.set(n.k,Math.max(A.get(n.k)||0,e))});
 const L=[...A].sort((a,b)=>b[1]-a[1]).slice(0,3).map(q=>[q[0],q[1]**2]);let su=0;L.forEach(q=>su+=q[1]*q[1]);su=Math.sqrt(su);const G=f.f,sp=stKl((D.hi-D.lo)/1,24,60),grund=.06/(su+.06);G.fill(0);
 const dazu=(a,b,s,v)=>{const Ca=a*N,Cb=b*N,q=f.c;for(let j=0;j<N;j++){const cb=q[Cb+j]*v,ca=q[Ca+j]*v*s,o=j*N;for(let i=0;i<N;i++)G[o+i]+=q[Ca+i]*cb+q[Cb+i]*ca}};
 L.forEach(([k,e])=>{const i=Math.round(stKl((k-D.lo)/sp)*12),M=stModen[i];dazu(M[0],M[1],k%2?1:-1,e/(su+.06))});dazu(2,4,1,grund);
 const F=stStaub(W,H,true),anz=Math.round(105000*(quer?.8:1)),ink=stRgb(P.ink),ak=stRgb(P.akz),ki=m.letzt(D.hits.kick),sn=m.letzt(D.hits.snare),wurf=(ki?ki.v*m.stoss(t-ki.t,.11):0)*.035+(sn?sn.v*m.stoss(t-sn.t,.09):0)*.02,un=.0032+.004*stKl(su)*m.vs,takt60=Math.floor((t+D.start)*60),Zt=(takt60*7919)&262143,s=gr/N,k0=.5*(gr/(900*u))**2*u*u;
 for(let i=0;i<anz;i++){let x=stZ[i]*N,y=stZ[(i*3+77777)&262143]*N;const x00=x,y00=y;
  for(let r=0;r<7;r++){let a=x|0,b=y|0;if(a<1)a=1;else if(a>N-2)a=N-2;if(b<1)b=1;else if(b>N-2)b=N-2;const o=b*N+a,v=G[o]+(x-a)*(G[o+1]-G[o])+(y-b)*(G[o+N]-G[o]),dx=(G[o+1]-G[o-1])*.5,dy=(G[o+N]-G[o-N])*.5,n=dx*dx+dy*dy+4e-5;let q=v/n*.55;const l=q*Math.sqrt(n);if(l>5)q*=5/l;else if(l<-5)q*=-5/l;x-=dx*q;y-=dy*q}
  if(x<0)x=-x;if(y<0)y=-y;if(x>N)x=2*N-x;if(y>N)y=2*N-y;
  // Reste, die liegen bleiben, und das Zittern der Körner
  const z=stZ[(i*5+13)&262143];if(z>.93){x=x*.25+x00*.75;y=y*.25+y00*.75}const a=stZ[(i+Zt)&262143]*6.2832,b=stZ[(i*11+5)&262143],w=stZ[(i*13+9)&262143],e=(un*(.35+1.5*b*b)+wurf*w*w*2.4)*N,h=wurf*w*w*N*1.3;x+=Math.cos(a)*e*b+(z-.5)*1.5;y+=Math.sin(a)*e*b+(w-.5)*1.5-h;
  const akz=i%23===0,q=akz?ak:ink;F.pf(X0+x*s,Y0+y*s,k0*(akz?1.5:.55+.9*b),q[0],q[1],q[2])}
 F.fertig(c,P.ink,P.dunkel?2.9:2.1);
 m.schild(TE.t);m.korn(.04)};
