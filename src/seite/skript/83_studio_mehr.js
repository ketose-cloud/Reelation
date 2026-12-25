/* ---------- v2.69: Tech-Video – die fünf Stile ----------
   Jeder Stil ist eine Regel, keine Nachbildung: Er legt fest, was ein Ton, ein Schlag und ein Wort im Bild TUN. Recherche dazu: docs/RECHERCHE.md. */

/* 1 · Partitur – der Song als Notenblatt aus Formen. Rechts vom Strich nur Umrisse, am Strich werden sie mit Farbe gefüllt. Bass = Band, Akkorde = Linsen,
   Melodie = Keile (dick beim Anschlag, dünn beim Ausklingen), Kick = Halbkreis, Snare = Kamm, Hi-Hat = Punkt. */
ST_STIL.partitur=m=>{const{c,D,t,W,H,u,P}=m,kh=m.kopf(P.ink),tx=m.mitText,th=tx?(m.hoch?.25:m.quer?.27:.25)*H:0,yo=kh+(tx?th+20*u:24*u),yu=H-m.ru*(m.hoch?1.5:1.1),G=yu-yo,sek=stKl((D.takt||2)*(m.quer?1.9:1.15),1.7,5.2),xp=W*(m.quer?.34:.4),pps=W/sek,X=q=>xp+(q-t)*pps,min=Math.min(W,H),yb=yu-G*.02,ge=stKl(G/(D.hi-D.lo+4)*2.5,G*.035,G*.075),
  tu=yb-G*(m.quer?.2:.17),to=yo+G*.05,Y=k=>tu-(k-D.lo)/(D.hi-D.lo)*(tu-to),von=t-xp/pps-.2,bis=t+(W-xp)/pps+.2,sicht=(L,r=0)=>L.filter(q=>q.t-r<bis&&q.t+q.l+r>von);
 const dick=ge*1.5,bass=D.toene.filter(q=>q.r==='bass').filter((q,i,A)=>!i||q.t-A[i-1].t>.04),B=sicht(bass,.6),A=sicht(D.toene.filter(q=>q.r==='akkorde')),M=sicht(D.toene.filter(q=>q.r!=='bass'&&q.r!=='akkorde')),kr=Math.min(min*.21,G*(m.quer?.25:.2));
 const schw=(q,x)=>{const a=t-q.t;return a<0?0:m.vib(a,11,.3)*(5+q.v*9)*Math.exp(-(((x-xp)/(W*.2))**2))};   // was gerade klingt, schwingt am Strich
 const bandPfad=()=>{c.beginPath();let vor=null;B.forEach((q,i)=>{const nx=B[i+1],x0=X(q.t),x1=Math.max(x0+2,X(Math.min(q.t+q.l,nx?nx.t:1e9))),y=Y(q.k);if(vor&&x0-vor[0]<pps*.5){const mx=Math.min((x0-vor[0])*.5+18*u,60*u);c.bezierCurveTo(vor[0]+mx,vor[1],x0-mx,y,x0,y)}else c.moveTo(x0,y);const n=Math.max(1,Math.ceil((x1-x0)/(16*u)));for(let j=1;j<=n;j++){const x=x0+(x1-x0)*j/n;c.lineTo(x,y+(m.klingt(q)||t-q.t-q.l<.5?schw(q,x)*Math.sin(Math.PI*j/n)*1.5:0))}vor=[x1,y]})};
 const linse=q=>{const x0=X(q.t),w=Math.max(20*u,q.l*pps),h=Math.min(ge*2.5,w*.55)*(.75+.5*q.v),y=Y(q.k),kl=m.klingt(q)?m.vs*7*u*(.5+.5*Math.exp(-(t-q.t)/.5)):0,n=kl||t-q.t<1.8&&t>q.t?Math.min(220,Math.max(24,Math.ceil(w/(12*u)))):Math.min(60,Math.max(14,Math.ceil(w/(26*u)))),P1=[];for(let j=0;j<=n;j++){const p=j/n,x=x0+w*p,d=schw(q,x)+(kl?kl*Math.sin((x-xp)/(34*u)-t*24)*Math.exp(-(((x-xp)/(W*.13))**2)):0),b=h*.55*Math.pow(4*p*(1-p),.8);P1.push([x,y+d,b])}
  c.beginPath();P1.forEach(([x,Y0,b],j)=>j?c.lineTo(x,Y0-b):c.moveTo(x,Y0-b));for(let j=n;j>=0;j--)c.lineTo(P1[j][0],P1[j][1]+P1[j][2]);c.closePath()};
 const keil=q=>{const x0=X(q.t),w=Math.max(26*u,q.l*pps*.96),h=ge*.62*(.75+.6*q.v)*(1+.5*m.stoss(t-q.t,.09)),y=Y(q.k),d=schw(q,xp)*1.6;c.beginPath();c.moveTo(x0,y-h+d);c.lineTo(x0+w,y);c.lineTo(x0,y+h+d);c.closePath()};
 const teil=fertig=>{const lw=3.2*u,mal=(f,al=1,rand=0)=>{c.fillStyle=f;c.globalAlpha=fertig?al:.13;c.fill();c.globalAlpha=1;c.strokeStyle=fertig?P.bg:P.ink;c.lineWidth=lw;if(!fertig||rand)c.stroke()};
  sicht(D.hits.kick,.7).forEach(q=>{const a=t-q.t,r=kr*(.62+.38*q.v)*(1+.22*m.stoss(a,.09));c.beginPath();c.arc(X(q.t)+kr*0,yb+m.vib(a,15,.12)*3,r,Math.PI,0);c.closePath();mal(P.drums)});
  c.lineCap='round';if(B.length){bandPfad();if(fertig){c.strokeStyle=P.bass;c.lineWidth=dick;c.stroke()}else{c.strokeStyle=P.ink;c.lineWidth=dick;c.stroke();c.strokeStyle=stMisch(P.bg,P.bass,.13);c.lineWidth=dick-lw*2;c.stroke()}}c.lineCap='butt';
  A.forEach(q=>{linse(q);mal(P.akkorde,.92,1)});
  sicht(D.hits.snare,.4).forEach(q=>{const a=t-q.t,h=kr*1.1*(.6+.4*q.v)*(1+.3*m.stoss(a,.08)),x=X(q.t);for(let i=0;i<6;i++){const hh=h*(1-i*.13);c.beginPath();c.rect(x+i*13*u+m.vib(a-i*.012,19,.1)*3.5,yb-hh,7*u,hh);mal(P.ink)}});
  M.forEach(q=>{keil(q);mal(P.melodie,1,1)});
  sicht(D.hits.hat,.2).forEach(q=>{const a=t-q.t;c.beginPath();c.arc(X(q.t),yb+26*u,9*u*(1+1.1*m.stoss(a,.07)),0,7);mal(P.ink)});
  sicht(D.hits.perc,.2).forEach(q=>{const a=t-q.t,s=15*u*(1+.9*m.stoss(a,.08));c.beginPath();c.rect(X(q.t)-s,yb-kr*1.35-s+m.vib(a,16,.12)*4,s*2,s*2);mal(P.drums)})};
 D.takte.forEach(q=>{const x=X(q.t),b=(D.takt||2)*pps;if(x>-b&&x<W&&q.n%2)m.r(x,yo,b,yb-yo,stMisch(P.bg,P.ink,.055))});
 m.rahmen(xp,0,W-xp,H,()=>teil(0));m.rahmen(0,0,xp,H,()=>teil(1));
 // Der Strich ist eine Saite: Sie biegt sich dort, wo gerade ein Ton anschlägt
 const S=D.toene.filter(q=>t-q.t>=0&&t-q.t<1.3).slice(-14);c.strokeStyle=P.ink;c.lineWidth=6*u;c.beginPath();for(let i=0;i<=90;i++){const y=yo-10*u+(yb-yo+10*u)*i/90;let d=0;S.forEach(q=>{const z=(y-Y(q.k))/(G*.09);d+=m.vib(t-q.t,12,.22)*q.v*17*Math.exp(-z*z)});i?c.lineTo(xp+d,y):c.moveTo(xp+d,y)}c.stroke();m.r(0,yb,W,5*u,P.ink);
 const z=m.zeile(),w=W-2*m.rx-(m.hoch?40*u:0);if(z)m.wortweise(z,m.rx,kh,w,th,{max:(m.quer?190:210)*u,g:800,b:'condensed',f:P.ink,unten:0,zab:.95})};

