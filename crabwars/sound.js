// Music and effects come from ../audio (all free to use). This file says which recording each event uses.
const A=window.GBAudio;export const vol=A.vol;export const apply=()=>A.apply();
const last={},pick=L=>Array.isArray(L[0])?L[Math.random()*L.length|0]:L;
export function sfx(k,v=1){const L=MAP[k];if(!L||v<.03)return;const n=performance.now()/1000;if(n-(last[k]??-9)<(GAP[k]??.03))return;last[k]=n;for(const[s,g=1,r=1,at=0]of L.all||[pick(L)])A.sfx(s,{vol:g*v,rate:r*(WOB[k]?1+(Math.random()-.5)*WOB[k]:1),at,gap:.012})}
const all=(...a)=>({all:a});
const MAP={tap:["tap"],sel:["sel"],go:["swish",.7],no:["no",.8],pick:["pop",.45,1.3],bank:["coin",.35,1.2],hit:[["wood",.5],["thump",.45],["knife",.35]],throw:["arrow",.6],boom:all(["boom2",.6],["sand",.6]),die:["pop2",.5,.75],place:["place"],built:["ding",.7],born:["pop2",.6,1.2],raze:all(["slam",.7],["brick",.8,.8,.1],["brick",.6,.6,.35]),stomp:["stomp",.8],horn:["horn",.8],win:all(["victory"],["cheer",.6,1,.5]),lose:["defeat"],give:["sparkle",.8],giant:all(["thunder",.8],["roll",.7,.8,.3],["roll",.8,.8,1.6],["roar",.9,.6,2.9],["horn",.9,.75,4.1],["slam",1,.8,4.3])},GAP={hit:.07,pick:.06,bank:.08,throw:.07,boom:.08,die:.08,stomp:.14},WOB={hit:.3,pick:.2,bank:.2,throw:.2,die:.3,place:.1,stomp:.15};
let mood="calm",on=false;const tune=()=>on&&(mood==="hush"?A.stop():A.music(mood==="war"?"claw":"tide"));
export const setMood=m=>{if(m!==mood){mood=m;tune()}};export function music(v){if(!!v===on&&A.playing)return;on=!!v;v?tune():A.stop()}export const surf=()=>{};
A.load("tap","sel","swish","no","pop","coin","wood","thump","arrow","place","ding","horn");
