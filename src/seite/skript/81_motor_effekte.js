/* ---------- Mini auf dem neuen Bildmotor (v2.51): Bild, Effekte, Übergänge und Text auf dem Grafikchip ----------
   Formeln und Zahlen stehen genauso in 72_effekte.py (fx_frame, fx_mix, fx_plan) – ändert sich ein Aussehen, dann an beiden Stellen.
   Alle Zwischenbilder liegen „oben = Zeile 0“; erst beim Zeigen wird gekippt. */
const MF_COL={leuchten:{blau:[.35,.62,1],weiss:[1,.92,.78],rot:[1,.25,.2],lila:[.72,.38,1],gruen:[.35,1,.55]},partikel:{blau:[.25,.5,1],cyan:[.2,.95,1],pink:[1,.32,.8],gold:[1,.75,.25]},waerme:{regenbogen:null,glut:null,nacht:null},
 echo:{szene:null,bunt:null,blau:[.25,.55,1],rot:[1,.25,.2],weiss:[1,.95,.88],gruen:[.3,1,.5]},strahlen:{lila:[.68,.36,1],blau:[.32,.6,1],gold:[1,.74,.3],rot:[1,.28,.2],weiss:[1,.95,.88]}};
const MF_ECHO=[[.2,.95,1],[.2,.55,1],[.45,.3,1],[.85,.25,.95],[1,.25,.55],[1,.45,.2]],MF_GAP=4,MF_TRANS={weich:.35,hart:0,flackern:.5,scan:.5,glitch:.4};
const mfCol=(m,c)=>{const t=MF_COL[m]||{},k=c in t?c:Object.keys(t)[0];return[k,t[k]||null]};
const mfRnd=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// Übergangs-Fenster wie fx_plan(): [{von,bis,fa,fb,art}]
function mfPlan(P,fps){const key=f=>f?f.m+'/'+(f.c||''):null,out=[],n=P.length;for(let i=0;i<=n;i++){const L=i?P[i-1]:null,R=i<n?P[i]:null,fl=L&&L.fx||null,fr=R&&R.fx||null;
  if(L&&R&&key(fl)===key(fr)||!(fl||fr))continue;const art=fxTr(fr||fl),t=R?R.f0:L.f1,d=Math.round(MF_TRANS[art]*fps);if(!d)continue;const room=p=>Math.floor((p.f1-p.f0)/2),p=(von,bis,fa,fb)=>{if(bis>von)out.push({von,bis,fa,fb,art})};
  if(!L||!R){if(art!=='weich'){const e=Math.min(d,room(R||L));R?p(t,t+e,null,fr):p(t-e,t,fl,null)}}
  else if(fl&&fr){if(R.cont)p(t-Math.min(d>>1,room(L)),t+Math.min(d-(d>>1),room(R)),fl,fr)}
  else if(!!fr!==!!R.cont)p(t,t+Math.min(d,room(R)),fl,fr);else p(t-Math.min(d,room(L)),t,fl,fr)}return out}

