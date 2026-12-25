/* ---------- Neuer Bildmotor (v2.50, Vorbereitung): Vorschau und Export aus derselben Rechnung ---------- */
// Quelle = Video bildgenau lesen, Buehne = Bild + Effekt + Text auf dem Grafikchip, motorExport = dieselbe Bühne als Datei.
const mWarte=ms=>new Promise(r=>setTimeout(r,ms));
class MotorQuelle{
 constructor(url,ix){this.url=url;this.ix=ix;this.fps=ix.fps;this.n=ix.n;this.zeit=ix.s.map((s,i)=>[s[2],i]).sort((a,b)=>a[0]-b[0]);this.teil=null;this.sprung=0;
  const d=atob(ix.desc);this.cfg={codec:ix.codec,codedWidth:ix.w,codedHeight:ix.h,description:Uint8Array.from(d,c=>c.charCodeAt(0)),optimizeForLatency:false}}
 async geht(){try{return !!(await VideoDecoder.isConfigSupported(this.cfg)).supported}catch(e){return false}}
 // Bytes in Stücken von ~4 MB holen (Bild und Ton liegen gemischt – einzeln wären das hunderte Anfragen)
 async bytes(i){const S=this.ix.s,[o,l]=S[i];let t=this.teil;
  if(!t||o<t.a||o+l>t.b){let b=o+l;for(let k=i+1;k<S.length&&S[k][0]>=o&&S[k][0]+S[k][1]-o<4e6;k++)b=Math.max(b,S[k][0]+S[k][1]);
   const r=await fetch(this.url,{headers:{Range:'bytes='+o+'-'+(b-1)}});if(!r.ok)throw Error('Video nicht lesbar ('+r.status+')');t=this.teil={a:o,b,d:new Uint8Array(await r.arrayBuffer())}}
  return t.d.subarray(o-t.a,o-t.a+l)}
 // Bilder ab..bis in Anzeige-Reihenfolge. Wer ein Bild bekommt, muss es schließen (close) – sonst bleibt der Dekoder stehen.
 async *bilder(ab,bis=this.n){const S=this.ix.s,ziel=this.zeit[ab][0];let i=this.zeit[ab][1];while(i>0&&!(S[i][3]&&S[i][2]<=ziel))i--;
  const q=[];let warte=false,wach=null,fehler=null,voll=false,alt=-1e18,n=ab;const los=()=>{if(wach){wach();wach=null}};
  const dec=new VideoDecoder({output:f=>{if(f.timestamp<alt)this.sprung++;alt=f.timestamp;let k=q.length;while(k&&q[k-1].timestamp>f.timestamp)k--;q.splice(k,0,f);los()},error:e=>{fehler=e;los()}});dec.configure(this.cfg);
  try{while(n<bis){if(fehler)throw fehler;
    while(i<S.length&&(q.length<4||warte&&q.length<8)&&dec.decodeQueueSize<8&&!fehler){const s=S[i],d=await this.bytes(i);dec.decode(new EncodedVideoChunk({type:s[3]?'key':'delta',timestamp:s[2],data:d}));i++}
    if(i>=S.length&&!voll){voll=true;dec.flush().then(los,e=>{fehler=e;los()});}
    if(!q.length){if(voll&&!dec.decodeQueueSize){await mWarte(30);if(!q.length&&!fehler){await mWarte(200);if(!q.length)return}continue}
     await new Promise(r=>{wach=r;setTimeout(r,6)});continue}
    // v2.56: manche Dekoder geben Bilder nicht ganz in Reihenfolge aus → fehlt das nächste noch, kurz warten (höchstens 8 Bilder)
    warte=q[0].timestamp>this.zeit[n][0]+500&&!voll&&q.length<8;if(warte){await new Promise(r=>{wach=r;setTimeout(r,6)});continue}
    const f=q.shift();if(f.timestamp<ziel-500){f.close();continue}
    n++;yield f}}
  finally{q.forEach(f=>f.close());try{if(dec.state!=='closed')dec.close()}catch(e){}}}
 // v2.56 Einzelbild beim Spulen: der Dekoder bleibt kurz offen – das nächste Bild (bis 24 weiter) kommt sofort, statt wieder ab dem letzten
 // Schlüsselbild zu rechnen. Der Empfänger schließt das Bild.
 async einzel(i){let L=this.lauf;this.lauf=null;clearTimeout(this.lt);
  for(;;){const alt=L&&i>=L.n&&i<=L.n+24;if(!alt){if(L)L.it.return();L={it:this.bilder(i),n:i}}
   let r;try{for(;;){r=await L.it.next();if(r.done||L.n++===i)break;r.value.close()}}catch(e){L.it.return();if(alt){L=null;continue}throw e}
   if(alt&&(r.done||Math.abs(r.value.timestamp-this.zeit[i][0])>2000)){if(!r.done)r.value.close();L.it.return();L=null;continue}
   if(r.done)return null;if(this.lauf)this.lauf.it.return();clearTimeout(this.lt);this.lauf=L;this.lt=setTimeout(()=>{const x=this.lauf;this.lauf=null;if(x)x.it.return()},4000);return r.value}}}

