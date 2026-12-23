// Loads the units and buildings. Animations are baked into textures so thousands can move at once,
// and every model has lighter versions for when it is far away.
import*as THREE from"three";import{GLTFLoader}from"three/addons/loaders/GLTFLoader.js";
export const MODELS={};const loader=new GLTFLoader(),FPS=20;export const uTime={value:0};
function grab(g,skin){const L=[];g.scene.updateMatrixWorld(true);let skel=null;g.scene.traverse(o=>{if(!o.isMesh)return;const i=+(o.name.match(/^L(\d)/)?.[1]??o.parent?.name.match(/^L(\d)/)?.[1]??0),s=o.geometry,q=new THREE.BufferGeometry(),n=s.attributes.position.count,p=s.attributes.position.clone();if(!skin)p.applyMatrix4(o.matrixWorld);q.setAttribute("position",p);const c=s.attributes.color,C=new Uint8Array(n*4),u=s.attributes.uv;for(let k=0;k<n;k++){C[k*4]=Math.round(Math.sqrt(Math.min(1,c.getX(k)))*255);C[k*4+1]=Math.round(Math.sqrt(Math.min(1,c.getY(k)))*255);C[k*4+2]=Math.round(Math.sqrt(Math.min(1,c.getZ(k)))*255);C[k*4+3]=u&&u.getX(k)>.5?255:0}q.setAttribute("aCol",new THREE.BufferAttribute(C,4,true));if(skin){const j=s.attributes.skinIndex,w=s.attributes.skinWeight,B=new Float32Array(n*3);for(let k=0;k<n;k++){let a=[0,1,2,3].map(z=>[w.getComponent(k,z),j.getComponent(k,z)]).sort((x,y)=>y[0]-x[0]);const t=a[0][0]+a[1][0]||1;B[k*3]=a[0][1];B[k*3+1]=a[1][1];B[k*3+2]=a[1][0]/t}q.setAttribute("aBone",new THREE.BufferAttribute(B,3));skel=o.skeleton}if(s.index)q.setIndex(s.index);L[i]=q});return{L,skel}}
function bake(g,skel){const bones=skel.bones,nb=bones.length,clips={};let rows=0;for(const a of g.animations){const n=Math.max(2,Math.min(40,Math.round(a.duration*FPS)+1));clips[a.name]={at:rows,n,dur:a.duration};rows+=n}const W=nb*3,D=new Float32Array(W*rows*4),mix=new THREE.AnimationMixer(g.scene),M=new THREE.Matrix4();for(const a of g.animations){const c=clips[a.name];mix.stopAllAction();const t=mix.clipAction(a);t.setLoop(THREE.LoopOnce);t.clampWhenFinished=true;t.reset().play();for(let f=0;f<c.n;f++){mix.setTime(Math.min(a.duration-1e-4,f/(c.n-1)*a.duration));g.scene.updateMatrixWorld(true);for(let b=0;b<nb;b++){M.multiplyMatrices(bones[b].matrixWorld,skel.boneInverses[b]);const e=M.elements,o=((c.at+f)*W+b*3)*4;for(let r=0;r<3;r++)for(let k=0;k<4;k++)D[o+r*4+k]=e[k*4+r]}}}
 const t=new THREE.DataTexture(D,W,rows,THREE.RGBAFormat,THREE.FloatType);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return{tex:t,clips,D,W}}
