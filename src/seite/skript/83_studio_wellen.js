/* ---------- v2.72: Tech-Video – Wellen und Schrift ----------
   Wellen: vorn schlägt der Song ein, jeder Ton hebt die Fläche auf seiner Höhe, dann läuft alles als dichtes Linienfeld nach hinten.
   Mit eigenem Clip wird dein Video selbst aus diesen Linien gezeichnet: Helligkeit und Töne heben die Zeilen an.
   v2.78: Hinter den Kämmen steht eine Sonne, und die gesungenen Wörter gehen vor ihr auf.
   Schrift: drei Arten zu setzen, mit jeder Zeile eine andere – von unten wachsend, von oben wachsend und als fester Plakatsatz. */
const ST_WB=256,ST_WZ=40;
// Höhen einer Zeile (Zeitpunkt z/ST_WZ s): Töne als Buckel auf ihrer Tonhöhe, nachschwingend, dazu feine Kräuselung aus dem Spektrum
function stWelle(D,z,vs){const M=D.wel&&D.welV===vs?D.wel:(D.welV=vs,D.wel=new Map());let r=M.get(z);if(r)return r;const T=z/ST_WZ,lo=D.lo,hi=D.hi;r=new Float32Array(ST_WB*2);
 for(const n of D.toene){const a=T-n.t;if(a<0)break;if(a>n.l+1.2)continue;const l=Math.max(.09,n.l),e=(1-Math.exp(-a/.045))*(a<l?.55+.45*Math.exp(-a/.22):(.55+.45*Math.exp(-l/.22))*Math.exp(-(a-l)/.13))*n.v;if(e<.01)continue;const bass=n.r==='bass',x=(.16+(n.k-lo)/(hi-lo)*.68)*ST_WB,b=(bass?.075:.03)*ST_WB,A=e*(bass?.72:1)*(1+vs*.3*Math.sin(2*Math.PI*2.5*a)*Math.exp(-a/.6)),j0=Math.max(0,Math.floor(x-b*3.4)),j1=Math.min(ST_WB-1,Math.ceil(x+b*3.4));for(let j=j0;j<=j1;j++){const d=(j-x)/b,q=A*Math.exp(-d*d);r[j]+=q;r[ST_WB+j]=Math.max(r[ST_WB+j],q)}}
 let k=0;for(const h of D.hits.kick){const a=T-h.t;if(a<0)break;if(a<.5)k+=h.v*Math.exp(-a/.07)}const S=stZeile(D,Math.max(0,Math.floor(T*30)));for(let j=0;j<ST_WB;j++){const p=j/ST_WB,q=S[Math.min(ST_B-1,Math.floor(p*ST_B))],e=Math.sin(Math.PI*p);r[j]=1.25*Math.tanh(r[j]/1.25)+.13*q*q+.05*k*e*(1+Math.sin(j*.55))}
 if(M.size>700)M.delete(M.keys().next().value);M.set(z,r);return r}