const M_VS=`#version 300 es
in vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}`,M_KOPF=`#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D a,b,c;uniform vec2 px;uniform vec4 k;uniform float t;`;
class MotorBuehne{
 constructor(w,h){const cv=this.cv=document.createElement('canvas');cv.width=w;cv.height=h;this.w=w;this.h=h;
  const g=this.g=cv.getContext('webgl2',{alpha:false,antialias:false,depth:false,powerPreference:'high-performance'});if(!g)throw Error('Grafikchip nicht erreichbar');
  const sh=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(x));return x};
  const pr=f=>{const x=g.createProgram();g.attachShader(x,sh(g.VERTEX_SHADER,M_VS));g.attachShader(x,sh(g.FRAGMENT_SHADER,M_KOPF+f));g.bindAttribLocation(x,0,'p');g.linkProgram(x);
   if(!g.getProgramParameter(x,g.LINK_STATUS))throw Error(g.getProgramInfoLog(x));const u={};['a','b','c','px','k','t'].forEach(n=>u[n]=g.getUniformLocation(x,n));return{x,u}};
  g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
  // k = Ausschnitt (x,y,breite,höhe) im Quellbild, oben links = 0
  this.pBild=pr('void main(){vec2 q=vec2(v.x,1.-v.y);o=vec4(texture(a,k.xy+q*k.zw).rgb,1.);}');
  this.pHell=pr('void main(){vec3 x=texture(a,v).rgb;float l=dot(x,vec3(.2126,.7152,.0722));o=vec4(x*smoothstep(.45,.95,l),1.);}');
  this.pWeich=pr('void main(){vec3 s=vec3(0.);float g=0.;for(int i=-12;i<=12;i++){float w=exp(-float(i*i)/60.);s+=texture(a,v+px*float(i)).rgb*w;g+=w;}o=vec4(s/g,1.);}');
  this.pEnde=pr(`float r(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec3 x=texture(a,v).rgb;x=1.-(1.-x)*(1.-texture(b,v).rgb*vec3(.85,.62,.45));x=mix(x,x*x*(3.-2.*x),.55);x*=vec3(1.04,1.,.95);
x+=(r(floor(gl_FragCoord.xy/2.)+fract(t*7.13)*91.)-.5)*.05;x*=1.-.35*pow(length(v-.5)*1.25,3.);vec4 u=texture(c,vec2(v.x,1.-v.y));o=vec4(x*(1.-u.a)+u.rgb,1.);}`);
  const tex=(w,h)=>{const x=g.createTexture();g.bindTexture(g.TEXTURE_2D,x);[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]].forEach(z=>g.texParameteri(g.TEXTURE_2D,...z));
   if(w){g.texImage2D(g.TEXTURE_2D,0,g.RGBA8,w,h,0,g.RGBA,g.UNSIGNED_BYTE,null);const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,x,0);return{x,f,w,h}}return{x}};
  this.tVid=tex();this.tText=tex();this.leer();const kl=[w>>2,h>>2];this.fBild=tex(w,h);this.f1=tex(...kl);this.f2=tex(...kl)}
 leer(){const g=this.g;g.bindTexture(g.TEXTURE_2D,this.tText.x);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);this.text=null}
 setText(bild){if(this.text===bild)return;if(!bild)return this.leer();const g=this.g;g.bindTexture(g.TEXTURE_2D,this.tText.x);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,bild);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);this.text=bild}
 schritt(p,ziel,ein,k,px,t){const g=this.g;g.useProgram(p.x);g.bindFramebuffer(g.FRAMEBUFFER,ziel?ziel.f:null);g.viewport(0,0,ziel?ziel.w:this.w,ziel?ziel.h:this.h);
  ein.forEach((x,i)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,x.x);g.uniform1i(p.u['abc'[i]],i)});g.activeTexture(g.TEXTURE0);
  if(k)g.uniform4f(p.u.k,...k);if(px)g.uniform2f(p.u.px,...px);if(t!==undefined)g.uniform1f(p.u.t,t);g.drawArrays(g.TRIANGLES,0,3)}
 male(frame,nr){const g=this.g,fw=frame.displayWidth,fh=frame.displayHeight,ar=this.w/this.h,cw=Math.min(1,ar*fh/fw),ch=Math.min(1,fw/fh/ar);
  g.bindTexture(g.TEXTURE_2D,this.tVid.x);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,frame);
  this.schritt(this.pBild,this.fBild,[this.tVid],[(1-cw)/2,(1-ch)/2,cw,ch]);this.schritt(this.pHell,this.f1,[this.fBild]);
  for(const r of [1,2.5]){this.schritt(this.pWeich,this.f2,[this.f1],null,[r/this.f1.w,0]);this.schritt(this.pWeich,this.f1,[this.f2],null,[0,r/this.f1.h])}
  this.schritt(this.pEnde,null,[this.fBild,this.f1,this.tText],null,null,nr)}
 fertig(){this.g.readPixels(0,0,1,1,this.g.RGBA,this.g.UNSIGNED_BYTE,this.px1||(this.px1=new Uint8Array(4)))}   // wartet, bis der Chip wirklich fertig ist
 klein(){const c=document.createElement('canvas');c.width=90;c.height=Math.round(90*this.h/this.w);const x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(this.cv,0,0,c.width,c.height);return x.getImageData(0,0,c.width,c.height).data}
 weg(){const e=this.g.getExtension('WEBGL_lose_context');if(e)e.loseContext()}}

