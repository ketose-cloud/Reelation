/* ---------- v2.72: Tech-Video – Wellen und Schrift ----------
   Wellen: vorn schlägt der Song ein, jeder Ton hebt die Fläche auf seiner Höhe, dann läuft alles als dichtes Linienfeld nach hinten.
   Mit eigenem Clip wird dein Video selbst aus diesen Linien gezeichnet: Helligkeit und Töne heben die Zeilen an.
   Schrift: das gesungene Wort steht groß unten, jedes frühere rückt hoch und wird um den goldenen Schnitt kleiner. */
const ST_WB=256,ST_WZ=40;
// Höhen einer Zeile (Zeitpunkt z/ST_WZ s): Töne als Buckel auf ihrer Tonhöhe, nachschwingend, dazu feine Kräuselung aus dem Spektrum
function stWelle(D,z,vs){const M=D.wel&&D.welV===vs?D.wel:(D.welV=vs,D.wel=new Map());let r=M.get(z);if(r)return r;const T=z/ST_WZ,lo=D.lo,hi=D.hi;r=new Float32Array(ST_WB*2);
 for(const n of D.toene){const a=T-n.t;if(a<0)break;if(a>n.l+1.2)continue;const l=Math.max(.09,n.l),e=(1-Math.exp(-a/.02))*(a<l?.55+.45*Math.exp(-a/.22):(.55+.45*Math.exp(-l/.22))*Math.exp(-(a-l)/.13))*n.v;if(e<.01)continue;const bass=n.r==='bass',x=(.16+(n.k-lo)/(hi-lo)*.68)*ST_WB,b=(bass?.075:.03)*ST_WB,A=e*(bass?.72:1)*(1+vs*.42*Math.cos(2*Math.PI*8*a)*Math.exp(-a/.4)),j0=Math.max(0,Math.floor(x-b*3.4)),j1=Math.min(ST_WB-1,Math.ceil(x+b*3.4));for(let j=j0;j<=j1;j++){const d=(j-x)/b,q=A*Math.exp(-d*d);r[j]+=q;r[ST_WB+j]=Math.max(r[ST_WB+j],q)}}
 let k=0;for(const h of D.hits.kick){const a=T-h.t;if(a<0)break;if(a<.5)k+=h.v*Math.exp(-a/.07)}const S=stZeile(D,Math.max(0,Math.floor(T*30)));for(let j=0;j<ST_WB;j++){const p=j/ST_WB,q=S[Math.min(ST_B-1,Math.floor(p*ST_B))],e=Math.sin(Math.PI*p);r[j]=1.25*Math.tanh(r[j]/1.25)+.13*q*q+.05*k*e*(1+Math.sin(j*.55))}
 if(M.size>700)M.delete(M.keys().next().value);M.set(z,r);return r}