ST_STIL.wellen=m=>{const{c,D,t,W,H,u,P}=m,min=Math.min(W,H),quer=m.quer,bild=m.O.clip&&m.O.clip.cv?m.O.clip:null,F=stStaub(W,H,true),ink=stRgb(P.ink),ak=stRgb(P.akz),sch=stRgb(stMisch(P.bg,P.akz,.6)),M=m.marke('mitte'),T=!!m.mitText,A=M[3]*(quer?.26:.2),MO=!bild&&!!m.O.motiv,oben=M[1]+M[3]*(bild?T?.3:.04:MO?quer?.6:.56:quer?.5:.44),vorn=H*1.04,nr=Math.round(stKl((vorn-oben)/u/(bild?5.2:9),36,190)),z0=Math.floor(t*ST_WZ),ph=t*ST_WZ-z0,ho=new Float32Array(W).fill(1e9),tief=new Float32Array(W).fill(1e9),x0=0,x1=W;   // v2.82: Das Feld läuft bis an die Bildränder und unten hinaus, nur Wörter und Name bleiben im sicheren Bereich
 let px=null,pw=0,phh=0;if(bild){pw=360;const ar=(x1-x0)/(vorn-oben),ca=bild.cv.width/bild.cv.height;phh=nr;if(bild.zk!==bild.i+'/'+nr+'/'+ar){const k=stWC||(stWC=document.createElement('canvas'));k.width=pw;k.height=phh;const g=k.getContext('2d',{willReadFrequently:true}),sw=ca>ar?bild.cv.height*ar:bild.cv.width,sh=ca>ar?bild.cv.height:bild.cv.width/ar;g.imageSmoothingQuality='high';g.drawImage(bild.cv,(bild.cv.width-sw)/2,(bild.cv.height-sh)/2,sw,sh,0,0,pw,phh);bild.zp=g.getImageData(0,0,pw,phh).data;bild.zk=bild.i+'/'+nr+'/'+ar}px=bild.zp}
 // v2.81: Die Linien stehen fest, nur die Höhen laufen durch sie hindurch. Vorher wanderten die Linien selbst, je Bild um mehr als einen halben Abstand: das flimmerte und lief scheinbar rückwärts
 const R=stWR;
 // von vorn nach hinten; was hinter einem höheren Kamm liegt, fällt weg
 for(let i=0;i<nr;i++){const q=i/nr,pe=bild?1:1/(1+q*1.9),lage=bild?q:(1-pe)/(1-1/2.9),Y=vorn-(vorn-oben)*lage,z=z0-i,Ra=stWelle(D,z,m.vs),Rb=stWelle(D,z+1,m.vs),A1=A*(bild?.4*(1-.4*q):pe),br=1,rand=stKl((1-q)*5),zl=bild?nr-1-i:0;for(let j=0;j<R.length;j++)R[j]=Ra[j]+(Rb[j]-Ra[j])*ph;let vy=null;
  for(let x=x0|0;x<x1;x++){const p=bild?(x-x0)/(x1-x0):.5+((x-x0)/(x1-x0)-.5)/br;if(p<0||p>=1){vy=null;continue}const jf=p*(ST_WB-1),j=jf|0,b=jf-j;let h=R[j]*(1-b)+R[j+1]*b,to=R[ST_WB+j]*(1-b)+R[ST_WB+j+1]*b,r=ink[0],g=ink[1],bl=ink[2],k;
   if(px){const X=p*(pw-1),xi=X|0,o=X-xi,a=(zl*pw+xi)*4,e=a+(xi<pw-1?4:0);r=px[a]+(px[e]-px[a])*o;g=px[a+1]+(px[e+1]-px[a+1])*o;bl=px[a+2]+(px[e+2]-px[a+2])*o;const L=(r*.3+g*.59+bl*.11)/255;h=h*(.75-.4*q)+L*.3;k=P.dunkel?.12+2.1*L:.3+1.9*(1-L)}
   else{ // Licht von der Seite: zugewandte Hänge in Tinte, abgewandte versinken im dunklen Akzent
    const ja=Math.max(0,j-2),jb=Math.min(ST_WB-1,j+3),li=stKl(.36+(R[jb]-R[ja])*1.5+.16*h);k=(.16+1.15*li*li+.25*Math.min(1,h))*(1-.45*q);const s=stKl(li*1.35-.1);r=sch[0]+(ink[0]-sch[0])*s;g=sch[1]+(ink[1]-sch[1])*s;bl=sch[2]+(ink[2]-sch[2])*s;k+=.22*(1-s)}
   const y=Y-h*A1;let o=y,v=y;if(vy!=null)vy<y?o=Math.max(vy,y-(y-vy)):v=vy;vy=y;
   if(o>=ho[x]-.6){if(y<ho[x])ho[x]=y;continue}
   const f=px?0:stKl(to*1.5-.15)*Math.exp(-(i+ph)*(2/ST_WZ)/.32);if(f>.01){r+=(ak[0]-r)*f;g+=(ak[1]-g)*f;bl+=(ak[2]-bl)*f;k+=.9*f}
   const un=Math.min(v,ho[x]-.4),n=Math.max(1,Math.ceil(un-o)),w=k*rand*(px?1.5:1.75)*Math.max(.45,u*1.4)/Math.pow(n,.42);for(let s=0;s<n;s++)F.pf(x,o+(n>1?(un-o)*s/(n-1):0),w,r,g,bl);if(y<ho[x])ho[x]=y}}
 // Himmel: Sonne und Songtext, verdeckt von allem, was davor aufragt
 const mx=M[0]+M[2]/2,vor=Math.exp(-((t-(m.letzt(D.hits.kick)||{t:-9}).t)/.16))*m.vs,G=m.gruppe(m.quer?16:11);
 if(MO){const h=oben-M[1],o=m.offen(.4);m.motiv(mx,M[1]+h*((quer?.28:.33)+.2*(1-o)),Math.min(h*(quer?.3:.33),M[2]*.4))}   // die Figur steht dort, wo sonst die Sonne steht
 else if(!bild){const R=Math.min(M[2]*.36,(oben-M[1])*(quer?.62:.54))*(1+.02*vor),sy=oben-R*.34,g=c.createLinearGradient(0,sy-R,0,sy+R);g.addColorStop(0,P.akz);g.addColorStop(.45,stMisch(P.akz,P.bg,.12));g.addColorStop(1,stMisch(P.akz,P.bg,.75));c.fillStyle=g;c.beginPath();c.arc(mx,sy,R,0,7);c.fill()}
 if(G){const x=G.ws.map(q=>q.x).join(' ').toUpperCase(),hm=(oben-M[1])*(bild?.8:MO?.3:.52);c.font=ST_SF;const q=c.measureText(x),f=Math.min(M[2]*.96/q.width,hm/145),auf=m.feder(t-G.t+.05,.07,1.5)*m.sanft((G.bis-t)/.06),Y=oben-(bild?26:M[3]*.03+A*.3)*(bild?u:1)+(1-auf)*145*f*1.25;c.save();c.beginPath();c.rect(0,0,W,oben+(bild?-10*u:A*.5));c.clip();c.translate(mx-q.width*f/2,Y);c.scale(f,f);c.textAlign='left';c.fillStyle=P.ink;c.fillText(x,0,0);c.restore()}
 if(!bild){c.fillStyle=P.bg;c.beginPath();c.moveTo(x0,H+2);for(let x=x0|0;x<x1;x++)c.lineTo(x,Math.min(H+2,ho[x]+.5));c.lineTo(x1,H+2);c.fill()}
 F.fertig(c,P.ink,1.5);m.korn(.05)};
