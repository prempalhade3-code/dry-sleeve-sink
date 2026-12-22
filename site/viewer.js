/* Screen-space fluid renderer over solver particle data. Two synchronised views in one canvas. */
const ENV=`
float box(vec3 d,vec3 c,vec3 u,vec3 v,vec2 s,float soft){float t=dot(c,c)/max(dot(d,c),1e-4);vec3 p=d*t-c;if(dot(d,c)<=0.)return 0.;vec2 q=abs(vec2(dot(p,u),dot(p,v)))-s;return (1.-smoothstep(-soft,soft,q.x))*(1.-smoothstep(-soft,soft,q.y));}
vec3 envc(vec3 d){float h=d.z*.5+.5;vec3 c=mix(vec3(.10,.17,.18),vec3(.42,.56,.58),smoothstep(.1,.95,h));
 c+=vec3(5.2,5.1,4.9)*box(d,vec3(.35,-.25,1.),normalize(vec3(1.,.1,-.33)),normalize(vec3(-.06,1.,.26)),vec2(.55,.30),.05);
 c+=vec3(2.6,2.8,3.)*box(d,vec3(-1.,.25,.45),normalize(vec3(.24,1.,0.)),normalize(vec3(.42,-.1,1.)),vec2(.22,.5),.06);
 c+=vec3(2.2,1.9,1.6)*box(d,vec3(.9,.9,.25),normalize(vec3(-1.,1.,0.)),vec3(0.,0.,1.),vec2(.12,.45),.05);return c;}`;
