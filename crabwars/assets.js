// Loads the Blender models. Crab animations are baked into a texture so hundreds can move at once.
import*as THREE from"three";import{GLTFLoader}from"three/addons/loaders/GLTFLoader.js";
export const CRABS=["common","ghost","stone","hermit","coconut","spider"],BUILDS=["castle","barracks","wall","tower","storage","collector"],SCENERY=["shrine","palm1","palm2","rock1","rock2","rock3","fern","bush","coral","star","bed","coconut_shot","driftwood","scallop","conch"];
export const MODELS={};const loader=new GLTFLoader(),FPS=20;
function merge(root){const P=[],Nn=[],C=[],T=[],B=[];root.updateMatrixWorld(true);let skel=null;const v=new THREE.Vector3(),nm=new THREE.Matrix3();root.traverse(o=>{if(!o.isMesh)return;const g=o.geometry,p=g.attributes.position,n=g.attributes.normal,ix=g.index,c=o.material.color,t=o.material.name.startsWith("Team")?1:o.material.name.startsWith("Glow")?2:0,sk=o.isSkinnedMesh;if(sk)skel=o.skeleton;const m=sk?new THREE.Matrix4():o.matrixWorld;nm.getNormalMatrix(m);const N=ix?ix.count:p.count;for(let i=0;i<N;i++){const k=ix?ix.getX(i):i;v.fromBufferAttribute(p,k).applyMatrix4(m);P.push(v.x,v.y,v.z);v.fromBufferAttribute(n,k).applyMatrix3(nm).normalize();Nn.push(v.x,v.y,v.z);C.push(c.r,c.g,c.b);T.push(t);B.push(sk?g.attributes.skinIndex.getX(k):0)}});
 const F=(a,s)=>new THREE.BufferAttribute(new Float32Array(a),s);return{pos:F(P,3),nor:F(Nn,3),col:F(C,3),team:F(T,1),bone:F(B,1),skel}}
function bake(g,skel){const bones=skel.bones,nb=bones.length,clips={};let rows=0;for(const a of g.animations){const n=Math.max(2,Math.round(a.duration*FPS)+1);clips[a.name]={at:rows,n,dur:a.duration};rows+=n}
 const W=nb*3,D=new Float32Array(W*rows*4),mix=new THREE.AnimationMixer(g.scene),M=new THREE.Matrix4();for(const a of g.animations){const c=clips[a.name];mix.stopAllAction();const act=mix.clipAction(a);act.setLoop(THREE.LoopOnce);act.clampWhenFinished=true;act.reset().play();for(let f=0;f<c.n;f++){mix.setTime(Math.min(a.duration-1e-4,f/(c.n-1)*a.duration));g.scene.updateMatrixWorld(true);for(let b=0;b<nb;b++){M.multiplyMatrices(bones[b].matrixWorld,skel.boneInverses[b]);const e=M.elements,o=((c.at+f)*W+b*3)*4;for(let r=0;r<3;r++)for(let k=0;k<4;k++)D[o+r*4+k]=e[k*4+r]}}}
 const t=new THREE.DataTexture(D,W,rows,THREE.RGBAFormat,THREE.FloatType);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return{tex:t,clips}}
