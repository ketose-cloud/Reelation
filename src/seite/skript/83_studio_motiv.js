/* ---------- v2.83: Tech-Video – Motiv ----------
   Eine Figur je Video, passend zu einem Wort aus dem Songtext. Sie dreht sich langsam im Takt, jeder Ton lässt seine Flächen aufleuchten, die Kick gibt ihr einen weichen Stoß,
   und wenn das Wort gesungen wird, dreht sie sich einmal ganz herum. Zwei Zeichenarten: aus Schriftzeichen oder aus flachen Flächen. O.motiv = {k, stil, seed, wann: [Sekunden]} */
const stFigM=new Map();
// ein ebenes Vieleck in Dreiecke zerlegen (Ohren abschneiden), auch wenn es Einbuchtungen hat
function stDrei(p){const n=p.length;if(n===3)return[[0,1,2]];let N=[0,0,0];for(let i=0;i<n;i++){const a=p[i],b=p[(i+1)%n];N[0]+=(a[1]-b[1])*(a[2]+b[2]);N[1]+=(a[2]-b[2])*(a[0]+b[0]);N[2]+=(a[0]-b[0])*(a[1]+b[1])}const k=N.map(Math.abs),m=k[2]>=k[0]&&k[2]>=k[1]?2:k[1]>=k[0]?1:0,[u,v]=[[1,2],[2,0],[0,1]][m],s=Math.sign(N[m])||1,q=p.map(x=>[x[u],x[v]*s]),kr=(a,b,c)=>(q[b][0]-q[a][0])*(q[c][1]-q[a][1])-(q[b][1]-q[a][1])*(q[c][0]-q[a][0]),I=[...p.keys()],D=[];
 for(let w=0;I.length>3&&w<200;w++){let ok=0;for(let i=0;i<I.length;i++){const a=I[(i+I.length-1)%I.length],b=I[i],c=I[(i+1)%I.length];if(kr(a,b,c)<=1e-9)continue;if(I.some(x=>x!==a&&x!==b&&x!==c&&kr(a,b,x)>=0&&kr(b,c,x)>=0&&kr(c,a,x)>=0))continue;D.push([a,b,c]);I.splice(i,1);ok=1;break}if(!ok)break}D.push(...(I.length===3?[I]:I.slice(1,-1).map((_,i)=>[I[0],I[i+1],I[i+2]])));return D}
function stFigur(mo){const s=mo.k+'/'+(mo.k==='kristall'?mo.seed:'');let F=stFigM.get(s);if(F)return F;const roh=mo.k==='kristall'?stKristall(mo.seed):ST_FIG[mo.k].f();let R=0,hh=0;for(const f of roh)for(const p of f.p){R=Math.max(R,Math.hypot(p[0],p[2]),Math.abs(p[1]));hh=Math.max(hh,Math.abs(p[1]))}if(hh<R*.62)R*=.82;   // flache Figuren (Auto, Flugzeug) dürfen etwas breiter sein
 F=roh.map((f,i)=>({a:f.a,p:f.p.map(p=>p.map(v=>v/R)),d:stDrei(f.p),g:Math.floor(stRnd(i*1.7+.3)*12)}));if(stFigM.size>8)stFigM.delete(stFigM.keys().next().value);stFigM.set(s,F);return F}
