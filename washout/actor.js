// The clay characters: painting, poses, walking and the wash-off effect
import*as THREE from"three";import{GLTFLoader}from"three/addons/loaders/GLTFLoader.js";import{MeshoptDecoder}from"three/addons/libs/meshopt_decoder.module.js";import{clone}from"three/addons/utils/SkeletonUtils.js";
export const gltf=new GLTFLoader();gltf.setMeshoptDecoder(MeshoptDecoder);
export const WHITE=[243,240,232],N=256;const D=Math.PI/180,V=(x,y,z)=>new THREE.Vector3(x,y,z);
let SRC,PM,NZ,PART,LIST,IDX,REST,WEAR;
// 3D position of every texel, so a brush stroke never shows texture seams
function bake(g){const p=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,ix=g.index;PM=new Float32Array(N*N*3);NZ=new Float32Array(N*N);const ok=new Uint8Array(N*N);IDX=ix.array;REST=p;
 for(let t=0;t<ix.count;t+=3){const a=ix.getX(t),b=ix.getX(t+1),c=ix.getX(t+2),ax=uv.getX(a)*N,ay=uv.getY(a)*N,bx=uv.getX(b)*N,by=uv.getY(b)*N,cx=uv.getX(c)*N,cy=uv.getY(c)*N,d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(!d)continue;
  for(let y=Math.max(0,Math.floor(Math.min(ay,by,cy))-1);y<=Math.min(N-1,Math.ceil(Math.max(ay,by,cy)));y++)for(let x=Math.max(0,Math.floor(Math.min(ax,bx,cx))-1);x<=Math.min(N-1,Math.ceil(Math.max(ax,bx,cx)));x++){const u=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/d,v=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/d,w=1-u-v,e=-.02;if(u<e||v<e||w<e)continue;const k=y*N+x;ok[k]=1;PM[k*3]=p.getX(a)*u+p.getX(b)*v+p.getX(c)*w;PM[k*3+1]=p.getY(a)*u+p.getY(b)*v+p.getY(c)*w;PM[k*3+2]=p.getZ(a)*u+p.getZ(b)*v+p.getZ(c)*w;NZ[k]=n.getZ(a)*u+n.getZ(b)*v+n.getZ(c)*w}}
 for(let r=0;r<3;r++){const add=[];for(let y=0;y<N;y++)for(let x=0;x<N;x++){const k=y*N+x;if(ok[k])continue;for(const[i,j]of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+i,Y=y+j,q=Y*N+X;if(X>=0&&Y>=0&&X<N&&Y<N&&ok[q]===1){add.push([k,q]);break}}}for(const[k,q]of add){ok[k]=1;PM[k*3]=PM[q*3];PM[k*3+1]=PM[q*3+1];PM[k*3+2]=PM[q*3+2];NZ[k]=NZ[q]}}
 LIST=[];PART=new Uint8Array(N*N);for(let k=0;k<N*N;k++)if(ok[k]){LIST.push(k);const x=Math.abs(PM[k*3]),y=PM[k*3+1];PART[k]=y>.65?0:x>.135&&y>.3?2:y<.34?3:1}}
export async function loadActors(){const g=await gltf.loadAsync("dab.glb");SRC=g.scene;SRC.traverse(o=>{if(o.isSkinnedMesh)bake(o.geometry)});try{WEAR=(await gltf.loadAsync("../studio/models/wear.glb")).scene}catch{}
 const a=new Dab({name:"x"});for(const k in POSES){const P=POSES[k];a.setPose(k,true);a.body.position.y=0;a.root.updateMatrixWorld(true);const s=a.posed();let lo=9,hi=-9;for(let i=1;i<s.length;i+=3){lo=Math.min(lo,s[i]);hi=Math.max(hi,s[i])}P.dy=-lo;P.h=hi-lo}a.dispose()}
// Rotations in degrees round x (nod), y (turn), z (lean), relative to the modelled pose
const down={armL:[0,0,-33],armR:[0,0,33]};
export const POSES={stand:{n:"Stand",b:{...down}},reach:{n:"Reach",b:{armL:[0,0,122],armR:[0,0,-122],foreL:[0,0,8],foreR:[0,0,-8]}},star:{n:"Star",b:{armL:[0,0,56],armR:[0,0,-56],legL:[0,0,30],legR:[0,0,-30]}},
 sit:{n:"Sit",b:{armL:[-12,0,-20],armR:[-12,0,20],legL:[-86,0,8],legR:[-86,0,-8],spine:[-4,0,0]}},curl:{n:"Curl",b:{hips:[22,0,0],spine:[44,0,0],head:[34,0,0],armL:[-62,0,-34],armR:[-62,0,34],foreL:[-40,-30,0],foreR:[-40,30,0],legL:[-128,0,4],legR:[-128,0,-4],shinL:[120,0,0],shinR:[120,0,0]}},
 lie:{n:"Lie",r:[0,0,90],b:{armL:[0,0,-30],armR:[0,0,36],legL:[-10,0,0],legR:[8,0,0]}},flat:{n:"Flat",r:[-90,0,0],b:{armL:[0,0,-20],armR:[0,0,20],legL:[0,0,6],legR:[0,0,-6]}}};