const MF_GLUT='x=clamp(x,0.,1.);vec3 a=vec3(.02,0.,.06),b=vec3(.35,.05,.55),c=vec3(.85,.15,.3),d=vec3(1.,.5,.05),e=vec3(1.,.85,.2),f=vec3(1.,1.,.9);return x<.25?mix(a,b,x/.25):x<.5?mix(b,c,(x-.25)/.25):x<.72?mix(c,d,(x-.5)/.22):x<.9?mix(d,e,(x-.72)/.18):mix(e,f,(x-.9)/.1);';
const MF_V=`#version 300 es
in vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}`,MF_K=`#version 300 es
precision highp float;precision highp sampler2D;precision highp sampler3D;in vec2 v;out vec4 o;
uniform sampler2D rausch;uniform vec2 rz;float korn(){return texelFetch(rausch,(ivec2(gl_FragCoord.xy)+ivec2(rz))&511,0).r;}
float hell(vec3 x){return dot(x,vec3(.299,.587,.114));}
`;
const MF={
 // Bild: Rahmen + Neigung + Kamera-Zoom, sauber gefiltert (Catmull-Rom, beim Verkleinern breiter), dann „Kino“-Farben
 bild:`uniform sampler2D vid;uniform vec4 rah;uniform vec2 dreh,sgr,ogr,mz;uniform float z,vrot,kino;uniform sampler3D lut;
float kr(float x){x=abs(x);return x<1.?(1.5*x-2.5)*x*x+1.:x<2.?((-.5*x+2.5)*x-4.)*x+2.:0.;}
void main(){vec2 d=((v-.5)/z+mz)*rah.zw;vec2 q=rah.xy+vec2(dreh.x*d.x-dreh.y*d.y,dreh.y*d.x+dreh.x*d.y);vec2 u=q/sgr;ivec2 gr=textureSize(vid,0);
 vec2 c=vrot<.5?u:vrot<1.5?vec2(u.y,1.-u.x):vrot<2.5?1.-u:vec2(1.-u.y,u.x);vec2 px=c*vec2(gr)-.5;float s=clamp(rah.z/ogr.x/z,1.,3.);
 vec3 x=vec3(0.);float g=0.;int R=int(ceil(2.*s));ivec2 b=ivec2(floor(px));
 for(int j=1-R;j<=R;j++){float wy=kr((float(b.y+j)-px.y)/s);if(wy==0.)continue;for(int i=1-R;i<=R;i++){float w=wy*kr((float(b.x+i)-px.x)/s);x+=texelFetch(vid,clamp(b+ivec2(i,j),ivec2(0),gr-1),0).rgb*w;g+=w;}}
 x=clamp(x/g,0.,1.);if(kino>.5){float n=float(textureSize(lut,0).x);x=mix(x,texture(lut,(x*(n-1.)+.5)/n).rgb,.7);float r=length((v-.5)*ogr)/length(ogr*.5);float c4=cos(.62831853*r);c4*=c4;c4*=c4;x=clamp(x*c4-.0731*(1.-c4),0.,1.);}
 o=vec4(x,1.);}`,
 kopie:`uniform sampler2D a;void main(){o=texture(a,v);}`,
 zeigen:`uniform sampler2D a;void main(){o=vec4(texture(a,vec2(v.x,1.-v.y)).rgb,1.);}`,
 basis:`uniform sampler2D bild,mk;uniform float z;uniform vec2 mz;void main(){float y=hell(texture(bild,v).rgb),m=texture(mk,.5+mz+(v-.5)/z).r;o=vec4(y,m,y*m,1.);}`,
 weich:`uniform sampler2D a;uniform vec2 px;uniform float sg;void main(){vec4 s=vec4(0.);float g=0.;int R=int(ceil(3.*sg));for(int i=-R;i<=R;i++){float w=exp(-.5*float(i*i)/(sg*sg));s+=texture(a,v+px*float(i))*w;g+=w;}o=s/g;}`,
 relief:`uniform sampler2D b5,b0;void main(){vec4 q=texture(b5,v);float lo=q.b/(q.g+1e-3),y=texture(b0,v).r;o=vec4(clamp((y-lo)/(.35*lo+.05),-1.,1.),0.,0.,1.);}`,
 leuchten:`uniform sampler2D bild,A,g1,g2,g3,rel;uniform vec3 C;void main(){vec3 x=texture(bild,v).rgb,sat=pow(C,vec3(1.8));vec4 a=texture(A,v);
 float fold=clamp(-texture(rel,v).r-.4,0.,.6);vec3 core=1.-fold*(1.-C)*.18,bg=(.45*x+.55*a.r*(.25+sat))*.42,h=clamp(texture(g1,v).g*(.5*C+.5*sat)+.95*texture(g2,v).g*sat+.55*texture(g3,v).g*sat,0.,1.);
 vec3 y=1.-(1.-bg)*(1.-h);y=y*(1.-a.g)+core*a.g;o=vec4(clamp(y+korn()*(.05-.03*a.g),0.,1.),1.);}`,
 waerme:`uniform sampler2D A,b5,b3,rel;uniform vec2 yy;uniform float art;
vec3 turbo(float x){x=clamp(x,0.,1.);return clamp(vec3(.13572138+x*(4.6153926+x*(-42.66032258+x*(132.13108234+x*(-152.94239396+x*59.28637943)))),.09140261+x*(2.19418839+x*(4.84296658+x*(-14.18503333+x*(4.27729857+x*2.82956604)))),.1066733+x*(12.64194608+x*(-60.58204836+x*(110.36276771+x*(-89.90310912+x*27.34824973))))),0.,1.);}
vec3 glut(float x){@@GLUT@@}
void main(){float in_=texture(b5,v).g,yp=clamp((v.y-yy.x)/max(.05,yy.y-yy.x),0.,1.),heat=clamp(.36+.24*in_+.36*yp+.05*texture(rel,v).r,.3,1.),cv=clamp(.05+.1*(1.-v.y)+.16*texture(b5,v).r,.02,.27);
 vec3 p=art<.5?turbo(heat):art<1.5?glut(heat):vec3(.1,1.,.25)*(.35+.75*heat),c=art<.5?turbo(cv):art<1.5?glut(cv*.9):vec3(.05,.4,.1)*(.25+1.2*cv);
 float e=clamp(texture(b3,v).g*1.3-.15,0.,1.);vec3 y=c*(1.-e)+p*e;if(art>1.5)y+=korn()*vec3(.02,.06,.02);o=vec4(clamp(y,0.,1.),1.);}`,
 // Glitzer: drei Tiefen Sterne (R ungefiltert, G/B werden danach leicht weich)
 punkte:`uniform sampler2D feld;uniform vec2 gr,s0,s1,s2;uniform float c,k;vec2 F(vec2 s){vec2 p=mod(floor(gl_FragCoord.xy)-s,gr);return texelFetch(feld,ivec2(p/c),0).rg;}
float d(vec2 s,float th,float q,float pw,float gn){vec2 f=F(s);return f.x<th?(.35+.65*pow(clamp(sin(f.y+k*(.05+.03*q)),0.,1.),pw))*gn:0.;}
void main(){o=vec4(d(s0,.03,0.,2.,.75),d(s1,.01,1.,3.,1.),d(s2,.0035,2.,4.,1.3),1.);}`,
 punktweich:`uniform sampler2D a;uniform vec2 px;void main(){vec3 s=vec3(0.);vec2 g=vec2(0.);for(int i=-7;i<=7;i++){vec2 w=exp(-.5*float(i*i)/vec2(2.,6.));vec3 x=texture(a,v+px*float(i)).rgb;s.gb+=x.gb*w;g+=w;}o=vec4(texture(a,v).r,s.gb/g,1.);}`,
 licht:`uniform sampler2D a,st,A,wolk;uniform vec2 wg;uniform float k;
void main(){vec3 d=texture(a,v).rgb;vec2 u=v*wg;float n1=clamp((texture(wolk,u+vec2(-.10,-.04)*k/256.).r+texture(wolk,u+vec2(.07,-.05)*k/256.).g-.62)*1.7,0.,1.),n2=clamp((texture(wolk,u+vec2(-.05,.06)*k/256.).b-.35)*2.2,0.,1.);
 o=vec4(d.r+clamp(d.g*11.,0.,1.5)+clamp(d.b*18.,0.,1.5),n1,n2,min(texture(st,v).r,1.3));}`,
 licht2:`uniform sampler2D a,A,rel;void main(){vec4 q=texture(a,v);float nb=clamp(q.g*(.85+.3*texture(rel,v).r),0.,1.);o=vec4(clamp(q.r*(.55+.75*nb)+q.a,0.,1.6)*texture(A,v).g,nb,q.b,1.);}`,
 partikel:`uniform sampler2D bild,A,m02,m012,m05,L,l1,l2;uniform vec3 C;void main(){vec3 x=texture(bild,v).rgb,sat=pow(C,vec3(1.8)),q=texture(L,v).rgb;vec4 a=texture(A,v);float M=a.g,rim=clamp((M-texture(m02,v).g)*2.,0.,1.);
 vec3 c2=clamp(sat*.55+vec3(.45,.12,.5)*max(sat.r,max(sat.g,sat.b)),0.,1.),body=sat*.1+mix(sat,c2,q.b)*(.62*pow(q.g,1.5))+C*(.3*pow(q.g,4.))+.42*rim*(.5*sat+.5*C);
 float glow=(texture(l1,v).r+texture(l2,v).r)*.9,aura=texture(m012,v).g*.38+texture(m05,v).g*.34;vec3 bg=(.25*x+.75*a.r*(.5+.6*sat))*.3;
 vec3 y=1.-(1.-bg)*(1.-clamp(aura*(.7*sat+.3*C),0.,1.));y=y*(1.-M)+(body+q.r*(.72+.28*C))*M;y=1.-(1.-clamp(y,0.,1.))*(1.-clamp(glow*(.55*sat+.45*C)*.75,0.,1.));o=vec4(clamp(y+korn()*.025,0.,1.),1.);}`,
 echo3:`uniform sampler2D e0,e1,e2;uniform vec3 ez;uniform vec2 mi,mz;uniform float z;float h(sampler2D e,float q){vec2 u=mi+(v-mi)/q;return texture(e,.5+mz+(u-.5)/z).r;}void main(){o=vec4(h(e0,ez.x),h(e1,ez.y),h(e2,ez.z),1.);}`,
 echo:`uniform sampler2D bild,A,a1,a2,b1,b2,m02;uniform vec3 F[6];
void main(){vec3 x=texture(bild,v).rgb;vec4 a=texture(A,v);vec3 y=(.55*x+.45*hell(x))*.36,s1=texture(a1,v).rgb,s2=texture(b1,v).rgb,w1=texture(a2,v).rgb,w2=texture(b2,v).rgb;
 for(int q=6;q>=1;q--){float s=q>3?s2[q-4]:s1[q-1],w=q>3?w2[q-4]:w1[q-1],al=.92-.1*float(q),li=clamp((s-w)*2.6,0.,1.);y=y*(1.-s*al*.8)+(s*al*.62+li*al*.55)*F[q-1];}
 y+=korn()*.035;float sh=clamp((texture(m02,v).g-a.g)*1.2,0.,1.);y*=1.-.55*sh;y=y*(1.-a.g)+clamp((x-.5)*1.12+.54,0.,1.)*a.g;o=vec4(clamp(y,0.,1.),1.);}`,
 funken:`uniform sampler2D feld,A;uniform float k;void main(){vec4 f=texelFetch(feld,ivec2(gl_FragCoord.xy),0);float m=texture(A,v).g,tw=.35+.65*clamp(sin(f.y+k*(.07+.1*f.z)),0.,1.);o=vec4(((f.x<.035?tw*3.2:0.)+.05)*m,0.,0.,1.);}`,
 ziehen:`uniform sampler2D a;uniform vec2 mi;uniform float q;void main(){o=vec4(.55*texture(a,v).r+.55*texture(a,mi+(v-mi)/q).r,0.,0.,1.);}`,
 strahlen:`uniform sampler2D bild,A,R,m012,m06,rel;uniform vec3 C;void main(){vec3 x=texture(bild,v).rgb,sat=pow(C,vec3(1.8));vec4 a=texture(A,v);float r=1.-exp(-2.4*clamp(texture(R,v).r,0.,3.));
 vec3 bg=(.35*x+.65*a.r*(.3+.9*sat))*.3,h=texture(m012,v).g*C*.7+texture(m06,v).g*sat*.5,y=1.-(1.-bg)*(1.-clamp(r*(.35*C+.75*sat)+h,0.,1.)),b=1.-(1.-C)*(.2+.14*clamp(-texture(rel,v).r-.2,0.,.8));
 y=y*(1.-a.g)+b*a.g;o=vec4(clamp(y+korn()*.045,0.,1.),1.);}`,
 mix:`uniform sampler2D X,Y,A,st;uniform vec3 tint;uniform vec2 gr;uniform float p,art,an;
vec3 st_(float cx){float x=mod(floor(gl_FragCoord.x)-cx,gr.x);vec2 s=texelFetch(st,ivec2(0,int(gl_FragCoord.y)),0).rg;ivec2 i=ivec2(int(mod(x-s.y,gr.x)),int(gl_FragCoord.y));return s.x>.5?texelFetch(Y,i,0).rgb:texelFetch(X,i,0).rgb;}
void main(){vec3 a=texture(X,v).rgb,b=texture(Y,v).rgb,y;
 if(art<.5){float w=p*p*(3.-2.*p);y=a*(1.-w)+b*w;}
 else if(art<1.5){float w=max(an,.1*p);y=a*(1.-w)+clamp(b*(1.+(an>0.&&an<1.?.18:0.)),0.,1.)*w;}
 else if(art<2.5){float q=p*p*(3.-2.*p),yl=1.06-1.12*q,yy=floor(gl_FragCoord.y)/gr.y,w=clamp((yy-yl)/.02+.5,0.,1.),d=abs(yy-yl),gl=(exp(-pow(d/.0035,2.))+.42*exp(-pow(d/.03,2.)))*(.3+.7*texture(A,v).g);y=a*(1.-w)+b*w+gl*(.45+.55*tint);}
 else{float am=1.-abs(2.*p-1.),c=floor(gr.x*.008*am+.5);y=vec3(st_(c).r,st_(0.).g,st_(-c).b);}
 o=vec4(clamp(y,0.,1.),1.);}`,
 text:`uniform sampler2D a;uniform float h;void main(){vec4 x=texture(a,v);if(h>-1.&&x.a>0.){vec3 c=x.rgb/x.a;float y=hell(c),u=(c.b-y)*.564,w=(c.r-y)*.713,r=radians(h),cs=cos(r)*1.15,sn=sin(r)*1.15;float U=cs*u-sn*w,V=sn*u+cs*w;c=clamp(vec3(y+1.403*V,y-.344*U-.714*V,y+1.773*U),0.,1.);x.rgb=c*x.a;}o=x;}`,
 // Bild als YUV 4:2:0, Rec. 709, begrenzter Bereich – je 4 Werte in einem Pixel; unter Y stehen erst alle U-, dann alle V-Zeilen (je zwei pro Pixelzeile)
 yuv:`uniform sampler2D a;uniform vec2 gr;uniform float tw;vec3 P(float x,float y){return texelFetch(a,ivec2(clamp(vec2(x,y),vec2(0.),gr-1.)),0).rgb;}const vec3 W=vec3(.2126,.7152,.0722);
void main(){vec2 f=floor(gl_FragCoord.xy);vec4 r;if(f.y<gr.y){for(int i=0;i<4;i++)r[i]=(16.+219.*dot(P(f.x*4.+float(i),f.y),W))/255.;}
 else{float hz=step(tw*.5,f.x),j=(f.y-gr.y)*2.+hz;bool V=j>=gr.y*.5;float x0=(f.x-hz*tw*.5)*4.,y=(V?j-gr.y*.5:j)*2.;for(int i=0;i<4;i++){float x=(x0+float(i))*2.;vec3 c=(P(x-1.,y)+2.*P(x,y)+P(x+1.,y)+P(x-1.,y+1.)+2.*P(x,y+1.)+P(x+1.,y+1.))/8.;float l=dot(c,W);r[i]=(128.+224.*(V?(c.r-l)/1.5748:(c.b-l)/1.8556))/255.;}}o=r;}`};