/* 2 · Module – ein Baukasten aus Grundformen auf festem Raster. Jede Kachel gehört zu einem Ton oder einer Trommel und dreht sich bei jedem Anschlag um 90 Grad.
   Alle vier Takte wird neu gelegt. Der Text bekommt eigene Reihen. */
ST_STIL.module=m=>{const{c,D,t,W,H,u,P}=m,cs=Math.round(W/(Math.min(W,H)*(m.hoch?.25:.25))),rs=Math.round(H/(W/cs)),cw=W/cs,ch=H/rs,ab=m.abschnitt(),sd=ab.i*17.3+3,R=D.rollen.filter(r=>r!=='stimme'&&r!=='fx'),arten=['kick','snare','hat','perc'].filter(k=>D.hits[k].length),ton={},of=m.offen(.26),z=m.zeile();
 ['bass','akkorde','melodie'].forEach(r=>{const L=D.toene.filter(q=>(q.r===r)&&q.t>=ab.t-.5&&q.t<ab.t+(D.takt||2)*4+.5);ton[r]=[...new Set((L.length?L:D.toene.filter(q=>q.r===r)).map(q=>q.k))]});
 const topf=[].concat(arten.length?['drums','drums']:[],ton.bass.length?['bass']:[],ton.akkorde.length?['akkorde','akkorde']:[],ton.melodie.length?['melodie','melodie']:[]);if(!topf.length)topf.push('drums');
 const tz=m.mitText?(m.hoch?3:m.quer?2:2):0,ty=Math.max(1,Math.floor((rs-tz)/2)),bel={},K=[];let nr={};
 for(let y=0;y<rs;y++)for(let x=0;x<cs;x++){if(bel[x+'_'+y])continue;const s=stRnd(sd+x*3.7+y*11.9),imText=q=>tz&&q>=ty&&q<ty+tz;let g=1;if(s<.34&&x+1<cs&&y+1<rs&&!bel[(x+1)+'_'+y]&&imText(y)===imText(y+1))g=2;for(let i=0;i<g;i++)for(let j=0;j<g;j++)bel[(x+i)+'_'+(y+j)]=1;const r=topf[Math.floor(stRnd(sd+x*7.1+y*5.3)*topf.length)%topf.length];nr[r]=(nr[r]||0)+1;K.push({x,y,g,r,i:nr[r]-1,f:Math.floor(stRnd(sd*1.3+x*2.9+y*8.3)*8),d:Math.floor(stRnd(sd+x*13+y*3)*4)})}
 const farb=P.F,form=(f,a,k)=>{const h=a/2;c.fillStyle=k;c.beginPath();
  if(f===0){c.moveTo(-h,-h);c.arc(-h,-h,a,0,Math.PI/2);c.closePath();c.fill()}
  else if(f===1){c.arc(0,-h,h,0,Math.PI);c.closePath();c.fill();c.beginPath();c.arc(0,0,h,0,Math.PI);c.closePath();c.fill()}
  else if(f===2){c.arc(0,0,h*.78,0,7);c.fill()}
  else if(f===3){c.moveTo(-h,-h);c.lineTo(h,h);c.lineTo(-h,h);c.closePath();c.fill()}
  else if(f===4){for(let i=0;i<4;i++)c.rect(-h+a*(i+.0)/4,-h,a/8,a);c.fill()}
  else if(f===5){c.strokeStyle=k;c.lineWidth=a/8.5;for(let i=0;i<4;i++){c.beginPath();c.arc(-h,h,a*(.15+i*.25),-Math.PI/2,0);c.stroke()}}
  else if(f===6){c.moveTo(-h,-h);c.arc(h,-h,a,Math.PI/2,Math.PI);c.moveTo(h,h);c.arc(-h,h,a,-Math.PI/2,0);c.fill()}
  else{c.moveTo(-h,-h);c.lineTo(h,-h);c.lineTo(-h,h);c.lineTo(h,h);c.closePath();c.fill()}};
 K.forEach(q=>{const L=q.r==='drums'?D.hits[arten[q.i%Math.max(1,arten.length)]]||[]:D.toene.filter(n=>n.r===q.r&&n.k===ton[q.r][q.i%ton[q.r].length]);let n=0,l=null;for(const e of L){if(e.t>t)break;if(e.t>=ab.t-.02){n++;l=e}}const a=l?t-l.t:9,an=l&&(q.r==='drums'?a<.12:m.klingt(l)),dr=q.d+(n?n-1+m.feder(a,.085,2.4):0),x=q.x*cw,y=q.y*ch,w=cw*q.g,h=ch*q.g;
  const vor=P[q.r];let gi=(q.f+q.d+q.x+q.y)%5;if(farb[gi]===vor)gi=(gi+1)%5;const gr=farb[gi],auf=m.sanft((t-ab.t-(q.x+q.y)*.022)/.24);c.save();c.beginPath();c.rect(x-.5,y-.5,w+1,h+1);c.clip();m.r(x-.5,y-.5,w+1,h+1,gr);
  c.translate(x+w/2+m.vib(a,14,.13)*5*(l?l.v:0),y+h/2+m.vib(a,17,.13)*5*(l?l.v:0));c.scale(w/100,h/100);c.rotate(dr*Math.PI/2);const g=(ab.t<0?1:.0+auf)*(1+.1*m.stoss(a,.1)*(q.f===2?2.4:1)-(q.f===2&&!an?.12:0));c.scale(g,g);form(q.f,100.6,vor);c.restore()});
 // Titel-Kachel unten links
 const tw=Math.min(cs,m.quer?2:2)*cw,tY=H-ch,px=Math.min(ch*.17,46*u),tg=P.ink,tf=stSchriftF(tg,P.F);if(m.O.name||m.O.titel){m.r(0,tY,tw,ch,tg);let a=m.O.name||'',b=m.O.titel||'';const li=m.rx*.55,k=q=>{let s=q;while(s.length>2&&c.measureText(s).width>tw-li*1.7)s=s.slice(0,-1);return s};m.schrift(px,800,'normal');m.s(k(a),li,tY+ch*.36,tf);m.schrift(px,500,'normal');m.s(k(b),li,tY+ch*.36+(a?px*1.18:0),tf);m.schrift(px*.72,600,'normal');m.s((D.bpm?Math.round(D.bpm)+' BPM':'')+'   '+Math.max(1,m.takt().n),li,H-ch*.16,tf)}
 if(of>0){const y=ty*ch,h=tz*ch,bg=P.bg,w=W*of;m.r(0,y,w,h,bg);if(z)m.rahmen(0,y,w,h,()=>m.wortweise(z,m.rx,y+h*.07,W-2*m.rx,h*.86,{max:h*.62,g:900,b:'extra-condensed',f:P.ink,mitte:1,zab:.9,gross:1,blass:.22}))}};

