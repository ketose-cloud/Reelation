/* ---------- v2.76: Tech-Video – Code ----------
   Oben eine Szene nur aus Schriftzeichen: ein Leuchtturm nachts am Meer. Darunter läuft der Code, der sie bewegt; die Zeile, die gerade etwas auslöst, leuchtet auf.
   Der Lichtkegel trifft auf jeder zweiten Eins die Kamera, die Kick schickt einen Ring übers Wasser, der Bass hebt die See, die Snare ist Wetterleuchten in den Wolken.
   Jede Tonhöhe hat ihren festen Stern; was zusammen klingt, wird ein Sternbild und spiegelt sich im Wasser. Mit eigenem Clip steht oben dein Video aus Zeichen. */
const ST_CW=8,ST_CH=14,ST_GL=" .·:-~_=+*oxX#%@/\\|'^";   // Zelle in 1080er-Pixeln und alle Zeichen, die vorkommen
const ST_GI=Object.fromEntries([...ST_GL].map((z,i)=>[z,i])),ST_RAMPE=[...' .·:-=+*o#%@'].map(z=>ST_GI[z]);
let stGlA=null;   // Deckkraft je Zeichen und Pixel
function stZeichen(){if(stGlA)return stGlA;const cv=document.createElement('canvas');cv.width=ST_CW*ST_GL.length;cv.height=ST_CH;const g=cv.getContext('2d',{willReadFrequently:true});g.font="500 13.4px 'rgt-mono',Menlo,monospace";g.textAlign='center';g.textBaseline='alphabetic';g.fillStyle='#fff';[...ST_GL].forEach((z,i)=>{g.save();g.beginPath();g.rect(i*ST_CW,0,ST_CW,ST_CH);g.clip();g.fillText(z,(i+.5)*ST_CW,z==='*'||z==="'"||z==='^'?13:10.8);g.restore()});
 const d=g.getImageData(0,0,cv.width,ST_CH).data;stGlA=new Float32Array(ST_GL.length*ST_CW*ST_CH);for(let i=0;i<ST_GL.length;i++)for(let y=0;y<ST_CH;y++)for(let x=0;x<ST_CW;x++)stGlA[(i*ST_CH+y)*ST_CW+x]=Math.min(1,d[(y*cv.width+i*ST_CW+x)*4+3]/255*1.25);return stGlA}
// weiches Rauschen auf dem Raster
function stRau(x,y){const X=Math.floor(x),Y=Math.floor(y),a=x-X,b=y-Y,u=a*a*(3-2*a),v=b*b*(3-2*b),h=(i,j)=>stZ[(i*7919+j*104729)&262143];return(h(X,Y)*(1-u)+h(X+1,Y)*u)*(1-v)+(h(X,Y+1)*(1-u)+h(X+1,Y+1)*u)*v}
const stFbm=(x,y)=>stRau(x,y)*.52+stRau(x*2.1+9,y*2.1)*.3+stRau(x*4.3,y*4.3+5)*.18;

