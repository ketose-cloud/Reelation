// ---- Lern-Log: jeder Klick, jede Einstellung, was du dir wie lange ansiehst (bleibt lokal)
const SID=Math.random().toString(36).slice(2,10);let UQ=[],uTab0=Date.now();
function uLabel(el){const tag=el.tagName,inp=tag==='INPUT'||tag==='TEXTAREA',box=!inp&&tag!=='BUTTON'&&tag!=='SELECT'&&el.children.length>2;
 // Eingabefelder nie mit Inhalt loggen (Schlüssel!), Container nur mit Namen statt mit ihrem ganzen Text
 const t=(el.getAttribute('aria-label')||el.title||(inp?el.placeholder||'':box?'':el.textContent||el.value)||'').replace(/\s+/g,' ').trim().slice(0,50);
 return el.id?(t&&t!==el.id?el.id+': '+t:el.id):(t||tag.toLowerCase())}
function uWhere(el){const c=el.closest('.card,.sbox,.mbox,section');const h=c&&c.querySelector('h2,h3,b');return h?h.textContent.trim().slice(0,30):''}
function uPush(e){try{const d=e.k==='set'&&({'Text erkennen':'text','Bild':'rec'})[e.where];if(d&&window.UNDO&&UNDO[d])UNDO[d].lab=String(e.el).replace(/^Mini /,'').replace(/^(fmt|grade|move)$/,m=>({fmt:'Format',grade:'Farbe',move:'Bewegung'})[m]).replace(/^Textzeile (\d+)$/,'Text in Zeile $1')}catch(x){}e.ts=Date.now();e.tab=(typeof TAB!=='undefined')?TAB:'';UQ.push(e);if(UQ.length>=40)uFlush()}
// uAkt: Tippen, Ziehen, Scrollen seit dem letzten Senden – daran merkt der Selbst-Test, dass du gerade arbeitest
let uAkt=0;['keydown','pointerdown','wheel'].forEach(t=>document.addEventListener(t,()=>{uAkt=1},{capture:true,passive:true}));
function uFlush(){if(!UQ.length&&!uAkt)return;const items=UQ,akt=uAkt;UQ=[];uAkt=0;fetch('/api/event',{method:'POST',keepalive:true,headers:{'Content-Type':'application/json'},body:JSON.stringify({type:'ui',sid:SID,items,akt})}).catch(()=>{})}
setInterval(uFlush,8000);window.addEventListener('pagehide',uFlush);
document.addEventListener('visibilitychange',()=>{uPush({k:document.hidden?'hide':'show'});if(document.hidden)uFlush()});
document.addEventListener('click',e=>{const el=e.target.closest&&e.target.closest('button,a,label,summary,select,input,textarea,video,canvas,img,[id]');if(!el||el.id==='sheet')return;uPush({k:'click',el:uLabel(el),where:uWhere(el)})},true);
document.addEventListener('change',e=>{const el=e.target;if(!el||!(el.id||el.name))return;let v=el.type==='checkbox'||el.type==='radio'?el.checked:el.value;
 if(/^k(Pix|Pex)$/.test(el.id)||el.type==='password')v=v?'***':'';if(typeof v==='string')v=v.slice(0,300);uPush({k:'set',el:el.id||el.name,v,where:uWhere(el)})},true);
const vName=v=>decodeURIComponent((v.currentSrc||v.src||'').split('?')[0].split('/').pop()||'video').slice(0,80);
['play','pause','ended','seeked'].forEach(t=>document.addEventListener(t,e=>{const v=e.target;if(v&&v.tagName==='VIDEO'&&!(vName(v).startsWith('lp_')&&!v.closest('#lkPrev'))&&!(t==='pause'&&v.ended)&&!(v.loop&&(t==='seeked'||t==='ended')&&(v.currentTime||0)<0.3))uPush({k:t,v:vName(v),at:+(v.currentTime||0).toFixed(1)})},true));
window.addEventListener('error',e=>/ResizeObserver loop/.test(e.message||'')||uPush({k:'jserr',msg:String(e.message||e).slice(0,200)}));
window.addEventListener('unhandledrejection',e=>uPush({k:'jserr',msg:'Promise: '+String(e.reason&&e.reason.message||e.reason).slice(0,200)}));
function closeSheet(){$('sheet').hidden=true}
const GB=n=>(n/1e9).toFixed(n<1e9?2:1).replace('.',',')+' GB';
async function storeInfo(msg){let r={};try{r=await api('/api/storage')}catch(e){return}
 $('storeInfo').textContent=(msg?msg+' ':'')+'Videos '+GB(r.videos)+' ('+r.videos_n+') · Clips '+GB(r.clips)+' · Zwischendateien '+GB(r.tmp)+(r.own_n?' · Eigene Clips '+GB(r.own)+' ('+r.own_n+', bleiben)':'')+'. Nicht gesendete Videos kommen nach '+r.keep_days+' Tagen automatisch in den Papierkorb, unbenutzte Clips nach '+r.clip_days+' Tagen weg.'}
$('cleanNow').onclick=async()=>{$('cleanNow').disabled=true;const r=await api('/api/cleanup',{});$('cleanNow').disabled=false;
 if(r.error){$('storeInfo').textContent=r.error;return}storeInfo(r.freed?'✓ '+GB(r.freed)+' frei ('+r.videos+' Videos im Papierkorb).':'✓ Nichts Altes gefunden.');recent()};
$('openHome').onclick=()=>api('/api/reveal',{file:''}).catch(()=>{});
