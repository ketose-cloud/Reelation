/* ---------- v2.84: Tech-Video – Grafikchip ----------
   Strom, Raum und Midi-Art rechnen auf dem Grafikchip (WebGL2) in Licht statt in Farben: erst sammeln, dann Schein, Korn und am Ende die Palette darüber.
   Eine einzige Bühne für Vorschau, kleine Bilder und Export. Gerechnet wird in „Punkten“: die kurze Bildseite hat immer 1080, egal wie groß die Leinwand ist. */
const ST_RAUSCH=`float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);vec2 a=i.xy+i.z*37.,b=a+37.;
 float p=mix(mix(h1(a),h1(a+vec2(1,0)),f.x),mix(h1(a+vec2(0,1)),h1(a+1.),f.x),f.y),q=mix(mix(h1(b),h1(b+vec2(1,0)),f.x),mix(h1(b+vec2(0,1)),h1(b+1.),f.x),f.y);return mix(p,q,f.z);}
`;
class StGl{
 constructor(){const cv=this.cv=document.createElement('canvas');cv.width=cv.height=16;const g=this.g=cv.getContext('webgl2',{alpha:false,antialias:false,depth:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});if(!g)throw Error('der Grafikchip ist hier nicht erreichbar');
  if(!g.getExtension('EXT_color_buffer_float'))throw Error('der Grafikchip kann das hier nicht');this.an=g.getExtension('EXT_texture_filter_anisotropic');cv.addEventListener('webglcontextlost',()=>{this.tot=true});
  this.P={};this.Z=new Map();this.M={};const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);this.vv=g.createVertexArray();g.bindVertexArray(this.vv);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);g.bindVertexArray(null)}
 groesse(W,H){this.W=W;this.H=H;const cv=this.cv;if(cv.width<W)cv.width=W;if(cv.height<H)cv.height=H}
 // Programm, einmal gebaut. f = Bildteil, v = Eckenteil (fehlt er: ganze Fläche, u = 0 … 1)
 prog(n,f,v,att){if(this.P[n])return this.P[n];const g=this.g,sh=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,'#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;\n'+s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS)&&!g.isContextLost())throw Error(n+': '+g.getShaderInfoLog(x));return x},p=g.createProgram();
  g.attachShader(p,sh(g.VERTEX_SHADER,v||'in vec2 p;out vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0.,1.);}'));g.attachShader(p,sh(g.FRAGMENT_SHADER,f));(att||['p']).forEach((a,i)=>g.bindAttribLocation(p,i,a));g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS)&&!g.isContextLost())throw Error(n+': '+g.getProgramInfoLog(p));p.l={};return this.P[n]=p}
 tex(w,h,art,dat,lin=true){const g=this.g,t=g.createTexture(),F={f:[g.RGBA32F,g.RGBA,g.FLOAT],h:[g.RGBA16F,g.RGBA,g.HALF_FLOAT],b:[g.RGBA8,g.RGBA,g.UNSIGNED_BYTE],r:[g.R8,g.RED,g.UNSIGNED_BYTE]}[art],l=lin?g.LINEAR:g.NEAREST;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_ALIGNMENT,1);g.texImage2D(g.TEXTURE_2D,0,F[0],w,h,0,F[1],F[2],dat||null);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,l);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,l);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);t.w=w;t.h=h;t.F=F;return t}
 // Daten oder eine Leinwand in eine vorhandene Textur schreiben (gleiche Größe)
 rein(t,q){const g=this.g;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_ALIGNMENT,1);if(ArrayBuffer.isView(q))g.texSubImage2D(g.TEXTURE_2D,0,0,0,t.w,t.h,t.F[1],t.F[2],q);else g.texSubImage2D(g.TEXTURE_2D,0,0,0,t.F[1],t.F[2],q)}
 fb(t){const g=this.g,f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);return{f,t,w:t.w,h:t.h}}
 weg(o){const g=this.g;for(const z of[].concat(o)){if(!z)continue;if(z.f){g.deleteFramebuffer(z.f);g.deleteTexture(z.t)}else g.deleteTexture(z)}}
 // Flächen in Bildgröße: Licht + zwei Stufen für den Schein. Höchstens drei Größen bleiben liegen.
 flaechen(){const k=this.W+'x'+this.H;let z=this.Z.get(k);if(!z){if(this.Z.size>2){const[a,b]=this.Z.entries().next().value;this.Z.delete(a);this.weg(b.alle)}const W=this.W,H=this.H,f=(q)=>this.fb(this.tex(Math.max(2,Math.round(W/q)),Math.max(2,Math.round(H/q)),'h'));z={A:f(1),a:[f(4),f(4)],b:[f(16),f(16)]};z.alle=[z.A,...z.a,...z.b];this.Z.set(k,z)}return z}
 uni(p,o){const g=this.g;g.useProgram(p);let k=0;for(const n in o){let l=p.l[n];if(l===undefined)l=p.l[n]=g.getUniformLocation(p,n);const v=o[n];if(l===null)continue;if(v instanceof WebGLTexture){g.activeTexture(g.TEXTURE0+k);g.bindTexture(g.TEXTURE_2D,v);g.uniform1i(l,k++)}else if(typeof v==='number')g.uniform1f(l,v);else g['uniform'+v.length+'fv'](l,v)}}
 ziel(z){const g=this.g;g.bindFramebuffer(g.FRAMEBUFFER,z?z.f:null);g.viewport(0,0,z?z.w:this.W,z?z.h:this.H)}
 voll(p,z,o){const g=this.g;this.ziel(z);this.uni(p,o);g.disable(g.BLEND);g.bindVertexArray(this.vv);g.drawArrays(g.TRIANGLES,0,3);g.bindVertexArray(null)}
 // Schein aus der Lichtfläche: eng (¼) und weit (1/16), Weite unabhängig von der Bildgröße
 schein(t,z,eng=1){const p=this.prog('weich','in vec2 u;out vec4 o;uniform sampler2D s;uniform vec2 d;void main(){vec4 a=vec4(0);float w=0.;for(int i=-9;i<=9;i++){float g=exp(-float(i*i)/32.);a+=min(texture(s,u+d*float(i)),vec4(6.))*g;w+=g;}o=a/w;}'),k=Math.min(this.W,this.H)/1080,x=k/this.W,y=k/this.H;
  this.voll(p,z.a[0],{s:t,d:[2.4*eng*x,0]});this.voll(p,z.a[1],{s:z.a[0].t,d:[0,2.4*eng*y]});this.voll(p,z.b[0],{s:z.a[1].t,d:[12*x,0]});this.voll(p,z.b[1],{s:z.b[0].t,d:[0,12*y]})}
 // Schluss: Licht (r), Akzentlicht (g) und Figur (b) in die Palette übersetzen, dazu Schein, Randabfall und Korn
 schluss(t,z,m,k){const p=this.prog('schluss',ST_RAUSCH+`in vec2 u;out vec4 o;uniform sampler2D s,a,b;uniform vec3 bg,mi,ink,akz,fig;uniform vec4 k;uniform vec2 gr;uniform float t;
 void main(){vec3 l=texture(s,u).rgb,g=texture(a,u).rgb,w=texture(b,u).rgb;float r=l.r+g.r*k.x+w.r*k.y,q=l.g+g.g*k.x+w.g*k.y;float v=1.-exp(-k.z*r),e=1.-exp(-k.z*q);
  vec2 c=u-.5;float ra=1.-k.w*dot(c,c);v*=ra;float n=h1(floor(gl_FragCoord.xy/gr.x)+fract(t*7.)*91.)-.5;v+=n*(.03+.07*v*(1.-v));
  vec3 f=mix(bg,mi,smoothstep(0.,.52,v));f=mix(f,ink,smoothstep(.40,.97,v));f=mix(f,akz,clamp(e*ra+n*.05*e,0.,1.));f=mix(f,fig,l.b);f+=n*.012;o=vec4(f,1.);}`),P=m.P,f=h=>stRgb(h).map(x=>x/255);
  this.voll(p,null,{s:t,a:z.a[1].t,b:z.b[1].t,bg:f(P.bg),mi:f(P.mi),ink:f(P.ink),akz:f(P.akz),fig:f(P.dunkel?stMisch(P.bg,'#000000',.6):P.ink),k,gr:[Math.max(1,Math.round(Math.min(this.W,this.H)/1080)),0],t:m.t+m.D.start});m.c.drawImage(this.cv,0,this.cv.height-this.H,this.W,this.H,0,0,m.W,m.H)}}
