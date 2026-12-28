// ---- v2.49 Timing neu: dein fertiger Text wird auf den Ton gelegt (Server: align_words). Von Hand gesetzte Zeilen (m) behalten Anfang und
// Ende, nur ihre Wörter rücken. Von selbst, sobald du mit Tippen fertig bist – dann nur für die geänderten Zeilen.
// v2.53 – „diese Striche machen keinen Sinn … hat nach dem Drücken deutlich besser geklappt, das muss bei allen Modi so gut funktionieren“: jede Zeile
// merkt sich in a, ob ihre Wörter auf der Stimme liegen (1 = ja, 2 = ging nicht/bewusst so gelassen, fehlt = noch nicht). Was noch fehlt – Text aus dem
// Gedächtnis, getippt, verschoben – wird von selbst gelegt, spätestens bevor gebaut wird (timingReady). Gilt für alle Modi, weil alle dieselben Zeilen nehmen.
// v2.97: a = 3 heißt „genau“ (Timing-Modell, 61_buchstaben.py). „Neu setzen“ sagt jetzt, was es getan hat und was nicht: selbst gesetzte Zeilen bleiben beim
// ersten Drücken stehen, beim zweiten (innerhalb von 10 s) legt es auch sie neu.
let rtT=0,rtBusy=false,rtNo='',rtAlle=0;
const rtOffen=()=>CAPS.filter(c=>!c.a&&c.t.trim()&&c.e>c.s);
function retimeSoon(c,ms){if(c)delete c.a;clearTimeout(rtT);rtT=setTimeout(()=>retime(true),ms||2500)}
async function timingReady(){const t0=Date.now();if(rtNo===regKey()||!song||!(rtBusy||rtOffen().length))return;uToast('Lege den Text noch auf den Ton …');
 while(Date.now()-t0<25000&&rtNo!==regKey()){if(rtBusy)await new Promise(r=>setTimeout(r,150));else if(rtOffen().length)await retime(true);else return}}
