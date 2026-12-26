/* ---------- v2.72: Tech-Video – Wellen und Schrift ----------
   Wellen: vorn schlägt der Song ein, jeder Ton hebt die Fläche auf seiner Höhe, dann läuft alles als dichtes Linienfeld nach hinten.
   Mit eigenem Clip wird dein Video selbst aus diesen Linien gezeichnet: Helligkeit und Töne heben die Zeilen an.
   Schrift: jede Zeile füllt das ganze Bild. Kommende Wörter liegen flach gedrückt da und klappen auf, wenn sie gesungen werden. */
const ST_WB=256,ST_WZ=40;
// Höhen einer Zeile (Zeitpunkt z/ST_WZ s): Töne als Buckel auf ihrer Tonhöhe, nachschwingend, dazu feine Kräuselung aus dem Spektrum
function stWelle(D,z,vs){const M=D.wel&&D.welV===vs?D.wel:(D.welV=vs,D.wel=new Map());let r=M.get(z);if(r)return r;const T=z/ST_WZ,lo=D.lo,hi=D.hi;r=new Float32Array(ST_WB*2);
 for(const n of D.toene){const a=T-n.t;if(a<0)break;if(a>n.l+1.2)continue;const l=Math.max(.09,n.l),e=(1-Math.exp(-a/.02))*(a<l?.55+.45*Math.exp(-a/.22):(.55+.45*Math.exp(-l/.22))*Math.exp(-(a-l)/.13))*n.v;if(e<.01)continue;const bass=n.r==='bass',x=(.16+(n.k-lo)/(hi-lo)*.68)*ST_WB,b=(bass?.075:.024)*ST_WB,A=e*(bass?.72:1)*(1+vs*.42*Math.cos(2*Math.PI*8*a)*Math.exp(-a/.4)),j0=Math.max(0,Math.floor(x-b*3.4)),j1=Math.min(ST_WB-1,Math.ceil(x+b*3.4));for(let j=j0;j<=j1;j++){const d=(j-x)/b,q=A*Math.exp(-d*d);r[j]+=q;r[ST_WB+j]=Math.max(r[ST_WB+j],q)}}
 let k=0;for(const h of D.hits.kick){const a=T-h.t;if(a<0)break;if(a<.5)k+=h.v*Math.exp(-a/.07)}const S=stZeile(D,Math.max(0,Math.floor(T*30)));for(let j=0;j<ST_WB;j++){const p=j/ST_WB,q=S[Math.min(ST_B-1,Math.floor(p*ST_B))],e=Math.sin(Math.PI*p);r[j]=1.25*Math.tanh(r[j]/1.25)+.13*q*q+.05*k*e*(1+Math.sin(j*.55))}
 if(M.size>700)M.delete(M.keys().next().value);M.set(z,r);return r}