// Lage zur Zeit t: Flächen in Bildkoordinaten (−1 … 1, y nach unten), von hinten nach vorn, mit Licht 0…1 und wie stark sie gerade klingen
StMal.prototype.figur=function(){if(this._fig)return this._fig;const{t,D,O}=this,mo=O.motiv,F=stFigur(mo),I=ST_FIG[mo.k]||{dr:1},T=(D.takt||2)*4,ph=2*Math.PI*(t+D.start)/T;let dreh=0,wort=0;for(const w of mo.wann||[]){const a=t-w;if(a<-.05)break;if(a<1.5){const p=stKl((a+.05)/1.15);dreh=2*Math.PI*(1-(1-p)**3);wort=this.sanft((a+.05)/.12)*this.sanft((1.5-a)/.5)}}
 const kl=new Float32Array(12);for(const n of D.toene){const a=t-n.t;if(a<0)break;if(a>n.l+1)continue;const e=this.huelle(n,.3)*n.v*(1-Math.exp(-a/.03)),i=((n.k*7)%12+12)%12;if(e>kl[i])kl[i]=e}
 const ki=this.letzt(D.hits.kick||[]),ka=ki?t-ki.t:9,st=ki&&this.vs?ki.v*(1-Math.exp(-ka/.03))*Math.exp(-ka/.2)*this.vs:0,gr=(I.gr||0)*Math.PI/180,yaw=(I.dr===1?ph:(I.gr?-gr*.75:0)+Math.sin(ph)*(I.gr?.38:.5))+dreh,kip=(I.kip==null?.12:I.kip)+.07*Math.sin(ph*.5+1),k=.93*(1+.07*st+.05*wort),cy=Math.cos(yaw),sy=Math.sin(yaw),cx=Math.cos(kip),sx=Math.sin(kip),auf=1/3.6,L=[-.46,.62,.64],aus=[];
 for(const f of F){const p=f.p.map(([x,y,z])=>{const X=x*cy+z*sy,Z=z*cy-x*sy,Y=y*cx-Z*sx,Q=y*sx+Z*cx,q=k/(1-Q*auf);return[X*q,-Y*q,Q,X,Y,q]});
  // Normale im Raum (Newell), immer zum Betrachter gedreht
  let a=0,b=0,c=0;for(let i=0;i<p.length;i++){const A=p[i],B=p[(i+1)%p.length];a+=(A[4]-B[4])*(A[2]+B[2]);b+=(A[2]-B[2])*(A[3]+B[3]);c+=(A[3]-B[3])*(A[4]+B[4])}const l=Math.hypot(a,b,c)||1;if(c<0){a=-a;b=-b;c=-c}
  const li=stKl((a*L[0]+b*L[1]+c*L[2])/l),gl=Math.pow(stKl((a*-.24+b*.36+c*.9)/l),18);aus.push({p,d:f.d,l:stKl(.16+.74*li+.3*gl),e:kl[f.g],a:f.a})}
return this._fig={F:aus,wort,st}};
/* Raster mit Tiefe: welche Fläche liegt an jedem Punkt vorn? sx, sy = Punkte je Einheit; Ergebnis: Nummer der Fläche + 1, 0 = nichts */
let stTi=new Float32Array(0),stNu=new Uint16Array(0);
function stTiefe(F,nx,ny,sx,sy){const n=nx*ny;if(stTi.length<n){stTi=new Float32Array(n);stNu=new Uint16Array(n)}stTi.fill(0,0,n);stNu.fill(0,0,n);const T=stTi,N=stNu,cx=nx/2,cy=ny/2;
 F.forEach((f,k)=>{for(const[i0,i1,i2]of f.d){const a=f.p[i0],b=f.p[i1],c=f.p[i2],x0=cx+a[0]*sx,y0=cy+a[1]*sy,x1=cx+b[0]*sx,y1=cy+b[1]*sy,x2=cx+c[0]*sx,y2=cy+c[1]*sy,ar=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0);if(Math.abs(ar)<1e-6)continue;
  const ya=Math.max(0,Math.ceil(Math.min(y0,y1,y2)-.5)),ye=Math.min(ny-1,Math.floor(Math.max(y0,y1,y2)-.5)),zx=((b[5]-a[5])*(y2-y0)-(c[5]-a[5])*(y1-y0))/ar,zy=((c[5]-a[5])*(x1-x0)-(b[5]-a[5])*(x2-x0))/ar;
  for(let y=ya;y<=ye;y++){const Y=y+.5;let l=1e9,r=-1e9;for(const[ax,ay,bx,by]of[[x0,y0,x1,y1],[x1,y1,x2,y2],[x2,y2,x0,y0]]){if((ay<=Y)===(by<=Y))continue;const x=ax+(Y-ay)*(bx-ax)/(by-ay);if(x<l)l=x;if(x>r)r=x}
   const xa=Math.max(0,Math.ceil(l-.5)),xe=Math.min(nx-1,Math.ceil(r-.5)-1);let q=a[5]+(xa+.5-x0)*zx+(Y-y0)*zy,o=y*nx+xa;for(let x=xa;x<=xe;x++,o++,q+=zx)if(q>T[o]){T[o]=q;N[o]=k+1}}}});return N}
