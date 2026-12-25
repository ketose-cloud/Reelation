// v2.30 – „ich cutte die Sätze da, wo ich sie sage – im Zweizeiligen muss er dann 1, 2 zusammenfügen“: je zwei deiner Zeilen
// werden EINE Einblendung (eine Zeile pro Reihe), die zweite kommt dazu, wenn du sie rappst (r2). Gespeichert wird nie gepaart.
function pairGroups(st){const L=CAPS.filter(c=>c.t.trim()&&c.e>c.s),map=new Map(),list=[];
 for(let i=0;i<L.length;i++){const a=L[i],b=L[i+1];
  if(st&&st.pair&&b&&!/\//.test(a.t)&&!/\//.test(b.t)&&b.s-a.e<=0.8&&b.e-a.s<=8){const o={t:a.t.trim()+' / '+b.t.trim(),s:a.s,e:b.e,r2:b.s,pair:1};
   if(capWs(a)&&capWs(b))o.w=a.w.concat(b.w);map.set(a,o);map.set(b,o);list.push(o);i++}else{map.set(a,a);list.push(a)}}
 return{map,list}}
function capsOut(st){st=st||capStyle();if(!st.pair)return capsClean();return pairGroups(st).list.map(c=>{const o={t:c.t.trim().replace(/\s*\/\s*/g,' / '),s:+(+c.s).toFixed(2),e:+(+c.e).toFixed(2)},ws=capWs(c);
 if(ws)o.w=ws;if(c.r2!=null)o.r2=+(+c.r2).toFixed(2);return o})}
/* ---- Zeilen bilden: wie ein Mensch – an Pausen und Satzzeichen, nie nach „der/von/und …“, und so, wie DU sonst trennst */
const FW=new Set(__FUNCWORDS__);let LEARN={bond:{},avg:0,n:0};
const nw=w=>String(w).toLowerCase().replace(/’/g,"'").replace(/[^\p{L}\p{N}']+/gu,'');
function wpcN(){const v=$('wpc').value;return v==='ich'?'ich':+v||3}
// v2.49 – „ich rap ja in Versen … und meistens ist ein Wort zu früh oder zu spät“. Gemessen an 23 deiner Abschnitte (430 Zeilen): deine Zeilen fangen
// nicht auf der Eins an, aber in einem Abschnitt immer an derselben Stelle IM Schlag (Bündelung 0,43 statt 0,25 bei zufälligen Wörtern).
// flowPos(t) = Zeit in Schlägen (echte Beats aus dem KI-Takt); group() probiert 16 Lagen und nimmt die, bei der alles am besten aufgeht.
function flowPos(){const B=song&&song.an&&song.an.ai&&song.an.beats;if(!B||B.length<8)return null;const k=song.an.bpm>110?2:1,b=B.filter((x,i)=>i%k===0).map(x=>x-song.start);
 return t=>{let i=0,j=b.length-2;while(i<j){const m=(i+j+1)>>1;if(b[m]<=t)i=m;else j=m-1}return i+(t-b[i])/Math.max(0.05,b[i+1]-b[i])}}
function group(ws,n){const phr=[],ich=n==='ich',two=!ich&&n>=6,tgt=ich?(LEARN.n>=8&&LEARN.avg>2?Math.max(2.8,Math.min(5,LEARN.avg)):3.5):two?Math.max(4,Math.min(7,LEARN.n>=8&&LEARN.avg>2?LEARN.avg+1:5)):n,
  maxc=ich?24:two?38:(n<=2?16:26),maxw=ich||two?9:n+2,fp=ich||n>=3&&!two?flowPos():null;
 ws.forEach((w,i)=>{const p=ws[i-1];if(!p||w.s-p.e>0.35||/[.,!?;:]$/.test(p.w)||p.br)phr.push([]);phr[phr.length-1].push(w)});
 const run=ph0=>{const pc=w=>fp?1-Math.cos(2*Math.PI*(fp(w.s)-ph0)):0;
  const cost=(ph,i,j)=>{const k=j-i;let ch=-1;for(let q=i;q<j;q++)ch+=ph[q].w.length+1;
   let c=(k>tgt?(ich?0.5:0.9):0.35)*(k-tgt)*(k-tgt);if(ch>maxc)c+=(ch-maxc)*0.7;
   if(j<ph.length){const a=nw(ph[j-1].w),b=nw(ph[j].w),bd=LEARN.bond[a+'|'+b]||0;
    if(FW.has(a))c+=3;if(bd>0)c+=2.5*Math.min(3,bd);else if(bd<0)c-=1.5*Math.min(3,-bd);
    c-=Math.min(0.3,Math.max(0,ph[j].s-ph[j-1].e))*8;if(/[,;:!?.]$/.test(ph[j-1].w))c-=2}
   if(k===1&&tgt>1&&ph.length>1)c+=nw(ph[i].w).length<6?1.2:0.4;return c+pc(ph[i])*(i?1:0.5)};
  let tot=0;const out=[];
  for(const ph of phr){const m=ph.length,best=[0],from=[0];
   for(let j=1;j<=m;j++){best[j]=1e9;for(let i=Math.max(0,j-maxw);i<j;i++){const v=best[i]+cost(ph,i,j);if(v<best[j]){best[j]=v;from[j]=i}}}
   tot+=best[m];const cuts=[];for(let j=m;j>0;j=from[j])cuts.unshift([from[j],j]);
   cuts.forEach(([i,j])=>{const part=ph.slice(i,j);out.push({t:part.map(w=>w.w).join(' '),s:part[0].s,e:part[part.length-1].e,w:part.map(w=>Object.assign({w:w.w,s:w.s,e:w.e},w.q?{q:1}:{}))})})}
  return[tot,out]};
 let R=run(0);if(fp)for(let q=1;q<16;q++){const r=run(q/16);if(r[0]<R[0])R=r}const out=R[1];
 // v2.34 – gemessen an deinen Zeitleisten-Korrekturen: 38 von 43 Zeilenenden hast du LÄNGER gezogen, im Mittel +0,43 s (der Text war
 // weg, bevor das letzte Wort ausgeklungen ist). Jetzt bleibt jede Zeile bis 0,45 s nach dem letzten Wort stehen – höchstens bis kurz
 // vor der nächsten Zeile. Kürzere Pausen werden damit automatisch überbrückt (kein Aufblitzen zwischen zwei Zeilen).
 out.forEach((c,i)=>{const nx=out[i+1],lim=nx?nx.s-0.03:c.e+0.6;let e=Math.min(c.e+0.45,lim);if(e-c.s<0.35)e=Math.min(c.s+0.35,Math.max(lim,c.s+0.2));c.e=+e.toFixed(2);c.s=+c.s.toFixed(2);c.t=c.t.replace(/[.,!?;:]+$/,'')});
 return out}
function splitTwo(ws){let best=1e9,bi=1;const tot=ws.join(' ').length;for(let i=1;i<ws.length;i++){const l=ws.slice(0,i).join(' ').length;let c=Math.abs(2*l-tot)/Math.max(1,tot)*4;
 if(FW.has(nw(ws[i-1])))c+=3;if(/[,;:.!?]$/.test(ws[i-1]))c-=1.5;if(c<best){best=c;bi=i}}return[ws.slice(0,bi).join(' '),ws.slice(bi).join(' ')]}
function capLines(t){const f=t.split('/').map(x=>x.trim()).filter(Boolean);if(f.length>1)return f.slice(0,3);const ws=f.join(' ').split(/\s+/).filter(Boolean),j=ws.join(' ');
 return ws.length>=3&&j.length>15?splitTwo(ws):[j]}
