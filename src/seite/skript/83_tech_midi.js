/* ---------- v2.84: Tech-Video – Midi-Art ----------
   Das klassische MIDI-Bild, in viele Formen gebogen. Eine Form ist nur eine Abbildung: Zeit und Tonhöhe → Ort im Bild. Töne, Taktstriche, Schläge, Tonspur und Abspiellinie laufen
   alle durch dieselbe Abbildung, deshalb passt immer alles zusammen und zwei Formen lassen sich ineinander verformen. Der Strich entscheidet, woraus ein Ton besteht.
   Form: f(E, z, p, n, q) → [x, y, Größe, Deckkraft]; z = Zeit, p = Tonhöhe 0 … 1, n = der Ton (oder nichts), q = Stelle im Ton 0 … 1.
   E = Bild: {x, y, w, h} Feld, {VW, VH} Bild in Punkten, phi(z) = Stelle im Abschnitt 0 … 1, dt(z) = Sekunden bis zum Anschlag, T = Takt */
const MI_PI=Math.PI,miPol=(E,a,r)=>[E.x+E.w/2+Math.sin(a)*r,E.y+E.h/2-Math.cos(a)*r];
const MI_FORM={
 // Fluss: die Töne ziehen durchs Bild, bei Jetzt schlagen sie an
 fluss:{n:'Fluss',f:(E,z,p)=>{const d=E.dt(z)/(E.T*1.25),r=E.ri,l=r[0]?E.VW:E.VH,a=.5+(d*.62-.10)*(r[0]?-r[0]:-r[1]),A=stKl((1.55-Math.abs(d))*3);return r[0]?[a*l,E.y+E.h*(1-p),1,A]:[E.x+E.w*p,a*l,1,A]}},
 kreis:{n:'Kreis',steht:1,voll:1,mitte:.40,f:(E,z,p)=>{const R=Math.min(E.w,E.h)/2,a=E.phi(z)*2*MI_PI*E.sinn+E.dreh;return[...miPol(E,a,R*(.50+.50*p)),1,1]}},
 // Notenblatt: vier Reihen untereinander, unter jeder läuft der Text mit
 blatt:{n:'Blatt',steht:1,voll:1,f:(E,z,p)=>{const v=stKl(E.phi(z),0,.99999)*E.reihen,r=Math.floor(v),h=E.h/E.reihen;return[E.x+(v-r)*E.w,E.y+h*(r+.70-p*.62),1,1,r]}},
 spirale:{n:'Spirale',steht:1,f:(E,z,p)=>{const R=Math.min(E.w,E.h)/2,v=E.phi(z),a=v*6*MI_PI*E.sinn+E.dreh;return[...miPol(E,a,R*(.16+.60*v+.215*p)),.8,1]}},
 strahlen:{n:'Strahlen',steht:1,voll:1,mitte:.38,f:(E,z,p,n,q)=>{const R=Math.min(E.w,E.h)/2,a=E.phi(n?n.t:z)*2*MI_PI*E.sinn+E.dreh,r=n?.48+.36*p+(q||0)*Math.min(.32,.05+n.l*.22):.48+.52*p;return[...miPol(E,a,R*r),1,1]}},
 // Ausbruch: jeder Ton schießt aus der Mitte hinaus
 stern:{n:'Ausbruch',voll:1,mitte:.37,vorbei:1,f:(E,z,p)=>{const d=-E.dt(z),R=Math.min(E.w,E.h)/2,g=Math.hypot(E.VW,E.VH)/2,r=R*.42+Math.max(0,d)*g/(E.T*.9),a=p*2*MI_PI*E.sinn+E.dreh*2;return[...miPol(E,a,r),.6+.8*stKl(d/E.T),d<0?0:stKl((E.T*1.3-d)/.6)]}},
 tunnel:{n:'Tunnel',voll:1,mitte:.52,f:(E,z,p)=>{const d=E.dt(z)*E.vor/E.T,s=1/(.30+Math.max(-.22,d)*.95+.70),R=Math.hypot(E.VW,E.VH)*.36,a=p*2*MI_PI+E.dreh*2;return[...miPol(E,a,R*s*(E.VW>E.VH*1.3?1.05:1)),s,stKl((d+.22)*6)*stKl((2.9-d)/1.6)]}},
 landschaft:{n:'Landschaft',boden:1,f:(E,z,p)=>{const d=E.dt(z)*E.vor/E.T,s=1/(1+Math.max(-.30,d)*1.05),ho=E.VH*.40;return[E.VW/2+(p-.5+E.neig*d*.12)*E.VW*1.35*s,ho+(E.VH*.83-ho)*s,s,stKl((d+.30)*5)*stKl((3.6-d)/2)]}},
 // Bögen: jeder Ton spannt sich bis zu seinem nächsten Auftritt
 boegen:{n:'Bögen',steht:1,f:(E,z,p,n,q)=>{const Y=E.y+E.h*.56;if(!n)return[E.x+E.phi(z)*E.w,Y+(p-.5)*-E.h*.10,1,1];const a=E.phi(n.t),b=Math.min(1,E.phi(n.bis||n.t+n.l)),w=(b-a)*E.w,o=n.r==='bass'||n.r==='drums'?-1:1,h=Math.min(w*.5,E.h*(o>0?.54:.42))*(.72+.28*p);return[E.x+a*E.w+w*(.5-.5*Math.cos(MI_PI*q)),Y-o*h*Math.sin(MI_PI*q),.75,1]}},
 kugel:{n:'Kugel',steht:1,f:(E,z,p)=>{const R=Math.min(E.w,E.h)*.5,a=(E.phi(z)-E.phi(E.t))*2*MI_PI*E.sinn+.25*Math.sin(E.t*.3),b=(p-.5)*2.25,ki=.32+.1*Math.sin(E.t*.23),x=Math.cos(b)*Math.sin(a),y0=Math.sin(b),z0=Math.cos(b)*Math.cos(a),y=y0*Math.cos(ki)-z0*Math.sin(ki)*-1*-1,zz=z0*Math.cos(ki)+y0*Math.sin(ki),s=1/(1-.20*zz);return[E.x+E.w/2+x*R*s*.86,E.y+E.h/2-y*R*s*.86,s*.8,.16+.84*stKl(zz*2.2+.5)]}},
 helix:{n:'Helix',f:(E,z,p)=>{const d=E.dt(z)/E.T,l=E.ri[0]?E.VW:E.VH,Q=(E.ri[0]?E.h:E.w)*.46,a=d*2.6+p*2*MI_PI+E.t*.5,s=1/(1-.28*Math.cos(a)),v=.5-(d*.44)*(E.ri[0]||E.ri[1]),A=(.20+.80*stKl(Math.cos(a)*1.4+.45))*stKl((1.5-Math.abs(d))*2);return E.ri[0]?[v*l,E.y+E.h/2+Math.sin(a)*Q*s,s*.8,A]:[E.x+E.w/2+Math.sin(a)*Q*s,v*l,s*.8,A]}}};