/* 3 · Streifen – ein Feld aus Streifen, jeder ist eine Tonhöhe. Ein Ton lässt seinen Streifen anschwellen, die Nachbarn weichen aus, die Beule läuft weiter.
   Der Text öffnet einen Spalt im Feld. */
ST_STIL.streifen=m=>{const{c,D,t,W,H,u,P}=m,kh=m.kopf(P.ink),yo=kh+6*u,yu=H,G=yu-yo,N=Math.round(m.hoch?30:m.quer?19:22),S=D.saiten.length?D.saiten:[40,44,48,52],n=S.length,reihe=k=>N-1-Math.round((n<2?.5:S.indexOf(k)/(n-1))*(N-1)),sp=m.quer?72:54,of=m.offen(.4),T=[];
 const wem=D.wem||(D.wem={});if(!wem[N]){const z=wem[N]=Array.from({length:N},()=>({}));D.toene.forEach(q=>{if(S.includes(q.k)){const e=z[reihe(q.k)];e[q.r]=(e[q.r]||0)+1}});for(let i=0;i<N;i++)z[i]=Object.entries(z[i]).sort((a,b)=>b[1]-a[1]).map(x=>x[0])[0]||null}
 const pha=x=>{let k=null;for(const q of D.takte){if(q.t<=x+.0005)k=q;else break}return k?stKl((x-k.t)/(D.takt||2)):.5};
 D.toene.forEach(q=>{if(!S.includes(q.k)||q.t>t||t-q.t-q.l>1.5)return;const e=m.huelle(q,.34);if(e>.01)T.push({q,e:e*(.55+.6*q.v),a:t-q.t,i:reihe(q.k),x:.1+.8*pha(q.t)})});
 const kick=m.letzt(D.hits.kick),ka=kick?t-kick.t:9,ks=m.stoss(ka,.13)*(kick?kick.v:0),sn=m.schlag('snare',.09),hh=m.schlag('hat',.05),Y=[];for(let i=0;i<=N;i++)Y.push(new Float32Array(sp+1));const wer=new Array(N).fill(null);T.forEach(q=>{if(!wer[q.i]||q.e>wer[q.i].e)wer[q.i]=q});
 const mitte=Math.round(N*(m.hoch?.5:.5)),gh=G*(m.hoch?.24:m.quer?.4:.36)*of,g=new Float32Array(N);
 for(let j=0;j<=sp;j++){const x=j/sp;for(let i=0;i<N;i++)g[i]=1+ks*2.2*Math.exp(-(((i-N*.86)/(N*.09))**2))*Math.exp(-(((x-.5)/.36)**2));T.forEach(q=>{const br=.085+Math.min(.5,q.a*.55),d=(x-q.x)/br,b=Math.exp(-d*d)*(1-.35*Math.min(1,q.a));g[q.i]+=q.e*6.5*b;if(q.i)g[q.i-1]+=q.e*1.1*b;if(q.i<N-1)g[q.i+1]+=q.e*1.1*b});
  let s0=0,s1=0;for(let i=0;i<N;i++)i<mitte?s0+=g[i]:s1+=g[i];const ym=(1-of)*(yo+G*s0/(s0+s1))+of*(yo+G*.5);let y=yo;for(let i=0;i<N;i++){Y[i][j]=y+(i===mitte?gh/2:0);y+=i<mitte?(ym-gh/2-yo)*g[i]/s0:(yu-ym-gh/2)*g[i]/s1;if(i===mitte-1){m.o=m.o||[];m.o[j]=y;y=ym}if(i===mitte&&0)y+=0}if(gh)for(let i=mitte;i<N;i++){}Y[N][j]=yu}
 // untere Hälfte sauber ab Spaltkante rechnen
 for(let j=0;j<=sp;j++){const y0=m.o[j]+gh;const b=Y[mitte][j]-gh/2;for(let i=mitte;i<N;i++)Y[i][j]=y0+(Y[i][j]-(i===mitte?gh/2:0)-b)*(yu-y0)/Math.max(1,(yu-b-gh/2)-0)}
 for(let i=0;i<N;i++){const w=wer[i],r=w?w.q.r:wem[N][i],ruhig=P[r]||P.ink,an=w?w.e:0,fu=stKl(.5+.36*Math.min(1,an)+.16*sn+.05*hh,0,.93),v=w?m.vib(w.a,9+i%4*1.6,.34)*(10+16*w.q.v):0,mo=2+i%3;c.fillStyle=ruhig;c.beginPath();const un=[];
  for(let j=0;j<=sp;j++){const x=W*j/sp,a=Y[i][j],b=i===mitte-1?m.o[j]:Y[i+1][j],h=(b-a)*fu,q=(b-a-h)/2,d=v*Math.sin(Math.PI*mo*j/sp)*Math.min(1,(b-a)/(70*u));j?c.lineTo(x,a+q+d):c.moveTo(x,a+q+d);un.push([x,a+q+h+d])}for(let j=un.length-1;j>=0;j--)c.lineTo(un[j][0],un[j][1]);c.closePath();c.fill()}
 const z=m.zeile();if(z&&of>.5){const y0=Math.max(...m.o),y1=Math.min(...m.o)+gh;m.wortweise(z,m.rx,y0+gh*.02,W-2*m.rx,y1-y0-gh*.04,{max:gh*(m.quer?.62:.5),g:800,b:'condensed',f:P.ink,mitte:1,zentr:0,zab:.94,blass:.25})}};

