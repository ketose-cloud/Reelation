/* ---- Song-Gedächtnis: jeder Teil nur einmal, mit der Zeit kennt er den ganzen Songtext */
let MEM=null,CAPS_EDITED=false,memDirty=false,memTimer=0,memLogged='',memBusy=false;
const regKey=()=>song?song.id+'|'+song.start.toFixed(2)+'|'+song.end.toFixed(2):'';
async function memSave(log,key){key=key||capsFor;if(!key||!song)return;const [id,st,en]=key.split('|');clearTimeout(memTimer);
 if(!memDirty&&!(log&&memLogged!==key&&CAPS.length))return;memDirty=false;if(log)memLogged=key;
 try{await api('/api/lyrics',{song:{id,start:+st,end:+en},lines:capsClean(),pasted:$('lyrics').value,edited:CAPS_EDITED,log:!!log});songLyr()}catch(e){}}
function memSoon(edited){try{uSync('text')}catch(e){}if(edited)CAPS_EDITED=true;memDirty=true;clearTimeout(memTimer);memTimer=setTimeout(()=>memSave(false),1500)}
async function memLoad(force){if(!song||memBusy)return;const k=regKey();if(!force&&k===capsFor)return;memBusy=true;
 try{if(capsFor&&capsFor!==k&&(memDirty||CAPS.length))await memSave(true,capsFor);
  const r=await api('/api/lyrics?id='+encodeURIComponent(song.id)+'&start='+song.start+'&end='+song.end);if(regKey()!==k)return;
  MEM=r;LEARN=r.learn||LEARN;if(r.pasted&&!$('lyrics').value.trim())$('lyrics').value=r.pasted;
  capsFor=k;WORDS=[];VOICE=[];CAPS=(r.lines||[]).map(l=>{const c={t:l.t,s:l.s,e:l.e},T=capToks(l.t);if(l.u)c.k0=1;if(l.m)c.m=1;else if(l.u&&!l.w)c.k=1;if(l.a&&!(l.a===1&&r.wann))c.a=l.a;if(l.w&&l.w.length===T.length)c.w=T.map((w,k)=>({w,s:l.w[k],e:k+1<T.length?l.w[k+1]:l.e}));if(c.w)(l.q||[]).forEach(k=>{if(c.w[k])c.w[k].q=1});return c});CAPS_EDITED=false;memDirty=false;capsUI();uBase('text');if(rtOffen().length)retimeSoon(null,60);
  let m='';$('txGo').textContent='Text aus dem Ausschnitt erkennen';$('txMsg').classList.remove('warn');
  if(r.frac>=0.9){m='📚 Diesen Teil kennt er schon – '+CAPS.length+' Zeilen aus deinem Song-Gedächtnis. Nur noch drüberlesen.';$('txGo').textContent='Trotzdem neu erkennen'}
  else if(r.frac>0)m='📚 '+Math.round(r.frac*100)+' % schon da – Erkennen ergänzt den Rest.';
  else if(r.total_lines)m='📚 Von „'+r.name+'“ sind schon '+r.total_lines+' Zeilen gespeichert (andere Stellen). Dieser Teil ist neu.';
  if(r.dur_mismatch)m+=' ⚠️ Songdatei anders lang – Zeiten prüfen.';
  $('txMsg').textContent=m;if(r.frac>0)ev('lyrics_mem',{frac:r.frac,lines:CAPS.length})}
 catch(e){}finally{memBusy=false}}
