// Music and effects come from ../audio (all free to use). This file says which recording each event uses.
const A=window.GBAudio;export const vol=A.vol;export const apply=()=>A.apply();
const last={},pick=L=>Array.isArray(L[0])?L[Math.random()*L.length|0]:L;
export function sfx(k,v=1){const L=MAP[k];if(!L||v<.03)return;const n=performance.now()/1000;if(n-(last[k]??-9)<(GAP[k]??.03))return;last[k]=n;for(const[s,g=1,r=1,at=0]of L.all||[pick(L)])A.sfx(s,{vol:g*v,rate:r*(WOB[k]?1+(Math.random()-.5)*WOB[k]:1),at,gap:.012})}
const all=(...a)=>({all:a});
const MAP={tap:["tap"],sel:["sel"],no:["no",.8],place:all(["place",.9],["thump",.5]),clang:[["clang",.42],["clang2",.32],["knife",.36]],thump:[["punch",.45],["wood",.4]],arrow:["arrow",.5],gun:["kick",.5,2.1],laser:[["laser",.3],["laser2",.3]],fire:["fire",.5],cannon:["cannon",.95],boom:["boom",.8],fall:all(["slam",.65],["brick",.8,.8,.08],["rock",.8,.8,.2],["brick",.6,.6,.42]),die:["thump",.3,1.2],stomp:["stomp",.6],roar:["roar",.8],quack:["quack",.55],cluck:["cluck",.45],splat:["pop2",.4,.8],horn:["horn",.85],cheer:["cheer",.7],win:all(["victory"],["cheer",.7,1,.4]),good:["ding"]},GAP={clang:.07,thump:.07,arrow:.06,gun:.05,laser:.08,die:.1,boom:.1,cannon:.1,quack:.45,cluck:.45,roar:1.6,splat:.08,fire:.12,stomp:.14,fall:.25},WOB={clang:.3,thump:.3,arrow:.25,gun:.2,laser:.2,fire:.2,cannon:.15,boom:.25,fall:.2,die:.4,stomp:.2,roar:.4,quack:.3,cluck:.3,splat:.3};
let mood="calm",on=false;const tune=()=>on&&(mood==="hush"?A.stop():A.music(mood==="war"?"banners":"plans"));
export const setMood=m=>{if(m!==mood){mood=m;tune()}};export function music(v){if(!!v===on&&A.playing)return;on=!!v;v?tune():A.stop()}
A.load("tap","sel","no","place","thump","clang","clang2","knife","punch","wood","arrow","horn");