/* 4 · Schrift – die Wörter sind das Instrument. Jeder Buchstabe gehört zu Tonhöhen; klingt eine, wird er breit und fett und schiebt die anderen zusammen.
   Die Zeile füllt immer das ganze Bild. Ohne Text spielen Titel und Akkord. */
const ST_BREIT=[['extra-condensed',.625],['condensed',.75],['semi-condensed',.875],['normal',1],['semi-expanded',1.125],['expanded',1.25]],stBM=new Map();
function stBreite(m,x,b,g){const k=x+b+g;let v=stBM.get(k);if(v==null){m.schrift(100,g,b);v=m.c.measureText(x).width/100;if(stBM.size>6000)stBM.clear();stBM.set(k,v)}return v}
ST_STIL.schrift=m=>{const{c,D,t,W,H,u}=m,ab=m.abschnitt(),wahl=m.P.F.filter(f=>m.P.F.filter(q=>stKon(q,f)>=2.4).length>=2),bg=wahl.length?wahl[((ab.i%wahl.length)+wahl.length)%wahl.length]:m.P.bg,ink=stSchriftF(bg,m.P.F),F=m.P.F.filter(f=>f!==bg&&f!==ink&&stKon(f,bg)>=1.9);if(!F.length)F.push(ink);m.r(0,0,W,H,bg);const kh=m.kopf(ink),x0=m.rx*.72,w=W-2*x0,yo=kh+6*u,yu=H-m.ru*.8,G=yu-yo,z=m.zeile();
 let ws,zeit=null;if(z){ws=z.w.map(q=>q.x);zeit=z.w}else{ws=(m.O.titel||m.O.name||'Reelation').split(/\s+/).filter(Boolean).slice(0,6);if(!m.mitText||ws.length<2){const A=stAkkorde(D);let a=null;for(const q of A)if(q.t<=t)a=q;if(a&&a.name)ws=ws.concat(a.name)}}
 ws=ws.map(x=>x.toUpperCase());const zs=(k)=>{const L=ws.map(x=>x.length+.6),ges=L.reduce((a,b)=>a+b,0),R=[];let r=[],s=0,rest=ges;ws.forEach((x,i)=>{const ziel=rest/(k-R.length);if(r.length&&R.length<k-1&&Math.abs(s+L[i]-ziel)>Math.abs(s-ziel)){R.push(r);rest-=s;r=[];s=0}r.push(i);s+=L[i]});R.push(r);return R};
 // Zeilenzahl, bei der die Buchstaben am natürlichsten stehen
 let R=null,gut=1e9;for(let k=1;k<=Math.min(ws.length,m.hoch?7:m.quer?3:5);k++){const q=zs(k),hz=G/q.length*1.28;let p=0;q.forEach(r=>{const nat=r.reduce((a,i)=>a+[...ws[i]].reduce((s,x)=>s+stBreite(m,x,'extra-condensed',800),0)+.2,0)*hz;p+=Math.abs(Math.log(w/nat*.74))});p/=q.length;if(p<gut){gut=p;R=q}}
 const S=D.saiten,E=new Map(),toene=D.toene.filter(q=>q.t<=t&&t-q.t-q.l<1);const alle=ws.join('').length;toene.forEach(q=>{const e=m.huelle(q,.22)*(.5+.6*q.v),i=S.length?Math.round(S.indexOf(q.k)/Math.max(1,S.length-1)*(alle-1)):0;if(S.indexOf(q.k)<0)return;const o=E.get(i);if(!o||e>o.e)E.set(i,{e,a:t-q.t,r:q.r})});
 const kk=m.schlag('kick',.14),sn=m.schlag('snare',.09),akt=ws.map((_,i)=>{if(!zeit)return .5;const a=t-zeit[i].t,b=(zeit[i+1]?zeit[i+1].t:z.e)-t;return a<0?0:m.sanft(a/.07)*(b>0?1:Math.exp(b/.16))}),hoehe=R.map((r,i)=>1+.75*Math.max(...r.map(j=>zeit?akt[j]:0))+(i===R.length-1?.3*kk:0)),hs=hoehe.reduce((a,b)=>a+b,0);
 let y=yo,nr=0;R.forEach((r,ri)=>{const h=G*hoehe[ri]/hs,um=r.some(i=>/[ÄÖÜ]/.test(ws[i]))?.21:0,px=(h-(R.length>1?14*u:0))/(.7+um),B=[]   /* Umlaut-Punkte brauchen Platz über den Versalien */;r.forEach((i,wi)=>{[...ws[i]].forEach(x=>{const e=E.get(nr++)||{e:0,a:9};const en=stKl(e.e),g=Math.round(stKl(520+300*(zeit?akt[i]:.4)+300*en+90*kk,100,900)/20)*20;B.push({x,i,e,en,g,n:stBreite(m,x,'extra-condensed',g)*(1+1.5*en+.35*(zeit?akt[i]:0)),l:0})});if(wi<r.length-1)B.push({x:'',n:.13})});
  const f=w/B.reduce((a,q)=>a+q.n,0);let X=x0;B.forEach((q,j)=>{const b=q.n*f;if(q.x){let bester=ST_BREIT[0],d=1e9;for(const k of ST_BREIT){const v=Math.abs(Math.log(b/(stBreite(m,q.x,k[0],q.g)*px)));if(v<d){d=v;bester=k}}const nb=stBreite(m,q.x,bester[0],q.g)*px,sx=b/nb*.985,a=q.e.a,ja=!zeit||t>=zeit[q.i].t;c.save();c.translate(X+m.vib(a,15,.16)*5,y+px*(.7+um)+m.vib(a,12,.2)*9*q.en+(sn>.02?m.vib(sn?Math.max(0,-Math.log(sn)*.09):9,18,.09)*4*(j%2?1:-1):0));c.scale(sx,1);m.schrift(px,q.g,bester[0]);const klang=q.en>.12?F[{bass:0,akkorde:1,melodie:2,fx:2}[q.e.r]%F.length]:null;c.globalAlpha=ja?1:.2;m.s(q.x,0,0,ink);if(klang){c.globalAlpha=stKl(q.en*1.7)*(ja?1:.3);m.s(q.x,0,0,klang)}c.restore()}X+=b});y+=h})};