ST_STIL.wellen=m=>{const{c,D,t,W,H,u,P}=m,min=Math.min(W,H),quer=m.quer,bild=m.O.clip&&m.O.clip.cv?m.O.clip:null,F=stStaub(W,H,true),ink=stRgb(P.ink),ak=stRgb(P.akz),sch=stRgb(stMisch(P.bg,P.akz,.6)),oben=H*(m.hoch?.2:.23),vorn=H*(m.mitText?(m.hoch?.74:.7):.86),A=H*(m.hoch?.15:quer?.25:.2),nr=Math.round(stKl((vorn-oben)/u/(bild?5.2:6.6),44,190)),z0=Math.floor(t*ST_WZ),ph=t*ST_WZ-z0,ho=new Float32Array(W).fill(1e9),tief=new Float32Array(W).fill(1e9),x0=bild?m.rx:0,x1=bild?W-m.rx:W;
 // Glut hinter dem Horizont
 if(!bild){const ki=m.schlag('kick',.2),R=W*.62;c.save();c.translate(W*.62,oben+H*.02);c.scale(1,H*(m.hoch?.17:.26)/R);const G=c.createRadialGradient(0,0,0,0,0,R);for(let i=0;i<=8;i++)G.addColorStop(i/8,stRgba(P.akz,(.34+.3*ki)*(1-i/8)**2.2));c.fillStyle=G;c.fillRect(-R,-R,2*R,2*R);c.restore()}
 let px=null,pw=0,phh=0;if(bild){pw=360;const ar=(x1-x0)/(vorn-oben),ca=bild.cv.width/bild.cv.height;phh=nr;if(bild.zk!==bild.i+'/'+nr+'/'+ar){const k=stWC||(stWC=document.createElement('canvas'));k.width=pw;k.height=phh;const g=k.getContext('2d',{willReadFrequently:true}),sw=ca>ar?bild.cv.height*ar:bild.cv.width,sh=ca>ar?bild.cv.height:bild.cv.width/ar;g.imageSmoothingQuality='high';g.drawImage(bild.cv,(bild.cv.width-sw)/2,(bild.cv.height-sh)/2,sw,sh,0,0,pw,phh);bild.zp=g.getImageData(0,0,pw,phh).data;bild.zk=bild.i+'/'+nr+'/'+ar}px=bild.zp}
 // von vorn nach hinten; was hinter einem höheren Kamm liegt, fällt weg
 for(let i=0;i<nr;i++){const q=bild?i/nr:(i+ph)/nr,pe=bild?1:1/(1+q*1.9),lage=bild?q:(1-pe)/(1-1/2.9),Y=vorn-(vorn-oben)*lage,z=z0-i,R=stWelle(D,bild?z:z-(z0%2?1:0)*0,m.vs),A1=A*(bild?.4*(1-.4*q):pe),br=bild?1:.8+.5*pe,rand=stKl((1-q)*5)*(bild?1:stKl((i+ph)/1.2)),zl=bild?nr-1-i:0;let vy=null;
  for(let x=x0|0;x<x1;x++){const p=bild?(x-x0)/(x1-x0):.5+(x/W-.5)/br;if(p<0||p>=1){vy=null;continue}const jf=p*(ST_WB-1),j=jf|0,b=jf-j;let h=R[j]*(1-b)+R[j+1]*b,to=R[ST_WB+j]*(1-b)+R[ST_WB+j+1]*b,r=ink[0],g=ink[1],bl=ink[2],k;
   if(px){const X=p*(pw-1),xi=X|0,o=X-xi,a=(zl*pw+xi)*4,e=a+(xi<pw-1?4:0);r=px[a]+(px[e]-px[a])*o;g=px[a+1]+(px[e+1]-px[a+1])*o;bl=px[a+2]+(px[e+2]-px[a+2])*o;const L=(r*.3+g*.59+bl*.11)/255;h=h*(.75-.4*q)+L*.3;k=P.dunkel?.12+2.1*L:.3+1.9*(1-L)}
   else{ // Licht von der Seite: zugewandte Hänge in Tinte, abgewandte versinken im dunklen Akzent
    const ra=stKl(p*12)*stKl((1-p)*12),ja=Math.max(0,j-2),jb=Math.min(ST_WB-1,j+3),li=stKl(.36+(R[jb]-R[ja])*1.5+.16*h);h*=ra;k=(.16+1.15*li*li+.25*Math.min(1,h))*(1-.45*q);const s=stKl(li*1.35-.1);r=sch[0]+(ink[0]-sch[0])*s;g=sch[1]+(ink[1]-sch[1])*s;bl=sch[2]+(ink[2]-sch[2])*s;k+=.22*(1-s)}
   const y=Y-h*A1;let o=y,v=y;if(vy!=null)vy<y?o=Math.max(vy,y-(y-vy)):v=vy;vy=y;
   if(o>=ho[x]-.6){if(y<ho[x])ho[x]=y;continue}
   const f=px?0:stKl(to*1.5-.15)*Math.exp(-(i+ph)*(2/ST_WZ)/.32);if(f>.01){r+=(ak[0]-r)*f;g+=(ak[1]-g)*f;bl+=(ak[2]-bl)*f;k+=.9*f}
   const un=Math.min(v,ho[x]-.4),n=Math.max(1,Math.ceil(un-o)),w=k*rand*(px?1.5:1.25)*Math.max(.45,u*1.4)/Math.pow(n,.42);for(let s=0;s<n;s++)F.pf(x,o+(n>1?(un-o)*s/(n-1):0),w,r,g,bl);if(y<ho[x])ho[x]=y}}
 F.fertig(c,P.ink,1.5);
 // Beschriftung an der vorderen Kante
 const xa=k=>{const p=.16+(k-D.lo)/(D.hi-D.lo)*.68;return bild?x0+p*(x1-x0):W*(.5+(p-.5)*1.3)},yb=vorn+34*u;let vx=-1e9;const E=new Map();D.toene.forEach(n=>{const a=t-n.t;if(a>=0&&a<n.l+.5){const e=m.huelle(n,.2);if(e>(E.get(n.k)||0))E.set(n.k,e)}});[...E].sort((a,b)=>a[0]-b[0]).forEach(([k,e])=>{const x=xa(k);if(x-vx<62*u||x>W-40*u)return;vx=x;c.globalAlpha=stKl(e*1.6);m.linie(x,vorn+6*u,x,vorn+16*u,P.akz,1.6);m.b(stTon(k),x,yb,P.akz,'center',18,500);c.globalAlpha=1});
 m.kopf();if(m.mitText){const y=yb+36*u;m.text(m.rx,y,W*(quer?.8:1)-2*m.rx,H-m.ru-y,{max:96})}m.korn(.05)};
let stWC=null;