let stGlB=null;
function stGl(W,H){if(stGlB&&(stGlB.tot||stGlB.g.isContextLost()))stGlB=null;const X=stGlB||(stGlB=new StGl());X.groesse(W,H);return X}

/* ---- Ton und Töne für die Stile ---- */
// Wert der Tonspur zur Zeit t, Kanal 0/1
const stTonwert=(D,t,c)=>{const T=D.ton;if(!T)return 0;const i=Math.round((t+T.vor)*T.sr),q=c?T.r:T.l;return i>=0&&i<q.length?q[i]:0};
// Lautstärke 0 … 1 (100 Werte je Sekunde, einmal gerechnet)
function stLaut(D,t){if(!D.laut){const T=D.ton,n=T?Math.ceil(T.l.length/T.sr*100):0,a=D.laut=new Float32Array(n+1),s=T?T.sr/100:1;let m=.001;for(let i=0;i<n;i++){let q=0,k=0;for(let j=Math.floor(i*s-s);j<i*s+s;j+=5)if(j>=0&&j<T.l.length){const v=T.l[j]+T.r[j];q+=v*v;k++}a[i]=Math.sqrt(q/Math.max(1,k))/2;m=Math.max(m,a[i])}for(let i=0;i<n;i++)a[i]/=m}
 if(!D.ton)return .4;const x=(t+D.ton.vor)*100,i=Math.floor(x);return i<0||i>=D.laut.length-1?.5:D.laut[i]+(D.laut[i+1]-D.laut[i])*(x-i)}