let stWC=null;const stWR=new Float32Array(ST_WB*2);

/* ---- Schrift ---- */
const stGM=new Map();   // Maße der Buchstaben bei 200 px
function stGlyph(c,b){let q=stGM.get(b);if(!q){c.font=ST_SF;const m=c.measureText(b);q={l:m.actualBoundingBoxLeft,b:Math.max(1,m.actualBoundingBoxLeft+m.actualBoundingBoxRight),o:m.actualBoundingBoxAscent,u:m.actualBoundingBoxDescent};stGM.set(b,q)}return q}
const ST_SF="700 condensed 200px 'rgt-archivo','Helvetica Neue',Arial,sans-serif";
ST_STIL.schrift=m=>{const{c,D,t,u,P,O}=m;let[x0,Y0,w,H0]=m.marke('weit');const z=m.zeile(),rein=x=>x.toUpperCase().replace(/[^\p{L}\p{N}'’?!&-]/gu,'')||x;
 // Reihen: [Wort, seit wann]. Ohne Text und in langen Pausen laufen Name und Titel, auf jede Eins und Drei das nächste Wort
 let R=[],art=0;if(z){R=z.w.map(q=>[rein(q.x),t-q.t+.03]);art=z.i%3}else if(m.offen()<=0){let ws=((O.name||'')+' '+(O.titel||'')).trim().split(/\s+/).filter(Boolean).map(rein);if(!ws.length)ws=['REELATION'];const s=m.takt(),hb=(D.takt||2)/2,k=Math.floor((t-s.t)/hb+.001),nr=(s.n-1)*2+k,a=t-s.t-k*hb;art=m.abschnitt().i&1;for(let i=5;i>=0;i--)R.push([ws[(((nr-i)%ws.length)+ws.length)%ws.length],a+i*hb])}
 // Die Figur hat ihren eigenen Platz im Satz: wie ein Wort, mal links, mal rechts, über oder unter dem Rest
 if(O.motiv){const[i,p]=m.stand(.45),n=i<0?m.abschnitt().i:i,unten=i<0?n&1:i%3===1,k=i<0?1:.8+.2*m.feder(p*.45,.09,1.2);if(m.quer){const b=w*.3,li=n&1;m.motiv(li?x0+b/2:x0+w-b/2,Y0+H0/2,Math.min(b,H0)*.5*k);w-=b*1.12;if(li)x0+=b*1.12}else{const h=H0*.29,r=h*.5;m.motiv([x0+r,x0+w-r,x0+w/2][n%3],unten?Y0+H0-r:Y0+r,r*k);H0-=h*1.08;if(!unten)Y0+=h*1.08}}
 const aus=z?m.sanft((z.bis-t)/.1):1,kl=D.toene.filter(q=>t>=q.t&&t-q.t-q.l<.9).map(q=>({p:(q.k-D.lo)/(D.hi-D.lo),e:m.huelle(q,.22)*q.v*(1-Math.exp(-(t-q.t)/.06))}));
 // ein Wort als Block zwischen X und X + W0, Oberkante yo, Unterkante yu; Töne ziehen seine Buchstaben breit
 const block=(r,X,W0,yo,yu,st,al)=>{const rh=yu-yo;c.globalAlpha=al;const B=[...r[0]],l=B.length,G=B.map(b=>stGlyph(c,b)),ba=G.map((q,i)=>{const p=(i+.5)/l;let e=0;kl.forEach(k=>{const d=(p-(.06+.88*k.p))*l;e+=k.e*Math.exp(-d*d*.9)});return Math.pow(q.b,.8)*(1+1.5*st*Math.tanh(e*.95))}),lu=Math.min(11*u,W0/l*.1),k=(W0-lu*(l-1))/ba.reduce((a,b)=>a+b,0),top=Math.max(120,...G.map((q,i)=>/[ÄÖÜ]/.test(B[i])?0:q.o)),um=top/Math.max(top,...G.map(q=>q.o));let x=X;
  B.forEach((b,i)=>{const q=G[i],bw=ba[i]*k;c.save();c.translate(x,yu);c.scale(bw/q.b,rh*um/top);c.font=ST_SF;c.textAlign='left';c.fillStyle=stMisch(P.akz,P.ink,m.sanft((r[1]-.12)/.5));c.fillText(b,q.l,0);c.restore();x+=bw+lu})},gap=11*u;
 if(art<2){ // das neueste Wort groß unten (oder oben), jedes frühere rückt weiter und wird um den goldenen Schnitt kleiner
  R=R.filter(q=>q[1]>0);const n=R.length,neu=n?m.feder(R[n-1][1],.1,1.2):0,voll=1-Math.pow(1/ST_PHI,n+neu),rand=i=>H0*(1-Math.pow(1/ST_PHI,i))/voll;
  for(let j=0;j<n&&j<7;j++){const a=rand(Math.max(0,j-1+neu)),b=rand(j+neu),d=b-a,rh=d-gap*Math.min(1,d/(60*u)),mi=(m.quer?46:16)*u;if(rh<mi)continue;const al=aus*stKl((rh-mi)/(mi*.4));art?block(R[n-1-j],x0,w,Y0+a,Y0+a+rh,j?.35:1,al):block(R[n-1-j],x0,w,Y0+H0-a-rh,Y0+H0-a,j?.35:1,al)}}
 else{ // Plakat: jedes Wort hat seinen festen Platz; kurze Wörter stehen klein und kursiv vor dem nächsten großen
  const Z=[[]];R.forEach((r,i)=>{const l=Z[Z.length-1],kurz=[...r[0]].length<=3&&i<R.length-1&&!(l.length&&l[l.length-1].kurz&&l.length>1);l.push({r,kurz,x:z.w[i].x.toLowerCase().replace(/[.,]/g,'')});if(!kurz)Z.push([])});if(!Z[Z.length-1].length)Z.pop();
  const max=m.quer?3:5;while(Z.length>max){let k=0,b=1e9;for(let i=0;i<Z.length-1;i++){const q=[...Z[i],...Z[i+1]].reduce((a,e)=>a+e.x.length,0);if(q<b){b=q;k=i}}Z.splice(k,2,[...Z[k],...Z[k+1]])}
  const da=aus*m.sanft((t-z.s+.12)/.2),ge=Z.map((q,i)=>Math.pow(ST_PHI,[1,0,1.5,0,.5][(i+z.i)%5])*(q.reduce((a,e)=>a+e.x.length,0)>9?.75:1)),su=ge.reduce((a,b)=>a+b,0);let Y=Y0;
  Z.forEach((q,i)=>{const h=(H0-gap*1.4*(Z.length-1))*ge[i]/su,kl=q.filter(e=>e.kurz),gr=q.filter(e=>!e.kurz),px=Math.min(h*.95,(m.quer?170:150)*u);m.serif(px);const lu=px*.2,bk=kl.map(e=>c.measureText(e.x).width+lu),re=w-bk.reduce((a,b)=>a+b,0)-(gr.length-1)*gap*2,le=gr.reduce((a,e)=>a+Math.max(2,[...e.r[0]].length),0);let X=x0;
   q.forEach(e=>{const an=e.r[1];if(e.kurz){const b=bk[kl.indexOf(e)];if(an<=0){m.serif(px);c.globalAlpha=.1*da;m.s(e.x,X,Y+h-px*.02,P.ink)}else{m.serif(px);c.globalAlpha=aus*m.sanft(an/.07);m.s(e.x,X,Y+h-px*.02+(1-m.sanft(an/.18))*px*.12,stMisch(P.akz,P.ink,m.sanft((an-.12)/.5)))}X+=b}
    else{const b=re*Math.max(2,[...e.r[0]].length)/le;if(an>0){const k=m.feder(an,.085,1.3);block(e.r,X,b,Y+h*(1-k),Y+h,.7,aus)}if(an<.2)block([e.r[0],9],X,b,Y,Y+h,0,.075*da*stKl(1-an/.2));X+=b+gap*2}});Y+=h+gap*1.4})}
 c.globalAlpha=1;m.korn(.035)};