// Zellen der Szene: Helligkeit, Farbe, Zeichen. Danach als Pixel gemalt, immer in 1080er-Größe und erst dann verkleinert
class StZellen{
 constructor(nx,ny){this.nx=nx;this.ny=ny;const n=nx*ny;this.k=new Float32Array(n);this.f=new Float32Array(n*3);this.g=new Uint8Array(n);this.cv=document.createElement('canvas');this.cv.width=nx*ST_CW;this.cv.height=ny*ST_CH;this.c=this.cv.getContext('2d');this.I=this.c.createImageData(this.cv.width,this.cv.height);this.kl=document.createElement('canvas');this.kl.width=nx;this.kl.height=ny;this.kc=this.kl.getContext('2d');this.J=this.kc.createImageData(nx,ny)}
 leer(){this.k.fill(0);this.g.fill(0);this.f.fill(0)}
 // setzt eine Zelle neu / legt Licht dazu
 set(i,k,f,g){this.k[i]=k;const j=i*3;this.f[j]=f[0];this.f[j+1]=f[1];this.f[j+2]=f[2];this.g[i]=g}
 plus(i,k,f,g){if(k<=0)return;const j=i*3,v=this.k[i],p=k/(v+k);this.f[j]+=(f[0]-this.f[j])*p;this.f[j+1]+=(f[1]-this.f[j+1])*p;this.f[j+2]+=(f[2]-this.f[j+2])*p;this.k[i]=v+k;if(g!=null)this.g[i]=g}
 malen(c,x,y,w,h,schein,kraft){const{nx,ny,k,f,g}=this,A=stZeichen(),D=this.I.data,E=this.J.data,W=nx*ST_CW;D.fill(0);
  for(let j=0,i=0;j<ny;j++)for(let q=0;q<nx;q++,i++){const v=1-Math.exp(-k[i]*kraft),R=f[i*3],G=f[i*3+1],B=f[i*3+2],e=i*4;E[e]=R;E[e+1]=G;E[e+2]=B;E[e+3]=v*v*schein*255;const z=g[i];if(!z||v<.02)continue;const a0=z*ST_CH*ST_CW,al=255*Math.min(1,.1+v);
   for(let b=0;b<ST_CH;b++){let o=((j*ST_CH+b)*W+q*ST_CW)*4,a=a0+b*ST_CW;for(let s=0;s<ST_CW;s++,o+=4,a++){const m=A[a];if(m>.02){D[o]=R;D[o+1]=G;D[o+2]=B;D[o+3]=m*al}}}}
  this.kc.putImageData(this.J,0,0);this.c.putImageData(this.I,0,0);c.save();c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';c.drawImage(this.kl,x,y,w,h);c.drawImage(this.cv,x,y,w,h);c.restore()}
}
const stZellM=new Map();function stZellen(nx,ny){const k=nx+'x'+ny;let Z=stZellM.get(k);if(!Z){if(stZellM.size>5)stZellM.delete(stZellM.keys().next().value);stZellM.set(k,Z=new StZellen(nx,ny))}Z.leer();return Z}

/* ---- Die Szene: Kamera 4,4 m über dem Wasser, Blick nach vorn. Maße in Metern, f = Brennweite in Pixeln ---- */
const ST_KH=4.4,ST_LZ=14;
function stLeuchtturm(m,nx,ny){const Z=stZellen(nx,ny),{D,t,P}=m,G=ST_GI,w=nx*ST_CW,h=ny*ST_CH,f=Math.max(760,Math.min(w,h*1.25)*.95),yh=h*.45,T=D.takt||2,ink=stRgb(P.ink),akz=stRgb(P.akz),see=stRgb(P.b),lila=stRgb(P.c),bg=stRgb(P.bg),mi=(a,b,p)=>[a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p,a[2]+(b[2]-a[2])*p],tief=mi(see,bg,.25),
 lsx=w*(w>h*1.3?.72:.7),lsy=h*.17,LX=(lsx-w/2)/f*ST_LZ,LY=ST_KH+(yh-lsy)/f*ST_LZ;
 // was gerade klingt
 let bass=0;for(const n of D.toene){if(n.t>t)break;if(n.r==='bass'&&t-n.t<n.l+1)bass=Math.max(bass,m.huelle(n,.3)*n.v)}
 const kick=m.schlag('kick',.16),snare=m.schlag('snare',.22),hat=m.schlag('hat',.06),sn=m.letzt(D.hits.snare||[]),wx=sn?stRnd(Math.round((sn.t+D.start)*50))*w:0,KI=(D.hits.kick||[]).filter(q=>t>=q.t&&t-q.t<2.2);
 // Lichtkegel: zwei gegenüber, eine Umdrehung in vier Takten, auf jeder zweiten Eins genau in die Kamera
 const q=m.takt(),th=Math.atan2(-LX,-ST_LZ)+Math.PI*((q.n-1)%2+(t-q.t)/T),bx=Math.sin(th),bz=Math.cos(th);
 // Himmel, Wolken, Lichtkegel
 const zug=(t+D.start)*.05,glut=mi(akz,bg,.2);
 for(let j=0;j<ny;j++){const y=(j+.5)*ST_CH;if(y>yh+ST_CH)break;const dy=(yh-y)/f,hz=1-(yh-y)/yh;for(let i=0;i<nx;i++){const x=(i+.5)*ST_CW,dx=(x-w/2)/f,z=j*nx+i;
   const wo=stKl((stFbm(x/w*3.2*(w/1080)+zug,y/210+zug*.3)-.4)*2.7)*stKl(1.2-hz*.8);const dit=stZ[(z*13)&262143];let k=.09+.12*hz*hz+.4*hz**7,g=hz>.9?G['-']:hz>.72+.2*dit?G[':']:hz>.4+.4*dit?G['·']:G['.'];const F=mi(tief,glut,stKl(hz**7*1.4));
   // Abstand Sehstrahl ↔ Lichtkegel in 3D
   let li=0;const dd=dx*dx+dy*dy+1;for(const s of[1,-1]){const ex=bx*s,ez=bz*s,b=dx*ex+ez,d0=dx*LX+dy*(LY-ST_KH)+ST_LZ,e0=ex*LX+ez*ST_LZ,ne=dd-b*b;let r=(b*d0-dd*e0)/Math.max(.02,ne);r=r<0?0:r>60?60:r;const u=(d0+b*r)/dd,ax=LX+ex*r-dx*u,ay=LY-ST_KH-dy*u,az=ST_LZ+ez*r-u,ds=Math.sqrt(ax*ax+ay*ay+az*az),br=.1+r*.085;li+=Math.exp(-((ds/br)**2))*Math.exp(-r/17)/Math.max(.35,Math.sqrt(ne/dd))*(u>0?1:0)}
   li=Math.min(1.5,li*.62);const bl=snare*Math.exp(-(((x-wx)/(w*.26))**2))*(.25+wo);
   Z.set(z,k,F,g);if(wo>.02){const kw=wo*(.26+.22*hz+.9*li+1.1*bl);Z.plus(z,kw,mi(mi(tief,lila,.45),ink,stKl(li+bl*.8+wo*.12)),0);Z.g[z]=ST_RAMPE[Math.min(11,1+Math.floor(stKl(wo*.55+li*.35+bl*.4)*9))]}
   if(li>.03){Z.plus(z,li*(.85+.3*kick),ink);if(wo<.25){const sx=Math.sign(x-lsx)*(lsy-y),st=Math.atan2(y-lsy,Math.abs(x-lsx)),a=Math.abs(st);Z.g[z]=li>.75?G['=']:a<.16?G['-']:a>1.2?G['|']:sx>0?G['/']:G['\\']}}}}
 // Sterne: jede Tonhöhe hat ihren Platz
 const S=new Map();D.toene.forEach(n=>{const a=t-n.t;if(a<0||a>n.l+1.4||n.r==='bass')return;const e=m.huelle(n,.42)*n.v;if(e>.02&&e>(S.get(n.k)||{e:0}).e)S.set(n.k,{e,a})});
 const ort=k=>{const p=(k-D.lo)/(D.hi-D.lo);let x=w*(.07+.86*stKl(p+.09*(stRnd(k*3.1)-.5))),y=h*(.07+.33*stRnd(k*1.7+.3));if(Math.abs(x-lsx)<w*.09)x=lsx-w*(.1+.07*stRnd(k));return[x,y]},zell=(x,y,k,F,g)=>{const i=x/ST_CW|0,j=y/ST_CH|0;if(i>=0&&j>=0&&i<nx&&j<ny)Z.plus(j*nx+i,k,F,g)};
 for(let i=0;i<70;i++)zell(stRnd(i*2.3)*w,stRnd(i*5.7+1)*yh*.86,.28+.5*hat*(i%3===0?1:0)+.12*Math.sin(t*2+i),ink,G['·']);
 D.saiten.forEach(k=>{if(S.has(k))return;const[x,y]=ort(k);zell(x,y,.5,ink,G['+'])});
 const an=[...S].filter(q=>q[1].e>.12).sort((a,b)=>a[0]-b[0]);
 for(let i=1;i<an.length;i++){const[x0,y0]=ort(an[i-1][0]),[x1,y1]=ort(an[i][0]),e=Math.min(an[i-1][1].e,an[i][1].e),n=Math.ceil(Math.max(Math.abs(x1-x0)/ST_CW,Math.abs(y1-y0)/ST_CH)),a=Math.min(an[i-1][1].a,an[i][1].a),st=(y1-y0)/((x1-x0)||1),g=Math.abs(st)<.35?G['-']:Math.abs(st)>3?G['|']:st>0?G['\\']:G['/'];for(let s=2;s<n-1;s++){const p=s/n,v=Math.sin(Math.PI*p*3)*Math.sin(2*Math.PI*9*a)*Math.exp(-a/.22)*m.vs*16;zell(x0+(x1-x0)*p,y0+(y1-y0)*p+v,e*.75,akz,g)}}
 S.forEach(({e,a},k)=>{const[x,y]=ort(k),r=e*(3.2+m.vs*1.4*Math.cos(2*Math.PI*9*a)*Math.exp(-a/.25));for(let j=-3;j<=3;j++)for(let i=-6;i<=6;i++){const d=Math.hypot(i*.57,j),kr=(i===0||j===0)?1:0,v=e*(Math.exp(-((d/Math.max(.5,r*.42))**2))+kr*.8*stKl(1-d/Math.max(.6,r)));if(v>.05)zell(x+i*ST_CW,y+j*ST_CH,v*1.5,d<1?ink:mi(akz,ink,.35),i===0&&j===0?G['@']:j===0?G['-']:i===0?G['|']:G['*'])}});
 // See: je Spalte von vorn nach hinten, was hinter einem Kamm liegt, fällt weg
 const zt=t+D.start,hub=.11+.17*bass,NZ=124,ZE=new Float32Array(NZ);for(let i=0;i<NZ;i++)ZE[i]=ST_KH*f/(h-yh)*.85*Math.pow(70,i/(NZ-1));
 const KA=KI.map(q=>{const a=t-q.t;return{r:3.7+a*5.6,s:q.v*m.sanft(a/.2)*stKl((2.2-a)/1.5)}}).filter(q=>q.s>.02),ring=(x,z)=>{const a=x-LX+.9,b=(z-ST_LZ)*1.15;return Math.sqrt(a*a+b*b)+.3*Math.sin(Math.atan2(a,b)*7+x*.4)};
 const welle=(x,z)=>{const na=1/(1+(z*.045)**3);let v=hub/(1+(z*.022)**2)*(Math.sin(x*.3+z*.85+zt*1.7)+.6*Math.sin(-x*.55+z*1.25+zt*2.3+1)+na*.4*Math.sin(x*1.5+z*1.9+zt*3.1))+na*(.035*Math.sin(x*3.1-z*2.6+zt*4.2)+.022*Math.sin(x*5.3+z*4.1+zt*5.4));if(KA.length){const R=ring(x,z);for(const q of KA){const d=(R-q.r)/.5;v+=.3*q.s*Math.exp(-d*d)}}return v};
 const SP=an.map(([k,q])=>({x:ort(k)[0],e:q.e,a:q.a}));
 for(let i=0;i<nx;i++){const x=(i+.5)*ST_CW,dx=(x-w/2)/f;let oben=ny;for(let n=0;n<NZ&&oben>0;n++){const z=ZE[n],X=dx*z,v=welle(X,z),y=yh+(ST_KH-v)*f/z,j0=Math.max(0,Math.ceil(y/ST_CH-.5));if(j0>=oben)continue;const ep=.012*z,sz=(welle(X,z+ep)-v)/ep,sx=(welle(X+ep,z)-v)/ep,fern=stKl(z/90);
   // Licht: Schein vom Horizont auf den abgewandten Hängen, Lichtkegel auf dem Wasser, Spiegelung der Sterne und der Lampe
   const px=X-LX,pz=z-ST_LZ,di=Math.sqrt(px*px+pz*pz)+.01,ko=(px*bx+pz*bz)/di,ke=Math.exp(-(1-Math.abs(ko))*42)*1.5/(1+di*.05),hang=stKl(.5-sz*1.1),glanz=stKl(.35-sz*.9+.5*Math.sin(x*.09+z*5+zt*5)*.6);
   let k=.1+.75*hang*hang*(.55+.6*stRau(X*.9+4,z*1.3-zt*.5))+.35*fern**2,F=mi(tief,see,stKl(hang*1.2));k+=ke*(.25+1.1*glanz);F=mi(F,ink,stKl(ke*(.3+glanz)));
   const la=Math.exp(-(((x-lsx+22*Math.sin(y*.05+zt*3))/(26+y*.02))**2))*glanz*.8;if(la>.03){k+=la;F=mi(F,ink,stKl(la))}
   for(const s of SP){const d=(x-s.x-m.vs*14*Math.sin(y*.045-s.a*22)*Math.exp(-s.a/.5))/(9+(y-yh)*.05),r=s.e*Math.exp(-d*d)*(.35+glanz);if(r>.03){k+=r*1.1;F=mi(F,akz,stKl(r*1.3))}}
   let sch=0;if(KA.length){const R=ring(X,z);for(const q of KA){const d=(R-q.r)/(q.r>R?.6:.2);sch=Math.max(sch,q.s*Math.exp(-d*d))}}const gi=stKl(sch*1.25-.62+1.1*(stRau(X*4,z*5+zt)-.42));if(gi>.02){k+=gi*.95;F=mi(F,ink,stKl(gi*1.3))}
   const st=sx*.75,g=gi>.3?(gi>.72?G['#']:gi>.5?G['*']:G['+']):st>.17?G['/']:st<-.17?G['\\']:hang>.62?G['=']:hang>.45?G['~']:hang>.26?G['-']:k>.2?G['_']:G['.'];
   for(let j=j0;j<oben;j++)Z.set(j*nx+i,k,F,g);oben=j0}}
 // Felsen, Haus und Turm stehen in Metern um (LX, ST_LZ)
 const M=f/ST_LZ,yw=yh+ST_KH*M,ga=Math.abs(Math.sin(th-Math.atan2(-LX,-ST_LZ))),nah=Math.pow(1-ga,6),stein=mi(tief,ink,.25),ok=a=>.62*a*a*(3-2*a);
 const fels=x=>{const a=stKl(1-Math.abs((x+.9)/(x>-.9?3.3:4.1)));return 1.75*ok(a)*1.75*(.78+.5*stRau(x*1.7+3,1))};
 const i0=Math.max(0,Math.floor((lsx-5.2*M)/ST_CW)),i1=Math.min(nx-1,Math.ceil((lsx+2.7*M)/ST_CW)),fens=stKl(.35+an.reduce((s,q)=>s+q[1].e,0)*.5);
 for(let i=i0;i<=i1;i++){const x=((i+.5)*ST_CW-lsx)/M,fh=fels(x),vo=1.05*Math.sqrt(Math.max(0,1-((x+.9)/(x>-.9?3.3:4.1))**2))+.12*stRau(x*2,9);for(let j=0;j<ny;j++){const y=(yw-(j+.5)*ST_CH)/M,z=j*nx+i;if(y<-vo)break;
   const H=LY,tb=1.15,sch=stKl((y-tb)/(H-tb-.55)),hb=.62-.24*sch;
   if(y>=tb&&y<H-.5&&Math.abs(x)<hb){const p=x/hb,ro=Math.floor(sch*5)%2===0,li=.22+.5*stKl(.5-p*.8)+.22*nah,F=ro?mi(akz,bg,.12):ink;Z.set(z,li*(1-p*p*.4)*(ro?1.1:1),F,Math.abs(p)>.78?G['|']:ro?G['#']:G[':']);if(!ro&&Math.abs(p)<.2&&Math.abs(sch*5%1-.5)<.17)Z.set(z,.2+fens*1.3,akz,G['@']);continue}
   if(y>=H-.52&&y<H-.3&&Math.abs(x)<.62){Z.set(z,.8,ink,G['=']);continue}
   if(y>=H-.3&&y<H+.34&&Math.abs(x)<.36){Z.set(z,1.5+2*nah,ink,Math.abs(x)>.27?G['|']:G['@']);continue}
   if(y>=H+.34&&y<H+.8&&Math.abs(x)<(.8+H-y)*1.0){Z.set(z,.75,akz,G['^']);continue}
   // Haus des Wärters: die Fenster gehen mit den Akkorden an
   const hx=x+2.15,hy=y-.95;if(hy>=0&&hy<.85&&Math.abs(hx)<1){const fe=hy>.25&&hy<.6&&(Math.abs(hx-.45)<.17||Math.abs(hx+.45)<.17);fe?Z.set(z,.35+1.5*fens,akz,G['#']):Z.set(z,.34,stein,G['|']);continue}
   if(hy>=.85&&hy<1.45&&Math.abs(hx)<1.2*(1.45-hy)/.6){Z.set(z,.5,mi(stein,ink,.3),hx<0?G['/']:G['\\']);continue}
   if(y<fh+.05){const r=stFbm(x*3.1+7,y*3.4),d=fels(x+.12)-fels(x-.12),li=.14+.85*stKl((r-.36)*2.6+d*.9)*(.5+.35*stKl(y+.6)),ab=y+vo,gi=ab<.2+.2*kick?stKl(stRau(x*6+zt*2,y*8)*1.6-.4):0;Z.set(z,li+gi*1.3,mi(stein,ink,stKl(gi*1.5)),gi>.35?G['*']:r>.6?G['%']:d>.12?G['/']:d<-.12?G['\\']:r>.45?G['#']:G['-'])}}}
 // Hof um die Lampe
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const dx=(i+.5)*ST_CW-lsx,dy=(j+.5)*ST_CH-lsy,r=Math.sqrt(dx*dx+dy*dy),v=(.5+1.6*nah)*Math.exp(-r/(34+90*nah))+.55*nah*Math.exp(-((dy/9)**2))*Math.exp(-Math.abs(dx)/(w*.3));if(v>.02)Z.plus(j*nx+i,v,ink)}
 return Z}