const NOISE=`float h1(float n){return fract(sin(n*127.1)*43758.5453);}float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f);}`;
const Q=new THREE.Quaternion(),Q2=new THREE.Quaternion(),E=new THREE.Euler(),T=V(0,0,0),T2=V(0,0,0);
export class Dab{
 constructor({name,seeker=false,hat=null,tint=null}){this.name=name;this.seeker=seeker;this.root=new THREE.Group();this.body=new THREE.Group();this.root.add(this.body);this.model=clone(SRC);this.body.add(this.model);
  this.data=new Uint8Array(N*N*4);this.tex=new THREE.DataTexture(this.data,N,N,THREE.RGBAFormat);this.tex.colorSpace=THREE.SRGBColorSpace;this.tex.magFilter=this.tex.minFilter=THREE.LinearFilter;this.fill(tint||(seeker?[43,36,58]:WHITE));
  const u=this.u={uWash:{value:0},uTop:{value:1.1},uBot:{value:0},uRim:{value:new THREE.Color(seeker?"#ff6b4a":"#000")},uClay:{value:new THREE.Color().setRGB(WHITE[0]/255,WHITE[1]/255,WHITE[2]/255,THREE.SRGBColorSpace)}};
  this.mat=new THREE.MeshLambertMaterial({map:this.tex});this.mat.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
   s.vertexShader=s.vertexShader.replace("#include <common>",`#include <common>\nuniform float uWash,uTop,uBot;varying float vWy;varying vec3 vRp;${NOISE}\nfloat edge(vec3 p){float a=atan(p.x,p.z+.0001)*3.+p.x*14.;return 1.12-uWash*1.55+n1(a*2.3+9.)*.30*min(1.,uWash*4.)+n1(a*6.1)*.10*min(1.,uWash*4.);}`)
    .replace("#include <skinning_vertex>",`#include <skinning_vertex>\nvRp=position;vWy=((modelMatrix*vec4(transformed,1.)).y-uBot)/max(.05,uTop-uBot);if(uWash>0.){float d=edge(position)-vWy;transformed+=normalize(objectNormal)*.016*smoothstep(-.02,.03,d)*smoothstep(.16,.04,d);}`);
   s.fragmentShader=s.fragmentShader.replace("#include <common>",`#include <common>\nuniform float uWash,uTop,uBot;uniform vec3 uRim,uClay;varying float vWy;varying vec3 vRp;${NOISE}\nfloat edge(vec3 p){float a=atan(p.x,p.z+.0001)*3.+p.x*14.;return 1.12-uWash*1.55+n1(a*2.3+9.)*.30*min(1.,uWash*4.)+n1(a*6.1)*.10*min(1.,uWash*4.);}`)
    .replace("#include <map_fragment>",`#include <map_fragment>\nfloat wet=0.;if(uWash>0.){float d=edge(vRp)-vWy;float film=smoothstep(-.10,0.,d)*.42;diffuseColor.rgb=mix(mix(uClay,diffuseColor.rgb,film),diffuseColor.rgb*.93,step(0.,d));wet=smoothstep(.0,.03,d)*smoothstep(.13,.05,d);}`)
    .replace("#include <opaque_fragment>",`outgoingLight+=uRim*pow(1.-abs(dot(normalize(normal),normalize(vViewPosition))),2.6)*1.5;float gl=pow(max(0.,dot(normalize(normal),normalize(normalize(vViewPosition)+vec3(.2,.8,.4)))),40.);outgoingLight+=vec3(wet*gl*.9);\n#include <opaque_fragment>`)};
  this.bones={};this.model.traverse(o=>{if(o.isBone)this.bones[o.name]=o;if(o.isSkinnedMesh){this.mesh=o;o.material=this.mat;o.frustumCulled=false}});
  this.root.updateMatrixWorld(true);this.rb={};for(const k in this.bones){const b=this.bones[k],pq=b.parent.getWorldQuaternion(new THREE.Quaternion());this.rb[k]={pq,pi:pq.clone().invert(),l:b.quaternion.clone(),c:[0,0,0]}}
  const em=new THREE.MeshLambertMaterial({color:seeker?"#ffd45e":"#2a2433",emissive:seeker?"#a86a12":"#000"});this.eyes=new THREE.Group();for(const s of[1,-1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.021,14,10),em);e.scale.set(.85,1.35,.5);e.position.set(s*.058,.812,.157);e.rotation.y=s*.34;this.eyes.add(e)}this.put(this.eyes,"head");
  if(seeker)this.kit();if(hat)this.wear(hat);
  this.pose="stand";this.vy=0;this.speed=0;this.ph=Math.random()*6;this.t=Math.random()*9;this.yaw=0;this.r=.17;this.tilt=[0,0,0];this.dy=0;this.closed=false;this.wash=0}
 put(o,bone){this.root.add(o);this.root.updateMatrixWorld(true);this.bones[bone].attach(o)}
 kit(){const m=(c,o={})=>new THREE.MeshLambertMaterial({color:c,...o}),g=new THREE.Group(),a=(geo,c,x,y,z,rx=0,rz=0)=>{const q=new THREE.Mesh(geo,m(c));q.position.set(x,y,z);q.rotation.set(rx,0,rz);g.add(q);return q};
  // toy water blaster, built pointing along +z
  a(new THREE.CapsuleGeometry(.032,.13,4,14),"#ff8a3c",0,0,.05,Math.PI/2);a(new THREE.CylinderGeometry(.014,.019,.09,14),"#f8f3e6",0,.004,.165,Math.PI/2);a(new THREE.TorusGeometry(.02,.007,8,16),"#37b6c9",0,.004,.205);a(new THREE.SphereGeometry(.042,18,14),"#58cfe6",0,.058,.02);a(new THREE.CylinderGeometry(.012,.012,.022,10),"#f8f3e6",0,.1,.02);a(new THREE.BoxGeometry(.026,.075,.03),"#e2662a",0,-.05,-.02,-.25);
  g.position.set(-.262,.402,.05);g.rotation.x=0;this.gun=g;this.put(g,"foreR");
  const k=new THREE.Group(),t=new THREE.Mesh(new THREE.CapsuleGeometry(.07,.12,4,16),m("#58cfe6",{transparent:true,opacity:.86}));t.position.set(0,.5,-.15);const c=new THREE.Mesh(new THREE.CylinderGeometry(.03,.03,.03,14),m("#ff8a3c"));c.position.set(0,.64,-.15);const s=new THREE.Mesh(new THREE.TorusGeometry(.118,.013,8,28),m("#ff8a3c"));s.position.set(0,.5,0);s.scale.set(1,1.35,1);k.add(t,c,s);this.put(k,"spine");
  const h=new THREE.Group();for(const x of[1,-1]){const r=new THREE.Mesh(new THREE.TorusGeometry(.042,.012,8,22),m("#ff8a3c"));r.position.set(x*.058,.812,.158);r.rotation.y=x*.34;h.add(r)}const b=new THREE.Mesh(new THREE.TorusGeometry(.168,.013,8,36),m("#ff8a3c"));b.position.set(0,.812,0);b.rotation.x=Math.PI/2;h.add(b);this.put(h,"head")}
 wear(n){this.hat?.removeFromParent();this.hat=null;const s=n&&WEAR?.getObjectByName(n);if(!s)return;const o=clone(s),h=new THREE.Group();o.traverse(q=>{if(q.isMesh){const c=q.material.color.clone();q.material=new THREE.MeshLambertMaterial({color:q.material.name==="Main"?HATC[n]||"#d8574a":c,map:q.material.map||null,side:2})}});h.add(o);h.scale.setScalar(.158);h.position.set(0,.885,-.005);
  const keep=[];for(const k in this.bones){keep.push([this.bones[k],this.bones[k].quaternion.clone()]);this.bones[k].quaternion.copy(this.rb[k].l)}const bp=this.body.position.y,br=this.body.rotation.clone(),rp=this.root.position.clone(),rr=this.root.rotation.clone();this.body.position.y=0;this.body.rotation.set(0,0,0);this.root.position.set(0,0,0);this.root.rotation.set(0,0,0);this.put(h,"head");for(const[b,q]of keep)b.quaternion.copy(q);this.body.position.y=bp;this.body.rotation.copy(br);this.root.position.copy(rp);this.root.rotation.copy(rr);this.hat=h}
 // ---- paint ----
 fill(c){const d=this.data;for(let i=0;i<d.length;i+=4){d[i]=c[0];d[i+1]=c[1];d[i+2]=c[2];d[i+3]=255}this.touch()}
 touch(){this.tex.needsUpdate=true;this.avg=null}
 dab(p,r,c){const d=this.data,r2=r*r,s=r*.86,s2=s*s;for(const k of LIST){const a=PM[k*3]-p.x,b=PM[k*3+1]-p.y,e=PM[k*3+2]-p.z,q=a*a+b*b+e*e;if(q<r2){const w=q<s2?1:(r-Math.sqrt(q))/(r-s),i=k*4;for(let j=0;j<3;j++)d[i+j]+=(c[j]-d[i+j])*w}}this.touch()}
 stroke(a,b,r,c){const n=Math.min(24,Math.max(1,Math.ceil(a.distanceTo(b)/(r*.4))));for(let i=1;i<=n;i++)this.dab(T.lerpVectors(a,b,i/n),r,c)}
 // bands: colours from feet to head, painted from the top down as p goes 0 to 1
 bands(cols,p,miss=0){const d=this.data;for(const k of LIST){const y=PM[k*3+1]/1.06,x=PM[k*3],n=Math.sin(x*37+y*21)*Math.sin(y*43-x*9+PM[k*3+2]*31);if(1-y>p*1.15+n*.04||n>1-miss)continue;const c=cols[Math.min(cols.length-1,Math.floor(y*cols.length))],i=k*4;d[i]=c[0];d[i+1]=c[1];d[i+2]=c[2]}this.touch()}
 // average colour of head, body, arms and legs, front and back
 averages(){if(this.avg)return this.avg;const s=Array.from({length:8},()=>[0,0,0,0]),d=this.data;for(let i=0;i<LIST.length;i+=5){const k=LIST[i],q=s[PART[k]*2+(NZ[k]<0?1:0)];q[0]+=d[k*4];q[1]+=d[k*4+1];q[2]+=d[k*4+2];q[3]++}return this.avg=s.map(q=>q[3]?[q[0]/q[3],q[1]/q[3],q[2]/q[3]]:WHITE)}
 colorAt(p){let b=1e9,o=0;for(let i=0;i<LIST.length;i+=7){const k=LIST[i],q=(PM[k*3]-p.x)**2+(PM[k*3+1]-p.y)**2+(PM[k*3+2]-p.z)**2;if(q<b){b=q;o=k}}return[this.data[o*4],this.data[o*4+1],this.data[o*4+2]]}
 // current posed vertices in world space, for touch painting
 posed(){const n=REST.count,a=new Float32Array(n*3);this.root.updateMatrixWorld(true);this.mesh.skeleton.update();for(let i=0;i<n;i++){this.mesh.getVertexPosition(i,T).applyMatrix4(this.mesh.matrixWorld);a[i*3]=T.x;a[i*3+1]=T.y;a[i*3+2]=T.z}return a}
 // ray against the posed body: gives distance and the matching spot on the unposed body
 hit(ray,ps){const o=ray.origin,d=ray.direction;let best=1e9,out=null;for(let t=0;t<IDX.length;t+=3){const a=IDX[t]*3,b=IDX[t+1]*3,c=IDX[t+2]*3,e1x=ps[b]-ps[a],e1y=ps[b+1]-ps[a+1],e1z=ps[b+2]-ps[a+2],e2x=ps[c]-ps[a],e2y=ps[c+1]-ps[a+1],e2z=ps[c+2]-ps[a+2],px=d.y*e2z-d.z*e2y,py=d.z*e2x-d.x*e2z,pz=d.x*e2y-d.y*e2x,det=e1x*px+e1y*py+e1z*pz;if(det<1e-9)continue;const tx=o.x-ps[a],ty=o.y-ps[a+1],tz=o.z-ps[a+2],u=(tx*px+ty*py+tz*pz)/det;if(u<0||u>1)continue;const qx=ty*e1z-tz*e1y,qy=tz*e1x-tx*e1z,qz=tx*e1y-ty*e1x,v=(d.x*qx+d.y*qy+d.z*qz)/det;if(v<0||u+v>1)continue;const k=(e2x*qx+e2y*qy+e2z*qz)/det;if(k>0&&k<best){best=k;const w=1-u-v,A=IDX[t],B=IDX[t+1],C=IDX[t+2];out=V(REST.getX(A)*w+REST.getX(B)*u+REST.getX(C)*v,REST.getY(A)*w+REST.getY(B)*u+REST.getY(C)*v,REST.getZ(A)*w+REST.getZ(B)*u+REST.getZ(C)*v)}}return out&&{d:best,p:out}}
 // ---- movement ----
 setPose(k,now){this.pose=k;if(now)this.animate(9)}
 spots(){this.root.updateMatrixWorld(true);return[["head",.2,.12],["spine",.15,.08],["hips",.15,0],["foreL",.09,.08],["foreR",.09,.08],["shinL",.1,.06],["shinR",.1,.06]].map(([b,r,o])=>({p:V(0,o,0).applyMatrix4(this.bones[b].matrixWorld),r}))}
 animate(dt){const P=POSES[this.pose],m=P.b,s=this.speed,mv=this.pose==="stand"&&s>.15,out={};this.t+=dt;const run=Math.min(1,s/2.6);if(mv||s>.15)this.ph+=dt*(5.5+s*3.1);const w=Math.sin(this.ph),w2=Math.cos(this.ph);
  for(const k in this.rb){const r=m[k]||[0,0,0];out[k]=[...r]}
  if(this.pose==="stand"){if(this.air){out.armL=[-20,0,40];out.armR=[-20,0,-40];out.legL=[-42,0,4];out.legR=[14,0,-4];out.shinL=[58,0,0];out.shinR=[34,0,0]}
   else if(mv){const a=26+run*22;out.legL[0]=-w*a;out.legR[0]=w*a;out.shinL[0]=Math.max(0,w2)*(30+run*42);out.shinR[0]=Math.max(0,-w2)*(30+run*42);out.armL=[w*a*.95,0,-30];out.armR=[-w*a*.95,0,30];out.foreL=[-24-run*36,0,0];out.foreR=[-24-run*36,0,0];out.spine=[5+run*9,w*7,0];out.head=[-4-run*6,-w*5,0];out.hips=[0,0,w*2.5]}
   else if(!this.still){const b=Math.sin(this.t*2);out.spine=[b*1.6,0,0];out.head=[-b*1.4,Math.sin(this.t*.6)*9,0];out.armL[2]+=b*1.8;out.armR[2]-=b*1.8}
   if(this.aim){out.armR=[-84+(this.aimP||0),-6,42];out.foreR=[-6,10,0];out.armL=[-70+(this.aimP||0),-40,-38];out.foreL=[-14,-34,0]}
   if(this.waveT>0){this.waveT-=dt;out.armL=[0,0,112+Math.sin(this.t*13)*16]}
   if(this.dance){const q=Math.sin(this.t*7);out.armL=[0,0,96+q*30];out.armR=[0,0,-96+q*30];out.hips=[0,q*16,q*7];out.legL[0]=Math.max(0,q)*-42;out.legR[0]=Math.max(0,-q)*-42;out.shinL[0]=Math.max(0,q)*52;out.shinR[0]=Math.max(0,-q)*52}
   if(this.shock){const q=Math.sin(this.t*26)*3;out.armL=[-30,0,62+q];out.armR=[-30,0,-62+q];out.head=[-10,q,0];out.legL=[0,0,10];out.legR=[0,0,-10];out.foreL=[0,0,40];out.foreR=[0,0,-40]}}
  const k=1-Math.exp(-dt*13);for(const n in this.rb){const R=this.rb[n],c=R.c,o=out[n];for(let i=0;i<3;i++)c[i]+=(o[i]-c[i])*k;Q.setFromEuler(E.set(c[0]*D,c[1]*D,c[2]*D));Q2.copy(R.pi).multiply(Q).multiply(R.pq).multiply(R.l);this.bones[n].quaternion.copy(Q2)}
  const r=P.r||[0,0,0];for(let i=0;i<3;i++)this.tilt[i]+=(r[i]-this.tilt[i])*k;this.body.rotation.set(this.tilt[0]*D,this.tilt[1]*D,this.tilt[2]*D);this.dy+=((P.dy||0)-this.dy)*k;this.body.position.y=this.dy+(mv?Math.abs(w2)*.03*(1+run):0)+(this.dance?Math.abs(Math.sin(this.t*7))*.05:0);
  this.eyes.visible=!this.closed;const bl=(this.t%3.7)<.12?.1:1;this.eyes.children.forEach(e=>e.scale.y=1.35*bl*(this.shock?1.35:1));
  this.root.rotation.y=this.yaw}
 dispose(){this.root.removeFromParent();this.tex.dispose();this.mat.dispose()}}
export const HATC={cap:"#e2574c",beanie:"#3f8f8a",cowboy:"#a8683a",tophat:"#3a3346",crown:"#e8b93a",wizard:"#5b4bb0",party:"#ef7fa6",viking:"#8d8f98",flowers:"#ef7fa6",hardhat:"#f1b72c"};
export const hats=()=>{const o=[];WEAR?.traverse(q=>{if(q.name in HATC&&!o.includes(q.name))o.push(q.name)});return o};
