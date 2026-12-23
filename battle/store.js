// Settings, saved things, sharing links and prices
import{UNITS,KEYS,PROPS,HN}from"./sim.js";import{MAPS,fromCustom}from"./maps.js";import{THEMES}from"./world.js";
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem("bw_"+k))??d}catch{return d}},put=(k,v)=>{try{localStorage.setItem("bw_"+k,JSON.stringify(v));return true}catch{return false}};export{get,put};
export const touch=matchMedia("(pointer:coarse)").matches,small=Math.min(innerWidth,innerHeight)<560;
export const S={q:touch?(small||(navigator.hardwareConcurrency||4)<4?"low":"medium"):"high",limit:touch?100:600,music:.5,sfx:.8,shake:1,tut:0,...get("set",{})};export const saveS=()=>put("set",S);
export const mine=get("units",[]),maps=get("maps",[]),reps=get("reps",[]);
export const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
export const costOf=U=>{const reach=U.at==="melee"?1:1+Math.min(40,U.range)/18,dps=U.dmg/(U.cd/20)*(U.splash?1.6:U.sweep?1.4:1);return Math.max(1,Math.round(Math.sqrt(U.hp/(1-(U.armor||0))*dps*reach)/5.2*(.75+U.sp/13)))};
export const priceOf=a=>a.o?costOf({...UNITS[a.k],...a.o}):UNITS[a.k].cost;export const armyPrice=a=>a.n*priceOf(a);
export const mapOf=m=>typeof m==="string"?MAPS[m]||MAPS.meadow:fromCustom({...m,edit:m.edit||null});
// everything that arrives in a link or from a friend is checked before it is used
const num=(v,a,b,d)=>Number.isFinite(+v)&&v!==null?Math.max(a,Math.min(b,+v)):d,AT=["melee","arrow","egg","bolt","fire","ball","rock","shell","laser","breath"];
const LIM={hp:[1,20000],dmg:[1,600],sp:[.5,10],scale:[.4,3],range:[.8,45],cd:[4,140],splash:[0,6],skin:[0,16777215],sweep:[0,5],min:[0,12],armor:[0,.6],wreck:[0,5],kb:[0,14]};
export function cleanO(o){if(!o||typeof o!=="object")return;const r={};for(const k in LIM)if(o[k]!==undefined)r[k]=num(o[k],...LIM[k],undefined);if(AT.includes(o.at))r.at=o.at;if(o.nm)r.nm=String(o.nm).slice(0,16);if(r.skin)r.skin|=0;return r}
export function cleanArmy(a,id){if(!a||!Object.hasOwn(UNITS,a.k))return null;const r={k:a.k,n:num(a.n,1,1000,1)|0,team:a.team?1:0,x:num(a.x,-58,58,0),z:num(a.z,-58,58,0),f:["block","line","wedge","ring"].includes(a.f)?a.f:"block",gap:num(a.gap,.8,3,1),dx:num(a.dx,-1,1,1),dz:num(a.dz,-1,1,0),id};if(a.o){r.o=cleanO(a.o)}return r}
export function cleanMap(m){if(typeof m==="string")return Object.hasOwn(MAPS,m)?m:"meadow";const r={id:"c"+String(m?.id||"").replace(/\W/g,"").slice(0,12),name:String(m?.name||"Shared map").slice(0,18),theme:Object.hasOwn(THEMES,m?.theme)?m.theme:"day",props:(Array.isArray(m?.props)?m.props:[]).slice(0,240).filter(p=>Array.isArray(p)&&Object.hasOwn(PROPS,p[0])).map(p=>[p[0],num(p[1],-59,59,0),num(p[2],-59,59,0),num(p[3],0,7,0)|0,num(p[4],.5,2,1)])};if(Array.isArray(m?.edit)&&m.edit.length===HN*HN)r.edit=m.edit.map(v=>num(v,-9,24,0)|0);return r}
export const cleanSetup=s=>({map:cleanMap(s?.map),armies:(Array.isArray(s?.armies)?s.armies:[]).slice(0,60).map((a,i)=>cleanArmy(a,i)).filter(Boolean),seed:num(s?.seed,1,4e9,7)|0||7});
const b64=u=>{let s="";for(const c of u)s+=String.fromCharCode(c);return btoa(s).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"")},un=s=>Uint8Array.from(atob(s.replace(/-/g,"+").replace(/_/g,"/")),c=>c.charCodeAt(0)),pipe=async(u,T)=>new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(T)).arrayBuffer());
// numbers in links are rounded so they stay short
export async function pack(o){const u=new TextEncoder().encode(JSON.stringify(o,(k,v)=>typeof v==="number"&&v%1?Math.round(v*100)/100:v));try{return"z"+b64(await pipe(u,new CompressionStream("deflate-raw")))}catch{return"j"+b64(u)}}
export async function unpack(s){let u=un(s.slice(1));if(s[0]==="z")u=await pipe(u,new DecompressionStream("deflate-raw"));if(u.length>4e5)throw Error("too big");return JSON.parse(new TextDecoder().decode(u))}
const mean=(A,t)=>{const L=A.filter(a=>a.team===t);return L.length?L.reduce((s,a)=>s+a.x,0)/L.length:null};export const facing=(A,t,x)=>{const m=mean(A,1-t);return(m===null?x<0:x<m)?1:-1};
// a surprise opponent worth about the same as your army
export function randomArmy(team,worth,limit,seed=Math.random()){const plans=[["sword","bow","stag"],["skeleton","mage","giant"],["zombie","goblin","trex"],["trooper","tank"],["duck","chicken","duck"],["axe","wolf","catapult"],["spear","bow","cannon"],["goblin","wolf","dragon"],["mech","trooper"],["sword","spear","trike"]],P=plans[seed*plans.length|0],s=team?1:-1,out=[];let left=limit;P.forEach((k,i)=>{const U=UNITS[k],n=Math.max(1,Math.min(left,Math.round(worth/P.length/U.cost)));if(left<=0)return;left-=n;const back=U.at!=="melee"&&U.sp<4;out.push({k,n,team,x:s*(back?32:20)+(i-1)*s*2,z:[0,-16,16][i%3]*(back?.4:1),f:["block","line","wedge"][(seed*97+i|0)%3],gap:1,dx:-s,dz:0})});return out}
export{KEYS};