/* ---- Eigener Clip aus Zeichen: Helligkeit wählt das Zeichen, Kanten legen es schräg, Töne lassen die Zeilen schwingen ---- */
let stCC=null;
function stClipZellen(m,nx,ny,bild){const Z=stZellen(nx,ny),{D,t,P}=m,G=ST_GI,cv=bild.cv,k=stCC||(stCC=document.createElement('canvas')),ar=nx*ST_CW/(ny*ST_CH),ca=cv.width/cv.height,sw=ca>ar?cv.height*ar:cv.width,sh=ca>ar?cv.height:cv.width/ar;k.width=nx;k.height=ny;const g=k.getContext('2d',{willReadFrequently:true});g.imageSmoothingQuality='high';g.drawImage(cv,(cv.width-sw)/2,(cv.height-sh)/2,sw,sh,0,0,nx,ny);const px=g.getImageData(0,0,nx,ny).data,L=new Float32Array(nx*ny),zz=new Float32Array(nx*ny);
 for(let i=0;i<nx*ny;i++){L[i]=(px[i*4]*.3+px[i*4+1]*.59+px[i*4+2]*.11)/255;zz[i]=L[i]}zz.sort();const lo=zz[nx*ny*.03|0],hi=Math.max(lo+.15,zz[nx*ny*.97|0]),ink=stRgb(P.ink),akz=stRgb(P.akz),snare=m.schlag('snare',.12);let bass=0;for(const n of D.toene){if(n.t>t)break;if(n.r==='bass'&&t-n.t<n.l+1)bass=Math.max(bass,m.huelle(n,.3)*n.v)}
 const ve=new Float32Array(ny);D.toene.forEach(n=>{const a=t-n.t;if(a<0||a>1)return;const j0=(1-(n.k-D.lo)/(D.hi-D.lo))*ny,e=m.huelle(n,.2)*n.v*Math.sin(2*Math.PI*10*a)*Math.exp(-a/.25)*m.vs*3.4;for(let j=Math.max(0,j0-5|0);j<Math.min(ny,j0+6);j++)ve[j]+=e*Math.exp(-(((j-j0)/2.2)**2))});
 const kr=m.letzt(D.hits.kick||[]),ra=kr?(t-kr.t)*2.2:9;
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const q=stKl(Math.round(i+ve[j]),0,nx-1),s=j*nx+q,z=j*nx+i,l=stKl((L[s]-lo)/(hi-lo)),a=L[j*nx+Math.max(0,q-1)],b=L[j*nx+Math.min(nx-1,q+1)],c=L[Math.max(0,j-1)*nx+q],d=L[Math.min(ny-1,j+1)*nx+q],gx=(b-a)/(hi-lo),gy=(d-c)/(hi-lo),st=Math.hypot(gx,gy);
  const dunkel=P.dunkel?l:1-l,rd=Math.hypot((i/nx-.5)*nx*ST_CW,(j/ny-.5)*ny*ST_CH)/(nx*ST_CW),ri=kr?kr.v*Math.exp(-(((rd-ra)/.09)**2))*Math.exp(-ra*1.4):0;let z0=ST_RAMPE[Math.min(11,Math.round(Math.pow(dunkel,.85)*11))];if(st>.34){const w=Math.atan2(gx,-gy)*180/Math.PI,v=((w%180)+180)%180;z0=v<23||v>157?G['-']:v<68?G['/']:v<113?G['|']:G['\\']}
  const mx=Math.max(px[s*4],px[s*4+1],px[s*4+2],1),he=P.dunkel?Math.min(255/mx,1.9):.8,F=[px[s*4]*he,px[s*4+1]*he,px[s*4+2]*he].map((v,n)=>Math.min(255,v)*.72+ink[n]*.28);Z.set(z,.04+1.5*Math.pow(dunkel,1.25)*(1+.35*snare+.5*bass*(j/ny)**3)+(st>.34?.25:0),F,z0);if(ri>.03)Z.plus(z,ri*(.3+dunkel),akz)}
 return Z}

