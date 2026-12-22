// Shared helpers, sound and the canvas game engine
const $=(s,r=document)=>r.querySelector(s), rand=n=>Math.floor(Math.random()*n), rnd=(a,b)=>a+Math.random()*(b-a);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), lerp=(a,b,t)=>a+(b-a)*t, TAU=Math.PI*2;
const shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=rand(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
const store={get(k,d){try{return localStorage.getItem(k)??d}catch{return d}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
const getBest=id=>Number(store.get("best_"+id,0))||0;
function saveBest(id,s,lower){const o=getBest(id);if(s>0&&(lower?(!o||s<o):s>o)){store.set("best_"+id,s);return s}return o}
let DIFF=store.get("diff","easy");
const CALM=matchMedia("(prefers-reduced-motion:reduce)").matches;

const Sound={ctx:null,muted:store.get("mute","0")==="1",timer:null,
  wake(){try{this.ctx=this.ctx||new(window.AudioContext||window.webkitAudioContext)();if(this.ctx.state!=="running")this.ctx.resume()}catch{}},
  tone(f,d=.12,type="triangle",v=.12,at=0,slide=0){const a=this.ctx;if(!a||this.muted)return;const t=Math.max(a.currentTime,at||0),o=a.createOscillator(),g=a.createGain();
    o.type=type;o.frequency.setValueAtTime(f,t);if(slide)o.frequency.exponentialRampToValueAtTime(slide,t+d);
    g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0008,t+d);o.connect(g).connect(a.destination);o.start(t);o.stop(t+d+.02)},
  good(n=0){this.tone(440*2**([0,2,4,7,9,12,14,16][n%8]/12),.16)},bad(){this.tone(190,.3,"sawtooth",.09,0,60)},tick(){this.tone(320,.05,"square",.04)},
  // Every game gets its own loop, composed from its seed number
  play(seed,bpm=100){this.stop();if(!this.ctx||!seed)return;let s=seed*7919;const r=()=>(s=(s*16807)%2147483647)/2147483647;
    const scale=[[0,3,5,7,10],[0,2,3,7,8],[0,2,5,7,9]][seed%3],root=98*2**((seed%7)/12);
    const lead=[...Array(32)].map(()=>r()<.36?scale[Math.floor(r()*5)]+12*(1+Math.floor(r()*2)):null),bass=[...Array(8)].map((_,i)=>i%4?scale[Math.floor(r()*5)]:0);
    let i=0,next=this.ctx.currentTime+.1;const d=15/bpm;
    this.timer=setInterval(()=>{if(next<this.ctx.currentTime-.3)next=this.ctx.currentTime+.05;while(next<this.ctx.currentTime+.18){
      if(i%4===0)this.tone(root*2**(bass[(i/4)%8]/12),d*3,"sine",.13,next);const l=lead[i%32];if(l!==null)this.tone(root*2**(l/12),d*1.7,"triangle",.035,next);
      i++;next+=d}},60)},
  stop(){clearInterval(this.timer);this.timer=null}};

const DIRS={ArrowUp:"up",ArrowDown:"down",ArrowLeft:"left",ArrowRight:"right",w:"up",s:"down",a:"left",d:"right"," ":"space"};

// make(A) returns {start,step,draw,down,move,up,key,keyup}
function arcade(root,g,W,H,make){
  root.innerHTML=`<div class="stage" style="--ar:${W/H}"><div class="hud"><span><small>Score</small><b class="sc">0</b></span><span class="mid"></span><span><small>Best</small><b class="be">0</b></span></div><div class="screen"><canvas></canvas><div class="ov"></div></div></div>`;
  const cv=$("canvas",root),c=cv.getContext("2d"),ov=$(".ov",root),sc=$(".sc",root),mid=$(".mid",root);
  let raf,last=0,state="ready",shake=0,parts=[],pops=[],timers=[],dead=false,shownMid;
  const A={W,H,c,score:0,lives:0,max:0,k:1,time:0,
    get diff(){return DIFF},
    setLives(n){A.lives=A.max=n},
    add(n,x,y){A.score+=n;sc.textContent=A.score;sc.classList.remove("bump");void sc.offsetWidth;sc.classList.add("bump");if(x!==undefined)A.pop("+"+n,x,y)},
    pop(t,x,y,col="#fff"){pops.push({t,x,y,col,l:1})},
    burst(x,y,col,n=14,sp=190){for(let i=0;i<(CALM?3:n);i++){const a=rnd(0,TAU),v=rnd(.2,1)*sp;parts.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:1,s:rnd(2,6),col})}},
    shake(n=8){if(!CALM)shake=n},
    lose(t){A.lives--;A.shake(12);Sound.bad();if(A.lives<=0)A.end(t||"Out of lives")},
    end(t){if(state!=="play")return;state="over";Sound.stop();const old=getBest(g.id),b=saveBest(g.id,A.score);timers.push(setTimeout(()=>{if(dead)return;
      panel(`<h2>${t}</h2><div class="big">${A.score}</div><p>${A.score>old&&A.score>0?"New best score!":"Best: "+b}</p><button class="btn go">Play again</button>`);$(".go",ov).onclick=begin},650))},
    choose(title,opts,cb){state="choose";panel(`<h2>${title}</h2>`+opts.map((o,i)=>`<button class="btn ${i?"alt":""}" data-i="${i}">${o.name}<br><small>${o.text}</small></button>`).join(""));
      ov.querySelectorAll("[data-i]").forEach(b=>b.onclick=()=>{ov.hidden=true;Sound.good(4);cb(opts[b.dataset.i]);state="play"})}};
  const G=make(A);
  function panel(h){ov.innerHTML=`<div>${h}</div>`;ov.hidden=false;ov.style.animation="none";void ov.offsetWidth;ov.style.animation=""}
  function ready(){state="ready";panel(`<h2>${g.name}</h2><ol class="how">${g.how.map(x=>`<li>${x}</li>`).join("")}</ol>${diffHTML()}<button class="btn go">Start</button>`);bindDiff(ov);$(".go",ov).onclick=begin}
  function setup(){A.score=0;A.time=0;A.k={easy:.72,normal:1,hard:1.28}[DIFF];parts=[];pops=[];A.setLives(0);G.start();sc.textContent=0;$(".be",root).textContent=getBest(g.id)}
  function begin(){Sound.wake();Sound.good(0);setup();ov.hidden=true;state="play";if(g.seed)Sound.play(g.seed,g.bpm)}
  function pause(){if(state==="play"){state="pause";Sound.stop();panel(`<h2>Paused</h2><button class="btn go">Keep playing</button>`);$(".go",ov).onclick=()=>{Sound.wake();ov.hidden=true;state="play";if(g.seed)Sound.play(g.seed,g.bpm)}}}
  function size(){const w=cv.clientWidth*Math.min(devicePixelRatio||1,2);if(w){cv.width=Math.round(w);cv.height=Math.round(w*H/W)}}
  const pt=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height]};
  cv.addEventListener("pointerdown",e=>{try{cv.setPointerCapture(e.pointerId)}catch{}if(state==="play"&&G.down)G.down(...pt(e))});
  cv.addEventListener("pointermove",e=>{if(state==="play"&&G.move)G.move(...pt(e),e.buttons>0||e.pointerType==="touch")});
  for(const ev of["pointerup","pointercancel"])cv.addEventListener(ev,()=>G.up&&G.up());
  const kd=e=>{const d=DIRS[e.key];if(!d||state!=="play")return;e.preventDefault();if(!e.repeat&&G.key)G.key(d)},ku=e=>{const d=DIRS[e.key];if(d&&G.keyup)G.keyup(d)},vis=()=>document.hidden&&pause();
  addEventListener("keydown",kd);addEventListener("keyup",ku);addEventListener("resize",size);document.addEventListener("visibilitychange",vis);
  function frame(t){
    const dt=Math.min((t-last)/1000||0,.033);last=t;
    if(state==="play"){A.time+=dt;G.step(dt)}
    c.setTransform(cv.width/W,0,0,cv.height/H,0,0);c.globalAlpha=1;c.save();
    if(shake>.3){c.translate(rnd(-shake,shake),rnd(-shake,shake));shake*=.86}
    G.draw(c);
    parts=parts.filter(p=>(p.l-=dt*1.9)>0);for(const p of parts){p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=.97;p.vy*=.97;c.globalAlpha=p.l;c.fillStyle=p.col;c.fillRect(p.x-p.s/2,p.y-p.s/2,p.s,p.s)}
    pops=pops.filter(p=>(p.l-=dt*1.3)>0);for(const p of pops){c.globalAlpha=Math.min(1,p.l*2);text(c,p.t,p.x,p.y-(1-p.l)*46,24,p.col)}
    c.restore();
    const m=A.max?Array.from({length:A.max},(_,i)=>`<i class="pip ${i<A.lives?"":"off"}"></i>`).join(""):(G.mid?G.mid():"");if(m!==shownMid)mid.innerHTML=shownMid=m;
    raf=requestAnimationFrame(frame)}
  setup();size();ready();raf=requestAnimationFrame(frame);
  return()=>{dead=true;cancelAnimationFrame(raf);timers.forEach(clearTimeout);Sound.stop();removeEventListener("keydown",kd);removeEventListener("keyup",ku);removeEventListener("resize",size);document.removeEventListener("visibilitychange",vis)}
}
const FONT='"Avenir Next Condensed","Roboto Condensed","Arial Narrow",sans-serif';
function text(c,t,x,y,s=20,col="#eef1f3",al="center"){c.fillStyle=col;c.font=`800 ${s}px ${FONT}`;c.textAlign=al;c.textBaseline="middle";c.fillText(t,x,y)}
function rr(c,x,y,w,h,r){c.beginPath();if(c.roundRect)c.roundRect(x,y,w,h,r);else c.rect(x,y,w,h)}
function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,Math.max(0,r),0,TAU);c.fill()}
const diffHTML=()=>`<div class="seg">${["easy","normal","hard"].map(d=>`<button data-diff="${d}" class="${d===DIFF?"on":""}">${d[0].toUpperCase()+d.slice(1)}</button>`).join("")}</div>`;
function bindDiff(r){r.querySelectorAll("[data-diff]").forEach(b=>b.onclick=()=>{DIFF=b.dataset.diff;store.set("diff",DIFF);r.querySelectorAll("[data-diff]").forEach(x=>x.classList.toggle("on",x===b));Sound.wake();Sound.tick()})}
// 3D-rendered pictures used inside the games
const ART={};const pic=n=>{if(!ART[n]){ART[n]=new Image();ART[n].src="art/"+n+".webp"}return ART[n]};
function stamp(c,n,x,y,w,h){const i=pic(n);if(i.complete&&i.naturalWidth)c.drawImage(i,x,y,w,h)}