const RAMP=`vec3 ramp(float t){t=clamp(t,0.,1.);vec3 a=vec3(.02,.12,.32),b=vec3(.02,.42,.66),c=vec3(.25,.78,.78),d=vec3(.97,.95,.72);return t<.33?mix(a,b,t/.33):t<.66?mix(b,c,(t-.33)/.33):mix(c,d,(t-.66)/.34);}`;
class SinkViewer{
 constructor(canvas){const T=THREE;this.cv=canvas;const r=this.r=new T.WebGLRenderer({canvas,antialias:false,alpha:false,powerPreference:'high-performance'});r.autoClear=false;r.outputEncoding=T.LinearEncoding;r.toneMapping=T.NoToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
  r.getContext().getExtension('EXT_color_buffer_float');r.getContext().getExtension('EXT_color_buffer_half_float');
  this.cam=new T.PerspectiveCamera(30,1,.05,8);this.cam.up.set(0,0,1);this.orb={az:-.75,el:.5,d:1.35,t:[0,.17,.02]};this.goal={...this.orb,t:[...this.orb.t]};
  const es=new T.Scene();es.add(new T.Mesh(new T.SphereGeometry(5,64,32),new T.ShaderMaterial({side:T.BackSide,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 d;'+ENV+'void main(){gl_FragColor=vec4(envc(normalize(d)),1.);}'})));
  const pm=new T.PMREMGenerator(r);this.env=pm.fromScene(es,.01).texture;
  this.views=[{},{}];this.cut={value:0};this.mode=0;this.t=0;this.rate=.2;this.play=true;this.single=-1;this.water=true;
  this.quad=new T.Mesh(new T.PlaneGeometry(2,2));this.qs=new T.Scene();this.qs.add(this.quad);this.qc=new T.OrthographicCamera(-1,1,1,-1,0,1);
  const fs='varying vec2 uv_;void main(){uv_=uv;gl_Position=vec4(position.xy,0.,1.);}';
  this.blur=new T.ShaderMaterial({vertexShader:fs,uniforms:{D:{value:null},dir:{value:new T.Vector2()},px:{value:1}},depthTest:false,depthWrite:false,fragmentShader:`varying vec2 uv_;uniform sampler2D D;uniform vec2 dir;uniform float px;void main(){float c=texture2D(D,uv_).r;if(c<=0.){gl_FragColor=vec4(0.);return;}
   float R=clamp(px/c,2.5,15.),s=0.,w=0.;for(int i=-15;i<=15;i++){float x=float(i)/R;if(abs(x)>1.05)continue;float z=texture2D(D,uv_+dir*float(i)).r;if(z<=0.)continue;float dz=z-c,g=exp(-x*x*2.2);if(dz>.009)continue;if(dz<-.009){z=c-.009;g*=.3;}s+=z*g;w+=g;}gl_FragColor=vec4(s/w,0.,0.,1.);}`});
  this.comp=new T.ShaderMaterial({vertexShader:fs,uniforms:{S:{value:null},D:{value:null},K:{value:null},ip:{value:new T.Vector2()},tx:{value:new T.Vector2()},V:{value:new T.Matrix3()},mode:{value:0},water:{value:1}},depthTest:false,depthWrite:false,fragmentShader:`varying vec2 uv_;uniform sampler2D S,D,K;uniform vec2 ip,tx;uniform mat3 V;uniform int mode;uniform float water;${ENV}
   vec3 P(vec2 u){float z=texture2D(D,u).r;return vec3((u*2.-1.)*ip*z,-z);}
   vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
   void main(){vec4 s=texture2D(S,uv_);vec3 c=s.rgb;float z=texture2D(D,uv_).r;
    if(z>0.&&water>.5){vec3 p=P(uv_),l=P(uv_-vec2(tx.x,0.)),r=P(uv_+vec2(tx.x,0.)),d=P(uv_-vec2(0.,tx.y)),u=P(uv_+vec2(0.,tx.y));
     vec3 a=r-p,a2=p-l,b=u-p,b2=p-d;if(r.z>-1e-4||(l.z<-1e-4&&abs(a2.z)<abs(a.z)))a=a2;if(u.z>-1e-4||(d.z<-1e-4&&abs(b2.z)<abs(b.z)))b=b2;
     vec3 n=normalize(cross(a,b));if(!(n.z>0.))n=vec3(0.,0.,1.);n=normalize(n+vec3(0.,0.,.12));
     vec4 k=texture2D(K,uv_);float th=min(k.a,.03);vec3 vd=normalize(p);
     vec2 off=n.xy*(.010+th*1.6)/z*.6/ip.y*vec2(ip.y/ip.x,1.);vec4 q=texture2D(S,uv_-off);if(q.a<z-.002)q=s;
     vec3 body=q.rgb*exp(-th*vec3(34.,9.,7.));vec3 R=reflect(vd,n);float F=.02+.98*pow(1.-max(dot(-vd,n),0.),5.);F=min(F,.55);
     vec3 refl=envc(normalize(V*R));vec3 w=mix(body,refl,F)+refl*.03;
     vec3 L=normalize(vec3(.35,-.25,1.));float sp=pow(max(dot(normalize(V*R),L),0.),260.);w+=vec3(3.2)*sp;
     if(mode>0){vec3 col=k.rgb/max(k.a,1e-5);float df=.45+.55*max(dot(normalize(V*n),L),0.);w=col*df*1.15+refl*F*.5+vec3(.8)*sp;}
     float e=smoothstep(0.,.0016,k.a);c=mix(c,w,mode>0?max(e,.6):e);}
    c=aces(c*.92);c=pow(c,vec3(1./2.2));gl_FragColor=vec4(c,1.);}`});
  this.bind();new ResizeObserver(()=>this.size()).observe(canvas);this.size();this.last=performance.now();const loop=n=>{requestAnimationFrame(loop);if(this.vis!==false)this.tick(n);};requestAnimationFrame(loop);
  new IntersectionObserver(e=>this.vis=e[0].isIntersecting).observe(canvas);}
 size(){const c=this.cv,w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;let d=Math.min(devicePixelRatio||1,1.6);const max=2.6e6;d=Math.min(d,Math.sqrt(max/(w*h)));this.r.setPixelRatio(d);this.r.setSize(w,h,false);this.W=w;this.H=h;const n=this.single>=0?1:2;this.vw=Math.floor(w*d/n);this.vh=Math.floor(h*d);
  const T=THREE,f=(o={})=>new T.WebGLRenderTarget(this.vw,this.vh,{type:T.HalfFloatType,format:T.RGBAFormat,minFilter:T.NearestFilter,magFilter:T.NearestFilter,...o});
  this.rt&&Object.values(this.rt).forEach(x=>x.dispose());this.rt={S:f({samples:4,minFilter:T.LinearFilter,magFilter:T.LinearFilter}),A:f({type:T.FloatType}),B:f({type:T.FloatType}),K:f({minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false})};
  this.cam.aspect=this.vw/this.vh;this.cam.updateProjectionMatrix();this.dirty=true;}
 mat(o,kind){const T=THREE;o={...o};for(const k of['color','sheenColor'])if(o[k]!==undefined)o[k]=new T.Color(o[k]).convertSRGBToLinear();const m=new T.MeshPhysicalMaterial({envMap:this.env,...o});m.onBeforeCompile=s=>{s.uniforms.cut=this.cut;s.vertexShader='attribute float ao;varying float vAo;varying vec3 vP;varying float vNx;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvAo=ao;vP=position;vNx=normal.x;');
   s.fragmentShader='varying float vAo;varying vec3 vP;varying float vNx;uniform float cut;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+(kind=='body'?'if(vP.x>0.)discard;':kind=='cap'?'diffuseColor.rgb*=.86+.14*step(.5,fract((vP.y+vP.z)*140.));':''))
    .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+'')
    .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.indirectDiffuse*=vAo;reflectedLight.indirectSpecular*=mix(1.,vAo,.75);reflectedLight.directDiffuse*=mix(1.,vAo,.35);')
    .replace(/}\s*$/,'gl_FragColor.a=vViewPosition.z;}');};m.customProgramCacheKey=()=>kind;m.blending=T.NoBlending;return m;}
 set(i,geo,fl,P){const T=THREE,v=this.views[i],sc=new T.Scene();v.scene=sc;v.P=P;
  const hd=new DataView(geo).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(geo,4,hd)));let o=4+hd;v.H=H;
  const kinds={cap:{color:0xc4785a,roughness:.95,envMapIntensity:.5},body:{color:0xeceae4,roughness:.16,clearcoat:.7,clearcoatRoughness:.05,envMapIntensity:.62},spout:{color:0xd9dcdc,metalness:1,roughness:.14,envMapIntensity:1.25},skin:{color:0xb98468,roughness:.46,envMapIntensity:.62,sheen:.3},sleeve:{color:0xe09a1e,roughness:.95,envMapIntensity:.55,sheen:1,sheenRoughness:.6,sheenColor:0x8a6a30}};
  for(const p of H.parts){const n=p.v*3+(p.v*3%2),a=new Int16Array(geo,o,n);o+=n*2;const nb=new Int8Array(geo,o,p.v*4);o+=p.v*4;const ix=new Uint32Array(geo,o,p.i);o+=p.i*4;const g=new T.BufferGeometry(),f=new Float32Array(p.v*3);for(let k=0;k<f.length;k++)f[k]=a[k]/H.scale;
   const ib=new T.InterleavedBuffer(nb,4);g.setAttribute('position',new T.BufferAttribute(f,3));g.setAttribute('normal',new T.InterleavedBufferAttribute(ib,3,0,true));g.setAttribute('ao',new T.InterleavedBufferAttribute(ib,1,3,true));g.setIndex(new T.BufferAttribute(ix,1));
   const m=new T.Mesh(g,this.mat(kinds[p.name],p.name));m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;sc.add(m);if(p.name=='cap'){v.cap=m;m.castShadow=false;}if(p.name=='body'){const q=m.clone();q.scale.x=-1;sc.add(q);v.mirror=q;}}
  const dy=P.m+P.b+P.yd*P.b,dm=(o)=>{const m=this.mat(o,'drain');return m;},add=(g,m,z)=>{g.setAttribute('ao',new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(.8),1));const q=new T.Mesh(g,m);q.rotation.x=Math.PI/2;q.position.set(0,dy,z);sc.add(q);return q;};
  add(new T.CylinderGeometry(.0225,.024,.003,48),dm({color:0xd9dcdc,metalness:1,roughness:.18}),-P.D+.0015);add(new T.CylinderGeometry(.0165,.0165,.0034,48),dm({color:0x0b1112,roughness:.6}),-P.D+.0016);add(new T.SphereGeometry(.0145,32,12,0,7,0,.55),dm({color:0xd9dcdc,metalness:1,roughness:.16}),-P.D-.0085);
  const L=new T.DirectionalLight(0xfff6e8,1.5);L.position.set(.35,-.12,1.3);L.target.position.set(0,.19,-.05);L.castShadow=true;L.shadow.mapSize.set(2048,2048);Object.assign(L.shadow.camera,{left:-.42,right:.42,top:.42,bottom:-.42,near:.3,far:2.2});L.shadow.bias=-.0006;L.shadow.normalBias=.004;L.shadow.radius=5;sc.add(L,L.target);
  if(fl){const h=new DataView(fl).getUint32(0,true),F=JSON.parse(new TextDecoder().decode(new Uint8Array(fl,4,h))),N=F.slots,K=F.frames;let q=4+h;v.F={N,K,p:new Int16Array(fl,q,N*K*3),s:new Uint8Array(fl,q+=N*K*6,N*K),c:new Uint8Array(fl,q+=N*K,N*K),f:new Uint8Array(fl,q+=N*K,N*K)};
   const g=new T.BufferGeometry();v.pA=new T.BufferAttribute(new Int16Array(N*3),3);v.pB=new T.BufferAttribute(new Int16Array(N*3),3);v.at=new T.BufferAttribute(new Uint8Array(N*4),4);for(const a of[v.pA,v.pB,v.at])a.setUsage(T.DynamicDrawUsage);g.setAttribute('position',v.pA);g.setAttribute('pB',v.pB);g.setAttribute('at',v.at);g.boundingSphere=new T.Sphere(new T.Vector3(),1e6);
   const al=P.alpha*Math.PI/180,sp=P.U/P.fps*4e4;const U={ju:{value:new T.Vector3(0,Math.sin(al)*sp,-Math.cos(al)*sp)},ou:{value:new T.Vector3(0,P.reach*4e4,P.Ho*4e4)},cut:this.cut,mixv:{value:0},rad:{value:P.dx*.95},hp:{value:1},S:{value:null},res:{value:new T.Vector2()},mode:{value:0}};v.U=U;
   const vs=`attribute vec3 pB;attribute vec4 at;uniform float mixv,rad,hp,cut;uniform int mode;uniform vec3 ju,ou;varying vec3 e;varying float R;varying vec3 col;${RAMP}
    void main(){bool dA=position.x<-32767.5,dB=pB.x<-32767.5;vec3 q=dB?position:mix(position,pB,mixv);if(dA&&!dB){q=pB-ju*(1.-mixv);dA=dot(q-ou,ju)<0.||dot(q-ou,ju)>dot(ju,ju)*1.6;}R=rad*(dB?1.-mixv:1.);if(cut>.5&&q.x>80.)dA=true;float sz=floor(at.z/8.)/31.;R*=mix(.60,1.08,sz);vec4 m=modelViewMatrix*vec4(q/40000.,1.);e=m.xyz;gl_Position=projectionMatrix*m;gl_PointSize=dA?0.:R*hp/-m.z;if(dA)gl_Position=vec4(9.,9.,9.,1.);
     int f=int(mod(at.z+.5,8.));col=mode==1?ramp(at.x/230.):mode==2?((f==2||f==3)?vec3(.92,.10,.03):(f==4||f==5)?vec3(.98,.62,.10):vec3(.10,.42,.62)):mode==3?ramp(at.y/200.):vec3(.5);}`;
   const mk=(fs,o)=>new T.ShaderMaterial({uniforms:U,vertexShader:vs,fragmentShader:'varying vec3 e;varying float R;varying vec3 col;uniform sampler2D S;uniform vec2 res;'+fs,...o});
   v.mD=mk('uniform mat4 projectionMatrix;void main(){vec2 c=gl_PointCoord*2.-1.;float r=dot(c,c);if(r>1.)discard;float z=-e.z-R*sqrt(1.-r);if(texture2D(S,gl_FragCoord.xy/res).a<z)discard;vec4 k=projectionMatrix*vec4(e.xy,-z,1.);gl_FragDepthEXT=k.z/k.w*.5+.5;gl_FragColor=vec4(z,0.,0.,1.);}',{extensions:{fragDepth:true}});
   v.mK=mk('void main(){vec2 c=gl_PointCoord*2.-1.;float r=dot(c,c);if(r>1.)discard;float z=-e.z;if(texture2D(S,gl_FragCoord.xy/res).a<z-R)discard;float t=R*1.1*sqrt(1.-r);gl_FragColor=vec4(col*t,t);}',{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.OneFactor,depthTest:false,depthWrite:false,transparent:true});
   v.pts=new T.Points(g,v.mD);v.pts.frustumCulled=false;v.ps=new T.Scene();v.ps.add(v.pts);v.fr=-1;}
  this.dirty=true;}
 frame(v){const F=v.F,u=((this.t*v.P.fps)%(F.K-1)+F.K-1)%(F.K-1),k=Math.floor(u);v.U.mixv.value=u-k;if(k!==v.fr){v.fr=k;const n=F.N*3;v.pA.array.set(F.p.subarray(k*n,k*n+n));v.pB.array.set(F.p.subarray(k*n+n,k*n+2*n));const a=v.at.array;for(let i=0,o=k*F.N;i<F.N;i++,o++){const q=F.p[(k*F.N+i)*3]==-32768?o+F.N:o;a[i*4]=F.s[q];a[i*4+1]=F.c[q];a[i*4+2]=F.f[q];}v.pA.needsUpdate=v.pB.needsUpdate=v.at.needsUpdate=true;}}
 pass(m,rt){this.quad.material=m;this.r.setRenderTarget(rt);this.r.render(this.qs,this.qc);}
 tick(now){const dt=Math.min((now-this.last)/1e3,.1);this.last=now;if(!this.rt)return;if(this.play){this.t+=dt*this.rate;this.dirty=true;}
  const o=this.orb,g=this.goal;let mv=0;for(const k of['az','el','d']){const q=(g[k]-o[k])*Math.min(1,dt*9);o[k]+=q;mv+=Math.abs(q);}for(let i=0;i<3;i++){const q=(g.t[i]-o.t[i])*Math.min(1,dt*9);o.t[i]+=q;mv+=Math.abs(q);}if(mv>1e-5)this.dirty=true;if(!this.dirty)return;this.dirty=false;
  const fit=Math.max(1,1.02/this.cam.aspect);this.cam.position.set(o.t[0]+o.d*fit*Math.cos(o.el)*Math.sin(o.az),o.t[1]-o.d*fit*Math.cos(o.el)*Math.cos(o.az),o.t[2]+o.d*fit*Math.sin(o.el));this.cam.lookAt(...o.t);this.cam.updateMatrixWorld();
  const r=this.r,R=this.rt,n=this.single>=0?[this.single]:[0,1];r.setRenderTarget(null);r.setScissorTest(false);
  n.forEach((i,k)=>{const v=this.views[i];if(!v.scene)return;if(v.mirror){v.mirror.visible=this.cut.value<.5;v.cap.visible=!v.mirror.visible;}r.setClearColor(0x0e3136,1);r.setRenderTarget(R.S);r.getContext().clearColor(0,0,0,0);r.setClearColor(new THREE.Color(.030/50,.115/50,.125/50),50);r.clear();r.render(v.scene,this.cam);
   const c=this.comp.uniforms;if(v.F){this.frame(v);const U=v.U,H=this.vh*this.cam.projectionMatrix.elements[5];U.hp.value=H;U.S.value=R.S.texture;U.res.value.set(this.vw,this.vh);U.mode.value=this.mode;
    r.setClearColor(0,0);v.pts.material=v.mD;r.setRenderTarget(R.A);r.clear();r.render(v.ps,this.cam);v.pts.material=v.mK;r.setRenderTarget(R.K);r.clear();r.render(v.ps,this.cam);
    const b=this.blur.uniforms;b.px.value=U.rad.value*H*1.25;for(let q=0;q<3;q++){b.D.value=R.A.texture;b.dir.value.set(1/this.vw,0);this.pass(this.blur,R.B);b.D.value=R.B.texture;b.dir.value.set(0,1/this.vh);this.pass(this.blur,R.A);}}
   c.water.value=v.F&&this.water?1:0;c.S.value=R.S.texture;c.D.value=R.A.texture;c.K.value=R.K.texture;c.tx.value.set(1/this.vw,1/this.vh);c.ip.value.set(this.cam.projectionMatrixInverse.elements[0],this.cam.projectionMatrixInverse.elements[5]);c.V.value.setFromMatrix4(this.cam.matrixWorld);c.mode.value=this.mode;
   const w=this.W/n.length;r.setRenderTarget(null);r.setViewport(k*w,0,w,this.H);this.quad.material=this.comp;r.render(this.qs,this.qc);r.setViewport(0,0,this.W,this.H);});}
 bind(){const c=this.cv,p=new Map();let pd=0;c.style.touchAction='pan-y';c.addEventListener('pointerdown',e=>{c.setPointerCapture(e.pointerId);p.set(e.pointerId,[e.clientX,e.clientY]);pd=0;});
  c.addEventListener('pointermove',e=>{const q=p.get(e.pointerId);if(!q)return;const dx=e.clientX-q[0],dy=e.clientY-q[1];p.set(e.pointerId,[e.clientX,e.clientY]);if(p.size==1){this.goal.az-=dx*.008;this.goal.el=Math.min(1.5,Math.max(-.5,this.goal.el+dy*.006));}else{const[a,b]=[...p.values()],D=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pd)this.zoom(pd/D);pd=D;}});
  for(const k of['pointerup','pointercancel'])c.addEventListener(k,e=>{p.delete(e.pointerId);pd=0;});c.addEventListener('wheel',e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();this.zoom(Math.exp(e.deltaY*.004));},{passive:false});}
 zoom(f){this.goal.d=Math.min(2.4,Math.max(.32,this.goal.d*f));}
 view(az,el,d,t){Object.assign(this.goal,{az,el,d,t});}
}