// measures a skinned model in its resting clip, so every unit can be given an exact height
function measure(m){const q=m.L[0],p=q.attributes.position,b=q.attributes.aBone,c=m.clips.Idle||m.clips.Walk,D=m.D,W=m.W;let lo=9e9,hi=-9e9,r=0;for(let i=0;i<p.count;i++){const X=[p.getX(i),p.getY(i),p.getZ(i),1];let v=[0,0,0];for(const[j,w]of[[b.getX(i),1-b.getZ(i)],[b.getY(i),b.getZ(i)]]){const o=(c.at*W+j*3)*4;for(let a=0;a<3;a++)v[a]+=w*(D[o+a*4]*X[0]+D[o+a*4+1]*X[1]+D[o+a*4+2]*X[2]+D[o+a*4+3])}lo=Math.min(lo,v[1]);hi=Math.max(hi,v[1]);r=Math.max(r,Math.hypot(v[0],v[2]))}m.lo=lo;m.h=hi-lo;m.r=r}
export async function loadModels(list,tick){let n=0;await Promise.all(list.map(async([k,skin])=>{if(!MODELS[k]){const g=await loader.loadAsync(`models/${k}.glb`),m=grab(g,skin);if(skin){Object.assign(m,bake(g,m.skel));measure(m);delete m.D}else{m.L[0].computeBoundingBox();const b=m.L[0].boundingBox;m.h=b.max.y;m.lo=0;m.r=Math.max(b.max.x,-b.min.x,b.max.z,-b.min.z)}delete m.skel;MODELS[k]=m}tick?.(++n/list.length)}))}
const HEAD=`attribute vec4 aCol,iPos,iAnim,iTint,iExt;uniform float uTime;varying vec3 vC;varying vec4 vF;
#ifdef BONES
attribute vec3 aBone;uniform sampler2D uBones;
vec3 bp(float b,float f,vec3 p){int x=int(b+.5)*3,y=int(f+.5);vec4 v=vec4(p,1.);return vec3(dot(texelFetch(uBones,ivec2(x,y),0),v),dot(texelFetch(uBones,ivec2(x+1,y),0),v),dot(texelFetch(uBones,ivec2(x+2,y),0),v));}
vec3 sk(float f,vec3 p){vec3 a=bp(aBone.x,f,p);
#if BONES>1
if(aBone.z>.02)a=mix(a,bp(aBone.y,f,p),aBone.z);
#endif
return a;}
#endif
vec3 paint(vec3 q,float w){if(w<.5)return q;vec3 c=vec3(floor(w/65536.),floor(mod(w,65536.)/256.),mod(w,256.))/255.;return mix(q,c*c*(dot(q,vec3(.3,.59,.11))*2.6+.14),.85);}
vec3 iP(vec3 p){
#ifdef BONES
#if BONES>1
p=mix(sk(iAnim.x,p),sk(iAnim.y,p),iAnim.z);
#else
p=sk(iAnim.x,p);
#endif
p*=iAnim.w;
#else
p*=iAnim.w;
#ifdef SWAY
float w=max(0.,p.y)*SWAY;p.x+=sin(uTime*1.4+iPos.x*.7+iPos.z*.4)*w;p.z+=cos(uTime*1.1+iPos.z)*w*.6;
#endif
p.x+=sin(uTime*70.+p.y*3.)*iAnim.x*.12;
#endif
float a=iExt.x,b=iExt.y;if(a!=0.){float c=cos(a),s=sin(a);p=vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c);}if(b!=0.){float c=cos(b),s=sin(b);p=vec3(p.x*c-p.y*s,p.x*s+p.y*c,p.z);}
float c=cos(iPos.w),s=sin(iPos.w);return vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iPos.xyz;}`;
const pool={};function material(k,def){const key=k+JSON.stringify(def);if(pool[key])return pool[key];const m=MODELS[k],U=s=>{s.uniforms.uTime=uTime;if(m.tex)s.uniforms.uBones={value:m.tex}},mat=new THREE.MeshLambertMaterial({flatShading:true,side:def.TWO?THREE.DoubleSide:THREE.FrontSide});mat.defines={...def};mat.onBeforeCompile=s=>{U(s);s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\n"+HEAD).replace("#include <begin_vertex>","vec3 transformed=iP(position);vec3 q=aCol.rgb*aCol.rgb;vC=aCol.a>.5?iTint.rgb*(q*1.35):paint(q,iExt.w);vF=vec4(iTint.a,iExt.z,0.,0.);");s.fragmentShader=s.fragmentShader.replace("#include <common>","#include <common>\nvarying vec3 vC;varying vec4 vF;").replace("#include <color_fragment>","diffuseColor.rgb=mix(vC,vec3(1.),clamp(vF.x,0.,1.)*.7);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.09,.07,.07),clamp(vF.y,0.,1.));")};mat.customProgramCacheKey=()=>JSON.stringify(def);
 const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});d.defines={...def};d.onBeforeCompile=s=>{U(s);s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\n"+HEAD).replace("#include <begin_vertex>","vec3 transformed=iP(position);vC=vec3(0.);vF=vec4(0.);")};d.customProgramCacheKey=()=>"d"+JSON.stringify(def);return pool[key]=[mat,d]}
// One model at one detail level: add() each visible copy, then flush(). The arrays are reused every frame.
export class Batch{constructor(scene,k,lod,max,{shadow=true,sway=0,two=false}={}){const m=MODELS[k],src=m.L[Math.min(lod,m.L.length-1)];this.max=max;const g=this.g=new THREE.InstancedBufferGeometry();for(const a in src.attributes)g.setAttribute(a,src.attributes[a]);g.setIndex(src.index);const A=n=>{const a=new THREE.InstancedBufferAttribute(new Float32Array(max*4),4);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(n,a);return a};this.at=[A("iPos"),A("iAnim"),A("iTint"),A("iExt")];const def={};if(m.tex)def.BONES=lod===0?2:1;if(sway)def.SWAY=sway.toFixed(3);if(two)def.TWO=1;const[mat,d]=material(k,def);const o=this.mesh=new THREE.Mesh(g,mat);o.customDepthMaterial=d;o.castShadow=shadow;o.receiveShadow=lod<2;o.frustumCulled=false;this.n=0;g.instanceCount=0;scene.add(o)}
 add(x,y,z,yaw,a,b,c,s,r,g,bl,flash,tx=0,tz=0,char=0,paint=0){const n=this.n;if(n>=this.max)return;const i=n*4,[P,A,T,E]=[this.at[0].array,this.at[1].array,this.at[2].array,this.at[3].array];P[i]=x;P[i+1]=y;P[i+2]=z;P[i+3]=yaw;A[i]=a;A[i+1]=b;A[i+2]=c;A[i+3]=s;T[i]=r;T[i+1]=g;T[i+2]=bl;T[i+3]=flash;E[i]=tx;E[i+1]=tz;E[i+2]=char;E[i+3]=paint;this.n++}
 flush(keep){for(const a of this.at){a.clearUpdateRanges();a.addUpdateRange(0,this.n*4);a.needsUpdate=true}this.g.instanceCount=this.n;this.mesh.visible=this.n>0;if(!keep)this.n=0}
 dispose(){this.mesh.removeFromParent();this.g.dispose()}}
// clip frame lookup: writes [frameA, frameB, blend]
const F=[0,0,0];export function frame(m,clip,t,once){const c=m.clips[clip]||m.clips.Idle||m.clips.Walk,q=c.n-1;let f=once?Math.min(q,t/c.dur*q):((t/c.dur)%1+1)%1*q;const i=Math.floor(f);F[0]=c.at+i;F[1]=c.at+Math.min(q,i+1);F[2]=f-i;return F}