ST_STIL.wellen=m=>{const{c,D,t,W,H,u,P}=m,min=Math.min(W,H),quer=m.quer,bild=m.O.clip&&m.O.clip.cv?m.O.clip:null,F=stStaub(W,H,true),ink=stRgb(P.ink),ak=stRgb(P.akz),sch=stRgb(stMisch(P.bg,P.akz,.6)),{m:M,t:tb}=m.teile(),A=M[3]*(quer?.34:.3),oben=M[1]+(bild?0:A*.62),vorn=M[1]+M[3],nr=Math.round(stKl((vorn-oben)/u/(bild?5.2:9),36,190)),z0=Math.floor(t*ST_WZ),ph=t*ST_WZ-z0,ho=new Float32Array(W).fill(1e9),tief=new Float32Array(W).fill(1e9),x0=Math.round(M[0]),x1=Math.round(M[0]+M[2]);
 let px=null,pw=0,phh=0;if(bild){pw=360;const ar=(x1-x0)/(vorn-oben),ca=bild.cv.width/bild.cv.height;phh=nr;if(bild.zk!==bild.i+'/'+nr+'/'+ar){const k=stWC||(stWC=document.createElement('canvas'));k.width=pw;k.height=phh;const g=k.getContext('2d',{willReadFrequently:true}),sw=ca>ar?bild.cv.height*ar:bild.cv.width,sh=ca>ar?bild.cv.height:bild.cv.width/ar;g.imageSmoothingQuality='high';g.drawImage(bild.cv,(bild.cv.width-sw)/2,(bild.cv.height-sh)/2,sw,sh,0,0,pw,phh);bild.zp=g.getImageData(0,0,pw,phh).data;bild.zk=bild.i+'/'+nr+'/'+ar}px=bild.zp}
 // von vorn nach hinten; was hinter einem höheren Kamm liegt, fällt weg
 for(let i=0;i<nr;i++){const q=bild?i/nr:(i+ph)/nr,pe=bild?1:1/(1+q*1.9),lage=bild?q:(1-pe)/(1-1/2.9),Y=vorn-(vorn-oben)*lage,z=z0-i,R=stWelle(D,bild?z:z-(z0%2?1:0)*0,m.vs),A1=A*(bild?.4*(1-.4*q):pe),br=1,rand=stKl((1-q)*5)*(bild?1:stKl((i+ph)/1.2)),zl=bild?nr-1-i:0;let vy=null;
  for(let x=x0|0;x<x1;x++){const p=bild?(x-x0)/(x1-x0):.5+((x-x0)/(x1-x0)-.5)/br;if(p<0||p>=1){vy=null;continue}const jf=p*(ST_WB-1),j=jf|0,b=jf-j;let h=R[j]*(1-b)+R[j+1]*b,to=R[ST_WB+j]*(1-b)+R[ST_WB+j+1]*b,r=ink[0],g=ink[1],bl=ink[2],k;
   if(px){const X=p*(pw-1),xi=X|0,o=X-xi,a=(zl*pw+xi)*4,e=a+(xi<pw-1?4:0);r=px[a]+(px[e]-px[a])*o;g=px[a+1]+(px[e+1]-px[a+1])*o;bl=px[a+2]+(px[e+2]-px[a+2])*o;const L=(r*.3+g*.59+bl*.11)/255;h=h*(.75-.4*q)+L*.3;k=P.dunkel?.12+2.1*L:.3+1.9*(1-L)}
   else{ // Licht von der Seite: zugewandte Hänge in Tinte, abgewandte versinken im dunklen Akzent
    const ra=stKl(p*12)*stKl((1-p)*12),ja=Math.max(0,j-2),jb=Math.min(ST_WB-1,j+3),li=stKl(.36+(R[jb]-R[ja])*1.5+.16*h);h*=ra;k=(.16+1.15*li*li+.25*Math.min(1,h))*(1-.45*q);const s=stKl(li*1.35-.1);r=sch[0]+(ink[0]-sch[0])*s;g=sch[1]+(ink[1]-sch[1])*s;bl=sch[2]+(ink[2]-sch[2])*s;k+=.22*(1-s)}
   const y=Y-h*A1;let o=y,v=y;if(vy!=null)vy<y?o=Math.max(vy,y-(y-vy)):v=vy;vy=y;
   if(o>=ho[x]-.6){if(y<ho[x])ho[x]=y;continue}
   const f=px?0:stKl(to*1.5-.15)*Math.exp(-(i+ph)*(2/ST_WZ)/.32);if(f>.01){r+=(ak[0]-r)*f;g+=(ak[1]-g)*f;bl+=(ak[2]-bl)*f;k+=.9*f}
   const un=Math.min(v,ho[x]-.4),n=Math.max(1,Math.ceil(un-o)),w=k*rand*(px?1.5:1.75)*Math.max(.45,u*1.4)/Math.pow(n,.42);for(let s=0;s<n;s++)F.pf(x,o+(n>1?(un-o)*s/(n-1):0),w,r,g,bl);if(y<ho[x])ho[x]=y}}
 F.fertig(c,P.ink,1.5);
 m.schild(tb);m.korn(.035)};
let stWC=null;