// AVCC (Länge + Daten) → Annex B, falls der Browser das Format nicht direkt liefert
function mAnnexB(d,desc){const out=[],sc=[0,0,0,1],dv=new DataView(d.buffer,d.byteOffset,d.byteLength);
 if(desc){let p=6;for(let r=0,n=desc[5]&31;r<2;r++){for(let i=0;i<n;i++){const l=desc[p]<<8|desc[p+1];out.push(sc,desc.subarray(p+2,p+2+l));p+=2+l}n=desc[p++]}}
 for(let p=0;p+4<=d.length;){const l=dv.getUint32(p);out.push(sc,d.subarray(p+4,p+4+l));p+=4+l}return out}
// malen(i) zeichnet Bild i auf die Bühne; heraus kommt eine MP4 auf dem Server
async function motorExport(bu,fps,anzahl,malen,info={}){const w=bu.w,h=bu.h,teile=[];let fehler=null,desc=null,letzte=-1;info.umsortiert=0;
 let cfg=null;for(const codec of ['avc1.640033','avc1.64002a','avc1.4d0033','avc1.42e033'])for(const avc of [{format:'annexb'},undefined]){if(cfg)break;const c={codec,width:w,height:h,bitrate:Math.round(w*h*fps*.28),framerate:fps,latencyMode:'quality',avc};
  try{if((await VideoEncoder.isConfigSupported(c)).supported)cfg=c}catch(e){}}
 if(!cfg)throw Error('Kein H.264-Export möglich');info.codec=cfg.codec+(cfg.avc?' annexb':' avcc');
 const enc=new VideoEncoder({output:(c,m)=>{const d=new Uint8Array(c.byteLength);c.copyTo(d);if(c.timestamp<letzte)info.umsortiert++;letzte=c.timestamp;
   if(m&&m.decoderConfig&&m.decoderConfig.colorSpace&&!info.farbraum){const z=m.decoderConfig.colorSpace;info.farbraum=[z.matrix,z.primaries,z.transfer,z.fullRange?'voll':'begrenzt'].join(' ')}
   if(m&&m.decoderConfig&&m.decoderConfig.description){const x=m.decoderConfig.description;desc=x instanceof ArrayBuffer?new Uint8Array(x):new Uint8Array(x.buffer,x.byteOffset,x.byteLength)}
   if(desc)mAnnexB(d,c.type==='key'?desc:null).forEach(x=>teile.push(x instanceof Uint8Array?x:new Uint8Array(x)));else teile.push(d)},error:e=>fehler=e});
 enc.configure(cfg);try{for(let i=0;i<anzahl;i++){if(fehler)throw fehler;if(await malen(i)===false)break;const f=new VideoFrame(bu.cv,{timestamp:Math.round(i*1e6/fps),duration:Math.round(1e6/fps)});
  enc.encode(f,{keyFrame:i%Math.round(fps*2)===0});f.close();while(enc.encodeQueueSize>4&&!fehler)await mWarte(2)}await enc.flush();if(fehler)throw fehler}finally{if(enc.state!=='closed')enc.close()}
 const r=await(await fetch('/api/motor/mux',{method:'POST',headers:{'X-Fps':String(fps)},body:new Blob(teile)})).json();if(r.error)throw Error(r.error);return r}