// gemalt wird in ein Quadrat um (x, y), r = halbe Größe
StMal.prototype.motiv=function(x,y,r,al=1,grund=1,stil){const mo=this.O.motiv;if(!mo||al<.01||r<6)return;const{c,P,u}=this,{F,wort}=this.figur();
 if((stil||mo.stil)!=='zeichen'){ // Flächen: Licht mischt Tinte und Grund, der Akzent bleibt für die Akzent-Flächen und für das, was klingt
  const hell=P.dunkel?P.ink:P.bg,dkl=P.dunkel?P.bg:P.ink,ton=f=>{const l=f.l,g=f.a===2?stMisch(dkl,hell,.06+.16*l):f.a===1?l>.62?stMisch(P.akz,hell,(l-.62)*.9):stMisch(P.akz,dkl,(.62-l)*1.05):f.a===3?stMisch(dkl,stMisch(P.b,hell,.2),.16+.72*l):stMisch(dkl,hell,.13+.74*l);return stRgb(f.a===2?g:stMisch(g,P.akz,stKl(f.e*.85+wort*.3)*(f.a===1?.4:.9)))},Q=F.map(ton),
   n=Math.ceil(2.7*r),s=2,N=stTiefe(F,n*s,n*s,r*s,r*s),k=stLein(stMoB||(stMoB=document.createElement('canvas')),n,n),g=k.getContext('2d',{willReadFrequently:true}),I=g.createImageData(n,n),d=I.data,w=n*s;
  for(let j=0,o=0;j<n;j++)for(let i=0;i<n;i++,o+=4){const p=j*s*w+i*s;let A=0,R=0,G=0,B=0;for(const e of[p,p+1,p+w,p+w+1]){const f=N[e];if(f){const q=Q[f-1];A++;R+=q[0];G+=q[1];B+=q[2]}}if(A){d[o]=R/A;d[o+1]=G/A;d[o+2]=B/A;d[o+3]=A*63.75}}
  g.putImageData(I,0,0);c.save();c.globalAlpha=al;c.drawImage(k,x-n/2,y-n/2);c.restore();return}
 // Zeichen: je Zelle 3 × 4 Punkte, daraus Licht, Farbe und Kante; jede Zelle wird ein Zeichen
 const zk=Math.max(.62,Math.min(1,r/u/300)),bx=ST_CW*zk*u,by=ST_CH*zk*u,nx=Math.ceil(2.7*r/bx),ny=Math.ceil(2.7*r/by),a=3,b=4,N=stTiefe(F,nx*a,ny*b,r/bx*a,r/by*b),Z=stZellen(nx,ny),ink=stRgb(P.ink),akz=stRgb(P.akz),ne=stRgb(P.b),G=ST_GI,DE=new Float32Array(nx*ny),FL=new Uint16Array(nx*ny);
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){let A=0,L=0,E=0;const z=j*nx+i,M=new Map();for(let q=0;q<b;q++)for(let p=0;p<a;p++){const k=N[(j*b+q)*nx*a+i*a+p];if(!k)continue;const f=F[k-1];A++;L+=f.l;E+=f.e;M.set(k,(M.get(k)||0)+1)}DE[z]=A/(a*b);if(!A)continue;let vo=0,wer=0;M.forEach((v,k)=>{if(v>vo){vo=v;wer=k}});FL[z]=wer;const art=F[wer-1].a,l=L/A,v=art===2?.1:P.dunkel?.12+.95*l:.25+.95*(1-l),F0=art===1?akz:art===3?ne:ink,h=stKl(E/A*1.1+wort*.35)*(art===2?.2:1);
  Z.set(z,(v+.55*h)*DE[z]*(P.dunkel?1.25:1.1),[0,1,2].map(n=>F0[n]+(akz[n]-F0[n])*h),ST_RAMPE[Math.min(11,1+Math.round(stKl(v*.95+.25*h)*10))])}
 // Umriss: wo die Figur aufhört, liegt ein Strich in Richtung der Kante
 for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const z=j*nx+i;if(DE[z]<.3)continue;const gx=DE[z+1]-DE[z-1],gy=DE[z+nx]-DE[z-nx];if(Math.hypot(gx,gy)<.62)continue;const w=((Math.atan2(gx*bx,-gy*by)*180/Math.PI)%180+180)%180;Z.g[z]=w<22||w>158?G[gy>0?'_':'-']:w<68?G['/']:w<112?G['|']:G['\\'];Z.k[z]=Math.max(Z.k[z],1)}
 c.save();if(grund){c.globalAlpha=al;c.fillStyle=stRgba(P.bg,.94);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)if(DE[j*nx+i]>.12){let e=i;while(e<nx&&DE[j*nx+e]>.12)e++;c.fillRect(x-nx*bx/2+(i-.4)*bx,y-ny*by/2+(j-.2)*by,(e-i+.8)*bx,by*1.4);i=e}}c.globalAlpha=al;Z.malen(c,x-nx*bx/2,y-ny*by/2,nx*bx,ny*by,P.dunkel?.3:.12,P.dunkel?1.5:2.7);c.restore()};
let stMoB=null;
// Nummer der Zeile, die zuletzt begonnen hat (auch in den Pausen danach), und weicher Übergang von ihrem Vorgänger: [Nummer, 0 … 1]
StMal.prototype.stand=function(d=.6){const Z=this.mitText?this.O.zeilen:[];let i=-1;for(let j=0;j<Z.length;j++)if(Z[j].s-.12<=this.t)i=j;else break;return[i,i<0?1:this.sanft((this.t-Z[i].s+.12)/d)]};