/* ---- Der Code darunter: vier Stücke, alle vier Takte das nächste. Vorn steht, was die Zeile auslöst: k Kick, s Snare, h Hi-Hat, b Bass, n Töne, t läuft immer ---- */
const ST_CODE=[
[' |// Der Lichtkegel dreht sich mit dem Song','t|const takt = 240 / bpm','t|let winkel = PI * (zeit / takt)','t|let strahl = [sin(winkel), 0, cos(winkel)]',' |','k|if (kick) lampe.hell += 0.3 * kick','n|for (const ton of klingt) {','n|  haus.fenster += 0.5 * ton.kraft',' |}',' |','t|for (const zelle of himmel) {','t|  let d = abstand(blick(zelle), strahl)','t|  zelle.licht += exp(-(d * d))','s|  if (snare) zelle.licht += blitz(zelle.x)',' |}',' |'],
[' |// Jede Kick schickt einen Ring übers Meer','k|if (kick) wellen.push({ r: 3.7, kraft: kick })',' |','b|let hub = 0.11 + 0.17 * bass','t|function meer(x, z) {','b|  let y = hub * sin(0.3*x + 0.85*z + 1.7*zeit)','b|  y += 0.6 * hub * sin(1.25*z - 0.55*x + 2.3*zeit)','k|  for (const w of wellen)','k|    y += 0.3 * w.kraft * exp(-((abstand(x, z) - w.r) ** 2))','t|  return y',' |}',' |','k|gischt = kamm(meer) > 0.5 ? "#" : "*"','n|spiegel(sterne, meer)',' |'],
[' |// Jede Tonhöhe hat ihren eigenen Stern','n|for (const ton of klingt) {','n|  const stern = himmel[ton.hoehe]','n|  stern.licht = ton.kraft * huelle(zeit - ton.start)','n|  stern.x += zittern(9, zeit - ton.start)',' |}',' |// Was zusammen klingt, wird ein Sternbild','n|klingt.sort((a, b) => a.hoehe - b.hoehe)','n|for (let i = 1; i < klingt.length; i++)','n|  linie(klingt[i - 1], klingt[i])',' |','h|if (hihat) sterne.funkeln(hihat)','s|if (snare) wolken.leuchten(zufall())','t|wolken.x += 0.05 * dt',' |'],
[' |// Aus Licht werden Zeichen','t|const RAMPE = " .·:-=+*o#%@"','t|function zeichen(zelle) {','b|  if (zelle.hang >  0.17) return "/"','b|  if (zelle.hang < -0.17) return "\\\\"','t|  return RAMPE[floor(zelle.licht * 11)]',' |}',' |','t|for (let y = 0; y < zeilen; y++)','t|  for (let x = 0; x < spalten; x++)','n|    male(x, y, zeichen(szene[y][x]))',' |','k|if (kick) szene.stoss(kick)','s|if (snare) szene.blitz(snare)','t|naechstesBild()',' |']];
// Mit eigenem Clip
const ST_CODE_C=[
[' |// Dein Video, Bild für Bild aus Zeichen','t|const RAMPE = " .·:-=+*o#%@"','t|const bild = clip.bild(zeit)',' |','t|for (const zelle of bild) {','t|  let i = floor(zelle.licht * 11)','t|  zelle.zeichen = RAMPE[i]',' |}',' |','k|if (kick) ringe.push({ r: 0, kraft: kick })','k|for (const ring of ringe)','k|  ring.r += 2.2 * dt',' |','s|if (snare) szene.blitz(snare)','n|for (const ton of klingt) {','n|  const zeile = zeileFuer(ton.hoehe)','n|  zeile.x += zittern(10, zeit - ton.start)',' |}',' |'],
[' |// Kanten bekommen Striche statt Punkte','t|function kante(x, y) {','t|  let gx = licht(x + 1, y) - licht(x - 1, y)','t|  let gy = licht(x, y + 1) - licht(x, y - 1)','t|  if (hypot(gx, gy) < 0.34) return null','t|  return strich(atan2(gx, -gy))',' |}',' |','n|for (const ton of klingt)','n|  zeilen[ton.hoehe].schwingen(ton.kraft)',' |','b|boden.licht = huelle(bass)','k|if (kick) szene.stoss(kick)','s|if (snare) szene.blitz(snare)','t|naechstesBild()',' |']];
const ST_TOK=/(\/\/.*$)|("[^"]*")|\b(const|let|for|of|if|function|return)\b|(\b\d+(?:\.\d+)?\b)|([A-Za-zÄÖÜäöü_]+(?=\())/g;
const stTokM=new Map();function stTok(z){let r=stTokM.get(z);if(r)return r;r=[];let p=0;for(const q of z.matchAll(ST_TOK)){if(q.index>p)r.push([z.slice(p,q.index),0]);r.push([q[0],q[1]?1:q[2]?2:q[3]?3:q[4]?4:5]);p=q.index+q[0].length}if(p<z.length)r.push([z.slice(p),0]);stTokM.set(z,r);return r}
function stCodeFeld(m,x,y,w,h,bild){const{c,D,t,u,P}=m,CO=bild?ST_CODE_C:ST_CODE,g=P.g,px=(m.hoch?24:22)*u,zh=px*1.55,N=CO.map(q=>q.length),ges=N.reduce((a,b)=>a+b,0),ab=m.abschnitt(),bar=46*u,sum=i=>{const v=Math.floor(i/N.length),r=((i%N.length)+N.length)%N.length;let s=v*ges;for(let j=0;j<r;j++)s+=N[j];return s},vis=(h-bar)/zh,oben=sum(ab.i)-(1-m.feder(t-ab.t,.12,0))*N[(((ab.i-1)%N.length)+N.length)%N.length]*(t-ab.t<1.2?1:0);
 const x0=x+m.rx*(m.hoch?1:.55),nr=px*2.6;m.r(x,y,w,h,stMisch(P.bg,P.ink,P.dunkel?.035:.045));m.r(x,y,w,Math.max(1,1.4*u),g(.24));
 // Was löst gerade aus? Wert steht hinter der Zeile
 const st={k:m.schlag('kick',.15),s:m.schlag('snare',.17),h:m.schlag('hat',.07),b:0,n:0,t:0},no=[];let bn=null;for(const n of D.toene){if(n.t>t)break;if(t-n.t>n.l+.6)continue;const e=m.huelle(n,.16)*n.v;if(n.r==='bass'){if(e>st.b){st.b=e;bn=n}}else if(e>.15){no.push([e,n]);st.n=Math.max(st.n,e)}}
 const zahl=v=>v.toFixed(2).replace('.',','),wert={k:'kick '+zahl(st.k),s:'snare '+zahl(st.s),h:'hihat '+zahl(st.h),b:bn?stTon(bn.k)+' '+Math.round(440*Math.pow(2,(bn.k-69)/12))+' Hz':'',n:[...new Set(no.sort((a,b)=>a[1].k-b[1].k).map(q=>stTon(q[1].k)))].slice(0,4).join(' ')};
 m.mono(20*u);m.s(bild?'clip.js':'leuchtturm.js',x0,y+bar*.68,g(.62));m.s('läuft',x+w-m.rx*(m.hoch?1:.55),y+bar*.68,g(.62),'right');const pu=m.schlag('kick',.2);c.fillStyle=stMisch(P.bg,P.akz,.45+.55*pu);c.beginPath();c.arc(x+w-m.rx*(m.hoch?1:.55)-c.measureText('läuft').width-16*u,y+bar*.68-6.5*u,5*u,0,7);c.fill();
 // Die Zeile, die am stärksten auslöst, bekommt den Balken; je Auslöser nur die erste sichtbare
 const zeile=n=>{let r=((n%ges)+ges)%ges,b=0;while(r>=N[b]){r-=N[b];b++}return CO[b][r]},gez={},farb=[g(.86),g(.42),P.c,P.akz,P.b,P.ink];
 m.rahmen(x,y+bar,w,h-bar,()=>{for(let n=Math.floor(oben);n<oben+vis+1;n++){const Y=y+bar+(n-oben)*zh,r=zeile(n),a=r[0],s=r.slice(2),e=a==='t'?0:(st[a]||0),erst=a!==' '&&a!=='t'&&!gez[a]&&n>=oben-.01;if(erst)gez[a]=1;const an=stKl(e*1.15),aus=stKl((oben+vis-n)/1.6+.12)*stKl((n-oben)*2+1);
   if(erst&&an>.03){c.globalAlpha=an;m.r(x,Y,w,zh,stMisch(P.bg,P.akz,.24));m.r(x,Y,5*u,zh,P.akz);c.globalAlpha=1}
   const By=Y+zh*.69;c.globalAlpha=aus;m.mono(px);m.s(String(((n%ges)+ges)%ges+1).padStart(2,' '),x0+px*1.25,By,erst&&an>.2?P.akz:g(.32),'right');let X=x0+nr;m.mono(px,erst&&an>.25?600:400);const bw=c.measureText('0').width;for(const[q,k]of stTok(s)){m.s(q,X,By,erst&&an>.25&&k===0?P.ink:farb[k]);X+=q.length*bw}
   if(erst&&an>.08&&wert[a]){m.mono(px*.84,500);const wl=c.measureText(wert[a]).width,re=x+w-m.rx*(m.hoch?.6:.4);if(X+wl+30*u<re){c.globalAlpha=aus*stKl(an*1.6);m.s(wert[a],X+26*u,By,P.akz)}}c.globalAlpha=1}})}

