// Music and sound effects for every Game Box game. All of it is free to use (see CREDITS.txt).
// GBAudio.music("snake")  GBAudio.sfx("coin",{vol:.8,rate:1.2})  GBAudio.note(4)  GBAudio.stop()
(()=>{const BASE=new URL(".",document.currentScript.src).href,LEN={"town":68.57143,"snake":73.84615,"slide":73.84615,"bricks":61.93549,"quick":55.65218,"beacon":68.57143,"courier":68.57143,"glass":80.0,"yard":76.8,"drill":60.95238,"orbit":65.45454,"ember":72.0,"clock":75.29413,"sneak":73.84615,"chase":54.85714,"tide":68.57143,"claw":58.18181,"plans":76.8,"banners":56.47059};
const V={music:.6,sfx:.9};let a,mg,sg,cur=null,want=null,tries=0;const buf={},busy={},last={};
const muted=()=>{try{return localStorage.getItem("mute")==="1"}catch{return false}};
function ctx(){try{if(!a){a=new(window.AudioContext||window.webkitAudioContext)({latencyHint:"interactive"});mg=a.createGain();sg=a.createGain();const c=a.createDynamicsCompressor();c.threshold.value=-10;c.ratio.value=5;mg.connect(c);sg.connect(c);c.connect(a.destination);vol()}return a}catch{return null}}
function vol(){if(!a)return;const m=muted()?0:1;mg.gain.setTargetAtTime(V.music*m,a.currentTime,.08);sg.gain.setTargetAtTime(V.sfx*m,a.currentTime,.02)}
// browsers only allow sound after a tap, so every tap makes sure it is awake
function wake(){const c=ctx();if(!c)return;if(c.state!=="running"&&!document.hidden)c.resume().catch(()=>{});if(want&&!cur&&!muted())begin(want)}
for(const e of["pointerdown","pointerup","touchend","keydown"])addEventListener(e,wake,{passive:true,capture:true});
document.addEventListener("visibilitychange",()=>{if(!a)return;if(document.hidden)a.suspend();else a.resume().catch(()=>{})});addEventListener("pageshow",()=>{if(a&&!document.hidden)a.resume().catch(()=>{})});
const get=(p)=>busy[p]??=fetch(BASE+p).then(r=>{if(!r.ok)throw Error(p);return r.arrayBuffer()}).then(b=>new Promise((ok,no)=>ctx().decodeAudioData(b,ok,no))).catch(e=>{delete busy[p];throw e});
async function begin(n){const c=ctx();if(!c||!LEN[n]||cur?.n===n)return;fade(.7);const me=cur={n};try{const b=await get(`music/${n}.mp3`);delete busy[`music/${n}.mp3`];if(cur!==me)return;const s=c.createBufferSource(),g=c.createGain();s.buffer=b;s.loop=true;s.loopStart=.1;s.loopEnd=Math.min(b.duration,.1+LEN[n]);g.gain.setValueAtTime(0,c.currentTime);g.gain.linearRampToValueAtTime(1,c.currentTime+.5);s.connect(g).connect(mg);s.start(0,.1);me.s=s;me.g=g}catch{if(cur===me)cur=null;if(tries++<2)setTimeout(()=>want===n&&!cur&&begin(n),2500)}}
function fade(t){const o=cur;cur=null;if(!o?.s)return;const n=a.currentTime;o.g.gain.cancelScheduledValues(n);o.g.gain.setValueAtTime(o.g.gain.value,n);o.g.gain.linearRampToValueAtTime(0,n+t);o.s.stop(n+t+.05)}
window.GBAudio={vol:V,apply:vol,get playing(){return cur?.n||null},
 music(n){if(want===n&&cur)return;want=n;tries=0;if(!n)return fade(.6);if(a&&!muted())begin(n)},stop(){want=null;if(a)fade(.4)},
 load(...L){if(!muted())for(const n of L.flat())if(!buf[n])get(`sfx/${n}.wav`).then(b=>buf[n]=b,()=>{})},
 sfx(n,{vol:v=1,rate:r=1,gap=.03,at=0,pan=0}={}){if(muted()||v<.02)return;const c=ctx();if(!c)return;if(!buf[n]){const t=performance.now();get(`sfx/${n}.wav`).then(b=>{buf[n]=b;if(performance.now()-t<350)this.sfx(n,{vol:v,rate:r,gap:0,at,pan})},()=>{});return}const t=c.currentTime;if(gap&&t-(last[n]??-9)<gap)return;last[n]=t;const s=c.createBufferSource(),g=c.createGain();s.buffer=buf[n];s.playbackRate.value=r;g.gain.value=v;if(pan&&c.createStereoPanner){const p=c.createStereoPanner();p.pan.value=pan;s.connect(g).connect(p).connect(sg)}else s.connect(g).connect(sg);s.start(t+at)},
 // steps up a friendly five-note scale
 note(n=0,o={}){const S=[0,2,4,7,9,12,14,16,19,21];this.sfx(o.inst||"note",{gap:.01,vol:.8,...o,rate:2**((S[Math.min(9,Math.max(0,n|0))]-3)/12)*(o.rate||1)})},
 get muted(){return muted()},set muted(m){try{localStorage.setItem("mute",m?"1":"0")}catch{}ctx();vol();if(!m)wake()}}})();