export async function loadAll(progress){const L=[...CRABS,...BUILDS,...SCENERY];let done=0;await Promise.all(L.map(async k=>{const g=await loader.loadAsync(`models/${k}.glb`),m=merge(g.scene);if(m.skel)Object.assign(m,bake(g,m.skel));let h=0,r=0;for(let i=0;i<m.pos.count;i++){h=Math.max(h,m.pos.getY(i));r=Math.max(r,Math.hypot(m.pos.getX(i),m.pos.getZ(i)))}m.h=h;m.r=r;delete m.skel;MODELS[k]=m;progress?.(++done/L.length)}))}
const HEAD=`attribute vec3 aCol;attribute float aTeam,aBone;attribute vec4 iPos,iAnim,iTint;uniform float uTime;varying vec3 vC;varying float vGl;varying vec4 vFl;
#ifdef BONES
uniform sampler2D uBones;mat4 bm(float f){int x=int(aBone+.5)*3,y=int(f+.5);vec4 a=texelFetch(uBones,ivec2(x,y),0),b=texelFetch(uBones,ivec2(x+1,y),0),c=texelFetch(uBones,ivec2(x+2,y),0);return mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.);}
#endif
vec3 iN(vec3 n){
#ifdef BONES
mat4 m=bm(iAnim.x)*(1.-iAnim.z)+bm(iAnim.y)*iAnim.z;n=mat3(m)*n;
#endif
float c=cos(iPos.w),s=sin(iPos.w);return normalize(vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s));}
vec3 iP(vec3 p){
#ifdef BONES
mat4 m=bm(iAnim.x)*(1.-iAnim.z)+bm(iAnim.y)*iAnim.z;p=(m*vec4(p,1.)).xyz*iAnim.w;
#else
float g=iAnim.x;p*=iAnim.w;
#ifdef SWAY
float w=max(0.,p.y)*.012*SWAY;p.x+=sin(uTime*1.3+iPos.x+p.y*.3)*w*(1.+p.y*.15);p.z+=cos(uTime*1.1+iPos.z)*w*.7;
#endif
if(g<1.){p.y=p.y*(.12+.88*g)-(1.-g)*.35;p.xz*=1.+.12*sin(g*20.)*(1.-g);}
if(iAnim.y>0.){float d=iAnim.y;p.y=p.y*max(.05,1.-d*1.15)-d*.3;p.xz*=1.+d*.45;p.x+=sin(p.y*9.+d*40.)*.05*(1.-d);}
p.x+=sin(uTime*60.+p.y*3.)*iAnim.z*.06;
#endif
float c=cos(iPos.w),s=sin(iPos.w);return vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iPos.xyz;}
`;
const time={value:0};export const setTime=t=>time.value=t;
// One draw call per model. add() each visible copy, then flush().
export class Batch{constructor(scene,k,max=400,{shadow=true,sway=0}={}){const m=MODELS[k];this.k=k;this.max=max;this.m=m;const g=this.g=new THREE.InstancedBufferGeometry();g.setAttribute("position",m.pos);g.setAttribute("normal",m.nor);g.setAttribute("aCol",m.col);g.setAttribute("aTeam",m.team);g.setAttribute("aBone",m.bone);const A=n=>{const a=new THREE.InstancedBufferAttribute(new Float32Array(max*4),4);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(n,a);return a};this.p=A("iPos");this.a=A("iAnim");this.t=A("iTint");
  const def={};if(m.tex)def.BONES=1;if(sway)def.SWAY=sway.toFixed(2);const U=s=>{s.uniforms.uTime=time;if(m.tex)s.uniforms.uBones={value:m.tex}};
  const mat=this.mat=new THREE.MeshLambertMaterial({side:k.startsWith("palm")?THREE.DoubleSide:THREE.FrontSide});mat.defines={...def};mat.onBeforeCompile=s=>{U(s);s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\n"+HEAD).replace("#include <beginnormal_vertex>","vec3 objectNormal=iN(normal);").replace("#include <begin_vertex>","vec3 transformed=iP(position);vC=aTeam>.5&&aTeam<1.5?iTint.rgb:aCol;vGl=aTeam>1.5?1.:0.;vFl=vec4(iTint.rgb,iTint.a);");
   s.fragmentShader=s.fragmentShader.replace("#include <common>","#include <common>\nvarying vec3 vC;varying float vGl;varying vec4 vFl;").replace("#include <color_fragment>","diffuseColor.rgb=mix(vC,vec3(1.),clamp(vFl.a,0.,1.)*.65);").replace("#include <opaque_fragment>","vec3 vv=normalize(vViewPosition),nn=normalize(normal);outgoingLight+=diffuseColor.rgb*pow(1.-max(0.,dot(nn,vv)),3.)*.35;outgoingLight+=vec3(.16)*pow(max(0.,dot(nn,normalize(vv+vec3(.1,.9,.3)))),24.);if(vGl>.5)outgoingLight=vC*1.15;\n#include <opaque_fragment>")};mat.customProgramCacheKey=()=>JSON.stringify(def);
  const o=this.mesh=new THREE.Mesh(g,mat);o.frustumCulled=false;o.receiveShadow=true;if(shadow){o.castShadow=true;const d=o.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});d.defines={...def};d.onBeforeCompile=s=>{U(s);s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\n"+HEAD).replace("#include <begin_vertex>","vec3 transformed=iP(position);")};d.customProgramCacheKey=()=>"d"+JSON.stringify(def)}
  this.n=0;g.instanceCount=0;scene.add(o)}
 add(x,y,z,yaw,a,b,c,s,col,flash=0){const n=this.n;if(n>=this.max)return;const i=n*4,P=this.p.array,A=this.a.array,T=this.t.array;P[i]=x;P[i+1]=y;P[i+2]=z;P[i+3]=yaw;A[i]=a;A[i+1]=b;A[i+2]=c;A[i+3]=s;T[i]=col.r;T[i+1]=col.g;T[i+2]=col.b;T[i+3]=flash;this.n++}
 // crab in a clip at time t (seconds)
 crab(x,y,z,yaw,clip,t,s,col,flash=0,once=false){const c=this.m.clips[clip],q=c.n-1,f=once?Math.min(q,t/c.dur*q):(t/c.dur%1+1)%1*q,i=Math.floor(f);this.add(x,y,z,yaw,c.at+i,c.at+Math.min(q,i+1),f-i,s,col,flash)}
 flush(keep){for(const a of[this.p,this.a,this.t]){a.clearUpdateRanges();a.addUpdateRange(0,this.n*4);a.needsUpdate=true}this.g.instanceCount=this.n;this.mesh.visible=this.n>0;if(!keep)this.n=0}
 dispose(){this.mesh.removeFromParent();this.g.dispose();this.mat.dispose()}}