ST_STIL.code=m=>{const{c,t,W,H,u,P}=m,quer=W>H*1.5,bild=m.O.clip&&m.O.clip.cv?m.O.clip:null;if(m.hoch)m.ro=m.Z.y;   // Name und Tempo unter die Leiste der Apps
 // Hoch: Szene, Eingabezeile, Code. Quer: Szene mit Eingabezeile links, Code rechts
 const sw=quer?Math.round(W*.62):W,th=m.mitText?H*(m.hoch?.115:quer?.17:.13):0,cy=quer?0:Math.round(H*(m.hoch?.62:.6)),sh=quer?H-th:cy-th+0,nx=Math.max(20,Math.round(sw/u/ST_CW)),ny=Math.max(16,Math.round(sh/u/ST_CH)),Z=bild?stClipZellen(m,nx,ny,bild):stLeuchtturm(m,nx,ny);
 Z.malen(c,0,0,sw,sh,P.dunkel?.42:.3,P.dunkel?1.5:2.3);
 if(m.O.motiv&&!bild)m.motiv(sw*.2,sh*.47,Math.min(sw*.165,sh*.19),1,1,'zeichen');   // schwebt als Zeichen-Figur links über dem Wasser
 // Kopf und Fußzeile liegen auf der Szene: dahinter wird sie dunkler
 const V=(y0,y1,a,b)=>{const G=c.createLinearGradient(0,y0,0,y1);G.addColorStop(0,stRgba(P.bg,a));G.addColorStop(1,stRgba(P.bg,b));c.fillStyle=G;c.fillRect(0,y0,sw,y1-y0)};if(bild){V(m.ro-110*u,m.ro+12*u,0,.86);V(m.ro+12*u,m.ro+140*u,.86,0)}else V(0,m.ro+80*u,.92,0);
 if(quer){const g=Object.assign(Object.create(Object.getPrototypeOf(m)),m,{W:sw+m.rx*.35});g.kopf()}else m.kopf();
 if(m.mitText){m.r(0,sh,sw,th,stMisch(P.bg,P.ink,P.dunkel?.035:.045));m.r(0,sh,sw,Math.max(1,1.4*u),P.g(.24));const z=m.zeile(),mx=(quer?58:64)*u,cur=(X,Y,p)=>{c.globalAlpha=(t*2.2%1)<.55||z?1:.25;m.r(X,Y-p*.78,p*.5,p*.96,P.akz);c.globalAlpha=1},x0=m.rx,ww=sw-2*m.rx;
  // Songtext wie in ein Terminal getippt: jedes Wort, wenn es gesungen wird, Buchstabe für Buchstabe
  const ws=z?z.w.map(q=>q.x):[];let p=mx,R=null;for(;;p*=.95){m.mono(p,500);const b=c.measureText('0').width,n=Math.floor((ww-p*.6)/b)-2;R=[[]];let l=0,ok=1;ws.forEach((q,i)=>{const k=[...q].length;if(k>n)ok=0;if(l&&l+1+k>n){R.push([]);l=0}R[R.length-1].push([q,i,l?l+1:0]);l=l?l+1+k:k});if(ok&&R.length*p*1.2<=th*.86||p<14*u){R.b=b;break}}
  const y0=sh+(th-R.length*p*1.2)/2+p*.93;m.mono(p,500);m.s('>',x0,y0,P.akz);let cx=x0+2*R.b,cY=y0;R.forEach((Q,j)=>Q.forEach(([q,i,l])=>{const a=t-z.w[i].t+.03;if(a<0)return;const B=[...q],n=Math.min(B.length,1+Math.floor(a/.022)),X=x0+(2+l)*R.b,Y=y0+j*p*1.2;m.mono(p,500);m.s(B.slice(0,n).join(''),X,Y,a<.16?stMisch(P.akz,P.ink,stKl(a/.16)):P.ink);cx=X+(n+.25)*R.b;cY=Y}));cur(cx,cY,p)}
 if(quer){m.r(sw,0,W-sw,H,P.bg);stCodeFeld(m,sw,0,W-sw,H,bild);m.r(sw,0,Math.max(1,1.4*u),H,P.g(.24))}else stCodeFeld(m,0,cy,W,H-cy,bild);m.korn(.035)};