const MI_STRICH={welle:'Tonspur',band:'Band',linien:'Linien',punkte:'Punkte'};
/* Ecken sammeln: x, y | a, b (Abstand von der Mitte in Bildpunkten) | halbe Dicke | Licht | Akzent */
class MiStift{
 constructor(){this.d=new Float32Array(7*60000);this.n=0}
 platz(k){if((this.n+k)*7>this.d.length){const q=new Float32Array(Math.max(this.d.length*2,(this.n+k)*7));q.set(this.d);this.d=q}}
 e(x,y,a,b,h,v,k){const d=this.d,i=this.n++*7;d[i]=x;d[i+1]=y;d[i+2]=a;d[i+3]=b;d[i+4]=h;d[i+5]=v;d[i+6]=k}
 // Punkte sind in 1080er-Größe, u = Bildpunkte je Einheit. Dünner als ein Bildpunkt geht nicht, dafür wird es dann blasser
 dick(h,v){const m=.55/this.u;return h<m?[m,v*Math.max(.12,h/m)]:[h,v]}
 strich(x0,y0,x1,y1,h,v,k){if(v<.004)return;[h,v]=this.dick(h,v);const l=Math.hypot(x1-x0,y1-y0)||1e-6,u=this.u,w=h+1/u,nx=-(y1-y0)/l*w,ny=(x1-x0)/l*w,a=w*u,H=h*u;this.platz(6);this.e(x0+nx,y0+ny,a,0,H,v,k);this.e(x0-nx,y0-ny,-a,0,H,v,k);this.e(x1+nx,y1+ny,a,0,H,v,k);this.e(x1+nx,y1+ny,a,0,H,v,k);this.e(x0-nx,y0-ny,-a,0,H,v,k);this.e(x1-nx,y1-ny,-a,0,H,v,k)}
 punkt(x,y,r,v,k){if(v<.004)return;[r,v]=this.dick(r,v);const u=this.u,w=r+1/u,a=w*u,H=r*u;this.platz(6);const q=(i,j)=>this.e(x+i*w,y+j*w,i*a,j*a,H,v,k);q(-1,-1);q(1,-1);q(-1,1);q(-1,1);q(1,-1);q(1,1)}
 // Zug durch viele Stellen S = [x, y, halbe Dicke, Licht, Bruch]
 zug(S,k){const n=S.length,u=this.u;let A=null;for(let i=0;i<n;i++){const s=S[i],a=S[i&&S[i-1][4]===s[4]?i-1:i],b=S[i<n-1&&S[i+1][4]===s[4]?i+1:i];let tx=b[0]-a[0],ty=b[1]-a[1];const l=Math.hypot(tx,ty);if(l<1e-6){A=null;continue}const[h,v]=this.dick(s[2],s[3]),w=h+1/u,nx=-ty/l*w,ny=tx/l*w,B=[s[0]+nx,s[1]+ny,s[0]-nx,s[1]-ny,w*u,h*u,v,s[4]];if(A&&A[7]===B[7]&&(A[6]>.003||B[6]>.003)){this.platz(6);const L=(q,o)=>this.e(o?q[0]:q[2],o?q[1]:q[3],o?q[4]:-q[4],0,q[5],q[6],k);L(A,1);L(A,0);L(B,1);L(B,1);L(A,0);L(B,0)}A=B}}
}
let miS=null;
ST_STIL.midi=m=>{const X=stGl(m.W,m.H),g=X.g,{D,O,t,u}=m,R=O.rg,VW=m.W/u,VH=m.H/u,V=miS||(miS=new MiStift()),T=D.takt||2,kraft=[.45,1,1.7][O.vib==null?1:O.vib],seed=O.seed||0;V.n=0;V.u=u;
 // Abschnitt: vier Takte (bei schnellen Songs acht), immer ab der Eins
 const tk=m.takt(),sb=T<1.15?8:4,ab=Math.floor((tk.n-1)/sb),t0=tk.t-(tk.n-1-ab*sb)*T,Ls=sb*T,arten=Object.keys(MI_FORM),akzent=R.akzent!=='aus';
 // Form dieses Abschnitts; „Wechselt“ geht der Reihe nach durch alle und verformt die eine in die nächste
 const F=k=>{const i=((k+seed)%arten.length+arten.length)%arten.length;return MI_FORM[R.form==='wechsel'?arten[(i*4)%arten.length]:R.form]||MI_FORM.kreis},A=F(ab),alt=F(ab-1),mo=R.form==='wechsel'&&A!==alt?m.sanft((t-t0)/.9):1;
 // Feld für die Form und Platz für den Text
 const kopf=m.marke(m.quer?'weit':'links'),Z={x:kopf[0]/u,y:kopf[1]/u,w:kopf[2]/u,h:kopf[3]/u},ln=m.mitText,feld=f=>{let r={...Z},s=null;if(ln&&!f.voll){if(f.boden)s={x:Z.x,y:Z.y+Z.h*.0,w:Z.w,h:VH*.40-Z.y-Z.h*.02};else if(VW>VH*1.2){r.w=Z.w*.58;s={x:Z.x+Z.w*.64,y:Z.y,w:Z.w*.36,h:Z.h}}else{r.h=Z.h*.62;s={x:Z.x,y:Z.y+Z.h*.68,w:Z.w,h:Z.h*.32}}}
  if(f===MI_FORM.fluss||f===MI_FORM.helix){const q=['links','rechts'].includes(R.richtung);if(!q&&VW<VH*1.2&&ln){r={...Z};s={x:Z.x,y:Z.y+Z.h*.72,w:Z.w,h:Z.h*.28}}else if(q&&VW>VH*1.2&&ln){r={...Z,h:Z.h*.62};s={x:Z.x,y:Z.y+Z.h*.70,w:Z.w,h:Z.h*.30}}}return[r,s]};
 const sinn=R.richtung==='links'||R.richtung==='ab'?-1:1,ri={links:[-1,0],rechts:[1,0],auf:[0,-1],ab:[0,1]}[R.richtung]||[-1,0],bild=(f,a)=>{const[r,s]=feld(f);return{...r,s,VW,VH,t,T,sinn,ri:[-ri[0],-ri[1]],vor:R.richtung==='rechts'||R.richtung==='ab'?.8:1.15,neig:Math.sin(t*.2+seed),dreh:seed%7+t*.045*sinn,reihen:VW>VH*1.2?2:4,phi:z=>(z-a)/Ls,dt:z=>z-t}};
 const E=bild(A,t0),Eo=bild(alt,t0),K=stKlang(D.hits.kick,t,.12)*kraft,cx=E.x+E.w/2,cy=E.y+E.h/2,zo=1+.014*K;
 const ort=(z,p,n,q,e=E,f=A)=>{let a=f.f(e,z,p,n,q);if(mo<1&&f===A){const b=alt.f(Eo,z,p,n,q),w=mo;a=[b[0]+(a[0]-b[0])*w,b[1]+(a[1]-b[1])*w,b[2]+(a[2]-b[2])*w,b[3]+(a[3]-b[3])*w,w>.5?a[4]:b[4]]}return a};
 // Tonhöhe → 0 … 1
 const lo=D.lo,sp=Math.max(18,D.hi-D.lo),hoehe=k=>(k-lo)/sp,dp=1/sp,sz=stOszi(D,t,240,120,.10),sw=.9/Math.max(.02,sz.e)*.3;
 // Töne: ein Abschnitt (steht) oder ein Zeitfenster (läuft)
 if(!D.naechste){D.naechste=1;const M=new Map();for(let i=D.toene.length-1;i>=0;i--){const n=D.toene[i],k=n.sp+'/'+n.k,b=M.get(k);n.bis=b&&b-n.t<T*4?b:n.t+Math.max(n.l,T/4);M.set(k,n.t)}}
 const male=(e,f,a0,a1,al,frisch)=>{const steht=f.steht;for(const n of D.toene){if(n.t>=a1)break;if(n.t<a0)continue;const p=hoehe(n.k);if(p<-.02||p>1.02)continue;const a=t-n.t,kl=m.huelle(n,.42)*(.55+.45*n.v),bassig=n.r==='bass';
   // Licht: kommt noch (blass) – klingt – war schon
   let v=a<0?(f.vorbei?0:steht?.16*frisch:.34):.40+.25*Math.exp(-Math.max(0,a-n.l)/1.2);v=(v+1.25*kl)*al;if(v<.01)continue;const ak=akzent?stKl(kl*1.6)*(1-.0*a):0,l=f.f===MI_FORM.strahlen.f||f===MI_FORM.boegen?1:Math.max(.05,n.l),e0=n.t,A0=ort(e0,p,n,0,e,f),A1=ort(e0+l,p,n,1,e,f),Am=ort(e0+l/2,p,n,.5,e,f),lp=Math.hypot(Am[0]-A0[0],Am[1]-A0[1])+Math.hypot(A1[0]-Am[0],A1[1]-Am[1]);if(!isFinite(lp))continue;
   const st=R.strich,nk=Math.max(2,Math.min(st==='welle'?150:st==='punkte'?70:110,Math.ceil(lp/(st==='welle'?5.2:st==='punkte'?13:8)))),S=[];let hx=0;
   for(let i=0;i<=nk;i++){const q=i/nk,z=e0+l*q,o=i===0?A0:i===nk?A1:ort(z,p,n,q,e,f);const o2=f===MI_FORM.boegen||f===MI_FORM.strahlen?null:ort(z,p+dp,n,q,e,f);if(!hx)hx=o2?Math.min(26,Math.max(3.4,Math.hypot(o2[0]-o[0],o2[1]-o[1])*.46)):f===MI_FORM.boegen?5:7;S.push([o[0],o[1],o[2],o[3],o[4]||0,z,q])}
   const dick=(bassig?1.5:1)*Math.min(20,hx)*(.62+1.05*kl*kraft),aus=kl*kraft*34*(bassig?1.3:1);
   // Richtung quer zum Ton an jeder Stelle; der angeschlagene Ton schwingt mit der echten Tonspur
   const Q=S.map((s,i)=>{const a=S[i&&S[i-1][4]===s[4]?i-1:i],b=S[i<nk&&S[i+1][4]===s[4]?i+1:i],x=b[0]-a[0],y=b[1]-a[1],w=Math.hypot(x,y)||1e-6;return[-y/w,x/w]}),wo=S.map((s,i)=>aus?stKl(sz.a[Math.min(239,Math.floor(s[6]*150)+((n.k*7)%80))]*sw,-1,1)*Math.sin(MI_PI*s[6])**.6*aus*s[2]:0);
   const hue=S.map(s=>f.steht===undefined&&s[5]>t+2.4?.5:.22+.78*Math.pow(stLaut(D,s[5]),.8));
   // am hellsten ist ein Ton da, wo er gerade gespielt wird; bis dahin ist er gezeichnet, danach noch blass
   const heiss=S.map(s=>a<0||s[5]===undefined||kl<.02||f===MI_FORM.boegen||f===MI_FORM.strahlen?1:s[5]>t?.16+.5*Math.exp(-(s[5]-t)/.12):.42+.85*Math.exp(-(t-s[5])/.4));
   if(st==='welle')S.forEach((s,i)=>{const w=dick*s[2]*(.35+1.15*hue[i])*(.8+.3*heiss[i])*Math.min(1,.35+4*Math.min(s[6],1-s[6])),x=s[0]+Q[i][0]*wo[i]*.6,y=s[1]+Q[i][1]*wo[i]*.6; V.strich(x-Q[i][0]*w,y-Q[i][1]*w,x+Q[i][0]*w,y+Q[i][1]*w,.95*s[2],v*s[3]*heiss[i],ak)});
   else if(st==='punkte')S.forEach((s,i)=>V.punkt(s[0]+Q[i][0]*wo[i]*.8,s[1]+Q[i][1]*wo[i]*.8,Math.max(1.6,dick*.42*s[2]*(.4+hue[i])),v*s[3]*1.1*heiss[i],ak));
   else{const N=st==='linien'?Math.max(3,Math.min(7,Math.round(dick/2.4))):1;for(let j=0;j<N;j++){const c=N>1?(j/(N-1)-.5)*2:0,ph=1+c*.5;V.zug(S.map((s,i)=>{const o=wo[i]*(N>1?ph:1)+c*dick*s[2]*1.15,en=Math.min(1,.25+6*Math.min(s[6],1-s[6]));return[s[0]+Q[i][0]*o*(N>1?1:1),s[1]+Q[i][1]*o,(N>1?.95:dick*.72*(.55+.6*hue[i])*en)*s[2],v*s[3]*heiss[i]*(N>1?.95:.8),s[4]]}),ak)}}}};
 const quer=(z,p0,p1,h,v,k,n=14,e=E,f=A)=>{if(v<.004)return;const S=[];for(let i=0;i<=n;i++){const o=ort(z,p0+(p1-p0)*i/n,null,0,e,f);S.push([o[0],o[1],h*o[2],v*o[3],0])}V.zug(S,k)};
 const geruest=(e,f,a0,a1,al)=>{const st=f.steht,rund=f.mitte||f===MI_FORM.helix||f===MI_FORM.spirale,n=rund?40:12,P0=0,P1=1;
  for(const q of D.takte){if(q.t<a0-.01||q.t>a1+.01)continue;if(st&&q.t>a1-.02)continue;quer(q.t,P0-.02,P1+.02,.8,((q.n-1)%4?.09:.17)*al,0,n,e,f)}
  // Schläge: Kick als Linie über alle Tonhöhen, Snare als kurzes Paar, Hi-Hat als Punkt am Rand
  for(const n2 of D.hits.kick){if(n2.t>=a1)break;if(n2.t<a0||f.vorbei&&n2.t>t)continue;const a=t-n2.t,kl=a<0?0:Math.exp(-a/.16)*kraft;quer(n2.t,P0,P1,.8+3.2*kl,(a<0?.10:.20+1.1*kl)*al,akzent?stKl(kl):0,n,e,f)}
  for(const n2 of D.hits.snare){if(n2.t>=a1)break;if(n2.t<a0||f.vorbei&&n2.t>t)continue;const a=t-n2.t,kl=a<0?0:Math.exp(-a/.14)*kraft;for(const d of[-.012,.012])quer(n2.t+d*T*.4,1.02,1.08+.05*kl,1+1.4*kl,(a<0?.2:.45+1.1*kl)*al,akzent?stKl(kl):0,3,e,f)}
  for(const n2 of[...D.hits.hat,...D.hits.perc]){if(n2.t>=a1||n2.t<a0||f.vorbei&&n2.t>t)continue;const a=t-n2.t,kl=a<0?0:Math.exp(-a/.09)*kraft,o=ort(n2.t,1.055,null,0,e,f);V.punkt(o[0],o[1],(1.7+4*kl)*o[2],(a<0?.28:.55+1.2*kl)*o[3]*al,akzent?stKl(kl):0)}
  // Tonspur: ein Strich je 1/75 s neben den Tönen
  if(st&&f!==MI_FORM.boegen||f===MI_FORM.fluss){const dz=Math.max(1/75,(a1-a0)/900);for(let z=Math.ceil(a0/dz)*dz;z<a1;z+=dz){const l=stLaut(D,z),p=f===MI_FORM.blatt?-.135:-.095,w=.004+.05*l*l+.02*l,a=ort(z,p-w,null,0,e,f),b=ort(z,p+w,null,0,e,f),na=Math.exp(-Math.abs(z-t)/.12);if(a[3]>.01&&a[4]===b[4])V.strich(a[0],a[1],b[0],b[1],.8*a[2],(z>t?.13:.40)*(1+1.6*na)*a[3]*al,0)}}
  if(f===MI_FORM.boegen){const dz=Math.max(1/75,Ls/700);for(let z=a0;z<a1;z+=dz){const l=stLaut(D,z),o=ort(z,.5,null,0,e,f),w=2+26*l*l,na=Math.exp(-Math.abs(z-t)/.1);V.strich(o[0],o[1]-w,o[0],o[1]+w,.8,(z>t?.18:.6)*(1+1.4*na)*al,0)}}};
 // was gerade gilt, dazu der alte Abschnitt, der sich auflöst
 if(A===MI_FORM.landschaft||A===MI_FORM.tunnel){const N=A===MI_FORM.tunnel?24:18;for(let i=0;i<=N-(A===MI_FORM.tunnel?1:0);i++){const S=[];for(let k=0;k<=26;k++){const o=ort(t+T*(-.24+4.2*(k/26)**1.8),i/N);S.push([o[0],o[1],.75*o[2],(i%6?.10:.2)*o[3],0])}V.zug(S,0)}}
 const win=A.steht?[t0,t0+Ls]:[t-T*1.75,t+T*3.8],fr=m.sanft((t-t0)/.5);if(A.steht&&mo===1){const q=1-m.sanft((t-t0)/.45);if(q>.01&&R.form!=='wechsel'){const e=bild(A,t0-Ls);geruest(e,A,t0-Ls,t0,q*.8);male(e,A,t0-Ls,t0,q*.8,1)}}geruest(E,A,...win,A.steht?.3+.7*fr:1);male(E,A,...win,1,fr);
 // Abspiellinie: die Tonspur, quer durch alle Tonhöhen
 {const n=160,S=[],st=A===MI_FORM.boegen;for(let i=0;i<=n;i++){const p=st?i/n:-.03+1.06*i/n,o=ort(t,p),o2=ort(t+.01,p),x=o2[0]-o[0],y=o2[1]-o[1],w=Math.hypot(x,y)||1,s=stKl(sz.a[Math.floor(i/n*239)]*sw,-1,1)*Math.sin(MI_PI*i/n)**.4*46*kraft*stKl(stLaut(D,t)*1.3)*Math.min(1.4,o[2]);if(st){const Y0=E.y+E.h*.02,Y1=E.y+E.h*.98;S.push([o[0]+s,Y0+(Y1-Y0)*i/n,1.1,.85,0])}else if(A===MI_FORM.stern||A===MI_FORM.kugel&&0){const a=i/n*2*MI_PI,r=Math.min(E.w,E.h)/2*.40+s*.8;S.push([...miPol(E,a,r),1.3,.9,0])}else S.push([o[0]+x/w*s,o[1]+y/w*s,1.2*Math.min(1.5,o[2]),.95*Math.max(.3,o[3]),0])}V.zug(S,akzent?.0:0)}
 // zeichnen
 let M=X.M.mi;if(!M){const b=g.createBuffer(),v=g.createVertexArray();g.bindVertexArray(v);g.bindBuffer(g.ARRAY_BUFFER,b);[[0,2,0],[1,2,8],[2,3,16]].forEach(([i,n,o])=>{g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,g.FLOAT,false,28,o)});g.bindVertexArray(null);M=X.M.mi={b,v}}
 const p=X.prog('midi','in vec2 a;in vec3 e;out vec4 o;void main(){float c=clamp(e.x+.5-length(a),0.,1.)*e.y;o=vec4(c*(1.-e.z),c*e.z,0.,0.);}','in vec2 p;in vec2 q;in vec3 w;uniform vec2 V,mi;uniform float zo;out vec2 a;out vec3 e;void main(){vec2 k=mi+(p-mi)*zo;gl_Position=vec4(k.x/V.x*2.-1.,1.-k.y/V.y*2.,0.,1.);a=q;e=w;}',['p','q','w']),z=X.flaechen();
 X.ziel(z.A);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.bindVertexArray(M.v);g.bindBuffer(g.ARRAY_BUFFER,M.b);g.bufferData(g.ARRAY_BUFFER,V.d.subarray(0,V.n*7),g.DYNAMIC_DRAW);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);X.uni(p,{V:[VW,VH],mi:[cx,cy],zo});g.drawArrays(g.TRIANGLES,0,V.n);g.disable(g.BLEND);g.bindVertexArray(null);
 X.schein(z.A.t,z);X.schluss(z.A.t,z,m,[m.P.dunkel?.5:.2,m.P.dunkel?.7:.22,m.P.dunkel?1.7:2.1,m.P.dunkel?.5:.12]);m.kopfgrund();m.marke(m.quer?'weit':'links');miText(m,A,E,mo)};