/* ---- Schrift ---- */
const stGM=new Map();   // Maße der Buchstaben bei 200 px
function stGlyph(c,b){let q=stGM.get(b);if(!q){c.font=ST_SF;const m=c.measureText(b);q={l:m.actualBoundingBoxLeft,b:Math.max(1,m.actualBoundingBoxLeft+m.actualBoundingBoxRight),o:m.actualBoundingBoxAscent,u:m.actualBoundingBoxDescent};stGM.set(b,q)}return q}
const ST_SF="700 condensed 200px 'rgt-archivo','Helvetica Neue',Arial,sans-serif";
const ST_STUFE=1/ST_PHI/ST_PHI;   // erste Zeile 38,2 % der Höhe, jede ältere um den goldenen Schnitt kleiner: zusammen genau das ganze Feld
ST_STIL.schrift=m=>{const{c,D,t,u,P,O,Z}=m,g=P.g,x0=Z.x,w=Z.w,H0=Z.h-58*u,unten=Z.y+H0,z=m.zeile(),rein=x=>x.toUpperCase().replace(/[^\p{L}\p{N}'’?!&-]/gu,'')||x;
 // Reihen: [Wort, seit wann]. Ohne Text und in langen Pausen laufen Name und Titel, auf jede Eins und Drei das nächste Wort
 let R=[];if(z){R=z.w.map(q=>[rein(q.x),t-q.t+.03]).filter(q=>q[1]>0)}else if(m.offen()<=0){let ws=((O.name||'')+' '+(O.titel||'')).trim().split(/\s+/).filter(Boolean).map(rein);if(!ws.length)ws=['REELATION'];const s=m.takt(),hb=(D.takt||2)/2,k=Math.floor((t-s.t)/hb+.001),nr=(s.n-1)*2+k,a=t-s.t-k*hb;for(let i=5;i>=0;i--)R.push([ws[(((nr-i)%ws.length)+ws.length)%ws.length],a+i*hb])}
 if(!R.length){m.schild();m.korn(.03);return}
 // Stelle jeder Reihe von unten (0 = die neueste), beim Umspringen weich dazwischen
 const n=R.length,neu=m.feder(R[n-1][1],.075,1.9),aus=z?m.sanft((z.bis-t)/.1):1,rand=i=>H0*(1-Math.pow(1/ST_PHI,i)),gap=11*u;
 const kl=D.toene.filter(q=>t>=q.t&&t-q.t-q.l<.9).map(q=>({p:(q.k-D.lo)/(D.hi-D.lo),e:m.huelle(q,.22)*q.v*(1+m.vs*.5*Math.cos(2*Math.PI*7*(t-q.t))*Math.exp(-(t-q.t)/.3))}));c.globalAlpha=aus;
 for(let j=0;j<n&&j<7;j++){const r=R[n-1-j],q0=Math.max(0,j-1+neu),q1=j+neu,yu=unten-rand(q0),yo=unten-rand(q1),rh=yu-yo-gap*Math.min(1,(yu-yo)/(60*u));const mi=(m.quer?46:16)*u;if(rh<mi)continue;c.globalAlpha=aus*stKl((rh-mi)/(mi*.4));   // ganz flache Reihen blenden aus
 
  const B=[...r[0]],l=B.length,G=B.map(b=>stGlyph(c,b)),st=j?.35:1,ba=G.map((q,i)=>{const p=(i+.5)/l;let e=0;kl.forEach(k=>{const d=(p-(.06+.88*k.p))*l;e+=k.e*Math.exp(-d*d*.9)});return Math.pow(q.b,.8)*(1+1.5*st*Math.tanh(e*.95))}),lu=Math.min(11*u,w/l*.1),k=(w-lu*(l-1))/ba.reduce((a,b)=>a+b,0),top=Math.max(120,...G.map((q,i)=>/[ÄÖÜ]/.test(B[i])?0:q.o)),um=top/Math.max(top,...G.map(q=>q.o));let x=x0;
  B.forEach((b,i)=>{const q=G[i],bw=ba[i]*k;c.save();c.translate(x,yu);c.scale(bw/q.b,rh*um/top);c.font=ST_SF;c.textAlign='left';c.fillStyle=j?P.ink:stMisch(P.akz,P.ink,m.sanft((r[1]-.12)/.5));c.fillText(b,q.l,0);c.restore();x+=bw+lu})}
 c.globalAlpha=1;m.schild();m.korn(.035)};