class MiniBuehne{
 constructor(w,h){const cv=this.cv=document.createElement('canvas');cv.width=this.w=w;cv.height=this.h=h;this.S=Math.min(w,h);
  const g=this.g=cv.getContext('webgl2',{alpha:false,antialias:false,depth:false,powerPreference:'high-performance',preserveDrawingBuffer:true});if(!g)throw Error('Grafikchip nicht erreichbar');
  if(!g.getExtension('EXT_color_buffer_float')&&!g.getExtension('EXT_color_buffer_half_float'))throw Error('Grafikchip kann keine feinen Zwischenbilder');
  cv.addEventListener('webglcontextlost',()=>this.tot=true);this.P={};this.frei={};this.belegt=[];this.mk=new Map();this.tx=new Map();
  g.disable(g.DITHER);g.pixelStorei(g.UNPACK_ALIGNMENT,1);g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);
  this.va=g.createVertexArray();g.bindVertexArray(this.va);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
  this.vid=this.tex(g.LINEAR);this.vidNr=null;
  const r=mfRnd(7),n=512,a=new Float32Array(n*n);for(let i=0;i<a.length;i+=2){const u=Math.sqrt(-2*Math.log(1-r())),w=r()*6.2831853;a[i]=u*Math.cos(w);a[i+1]=u*Math.sin(w)}
  this.rausch=this.tex(g.NEAREST);g.texImage2D(g.TEXTURE_2D,0,g.R32F,n,n,0,g.RED,g.FLOAT,a);
  this.lut=g.createTexture();g.bindTexture(g.TEXTURE_3D,this.lut);g.texImage3D(g.TEXTURE_3D,0,g.RGB8,1,1,1,0,g.RGB,g.UNSIGNED_BYTE,new Uint8Array(3));this.lutDa=false;
  this.aus=this.ziel(w,h);this.belegt=[]}
 tex(fi,wr){const g=this.g,x=g.createTexture();g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,x);[[g.TEXTURE_MIN_FILTER,fi],[g.TEXTURE_MAG_FILTER,fi],[g.TEXTURE_WRAP_S,wr||g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,wr||g.CLAMP_TO_EDGE]].forEach(z=>g.texParameteri(g.TEXTURE_2D,...z));return x}
 // Zwischenbild aus dem Vorrat (nach jedem Bild gehen alle zurück)
 ziel(w,h,fein=true){const k=w+'x'+h+fein,g=this.g;let z=(this.frei[k]||(this.frei[k]=[])).pop();
  if(!z){const x=this.tex(g.LINEAR);g.texImage2D(g.TEXTURE_2D,0,fein?g.RGBA16F:g.RGBA8,w,h,0,g.RGBA,fein?g.HALF_FLOAT:g.UNSIGNED_BYTE,null);const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,x,0);
   if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('Zwischenbild geht nicht');z={x,f,w,h,k}}z.py=null;this.belegt.push(z);return z}
 prog(name,vs,quelle){const g=this.g;if(this.P[name])return this.P[name];const s=MF_K+(quelle||MF[name]).replace('@@GLUT@@',MF_GLUT),sh=(t,q)=>{const x=g.createShader(t);g.shaderSource(x,q);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))throw Error(name+': '+g.getShaderInfoLog(x));return x};
  const p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,vs||MF_V));g.attachShader(p,sh(g.FRAGMENT_SHADER,s));['p','q','r'].forEach((a,i)=>g.bindAttribLocation(p,i,a));g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(name+': '+g.getProgramInfoLog(p));
  const u={};for(let i=0,n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i<n;i++){const a=g.getActiveUniform(p,i),k=a.name.replace('[0]','');u[k]={l:g.getUniformLocation(p,a.name),t:a.type}}return this.P[name]={p,u}}
 setz(P,U,z){const g=this.g;g.useProgram(P.p);g.bindFramebuffer(g.FRAMEBUFFER,z?z.f:null);g.viewport(0,0,z?z.w:this.w,z?z.h:this.h);let e=0;
  for(const k in P.u){const {l,t}=P.u[k],x=k==='rausch'?this.rausch:k==='rz'?this.rz:U[k];if(x===undefined)throw Error('fehlt: '+k);
   if(t===g.SAMPLER_2D||t===g.SAMPLER_3D){g.activeTexture(g.TEXTURE0+e);g.bindTexture(t===g.SAMPLER_3D?g.TEXTURE_3D:g.TEXTURE_2D,x.x||x);g.uniform1i(l,e++)}
   else if(t===g.FLOAT)g.uniform1f(l,x);else if(t===g.FLOAT_VEC2)g.uniform2fv(l,x);else if(t===g.FLOAT_VEC3)g.uniform3fv(l,x);else g.uniform4fv(l,x)}g.activeTexture(g.TEXTURE0)}
 lauf(name,z,U){const g=this.g;this.setz(this.prog(name),U,z);g.bindVertexArray(this.va);g.drawArrays(g.TRIANGLES,0,3);return z}
 halb(z){if(!z.py){z.py=this.ziel(Math.max(1,z.w>>1),Math.max(1,z.h>>1));this.lauf('kopie',z.py,{a:z})}return z.py}
 // Weichzeichnen mit demselben Radius wie _fx_blur (dreifacher Kasten ≈ Gauß), auf der passenden Verkleinerung gerechnet
 weich(z,r){const f=Math.max(1,Math.floor(r/4)),q=Math.max(1,Math.round(r/f*.58)),va=f*f*(q*q+q+(f>1?1/3:0));let L=0;while(va/4**(L+1)>5&&L<6)L++;
  let s=z;for(let i=0;i<L;i++)s=this.halb(s);const k=4**L,sg=Math.sqrt(Math.max(.2,(va-(k-1)/12-(L?k/6:0))/k)),a=this.ziel(s.w,s.h),b=this.ziel(s.w,s.h);this.lauf('weich',a,{a:s,px:[1/s.w,0],sg});return this.lauf('weich',b,{a,px:[0,1/s.h],sg})}
 setLut(b){const g=this.g,n=new DataView(b).getUint32(0,true);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_3D,this.lut);[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_R,g.CLAMP_TO_EDGE]].forEach(z=>g.texParameteri(g.TEXTURE_3D,...z));
  g.texImage3D(g.TEXTURE_3D,0,g.RGB16F,n,n,n,0,g.RGB,g.FLOAT,new Float32Array(b,4,n*n*n*3));this.lutDa=true}
 setVideo(f,nr){const g=this.g;g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,this.vid);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,f);this.vidNr=nr}
 vorrat(M,k,n,neu){let x=M.get(k);if(x){M.delete(k);M.set(k,x);return x}if(M.size>=n){const[a,b]=M.entries().next().value;M.delete(a);this.g.deleteTexture(b)}x=neu();M.set(k,x);return x}
 maske(i,d){const g=this.g;return this.vorrat(this.mk,i,30,()=>{const x=this.tex(g.LINEAR);g.texImage2D(g.TEXTURE_2D,0,g.R8,this.w,this.h,0,g.RED,g.UNSIGNED_BYTE,d);return x})}
 feld(w,h){const k='f'+w+'x'+h;if(!this[k]){const g=this.g,r=mfRnd(48),a=new Float32Array(w*h*4);for(let i=0;i<a.length;i+=4){a[i]=r();a[i+1]=r()*6.2832;a[i+2]=r()}this[k]=this.tex(g.NEAREST);g.texImage2D(g.TEXTURE_2D,0,g.RGBA32F,w,h,0,g.RGBA,g.FLOAT,a)}return this[k]}
 // Nebel für „Glitzer“: genau die Wolkenfelder des Servers (drei Felder in R, G, B)
 setWolken(b){const g=this.g;this.wo=this.tex(g.LINEAR,g.REPEAT);g.texImage2D(g.TEXTURE_2D,0,g.RGBA16F,256,256,0,g.RGBA,g.FLOAT,new Float32Array(b))}
 // Einzelne Glitzer-Sterne mit vier Zacken, nur auf der Gestalt (die Prüfung macht der Grafikchip an der Maske)
 sterne(A,k){const g=this.g,W=this.w,H=this.h,S=this.S,L0=Math.max(5,Math.floor(S*.045)),LL=[L0,Math.floor(L0*.62),Math.floor(L0*.4)],z=this.ziel(W,H);if(!this.R){const r=mfRnd(99);this.R=Array.from({length:1100},()=>[r(),r(),r(),r(),r()]);this.sb=g.createBuffer();this.sv=g.createVertexArray();g.bindVertexArray(this.sv);g.bindBuffer(g.ARRAY_BUFFER,this.sb);[0,1,2].forEach(i=>{g.enableVertexAttribArray(i);g.vertexAttribPointer(i,[2,2,3][i],g.FLOAT,false,28,[0,8,16][i])})}
  const a=[];this.R.forEach(([y_,x_,p,v,f],q)=>{const t=Math.sin(p*6.2832+k*(.1+.14*v));if(t<.75)return;const L=LL[q%7===0?0:q%3===0?1:2],y=Math.floor(L+y_*(H-2*L-2)),x=Math.floor(L+x_*(W-2*L-2)),w=Math.max(.8,S*.0014*(.5+.5*L/L0)),s=(t-.75)/.25*(.5+.6*f),R=L+.5;
   for(const[i,j]of[[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]])a.push(x+.5,y+.5,i*R,j*R,L,w,s)});
  this.setz(this.prog('stern',`#version 300 es
in vec2 p,q;in vec3 r;uniform sampler2D A;uniform vec2 gr;out vec2 v;flat out vec3 k;void main(){v=q;k=r;bool an=texelFetch(A,ivec2(p),0).g>=.6;gl_Position=an?vec4((p+q)/gr*2.-1.,0.,1.):vec4(2.,2.,0.,1.);}`,`flat in vec3 k;void main(){vec2 a=abs(v);vec2 arm=pow(max(1.-a/k.x,0.),vec2(3.)),th=exp(-pow(a/k.y,vec2(2.)));o=vec4(max(arm.y*th.x,th.y*arm.x)*k.z,0.,0.,1.);}`),{A,gr:[W,H]},z);
  g.clearColor(0,0,0,1);g.clear(g.COLOR_BUFFER_BIT);g.bindVertexArray(this.sv);g.bindBuffer(g.ARRAY_BUFFER,this.sb);g.bufferData(g.ARRAY_BUFFER,new Float32Array(a),g.DYNAMIC_DRAW);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);g.drawArrays(g.TRIANGLES,0,a.length/7);g.disable(g.BLEND);g.bindVertexArray(this.va);return z}
 // Ein Effekt: bild = fertig zugeschnittenes Bild, B = {A, z, info, echo:[Masken], pal}
 effekt(fx,bild,B,k){const W=this.w,H=this.h,S=this.S,z=this.ziel(W,H),[ck,C]=mfCol(fx.m,fx.c),A=B.A,w=r=>B.w[r]||(B.w[r]=this.weich(A,S*r)),rel=r=>{if(!B.rel){B.rel=this.ziel(W,H);this.lauf('relief',B.rel,{b5:w(.05),b0:w(.0025)})}return this.weich(B.rel,S*r)},i=B.info,zx=x=>.5+(x-.5-B.mz[0])*B.z,zm=y=>.5+(y-.5-B.mz[1])*B.z;
  if(fx.m==='leuchten')return this.lauf('leuchten',z,{bild,A,g1:w(.008),g2:w(.028),g3:w(.1),rel:rel(.007),C});
  if(fx.m==='waerme')return this.lauf('waerme',z,{A,b5:w(.05),b3:w(.003),rel:rel(.018),yy:i.da?[zm(i.y0),zm(i.y1)]:[0,1],art:ck==='glut'?1:ck==='nacht'?2:0});
  if(fx.m==='partikel'){const c=S>700?2:1,sh=(q,sp)=>[Math.trunc(k*sp*S/1080)+257*q,Math.trunc(-k*sp*.6*S/1080)+131*q],d=this.ziel(W,H),d1=this.ziel(W,H),d2=this.ziel(W,H),L=this.ziel(W,H),l=this.ziel(W,H),mx=Math.max(W,H);
   this.lauf('punkte',d,{feld:this.feld(Math.ceil(W/c),Math.ceil(H/c)),gr:[W,H],s0:sh(0,.1),s1:sh(1,.22),s2:sh(2,.42),c,k});this.lauf('punktweich',d1,{a:d,px:[1/W,0]});this.lauf('punktweich',d2,{a:d1,px:[0,1/H]});
   this.lauf('licht',l,{a:d2,st:this.sterne(A,k),A,wolk:this.wo,wg:[W/mx,H/mx],k});this.lauf('licht2',L,{a:l,A,rel:rel(.006)});
   return this.lauf('partikel',z,{bild,A,m02:w(.02),m012:w(.012),m05:w(.05),L,l1:this.weich(L,S*.005),l2:this.weich(L,S*.02),C})}
  if(fx.m==='echo'){const h=[W>>1,H>>1],e=q=>B.echo.length?B.echo[Math.min(q,B.echo.length)-1]:B.roh,mi=[zx(i.cx),zm(i.cy)],E=[0,3].map(o=>this.lauf('echo3',this.ziel(...h),{e0:e(o+1),e1:e(o+2),e2:e(o+3),ez:[1,2,3].map(q=>1+.035*(o+q)),mi,z:B.z,mz:B.mz}));const F=[];
   for(let q=1;q<=6;q++){const t=(q-1)/5;F.push(...(ck==='szene'?B.pal[0].map((v,j)=>(v*(1-t)+B.pal[1][j]*t)*(1.05-.3*t)):C?C.map(v=>Math.max(0,Math.min(1,v*(1.05-.1*q)+.12*(6-q)/6))):MF_ECHO[q-1]))}
   return this.lauf('echo',z,{bild,A,a1:this.weich(E[0],S*.002),a2:this.weich(E[0],S*.011),b1:this.weich(E[1],S*.002),b2:this.weich(E[1],S*.011),m02:w(.02),F})}
  if(fx.m==='strahlen'){const h=[Math.floor(W/3),Math.floor(H/3)],mi=[zx(i.cx),zm(i.y0+.42*(i.y1-i.y0))];let r=this.lauf('funken',this.ziel(...h),{feld:this.feld(...h),A,k});for(const q of[.02,.04,.08,.16,.32,.6])r=this.lauf('ziehen',this.ziel(...h),{a:r,mi,q:1+q});
   return this.lauf('strahlen',z,{bild,A,R:r,m012:w(.012),m06:w(.06),rel:rel(.007),C})}
  return bild}
 mische(art,X,Y,p,A,k,tint){const g=this.g,H=this.h,W=this.w,U={X,Y,A,st:this.rausch,tint,gr:[W,H],p,art:{weich:0,flackern:1,scan:2,glitch:3}[art]||0,an:0};if(art==='flackern')U.an=p>=.12&&p<.26?.7:p>=.46&&p<.62?.9:p>=.8?1:0;
  if(art==='glitch'){const r=mfRnd(911+(k>>1)),am=1-Math.abs(2*p-1),d=new Float32Array(H*2);let y=0;while(y<H){const h=Math.max(6,Math.floor(H*(.015+.095*r()))),s=r()<p*1.15-.05?1:0,dx=r()<.45?Math.trunc(W*am*(.18*r()-.09)):0;for(let j=y;j<Math.min(H,y+h);j++){d[j*2]=s;d[j*2+1]=dx}y+=h}
   if(!this.st)this.st=this.tex(g.NEAREST);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,this.st);g.texImage2D(g.TEXTURE_2D,0,g.RG32F,1,H,0,g.RG,g.FLOAT,d);U.st=this.st}
  return this.lauf('mix',this.ziel(W,H),U)}
 // j = {rahmen, neigung, zoom, sw, sh, vrot, kino, how:{fa,fb,p,art}, k, maske, info, echo, pal} → fertiges Bild (ohne Text) in this.ohne
 male(j){const g=this.g,W=this.w,H=this.h;for(const z of this.belegt)this.frei[z.k].push(z);this.belegt=[];const r=mfRnd(7000+j.k);this.rz=[Math.floor(r()*512),Math.floor(r()*512)];
  const a=(j.neigung||0)*Math.PI/180,[cw,ch,cx,cy]=j.rahmen,mz=j.mitte||[0,0],bild=this.ziel(W,H);
  this.lauf('bild',bild,{vid:this.vid,rah:[cx+cw/2,cy+ch/2,cw,ch],dreh:[Math.cos(a),Math.sin(a)],sgr:[j.sw,j.sh],ogr:[W,H],mz,z:j.zoom,vrot:j.vrot/90,kino:j.kino&&this.lutDa?1:0,lut:this.lut});let y=bild;const h=j.how;
  if(h&&(h.fa||h.fb)&&j.maske){const B={A:this.ziel(W,H),z:j.zoom,mz,info:j.info,echo:j.echo||[],roh:j.maske,pal:j.pal,w:{}};this.lauf('basis',B.A,{bild,mk:j.maske,z:j.zoom,mz});const e=f=>f?this.effekt(f,bild,B,j.k):bild;
   if(!h.art)y=e(h.fb);else{const f=h.fb||h.fa,t=mfCol(f.m,f.c)[1]||[1,.95,.9];y=h.fb?this.mische(h.art,e(h.fa),e(h.fb),h.p,B.A,j.k,t):this.mische(h.art,bild,e(h.fa),1-h.p,B.A,j.k,t)}}
  this.ohne=y;return y}
 // Text-Ebenen drüber: L = [{im, url, x, y, w, h, hue}] → this.mit
 texte(L){const g=this.g;this.lauf('kopie',this.aus,{a:this.ohne});if(L&&L.length){g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
   for(const t of L){const x=this.vorrat(this.tx,t.url,40,()=>{const x=this.tex(g.LINEAR);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,t.im);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);return x});
    this.setz(this.prog('text',`#version 300 es
in vec2 p;out vec2 v;uniform vec4 re;uniform vec2 gr;void main(){v=vec2(gl_VertexID&1,gl_VertexID>>1);gl_Position=vec4((re.xy+v*re.zw)/gr*2.-1.,0.,1.);}`),{a:x,h:t.hue==null?-9:t.hue,re:[t.x,t.y,t.w,t.h],gr:[this.w,this.h]},this.aus);g.bindVertexArray(this.va);g.drawArrays(g.TRIANGLE_STRIP,0,4)}g.disable(g.BLEND)}return this.mit=this.aus}
 zeig(z){this.lauf('zeigen',null,{a:z})}
 lies(z,w,h){const g=this.g,d=new Uint8Array(w*h*4);g.bindFramebuffer(g.FRAMEBUFFER,z.f);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,d);return d}
 // kleines Bild (54 px breit) für den Lesbarkeits-Test des Textes
 klein(z,w,h){while(z.w>=w*2&&z.h>=h*2)z=this.halb(z);const a=this.ziel(w,h,false);this.lauf('kopie',a,{a:z});return this.lies(a,w,h)}
 yuv(z){const tw=2*Math.ceil(this.w/8),h=this.h*1.5,a=this.ziel(tw,h,false);this.lauf('yuv',a,{a:z,gr:[this.w,this.h],tw});return{d:this.lies(a,tw,h),s:tw*4}}
 weg(){const e=this.g.getExtension('WEBGL_lose_context');if(e)e.loseContext()}}