async function retime(auto){clearTimeout(rtT);if(!song||rtBusy||!CAPS.length){if(auto&&rtBusy)rtT=setTimeout(()=>retime(true),1500);return}
 if(auto){if(rtNo===regKey()||!rtOffen().length)return;if(tlDrag){rtT=setTimeout(()=>retime(true),1500);return}}
 const key=regKey(),L=CAPS.filter(c=>c.t.trim()&&c.e>c.s),sig=L.map(c=>c.t+c.s+c.e).join('|'),todo=auto?new Set(rtOffen()):null,fix=c=>c.m&&!alle||auto&&c.k,old=$('txMsg').textContent;rtBusy=true;const alle=!auto&&Date.now()<rtAlle;rtAlle=0;const b=$('capRe');b.disabled=true;$('txMsg').textContent='⏱ Lege deinen Text auf den Ton …';
 let r;try{r=await api('/api/align',{song:{id:song.id,start:song.start,end:song.end},lines:L.map(c=>({t:c.t,s:c.s,e:c.e,m:fix(c)&&(!todo||todo.has(c))?1:0})),lang:$('lang').value,quiet:!!auto})}catch(e){r={error:String(e)}}
 rtBusy=false;b.disabled=false;if(regKey()!==key)return;
 if(r.error||!r.lines){$('txMsg').textContent=auto?old:r.error||'Ging nicht.';if(auto)rtNo=key;return}rtNo='';   // ohne Sprachmodell auf dem Mac: nicht von selbst 1,6 GB laden
 if(L.map(c=>c.t+c.s+c.e).join('|')!==sig||L.some(c=>!CAPS.includes(c))||tlDrag){if(auto){$('txMsg').textContent=old;rtT=setTimeout(()=>retime(true),2500)}else $('txMsg').textContent='Text hat sich geändert – nochmal drücken.';return}
 uSync('text');let n=0,weg=0;const G=r.genau,use=c=>!todo||todo.has(c);
 L.forEach((c,i)=>{const w=r.lines[i];if(use(c)){c.a=2;weg++}if(!w||!w.length||!use(c)||w.length!==capToks(c.t).length)return;const p=w.reduce((q,x)=>q+x.p,0)/w.length,sp=w[w.length-1].e-w[0].s,M=fix(c),w1=c.w;
  // passt der Text hier nicht zum Ton (nichts erkannt, alles auf einem Haufen, weit weg, Reihenfolge kaputt) → Finger weg
  if(!M&&(p<(G?0.12:0.15)||sp<(G?0.05:0.09)*(w.length-(G?1:0))||Math.abs(w[0].s-c.s)>(G||p>0.5?2.5:1.2)||i&&w[0].s<L[i-1].s+0.1||L[i+1]&&w[0].s>(use(L[i+1])&&r.lines[i+1]&&r.lines[i+1].length?Math.max(r.lines[i+1][0].s,L[i+1].s):L[i+1].s)))return;
  if(!M){const s0=c.s;c.s=+(+w[0].s).toFixed(2);c.ne=1;if(Math.abs(c.s-s0)>0.04){n++;c.nn=1}}
  c.w=w.map(x=>({w:x.w,s:M?Math.max(c.s,Math.min(c.e-0.05,x.s)):x.s,e:M?Math.min(c.e,Math.max(c.s,x.e)):x.e}));if(M)c.w[0].s=c.s;c.a=G?3:1;weg--;if(alle)delete c.m;if(!c.nn&&(!w1||w1.length!==c.w.length||w1.some((x,k)=>Math.abs(x.s-c.w[k].s)>0.08)))n++;delete c.nn});
 CAPS.sort((a,b)=>a.s-b.s);CAPS.forEach((c,i)=>{const nx=CAPS[i+1],lim=nx?nx.s-0.03:song.end-song.start;if(c.ne){const le=c.w[c.w.length-1].e;c.e=+Math.max(c.s+0.15,Math.min(le+0.45,lim)).toFixed(2);delete c.ne}else if(nx&&c.e>nx.s)c.e=+Math.max(c.s+0.1,lim).toFixed(2)});
 const a=document.activeElement,ri=a&&a.closest&&a.closest('#caps')?+a.closest('.cap').dataset.i:-1,cur=ri>=0?[a.selectionStart,a.selectionEnd]:null,sc=$('caps').scrollTop;if(ri>=0)a.dispatchEvent(new Event('change'));   // Korrektur erst ins Lern-Log
 UNDO.text.lab='Timing neu';capsUI();$('caps').scrollTop=sc;if(ri>=0){const el=$('caps').querySelectorAll('input[type=text]')[ri];if(el){el.focus({preventScroll:true});try{el.setSelectionRange(cur[0],cur[1])}catch(e){}}}
 memSoon(!auto||CAPS_EDITED);$('txMsg').textContent=auto?(n?'⏱ '+zl(n)+' auf den Ton gelegt – ⌘Z macht es rückgängig':old):rtText(n,weg,L.filter(c=>c.m).length,r);if(capSrc)capPrefetch(Math.max(0,CAPS.findIndex(c=>c.e>capNow)));
 if(STEP==='rec'&&typeof recDraw==='function'){recDraw();if(!recProbe)recShowTl(recT)}ev('retime',{auto:!!auto,n})}
const zl=n=>n+(n===1?' Zeile':' Zeilen');
function rtText(n,weg,fest,r){let m=n?'⏱ '+zl(n)+' neu auf den Ton gelegt – ⌘Z macht es rückgängig.':'⏱ Neu gehört: gleiche Zeiten wie vorher.';
 if(weg)m+=' '+zl(weg)+' nicht im Ton gefunden, bitte selbst schieben.';
 if(fest){rtAlle=Date.now()+10000;m+=' '+zl(fest)+' hast du selbst gesetzt, '+(fest===1?'die bleibt':'die bleiben')+'. Nochmal drücken legt auch '+(fest===1?'sie':'diese')+' neu.'}
 if(!r.genau&&r.laedt!=null)m+=' Das genauere Timing lädt noch ('+r.laedt+' %).';return m}
$('capRe').onclick=()=>retime(false);
const CAP_SOLID={weiss:'#f4f4f0',creme:'#f3e6cc',schwarz:'#111111'},CAP_PAL={neon:['#ff00d4','#00f0ff','#39ff14','#ffe600','#ff2a2a','#8a2bff','#ff7a00'],pastell:['#ffd1dc','#c1f0dc','#fdfd96','#d9c2f0','#aed8ef','#ffdac1']};
function capColor(i,t){const m=$('capColor').value;if(m==='auto')return CAP_SOLID.weiss;if(CAP_SOLID[m])return CAP_SOLID[m];if(m==='eigen')return $('capCustom').value;
 if(m==='flash'){const k=Math.floor((t!=null?t:performance.now()/1000)/0.34)+i*3,neo=['neon','glow'].includes($('capLook').value);return'hsl('+Math.round((330+k*137.5)%360)+',100%,'+(neo?56:68)+'%)'}
 if(CAP_PAL[m])return CAP_PAL[m][(i*2)%CAP_PAL[m].length];return['#c8fff4','#4b4bff','#ff3b1f','#ff3cf0','#b8ff1a','#c9a8ff','#e01b1b','#3fe0ff'][(i*5+2)%8]}