/* ---- Schrift ---- */
const stGM=new Map();   // Maße der Buchstaben bei 200 px
function stGlyph(c,b){let q=stGM.get(b);if(!q){c.font=ST_SF;const m=c.measureText(b);q={l:m.actualBoundingBoxLeft,b:Math.max(1,m.actualBoundingBoxLeft+m.actualBoundingBoxRight),o:m.actualBoundingBoxAscent,u:m.actualBoundingBoxDescent};stGM.set(b,q)}return q}
const ST_SF="700 condensed 200px 'rgt-archivo','Helvetica Neue',Arial,sans-serif";
ST_STIL.schrift=m=>{const{c,D,t,W,H,u,P,O}=m,g=P.g,z=m.zeile(),x0=m.rx,w=W-2*m.rx,y0=m.kopf()+14*u,y1=H-m.ru,h=y1-y0,gap=20*u;
 let ws,za,feld=1;if(z){ws=z.w.map(q=>q.x);za=z.w.map(q=>q.t);feld=1}else{ws=((O.name||'')+' '+(O.titel||'')).trim().split(/\s+/).filter(Boolean).slice(0,6);if(!ws.length)ws=['Reelation'];for(const n=ws.length;ws.length<(m.quer?2:4);)ws.push(ws[ws.length%n]);za=null}
 // höchstens sechs Reihen (quer drei): kurze Nachbarn teilen sich eine
 const mx=m.quer?(H/W<.5?2:3):m.hoch?6:4,R=ws.map((x,i)=>({x:x.toUpperCase().replace(/[^\p{L}\p{N}'’?!&-]/gu,'')||x,i}));for(;R.length>mx;){let b=0,bl=1e9;for(let i=0;i<R.length-1;i++){const l=R[i].x.length+R[i+1].x.length;if(l<bl){bl=l;b=i}}R[b]={x:R[b].x+' '+R[b+1].x,i:R[b].i};R.splice(b+1,1)}
 // Höhe je Reihe: flach, bis sie dran ist; die gesungene ist die größte
 const auf=(a)=>m.feder(a,.085,2.1),ge=R.map((r,j)=>{if(!za){const s=m.takt(),k=Math.floor((t-s.t)/(D.takt||2)*D.zaehler),dr=(k%R.length+R.length)%R.length,a=t-s.t-k*(D.takt||2)/D.zaehler;return 1+(dr===j?.9*m.stoss(a,.2):0)}const a=t-za[r.i]+.03,nx=R[j+1]?t-za[R[j+1].i]+.03:-1;return .1+(a>0?1.15*auf(a):0)-(nx>0?.62*auf(nx):0)}),su=ge.reduce((a,b)=>a+b,0),frei=h-gap*(R.length-1);
 // Töne ziehen die Buchstaben breit: tief links, hoch rechts in jeder Reihe
 const kl=D.toene.filter(n=>t>=n.t&&t-n.t-n.l<.9).map(n=>({p:(n.k-D.lo)/(D.hi-D.lo),e:m.huelle(n,.22)*n.v*(1+m.vs*.5*Math.cos(2*Math.PI*7*(t-n.t))*Math.exp(-(t-n.t)/.3)),n}));let y=y0;
 R.forEach((r,j)=>{const rh=frei*ge[j]/su,B=[...r.x],n=B.length,sung=!za||t>=za[r.i]-.03,G=B.map(b=>b===' '?null:stGlyph(c,b)),ba=G.map((q,i)=>{const p=(i+.5)/n;let e=0;kl.forEach(k=>{const d=(p-(.06+.88*k.p))*n;e+=k.e*Math.exp(-d*d*.9)});return(q?Math.pow(q.b,.8):26)*(1+1.9*Math.tanh(e*.95))*(q?1:.5)}),lu=Math.min(12*u,w/n*.12),sb=ba.reduce((a,b)=>a+b,0),k=(w-lu*(n-1))/sb;let x=x0,top=0;B.forEach((b,i)=>{if(G[i])top=Math.max(top,/[ÄÖÜ]/.test(b)?0:G[i].o)});top=top||140;const um=top/Math.max(top,...G.map(q=>q?q.o:0)),fa=sung?P.ink:g(.5);
  B.forEach((b,i)=>{const q=G[i],bw=ba[i]*k;if(q){c.save();c.translate(x,y+rh);c.scale(bw/q.b,rh*um/top);c.font=ST_SF;c.textAlign='left';c.fillStyle=fa;c.fillText(b,q.l,0);c.restore()}x+=bw+lu});y+=rh;
  if(j<R.length-1){const Y=y+gap/2;m.linie(x0,Y,x0+w,Y,g(.22),1);kl.forEach(q=>{if(q.e<.12)return;const X=x0+w*(.06+.88*q.p);m.r(X-1.2*u,Y-5*u,2.4*u,10*u,stRgba(P.akz,stKl(q.e*2)))})}y+=gap});
 // Fußzeile: was gerade klingt
 const na=[...new Set(kl.filter(q=>q.e>.2).map(q=>q.n.k))].sort((a,b)=>a-b).slice(0,8).map(stTon).join('  ');m.b(na,x0,y1+30*u,P.akz,'left',19,500);m.korn(.04)};