/* 5 · Glas – Lichter hinter Riffelglas. Jeder Ton leuchtet an seiner Stelle auf, jede Rille bricht das Licht einzeln und zittert beim Anschlag.
   Kommende Wörter stehen noch hinter dem Glas, beim Singen treten sie scharf hervor. */
let stLicht=null,stText=null,stKorn=null;
const stLein=(q,w,h)=>{q=q||document.createElement('canvas');if(q.width!==w||q.height!==h){q.width=w;q.height=h}return q},stRgba=(h,a)=>'rgba('+[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)).join()+','+a.toFixed(3)+')';
ST_STIL.glas=m=>{const{c,D,t,W,H,u,P}=m,dunkel=stHell(P.bg)<.2,k=8,lw=Math.ceil(W/k),lh=Math.ceil(H/k);stLicht=stLein(stLicht,lw,lh);const g=stLicht.getContext('2d');g.globalAlpha=1;g.globalCompositeOperation='source-over';g.fillStyle=P.bg;g.fillRect(0,0,lw,lh);
 const tf=dunkel?'#ffffff':stSchriftF(P.bg,P.F),L={};['drums','bass','akkorde','melodie','ink'].forEach(r=>{let f=P[r];if(r!=='ink'||m.mitText)for(let i=0;i<9&&stKon(f,tf)<(m.mitText?2.9:1.6);i++)f=stMisch(f,dunkel?P.bg:'#ffffff',.16);L[r]=f});
 const fleck=(x,y,rx,ry,f,a)=>{if(a<.01)return;g.save();g.translate(x*lw,y*lh);g.scale(rx*lw,ry*lh);const q=g.createRadialGradient(0,0,0,0,0,1);q.addColorStop(0,stRgba(f,a));q.addColorStop(.42,stRgba(f,a*.72));q.addColorStop(.75,stRgba(f,a*.2));q.addColorStop(1,stRgba(f,0));g.fillStyle=q;g.fillRect(-1,-1,2,2);g.restore()},r0=t+D.start,wo=(i,a)=>[.5+.42*Math.sin(r0*.11*(1+i*.23)+i*2.1),.5+.4*Math.cos(r0*.09*(1+i*.31)+i*1.7)];
 ['bass','akkorde','melodie','drums'].forEach((r,i)=>{const[x,y]=wo(i);fleck(x,y,.75,.42,L[r],r==='drums'?.3:.5)});
 const lo=D.lo,hi=D.hi,kick=m.schlag('kick',.2),T=D.toene.filter(q=>q.t<=t&&t-q.t-q.l<1.6);fleck(.5,1.02,.95+.25*kick,.16+.24*kick,L.drums,.25+.75*kick);
 T.forEach(q=>{const e=m.huelle(q,.4)*(.6+.5*q.v),x=.08+.84*(q.k-lo)/(hi-lo),y=q.r==='bass'?.74:q.r==='akkorde'?.5:.26,s=q.r==='bass'?1.7:1;fleck(x,y,.12*s*(m.quer?.7:1),(q.r==='bass'?.2:.3)*(.7+.5*e),L[q.r]||L.melodie,Math.min(1,e*1.1));if(dunkel&&!m.mitText)fleck(x,y,.045*s,.13*(.6+.6*e),'#ffffff',e*.55)});
 const sn=m.schlag('snare',.1);if(sn>.02)fleck(.5,.1,1,.12+.1*sn,L.ink,.5*sn);
 // Rillen: jede zeigt einen breiteren Ausschnitt des Lichts, seitlich gestaucht
 const n=Math.round(W/(m.hoch?58:66)/u*1),b=W/n;c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';const ruck=i=>{const x=(i+.5)/n;let d=0;T.forEach(q=>{const a=t-q.t;if(a<1.2){const z=(x-(.08+.84*(q.k-lo)/(hi-lo)))/.1;d+=m.vib(a,10,.24)*q.v*26*Math.exp(-z*z)}});return d};
 for(let i=0;i<n;i++){const br=b*3.4,sx=stKl(((i+.5)*b-br/2+ruck(i))/k,0,lw-br/k);c.save();c.translate((i+1)*b,0);c.scale(-1,1);c.drawImage(stLicht,sx,0,br/k,lh,-.5,0,b+1,H);c.restore()}
 for(let i=0;i<n;i++){const v=c.createLinearGradient(i*b,0,(i+1)*b,0),s=dunkel?.34:.16,w=dunkel?.13:.34;v.addColorStop(0,'rgba(255,255,255,'+w+')');v.addColorStop(.12,'rgba(255,255,255,'+w*.25+')');v.addColorStop(.5,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,'+s+')');c.fillStyle=v;c.fillRect(i*b,0,b+.6,H)}
 // feines festes Korn gegen Streifen in den Verläufen
 if(!stKorn){stKorn=document.createElement('canvas');stKorn.width=stKorn.height=256;const q=stKorn.getContext('2d'),I=q.createImageData(256,256);for(let i=0;i<65536;i++){const v=stRnd(i*.731+i%256)>.5?255:0;I.data[i*4]=I.data[i*4+1]=I.data[i*4+2]=v;I.data[i*4+3]=6}q.putImageData(I,0,0)}c.fillStyle=c.createPattern(stKorn,'repeat');c.fillRect(0,0,W,H);
 m.kopf(tf);const z=m.zeile();if(!z)return;const hb=H*(m.hoch?.4:.6),w=W-2*m.rx,S=m.satz(z.w.map(q=>q.x),w,hb,(m.quer?230:235)*u,700,'normal',1);if(!S)return;stText=stLein(stText,W,H);const q=stText.getContext('2d');q.clearRect(0,0,W,H);q.textBaseline='alphabetic';const alt=m.c;m.c=q;let y=(H-S.h)/2+S.la*.82;const O=[];
 S.R.forEach(R=>{R.forEach(p=>{m.schrift(S.px,700,'normal');m.s(p.x,m.rx+p.X,y,tf);O.push([p,y])});y+=S.la});m.c=alt;
 O.forEach(([p,y])=>{const a=t-z.w[p.i].t,kl=m.sanft((a+.05)/.2),x0=m.rx+p.X-S.px*.1,x1=x0+p.b+S.px*.2,oy=Math.max(0,y-S.px*.76),h=S.px*1.01,vz=m.vib(a,15,.12)*S.px/(100*u);c.save();c.beginPath();c.rect(x0,oy-20*u,x1-x0,h+40*u);c.clip();
  if(kl<1){c.globalAlpha=.5+.5*kl;const v=1+1.5*(1-kl);for(let i=Math.floor(x0/b);i*b<x1;i++){const br=b*v,mi=(i+.5)*b;c.drawImage(stText,mi-br/2,oy,br,h,i*b,oy,b+.5,h)}}else c.drawImage(stText,x0,oy,x1-x0,h,x0+vz*1.5,oy+vz*2-S.px*.03*m.stoss(a-.15,.08),x1-x0,h);c.restore()});c.globalAlpha=1};

/* ---- Akkorde: Einsätze bündeln, Namen finden ---- */
const ST_AKK=[['',[0,4,7]],['m',[0,3,7]],['7',[0,4,7,10]],['m7',[0,3,7,10]],['maj7',[0,4,7,11]],['mMaj7',[0,3,7,11]],['dim',[0,3,6]],['m7b5',[0,3,6,10]],['dim7',[0,3,6,9]],['aug',[0,4,8]],['sus2',[0,2,7]],['sus4',[0,5,7]],['6',[0,4,7,9]],['m6',[0,3,7,9]],['add9',[0,2,4,7]],['madd9',[0,2,3,7]],['9',[0,2,4,7,10]],['m9',[0,2,3,7,10]],['maj9',[0,2,4,7,11]],['m11',[0,3,5,7,10]],['5',[0,7]]],ST_KN=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
function stAkkName(K){const pc=[...new Set(K.map(k=>k%12))],tief=Math.min(...K)%12;if(pc.length===1)return ST_KN[pc[0]];let best=null;for(const r of pc)for(const[n,I]of ST_AKK){const hat=I.filter(i=>pc.includes((r+i)%12)).length,zu=pc.length-hat,fehlt=I.length-hat;if(zu||fehlt>(I.length>3?1:0)||fehlt&&!pc.includes((r+(I.includes(3)?3:4))%12))continue;const p=(r===tief?1:0)-fehlt*1.2-I.length*.05;if(!best||p>best[0])best=[p,ST_KN[r]+n+(r===tief?'':'/'+ST_KN[tief])]}return best?best[1]:null}
function stAkkorde(D){if(D.akk)return D.akk;let L=D.toene.filter(q=>q.r==='akkorde');if(L.length<3)L=D.toene.filter(q=>q.r==='melodie');if(L.length<3)L=D.toene;const E=[];L.forEach(q=>{const e=E[E.length-1];if(e&&q.t-e.t<.05)e.n.push(q);else E.push({t:q.t,n:[q]})});
 const A=E.map(e=>{const M=new Map();L.forEach(q=>{if(q.t<=e.t+.05&&q.t+Math.max(.1,q.l)>e.t+.07)M.set(q.k,q)});return{t:e.t,n:[...M.values()].sort((a,b)=>a.k-b.k)}}).filter(a=>a.n.length);
 A.forEach((a,i)=>{const nx=A[i+1];a.b=Math.min(nx?nx.t:1e9,Math.max(...a.n.map(q=>q.t+Math.max(.1,q.l))));a.name=stAkkName(a.n.map(q=>q.k))});return D.akk=A}