/* Songtext: im Blatt unter den Noten, in runden Formen in der Mitte, sonst groß auf dem freien Platz */
function miFont(m,px){const s=m.O.rg.schrift;s==='serif'?m.serif(px*1.1):s==='mono'?m.mono(px*.86,500):StMal.prototype.schrift.call(m,px,600)}
function miText(m,A,E,mo){if(!m.mitText)return;const{c,u,t,P,O}=m,al=stKl(mo*2-1),alt=m.schrift;if(!al)return;c.save();c.globalAlpha=al;
 if(A===MI_FORM.blatt){const h=E.h/E.reihen,px=Math.min(h*.17,54)*u;miFont(m,px);const lz=c.measureText('n').width*.55;let xr=-1e9,re=-1;for(const z of O.zeilen)for(const w of z.w){const f=E.phi(w.t);if(f<0||f>=1||w.t-.03>t)continue;const o=A.f(E,w.t,-.40),r=o[4];if(r!==re){xr=-1e9;re=r}const b=c.measureText(w.x).width;let x=Math.max(o[0]*u,xr+lz);x=Math.min(x,(E.x+E.w)*u-b+px*.3);x=Math.max(x,xr+lz);xr=x+b;const a=stKl((t-w.t+.03)/.09),jetzt=t<w.t+.32;m.s(w.x,x,o[1]*u+px*.35+(1-a)*px*.3,jetzt?(O.rg.akzent==='aus'?P.ink:P.akz):P.g(.80*a+.05))}c.restore();return}
 if(A.mitte){const g=m.gruppe(12,.5);if(g){const R=Math.min(E.w,E.h)/2*A.mitte*u,X=(E.x+E.w/2)*u,Y=(E.y+E.h/2)*u;const da=g.ws.filter(w=>t>=w.t-.03);m.schrift=(px,q)=>miFont(m,px);const s=m.satz(g.ws.map(w=>w.x),R*1.72,R*1.25,170*u,600,.98);m.schrift=alt;if(s&&da.length){miFont(m,s.px);const a0=stKl((g.bis-t)/.1);s.R.forEach((r,j)=>{const l=r[r.length-1],x0=X-(l.X+l.b)/2,y=Y-s.h/2+s.la*(j+.5)+s.px*.35;for(const q of r){const w=g.ws[q.i];if(t<w.t-.03)continue;const a=stKl((t-w.t+.03)/.08);c.globalAlpha=al*a*a0;m.s(q.x,x0+q.X,y+(1-a)*s.px*.18,P.ink)}})}}c.restore();return}
 const s0=E.s,z=m.zeile();if(!s0||!z){c.restore();return}
 // läuft die Form durchs ganze Bild, löst sie sich vor dem Text auf
 if(!m.quer&&(A===MI_FORM.fluss||A===MI_FORM.helix)&&E.ri[1]){const y=(s0.y-70)*u,h=170*u,g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,stRgba(P.bg,0));g.addColorStop(1,stRgba(P.bg,.94));c.fillStyle=g;c.fillRect(0,y,m.W,h);c.fillStyle=stRgba(P.bg,.94);c.fillRect(0,y+h,m.W,m.H)}m.schrift=(px)=>miFont(m,px);const s=m.satz(z.w.map(w=>w.x),s0.w*u,s0.h*u,(m.quer?130:150)*u,600,.99);m.schrift=alt;if(s){miFont(m,s.px);const y0=A.boden?(s0.y+s0.h)*u-s.h:m.quer?s0.y*u+(s0.h*u-s.h)/2:s0.y*u+Math.min(s0.h*u-s.h,s0.h*u*.12);s.R.forEach((r,j)=>{for(const q of r){const w=z.w[q.i];if(t<w.t-.03)continue;const a=stKl((t-w.t+.03)/.09);c.globalAlpha=al*a;m.s(q.x,s0.x*u+q.X,y0+s.la*(j+.5)+s.px*.35+(1-a)*s.px*.2,P.ink)}})}c.restore()}