// Wie stark klingt gerade etwas aus dieser Liste? Schneller Anschlag, Ausklang ab
function stKlang(L,t,ab){let a=0,b=L.length;while(a<b){const m=a+b>>1;L[m].t<=t?a=m+1:b=m}let r=0;for(let i=a-1;i>=0&&t-L[i].t<ab*6;i--)r=Math.max(r,L[i].v*Math.exp(-(t-L[i].t)/ab)*Math.min(1,(t-L[i].t)/.012+.3));return r}
// Töne einer Rolle, nach Zeit sortiert (gemerkt)
function stRolle(D,...r){const k=r.join();const M=D._ro||(D._ro={});return M[k]||(M[k]=D.toene.filter(n=>r.includes(n.r)))}
// Schwingungsbild wie am Oszilloskop: startet immer an einem Nulldurchgang, deshalb steht es ruhig. n Werte je Kanal, −1 … 1
function stOszi(D,t,n,tief=85,hoch=.05){const d=1/11,ex=Math.round(n*.6),sr=n/d,q=h=>1-Math.exp(-6.283*h/sr),A=new Float32Array(n+ex),B=new Float32Array(n+ex),f=al=>{let a=0,b=0;return x=>{a+=(x-a)*al;b+=(a-b)*al;return b}},f1=f(q(tief)),f2=f(q(tief)),g1=f(q(700)),g2=f(q(700)),N=n+ex,t0=t-d*N/n;
 for(let i=-400;i<N;i++){const z=t0+i/n*d,x=(stTonwert(D,z,0)+stTonwert(D,z+3e-5,0))/2,y=(stTonwert(D,z-.0062,1)+stTonwert(D,z-.00617,1))/2,a=f1(x),b=f2(y),c=g1(x)-a,e=g2(y)-b;if(i>=0){A[i]=a+c*hoch;B[i]=b+e*hoch}}
 let s=ex;for(let i=ex;i>1;i--)if(A[i-1]<0&&A[i]>=0){s=i;break}let e=0;for(let i=0;i<n;i++)e+=A[s+i]**2+B[s+i]**2;return{a:A.subarray(s,s+n),b:B.subarray(s,s+n),e:Math.sqrt(e/n)}}
