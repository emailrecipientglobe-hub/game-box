// Shared helpers, sound and the canvas game engine
const $=(s,r=document)=>r.querySelector(s), rand=n=>Math.floor(Math.random()*n), rnd=(a,b)=>a+Math.random()*(b-a);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), lerp=(a,b,t)=>a+(b-a)*t, TAU=Math.PI*2;
const shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=rand(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
const store={get(k,d){try{return localStorage.getItem(k)??d}catch{return d}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
const getBest=id=>Number(store.get("best_"+id,0))||0;
function saveBest(id,s,lower){const o=getBest(id);if(s>0&&(lower?(!o||s<o):s>o)){store.set("best_"+id,s);return s}return o}
let DIFF=store.get("diff","easy");
const CALM=matchMedia("(prefers-reduced-motion:reduce)").matches;

// Sound for the small games: real recordings, played by audio/audio.js
const Sound={tune:null,get muted(){return GBAudio.muted},set muted(m){GBAudio.muted=m},
  wake(){if(this.tune)GBAudio.music(this.tune)},play(){GBAudio.music(this.tune)},stop(){GBAudio.stop()},
  sfx(n,o){GBAudio.sfx(n,o)},good(n=0){GBAudio.note(((n%8)+8)%8)},bad(){GBAudio.sfx("bad")},tick(){GBAudio.sfx("tick")},
  // f is a pitch in hertz
  tone(f,d,t,v=.12){GBAudio.sfx(d>.3?"chime":"note",{rate:f/523.25,vol:Math.min(1,v*6),gap:.01})}};

const DIRS={ArrowUp:"up",ArrowDown:"down",ArrowLeft:"left",ArrowRight:"right",w:"up",s:"down",a:"left",d:"right"," ":"space"};

// On phones and tablets a game fills the whole screen. Its board is measured in units, and takes the shape of the screen:
//   fit.p and fit.l are the smallest board [width,height] the game needs upright and sideways, fit.max is the longest shape it allows.
// A.W and A.H are the board size now. A.V is everything visible, so backgrounds can reach the edges.
//   G.resize(oldW,oldH)  the game can change shape while playing        G.turn()  the board swaps its sides when the device turns
const FULL=GB.touch||Math.min(innerWidth,innerHeight)<600;if(FULL)document.documentElement.classList.add("full");
// make(A) returns {start,step,draw,down,move,up,key,keyup}
function arcade(root,g,W0,H0,make,fit={}){
  root.innerHTML=`<div class="stage" style="--ar:${W0/H0}"><i class="safe"></i><div class="hud"><span><small>Score</small><b class="sc">0</b></span><span class="mid"></span><span><small>Best</small><b class="be">0</b></span></div><div class="screen"><canvas></canvas><div class="ov"></div></div></div>`;
  const cv=$("canvas",root),c=cv.getContext("2d"),ov=$(".ov",root),sc=$(".sc",root),mid=$(".mid",root);
  let raf,last=0,state="ready",shake=0,parts=[],pops=[],timers=[],dead=false,shownMid;
  const A={W:W0,H:H0,V:{l:0,t:0,r:W0,b:H0},c,score:0,lives:0,max:0,k:1,time:0,
    get diff(){return DIFF},
    setLives(n){A.lives=A.max=n},
    add(n,x,y){A.score+=n;sc.textContent=A.score;sc.classList.remove("bump");void sc.offsetWidth;sc.classList.add("bump");if(x!==undefined)A.pop("+"+n,x,y)},
    pop(t,x,y,col="#fff"){pops.push({t,x,y,col,l:1})},
    burst(x,y,col,n=14,sp=190){for(let i=0;i<(CALM?3:n);i++){const a=rnd(0,TAU),v=rnd(.2,1)*sp;parts.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:1,s:rnd(2,6),col})}},
    shake(n=8){if(!CALM)shake=n},
    lose(t){A.lives--;A.shake(12);Sound.bad();if(A.lives<=0)A.end(t||"Out of lives")},
    end(t){if(state!=="play")return;state="over";Sound.stop();const old=getBest(g.id),b=saveBest(g.id,A.score);Sound.sfx(A.score>old&&A.score>0?"level":"lose",{at:.25});timers.push(setTimeout(()=>{if(dead)return;
      panel(`<h2>${t}</h2><div class="big">${A.score}</div><p>${A.score>old&&A.score>0?"New best score!":"Best: "+b}</p><button class="btn go">Play again</button>`);$(".go",ov).onclick=begin},650))},
    choose(title,opts,cb){state="choose";panel(`<h2>${title}</h2>`+opts.map((o,i)=>`<button class="btn ${i?"alt":""}" data-i="${i}">${o.name}<br><small>${o.text}</small></button>`).join(""));
      ov.querySelectorAll("[data-i]").forEach(b=>b.onclick=()=>{ov.hidden=true;Sound.sfx("powerup",{vol:.7});cb(opts[b.dataset.i]);state="play"})}};
  const G=make(A);
  function panel(h){ov.innerHTML=`<div>${h}</div>`;ov.hidden=false;ov.style.animation="none";void ov.offsetWidth;ov.style.animation=""}
  function ready(){state="ready";panel(`<h2>${g.name}</h2><ol class="how">${g.how.map(x=>`<li>${x}</li>`).join("")}</ol>${diffHTML()}<button class="btn go">Start</button>`);bindDiff(ov);$(".go",ov).onclick=begin}
  function setup(){A.score=0;A.time=0;A.k={easy:.72,normal:1,hard:1.28}[DIFF];parts=[];pops=[];A.setLives(0);G.start();sc.textContent=0;$(".be",root).textContent=getBest(g.id)}
  function begin(){Sound.sfx("sel");state="ready";size();setup();ov.hidden=true;state="play";Sound.play()}
  function pause(){if(state==="play"){state="pause";Sound.stop();panel(`<h2>Paused</h2><button class="btn go">Keep playing</button>`);$(".go",ov).onclick=()=>{Sound.sfx("sel");ov.hidden=true;state="play";Sound.play()}}}
  let sc1=1,ox=0,oy=0,hold=null;
  function size(){const r=cv.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);if(!r.width||!r.height)return;const cw=Math.round(r.width*d),chh=Math.round(r.height*d);if(cv.width!==cw||cv.height!==chh){cv.width=cw;cv.height=chh}
    let q={x:0,y:0,w:r.width,h:r.height};const ow=A.W,oh=A.H;
    if(FULL){const z=$(".safe",root).getBoundingClientRect();q={x:z.left-r.left,y:z.top-r.top,w:z.width,h:z.height};const ar=q.w/q.h,up=ar<1,[mw,mh]=(up?fit.p:fit.l)||[W0,H0],mx=fit.max||2.3;let w=Math.max(mw,mh*ar),h=w/ar;if(h/w>mx)h=w*mx;if(w/h>mx)w=h*mx;if(fit.snap){w-=w%fit.snap;h-=h%fit.snap}
      const busy=state!=="ready";if(!busy||G.resize){A.W=w;A.H=h}else if(G.turn&&w>h!==ow>oh){A.W=oh;A.H=ow}}
    sc1=Math.min(q.w/A.W,q.h/A.H);ox=q.x+(q.w-A.W*sc1)/2;oy=q.y+(q.h-A.H*sc1)/2;A.V={l:-ox/sc1,t:-oy/sc1,r:(r.width-ox)/sc1,b:(r.height-oy)/sc1};
    if(ow!==A.W||oh!==A.H){if(state!=="ready"){if(G.resize)G.resize(ow,oh);else G.turn&&G.turn()}else setup()}}
  const pt=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left-ox)/sc1,(e.clientY-r.top-oy)/sc1]};const fingers=new Set();
  cv.addEventListener("pointerdown",e=>{fingers.add(e.pointerId);hold=e.pointerId;try{cv.setPointerCapture(e.pointerId)}catch{}if(state==="play"&&G.down)G.down(...pt(e))});
  cv.addEventListener("pointermove",e=>{if(state==="play"&&G.move&&(hold===null||hold===e.pointerId||!fingers.size))G.move(...pt(e),e.buttons>0||e.pointerType==="touch")});
  for(const ev of["pointerup","pointercancel"])cv.addEventListener(ev,e=>{fingers.delete(e.pointerId);if(hold===e.pointerId)hold=[...fingers].at(-1)??null;if(!fingers.size&&G.up)G.up()});
  const kd=e=>{const d=DIRS[e.key];if(!d||state!=="play")return;e.preventDefault();if(!e.repeat&&G.key)G.key(d)},ku=e=>{const d=DIRS[e.key];if(d&&G.keyup)G.keyup(d)},vis=()=>document.hidden&&pause();
  addEventListener("keydown",kd);addEventListener("keyup",ku);const ro=new ResizeObserver(size);ro.observe(cv);ro.observe($(".safe",root));document.addEventListener("visibilitychange",vis);
  function frame(t){
    const dt=Math.min((t-last)/1000||0,.033);last=t;
    if(state==="play"){A.time+=dt;G.step(dt)}
    const d=cv.width/(cv.clientWidth||1);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle=G.bg||"#12171a";c.fillRect(0,0,cv.width,cv.height);c.setTransform(sc1*d,0,0,sc1*d,ox*d,oy*d);c.save();
    if(shake>.3){c.translate(rnd(-shake,shake),rnd(-shake,shake));shake*=.86}
    G.draw(c);
    parts=parts.filter(p=>(p.l-=dt*1.9)>0);for(const p of parts){p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=.97;p.vy*=.97;c.globalAlpha=p.l;c.fillStyle=p.col;c.fillRect(p.x-p.s/2,p.y-p.s/2,p.s,p.s)}
    pops=pops.filter(p=>(p.l-=dt*1.3)>0);for(const p of pops){c.globalAlpha=Math.min(1,p.l*2);text(c,p.t,p.x,p.y-(1-p.l)*46,24,p.col)}
    c.restore();
    const m=A.max?Array.from({length:A.max},(_,i)=>`<i class="pip ${i<A.lives?"":"off"}"></i>`).join(""):(G.mid?G.mid():"");if(m!==shownMid)mid.innerHTML=shownMid=m;
    raf=requestAnimationFrame(frame)}
  setup();size();ready();requestAnimationFrame(size);raf=requestAnimationFrame(frame);
  return()=>{dead=true;cancelAnimationFrame(raf);timers.forEach(clearTimeout);Sound.stop();removeEventListener("keydown",kd);removeEventListener("keyup",ku);ro.disconnect();document.removeEventListener("visibilitychange",vis)}
}
const FONT='"Avenir Next Condensed","Roboto Condensed","Arial Narrow",sans-serif';
function text(c,t,x,y,s=20,col="#eef1f3",al="center"){c.fillStyle=col;c.font=`800 ${s}px ${FONT}`;c.textAlign=al;c.textBaseline="middle";c.fillText(t,x,y)}
function rr(c,x,y,w,h,r){c.beginPath();if(c.roundRect)c.roundRect(x,y,w,h,r);else c.rect(x,y,w,h)}
const fillV=(c,A,col)=>{c.fillStyle=col;c.fillRect(A.V.l-20,A.V.t-20,A.V.r-A.V.l+40,A.V.b-A.V.t+40)};
function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,Math.max(0,r),0,TAU);c.fill()}
const diffHTML=()=>`<div class="seg">${["easy","normal","hard"].map(d=>`<button data-diff="${d}" class="${d===DIFF?"on":""}">${d[0].toUpperCase()+d.slice(1)}</button>`).join("")}</div>`;
function bindDiff(r){r.querySelectorAll("[data-diff]").forEach(b=>b.onclick=()=>{DIFF=b.dataset.diff;store.set("diff",DIFF);r.querySelectorAll("[data-diff]").forEach(x=>x.classList.toggle("on",x===b));Sound.sfx("sel")})}
// 3D-rendered pictures used inside the games
const ART={};const pic=n=>{if(!ART[n]){ART[n]=new Image();ART[n].src="art/"+n+".webp"}return ART[n]};
function stamp(c,n,x,y,w,h){const i=pic(n);if(i.complete&&i.naturalWidth)c.drawImage(i,x,y,w,h)}