/* ---- Test auf deinem Mac (Einstellungen): schafft das Fenster den neuen Motor flüssig? ---- */
async function motorTest(say,zeig,opt={}){let stopp=false;const R={ua:navigator.userAgent,sicher:isSecureContext,dekoder:!!window.VideoDecoder,enkoder:!!window.VideoEncoder,ton:!!window.AudioEncoder,webgpu:!!navigator.gpu,fehler:[]};
 const frist=(p,s,was)=>Promise.race([p,new Promise((_,x)=>setTimeout(()=>x(Error('keine Antwort nach '+s+' s')),s*1000))]);
 const teil=async(was,s,f)=>{say(was);try{R[was]=await frist(f(),s,was)}catch(e){stopp=true;R.fehler.push(was+': '+((e&&e.message)||e))}stopp=false};
 const rund=(x,n=1)=>+(+x).toFixed(n);let bu=null;
 try{if(!R.dekoder||!R.enkoder)throw Error('Dieses Fenster kann Videos nicht direkt lesen');
  say('Sucht ein Video');const m=await api('/api/motor/material',{});if(m.error)throw Error(m.error);let q=null;
  for(const x of m.m){const k=new MotorQuelle(x.url,x.ix);if(await k.geht()){q=k;R.video={art:x.art,groesse:x.ix.w+'×'+x.ix.h,codec:x.ix.codec,fps:x.ix.fps,dreh:x.ix.rot,bilder:x.ix.n};break}R.fehler.push('nicht lesbar: '+x.ix.codec)}
  if(!q)throw Error('Kein Video lesbar');
  const hoch=q.ix.h>q.ix.w,W=opt.w||(hoch?1080:1350),H=opt.h||(hoch?1920:1080),fps=q.fps>45?q.fps/2:q.fps,N=Math.min(q.n,Math.round(q.fps*8));
  bu=new MotorBuehne(W,H);zeig(bu.cv);R.ausgabe=W+'×'+H;const di=bu.g.getExtension('WEBGL_debug_renderer_info');R.chip=di?bu.g.getParameter(di.UNMASKED_RENDERER_WEBGL):'';
  const T=['Das ist ein Test','Jede Zeile sitzt','Vorschau gleich Export','Fertig'],bild=[];
  for(const t of T){const r=await api('/api/capprev',{t,style:{look:'soft',size:1,pos:'mitte',color:'white',anim:'aus',contrast:'auto'},pw:720,ar:W/H,dur:2});const s=(r.steps||[])[0];if(!s)continue;
   const im=new Image();im.src=s.img;await im.decode();const c=document.createElement('canvas');c.width=W;c.height=H;c.getContext('2d').drawImage(im,s.x*W,s.y*H,s.w*W,s.h*H);bild.push(c)}
  const texte=bild.length;const malen=(f,i)=>{bu.setText(texte?bild[Math.floor(i/q.fps/2)%texte]:null);bu.male(f,i)};
  await teil('Lesen',40,async()=>{const t0=performance.now();let n=0;for await(const f of q.bilder(0,N)){f.close();n++}const s=(performance.now()-t0)/1000;return{bilder:n,proSek:rund(n/s)}});
  await teil('Rechnen',60,async()=>{const t0=performance.now();let n=0,mx=0;for await(const f of q.bilder(0,N)){const a=performance.now();malen(f,n);f.close();bu.fertig();mx=Math.max(mx,performance.now()-a);n++}const s=(performance.now()-t0)/1000;return{bilder:n,proSek:rund(n/s),laengstesBildMs:rund(mx)}});
  await teil('Abspielen',30,async()=>{const it=q.bilder(0,N);let nx=(await it.next()).value,i=0,t0=0,spaet=0,weg=0,mal=0,mxLuecke=0,vor=0;const z0=nx.timestamp;
   for(;;){const now=await new Promise(requestAnimationFrame);if(!t0){t0=now;vor=now}const soll=(now-t0)*1000+z0;let f=null;
    while(nx&&nx.timestamp<=soll+2000){if(f){f.close();weg++}f=nx;i++;const r=await it.next();nx=r.done?null:r.value}
    if(f){malen(f,i-1);const late=(performance.now()-t0)*1000+z0-f.timestamp;if(late>1.5e6/q.fps)spaet++;f.close();mal++;mxLuecke=Math.max(mxLuecke,now-vor);vor=now}
    if(!nx)break}
   return{gezeigt:mal,ausgelassen:weg,spaet,laengsteLueckeMs:rund(mxLuecke)}});
  await teil('Springen',40,async()=>{const z=[];for(let k=0;k<8;k++){const i=Math.floor(q.n*((k*.37+.13)%1)),t0=performance.now();for await(const f of q.bilder(i,i+1)){malen(f,i);f.close();bu.fertig()}z.push(performance.now()-t0)}z.sort((a,b)=>a-b);return{mittelMs:rund(z[4]),laengsterMs:rund(z[7])}});
  R.falscheReihenfolge=q.sprung;
  await teil('Export',120,async()=>{const n=Math.min(N,Math.round(q.fps*5),Math.max(30,Math.round(((R.Rechnen||{}).proSek||30)*15))),pr=[Math.floor(n*.1),Math.floor(n*.5),Math.floor(n*.9)],soll={},info={},it=q.bilder(0,n),t0=performance.now();
   const r=await motorExport(bu,q.fps,n,async i=>{const x=await it.next();if(x.done||stopp)return false;malen(x.value,i);x.value.close();if(pr.includes(i)){soll[i]=bu.klein();}},info);
   const s=(performance.now()-t0)/1000,e=new MotorQuelle(r.url+'?t='+Date.now(),r.ix),d=[];
   const c=document.createElement('canvas');c.width=90;c.height=Math.round(90*H/W);const x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';
   for(const i of pr)for await(const f of e.bilder(i,i+1)){x.drawImage(f,0,0,c.width,c.height);f.close();const g=x.getImageData(0,0,c.width,c.height).data;let u=0;for(let j=0;j<g.length;j+=4)u+=Math.abs(g[j]-soll[i][j])+Math.abs(g[j+1]-soll[i][j+1])+Math.abs(g[j+2]-soll[i][j+2]);d.push(rund(u/(g.length*.75),2))}
   return Object.assign(info,{bilder:n,imFilm:r.ix.n,sekunden:rund(s),malEchtzeit:rund(n/q.fps/s),abweichung:d})});
  // Farbprobe: kommen reine Farben so aus der Datei, wie sie auf der Bühne lagen?
  await teil('Farben',30,async()=>{const F=[[200,30,30],[30,180,40],[40,60,210],[240,240,240],[16,16,16],[128,128,128],[220,170,130],[250,210,20]],w=640,h=320,cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('webgl2',{alpha:false});
   g.enable(g.SCISSOR_TEST);const r=await motorExport({w,h,cv},30,12,async()=>F.forEach((c,k)=>{g.scissor(k%4*160,k<4?160:0,160,160);g.clearColor(c[0]/255,c[1]/255,c[2]/255,1);g.clear(g.COLOR_BUFFER_BIT)}));
   const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:true}),e=new MotorQuelle(r.url+'?t='+Date.now(),r.ix);for await(const f of e.bilder(6,7)){x.drawImage(f,0,0,w,h);f.close()}
   const d=F.map((c,k)=>[...x.getImageData(k%4*160+80,k<4?80:240,1,1).data].slice(0,3)),ab=F.flatMap((c,k)=>c.map((z,j)=>Math.abs(z-d[k][j])));return{groessteAbweichung:Math.max(...ab),gelesen:d.map(x=>x.join(','))}})}
 catch(e){R.fehler.push(String((e&&e.message)||e))}finally{if(bu)bu.weg()}
 const a=R.Abspielen,x=R.Export,re=R.Rechnen,f=R.video?R.video.fps:30;R.tempo=re?rund(re.proSek/f):0;
 R.fluessig=!!(a&&re&&R.tempo>=1.5&&(a.ausgelassen+a.spaet)<=Math.max(2,a.gezeigt*.02));R.exportOk=!!(x&&x.bilder===x.imFilm&&Math.max(...x.abweichung)<5&&R.Farben&&R.Farben.groessteAbweichung<8);
 try{await api('/api/motor/ergebnis',R)}catch(e){}return R}
$('motTest').onclick=async()=>{const b=$('motTest'),v=$('motView'),m=$('motMsg');b.disabled=true;v.hidden=false;v.innerHTML='';ev('click',{label:'Motor-Test'});
 const R=await motorTest(t=>m.textContent=t+' …',c=>v.appendChild(c));b.disabled=false;v.hidden=true;v.innerHTML='';
 const tp=String(R.tempo).replace('.',',');
 m.textContent=(R.fluessig&&R.exportOk?'✓ Läuft flüssig: '+tp+'× schneller als nötig.':R.fluessig?'Abspielen läuft flüssig, der Export noch nicht richtig.':R.tempo?'Noch nicht flüssig genug ('+tp+'×).':'Geht hier noch nicht.')+' Schick mir jetzt den Bericht.';$('motRep').hidden=false};
$('motRep').onclick=async()=>{const r=await api('/api/report',{});$('motMsg').textContent=r.error||'Liegt im Finder bereit: '+r.path.split('/').pop()+' – ab in den Chat damit.'};