function prevShow(c){if(!capSrc)capVidZeit(c?Math.min(c.e-0.05,c.s+0.15):0);const sp=$('capPrevT');if(!c){sp.textContent='';cpvKey='';capPrevImg().hidden=true;return}const i=CAPS.indexOf(c),st=capStyle(),v=FONTS[st.font]||[0,0,1];capMark(i);
 if(NEW3[st.look])return prevShow3(sp,c,i,st);capPrevImg().hidden=true;sp.style.width='';sp.style.left='';sp.style.right='';
 let t=st.upper?c.t.toUpperCase():c.t;sp.style.whiteSpace='pre-line';sp.textContent=capLines(t).join('\n');sp.style.fontFamily="'rg-"+st.font+"',Impact,sans-serif";sp.style.fontWeight=v[3]||400;const col=capColor(i,capSrc?capNow:null),dark=$('capColor').value==='schwarz';
 const pw=$('capPrev').clientWidth||112;let fs=pw*0.1*st.size*(v[4]||1)*(st.look==='spaced'?0.7:1);sp.style.fontSize=fs+'px';
 if(st.look!=='spaced'){sp.style.letterSpacing='0';const w=sp.getBoundingClientRect().width,want=pw*0.5*Math.min(1,st.size),mx=pw*(st.look==='vhs'||st.look==='glow'?0.94:0.86);if(w>0&&w<want*0.98){fs*=Math.min(1.3,want/w,mx/w*0.98);sp.style.fontSize=fs+'px'}}sp.style.top={mitte:'47%',unten:'72%',oben:'25%'}[st.pos];
 sp.style.transform='translateY(-50%) scaleY('+v[2]+')';if(st.look==='raster'){const B=2*Math.max(2,Math.round(fs/38));$('rgPixC').setAttribute('width',B);$('rgPixC').setAttribute('height',B);$('rgPixM').setAttribute('radius',B/2-1)}
 sp.style.filter=st.look==='vhs'?'blur(.5px)':st.look==='raster'?'url(#rgPix)':'none';sp.style.letterSpacing=st.look==='spaced'?'.2em':'0';
 const neo=st.look==='neon',core=neo?'color-mix(in srgb,'+col+' 22%,white)':col;
 sp.style.opacity=(st.anim==='flacker'&&capSrc&&c)?(flickOn(capNow-c.s,i)?1:0.06):1;
 sp.style.color=st.look==='outline'?'transparent':core;sp.style.webkitTextStroke=st.look==='outline'?Math.max(1,fs/22)+'px '+col:'0';
 sp.style.textShadow=neo?[.03,.1,.25,.6].map(r=>'0 0 '+(fs*r).toFixed(1)+'px '+col).join(','):st.look==='vhs'?(o=>'-'+o+'px 0 rgba(255,30,50,.75),'+o+'px 0 rgba(30,110,255,.75),'+[[1.6,.22],[3.2,.13],[5.5,.07]].map(q=>(o*q[0]).toFixed(1)+'px 0 color-mix(in srgb,'+col+' '+Math.round(q[1]*100)+'%,transparent)').join(','))(Math.max(1,pw*0.0065).toFixed(1)):st.look==='glow'?'0 0 '+fs*0.15+'px '+col+',0 0 '+fs*0.5+'px '+col:st.look==='outline'?'none':st.look==='raster'?'0 0 '+(fs*0.12).toFixed(1)+'px '+col:dark?'0 2px 4px rgba(255,255,255,.4)':'0 2px 4px rgba(0,0,0,.6)';
 if(st.contrast!=='aus'&&st.look!=='glow'&&!neo){const hc=dark?'255,255,255':'0,0,0',a=st.contrast==='stark'?.85:.55;sp.style.textShadow+=(sp.style.textShadow&&sp.style.textShadow!=='none'?',':'')+'0 0 '+(fs*.12).toFixed(1)+'px rgba('+hc+','+a+'),0 0 '+(fs*.3).toFixed(1)+'px rgba('+hc+','+(a*.6).toFixed(2)+')';if(st.look==='outline')sp.style.textShadow=sp.style.textShadow.replace(/^none,/,'')}
}
