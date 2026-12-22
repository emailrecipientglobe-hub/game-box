// CLOCKWORK GARDEN: snap blocks together to guide Tock the robot. The Together block runs its blocks at the same time.
const TK={
 walk:{name:"Walk",c:"#7fd6e8",n:1,max:9,ic:'<path d="M4 12h14m-6-6 6 6-6 6"/>'},
 jump:{name:"Jump",c:"#ff8a5f",ic:'<path d="M12 20V5m-6 6 6-6 6 6"/>'},
 turn:{name:"Turn",c:"#e6c95a",n:1,ic:'<path d="M5 19v-6a6 6 0 0 1 6-6h8m-5-5 5 5-5 5"/>'},
 wait:{name:"Wait",c:"#aab4bd",n:1,max:5,ic:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/>'},
 paint:{name:"Paint",c:"#d59be0",n:1,ic:'<path d="M12 3s7 7 7 11a7 7 0 0 1-14 0c0-4 7-11 7-11z"/>'},
 together:{name:"Together",c:"#f2f4f5",box:1,ic:'<path d="M12 4v16M4 12h16"/>'},
 repeat:{name:"Repeat",c:"#a5d66f",n:3,max:9,box:1,ic:'<path d="M5 12a7 7 0 0 1 12-5l2 2m0-5v5h-5M19 12a7 7 0 0 1-12 5l-2-2m0 5v-5h5"/>'},
 gap:{name:"If there's a gap ahead",c:"#c0b2ff",box:1,ic:'<path d="M3 9h6v11M21 9h-6v11M12 3v2"/>'}};
const TK_PAINT=["#ff6a3d","#7fd6e8","#e6c95a","#a5d66f","#d59be0"];
// map: number = height, dot = gap. seeds: [x,y,high]. sol: one good answer in short code
const TK_LV=[
{t:"First steps",m:["0000"],go:[3,0],use:"walk",sol:"w3",tip:"Tap Walk to add it. Use + to walk further, then press Run."},
{t:"Round the corner",m:["000","..0","..0"],go:[2,2],use:"walk turn",sol:"w2 r w2",tip:"Walk to the corner, turn right, then walk again."},
{t:"Out of reach",m:["00000"],seeds:[[2,0,1]],go:[4,0],use:"walk turn jump",sol:"w2 j w2",tip:"The seed floats above the third tile. Stop under it and jump."},
{t:"Both at once",m:["00.00"],go:[4,0],use:"walk jump together",sol:"w1 T[w2 j] w1",tip:"Put Walk 2 and Jump inside Together. Tock leaps over the gap."},
{t:"The stairs",m:["0123"],go:[3,0],use:"walk jump together repeat",sol:"R3[T[w1 j]]",tip:"Walking into a step doesn't work. Walk 1 and Jump together climbs it. Repeat saves blocks."},
{t:"Around the pond",m:["0000","0..0","0..0","0000"],seeds:[[3,0],[3,3],[0,3]],go:[0,1],use:"walk turn jump together repeat",sol:"R4[w3 r]",tip:"Every side is the same: walk 3, turn right. How many sides are there?"},
{t:"Leap and turn",m:["0.0","...","0.0"],seeds:[[2,0],[2,2]],go:[0,2],use:"walk turn jump together repeat",sol:"R3[T[w2 j r]]",tip:"Try all three at once: Walk 2, Jump and Turn inside one Together block."},
{t:"Zigzag",m:["00...",".00..","..00.","...00","....0"],seeds:[[2,2]],go:[4,4],use:"walk turn jump together repeat",sol:"R4[T[w1 r] T[w1 l]]",tip:"Walk and turn right, then walk and turn left. Look for the pattern."},
{t:"Seeds in the sky",m:["0.0.0.0"],seeds:[[1,0,1],[3,0,1],[5,0,1]],go:[6,0],use:"walk turn jump together repeat",sol:"R3[T[w2 j]]",tip:"Tock grabs seeds in the middle of a long leap."},
{t:"The tower",m:["012","..3",".54"],go:[1,2],use:"walk turn jump together repeat",sol:"R3[R2[T[w1 j]] r]",tip:"Climb two steps, turn right, climb two more. You can put a Repeat inside a Repeat."},
{t:"Tock decides",m:["000.00.0.000"],go:[11,0],use:"walk turn jump together repeat gap",sol:"R8[G[T[w2 j]|w1]]",tip:"The gaps aren't even. Let Tock check: if there's a gap, leap. If not, walk 1."},
{t:"Grand tour",m:["00.01","....2","....0",".....","00.00"],seeds:[[2,0,1],[4,1],[4,3,1],[2,4,1]],go:[0,4],use:"walk turn jump together repeat gap",sol:"w1 T[w2 j] T[w1 j r] T[w1 j] w1 T[w2 j r] w1 T[w2 j] w1",tip:"Build it one part at a time and press Run often to see how far you get."},
{t:"Free garden",free:1,m:["0000000","0000000","0011100","0012100","0011100","0000000","0000000"],s:[0,6,0],use:"walk turn jump wait paint together repeat gap",sol:"R3[p1 w1 p2 w1] l R3[p3 w1 p4 w1] j",tip:"No goal here. Paint tiles, climb the hill and invent a dance."}];
let tkId=1;const tkNode=(t,n)=>{const o={id:tkId++,t};if(TK[t].n)o.n=n||TK[t].n;if(TK[t].box)o.kids=[];if(t==="gap")o.other=[];return o};
function tkParse(s){const k=s.match(/[a-zA-Z]\d*|[[\]|]/g)||[];let i=0;const T={w:"walk",j:"jump",r:"turn",l:"turn",x:"wait",p:"paint",T:"together",R:"repeat",G:"gap"};
  const list=()=>{const L=[];while(i<k.length&&k[i]!=="]"&&k[i]!=="|"){const q=k[i++],o=tkNode(T[q[0]],+q.slice(1)||0);if(q[0]==="r")o.n=1;if(q[0]==="l")o.n=-1;if(o.kids){i++;o.kids=list();if(k[i]==="|"){i++;o.other=list()}i++}L.push(o)}return L};return list()}
const tkCount=L=>L.reduce((s,o)=>s+1+tkCount(o.kids||[])+tkCount(o.other||[]),0);
// Work out the whole run first, then the screen plays it back
function tkRun(lv,prog){
  const H=(x,y)=>{const c=(lv.m[y]||"")[x];return c===undefined||c==="."?null:+c},V=[[1,0],[0,1],[-1,0],[0,-1]];const[sx,sy,sd]=lv.s||[0,0,0];
  let x=sx,y=sy,d=sd,over=null,left=new Set((lv.seeds||[]).map((_,i)=>i)),segs=[];
  const grab=(a,b,hi)=>(lv.seeds||[]).flatMap(([p,q,h],i)=>left.has(i)&&p===a&&q===b&&!!h===hi&&left.delete(i)?[i]:[]);
  const seg=o=>{segs.push(o);if(segs.length>600)over={why:"That program is very long. Try smaller repeats."}};
  const check=()=>{if(!lv.free&&x===lv.go[0]&&y===lv.go[1]&&!left.size)over={win:1}};
  function act(list,id){let w=0,j=false,r=0,t=0;for(const o of list){if(o.t==="walk")w+=o.n;if(o.t==="jump")j=true;if(o.t==="turn")r+=o.n;if(o.t==="wait")t+=o.n;if(o.t==="paint")seg({k:"paint",id,x,y,n:o.n,dur:.12})}
    const leap=j&&w?Math.min(w,2):0,moves=(leap?[leap]:[]).concat(Array(w-leap).fill(1)),n=Math.max(1,moves.length),[vx,vy]=V[d],d0=d;
    if(!w&&!j&&!r&&!t)return;
    if(!w){const g=j?grab(x,y,true):[];seg({k:j?"hop":"stay",id,from:[x,y,H(x,y)],to:[x,y,H(x,y)],d0,d1:d0+r,dur:Math.max(j?.62:r?.42:0,t*.6),got:g});d=((d+r)%4+4)%4;return}
    moves.forEach((m,i)=>{if(over)return;const z=H(x,y),a=x+vx*m,b=y+vy*m,h=H(a,b),jump=leap&&i===0,o={k:jump?"leap":"walk",id,from:[x,y,z],to:[a,b,h],d0:d0+r*i/n,d1:d0+r*(i+1)/n,dur:jump?.5+.16*m:.44,got:[]};
      const mid=jump&&m===2?H(x+vx,y+vy):null;
      if(mid!==null&&mid>z+1||h!==null&&h>z+(jump?1:0)){o.k="bump";o.to=[x,y,z];o.v=[vx,vy];seg(o);over={why:jump?"That wall is too high to jump.":"That step is too high to walk up. Put Walk and Jump in a Together block."};return}
      if(jump&&m===2)o.got.push(...grab(x+vx,y+vy,true));
      if(h===null){o.fall=1;o.to[2]=z;seg(o);over={why:jump?"Tock jumped, but missed the ground. Check how far the leap goes.":"Tock walked into a gap. Leap over it with Walk and Jump together."};return}
      x=a;y=b;o.got.push(...grab(x,y,false));seg(o);check()});d=((d+r)%4+4)%4}
  function list(L){for(const o of L){if(over)return;if(o.t==="repeat"){for(let i=0;i<o.n&&!over;i++){const c=segs.length;list(o.kids);if(segs.length===c)break}}else if(o.t==="gap")list(H(x+V[d][0],y+V[d][1])===null?o.kids:o.other);else if(o.t==="together")act(o.kids,o.id);else act([o],o.id)}}
  check();over=null;list(prog);
  if(!over)over=lv.free?{done:1}:{why:left.size?"Tock hasn't collected every seed yet.":"Tock stopped before the door. Add more blocks."};
  return{segs,...over}}
function coder(root,_,g){
  let li=clamp(+store.get("tk_level",0)||0,0,TK_LV.length-1),lv,prog,sel,undo=[],run=null,raf,last=0,dead=false,fast=store.get("tk_fast","0")==="1",tips=0,paint={},seeds,bot,parts=[],status="";
  let done;try{done=JSON.parse(store.get("tk_done","{}"))}catch{done={}}
  root.innerHTML=`<div class="tk"><div class="tk-top"><div class="tk-lv"></div><div class="tk-stage"><canvas></canvas><p class="tk-msg" aria-live="polite"></p></div>
   <div class="tk-bar"><button class="btn" data-a="run">Run</button><button class="btn alt" data-a="fast"></button><button class="btn alt" data-a="undo">Undo</button><button class="btn alt" data-a="clear">Clear</button><button class="btn alt" data-a="help">Help</button></div></div>
   <div class="tk-ed"><div class="tk-pal"></div><div class="tk-prog"></div></div></div>`;
  const cv=$("canvas",root),c=cv.getContext("2d"),P=$(".tk-prog",root),pal=$(".tk-pal",root),msg=$(".tk-msg",root);let lists=[];
  const say=(t,k="")=>{msg.textContent=t;msg.className="tk-msg "+k};
  const ico=t=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">${TK[t].ic}</svg>`;
  const save=()=>store.set("tk_p"+li,JSON.stringify(prog)),mark=()=>{undo.push(JSON.stringify(prog));if(undo.length>60)undo.shift()};
  const walkAll=(L,f)=>{for(const o of L){f(o,L);walkAll(o.kids||[],f);walkAll(o.other||[],f)}},find=id=>{let r;walkAll(prog,(o,L)=>{if(o.id===id)r=[o,L]});return r};
  const load=s=>{try{prog=JSON.parse(s)||[]}catch{prog=[]}walkAll(prog,o=>o.id=tkId++);sel=prog};
  function block(o){const T=TK[o.t],num=o.t==="turn"?`<button class="tk-v" data-v="t">${o.n>0?"right":"left"}</button>`:o.t==="paint"?`<button class="tk-v" data-v="p" aria-label="Change colour" style="background:${TK_PAINT[o.n-1]}">&nbsp;</button>`:o.n?`<span class="tk-n"><button data-v="-" aria-label="Less">−</button><b>${o.n}</b><button data-v="+" aria-label="More">+</button></span>`:"";
    const L=(a,cls,lab)=>{const k=lists.push(a)-1;return`${lab?`<div class="tk-else">${lab}</div>`:""}<div class="tk-list ${cls} ${sel===a?"sel":""}" data-list="${k}">${a.map(block).join("")}<div class="tk-empty">${a.length?"":cls==="row"?"Add walk, jump and turn":"Add blocks here"}</div></div>`};
    return`<div class="tk-b ${T.box?"box":""}" data-id="${o.id}" style="--c:${T.c}"><div class="tk-h">${ico(o.t)}<span>${T.name}</span>${num}${o.t==="repeat"?"<span>times</span>":""}<button class="tk-x" data-x aria-label="Remove ${T.name}">×</button></div>${T.box?L(o.kids,o.t==="together"?"row":""):""}${o.other?L(o.other,"","Otherwise"):""}</div>`}
  function render(){lists=[prog];const target=sel===prog?"":"<button class='tk-done' data-main>Done with this block</button>";
    P.innerHTML=`<div class="tk-start">When you press Run</div><div class="tk-list main ${sel===prog?"sel":""}" data-list="0">${prog.map(block).join("")}<div class="tk-empty">${prog.length?"":"Tap a block above, or drag it here"}</div></div>${target}`;
    pal.innerHTML=lv.use.split(" ").map(t=>`<button class="tk-pb" data-pal="${t}" style="--c:${TK[t].c}">${ico(t)}${t==="gap"?"If gap":TK[t].name}</button>`).join("");$('[data-a="fast"]',root).textContent=fast?"Speed 2×":"Speed 1×"}
  const leaf=t=>!TK[t].box;
  const isRow=L=>{let r=false;walkAll(prog,o=>{if(o.t==="together"&&o.kids===L)r=true});return r};
  function put(o,L,i){if(isRow(L)&&!leaf(o.t)){say("Together holds simple blocks, like Walk, Jump and Turn.","bad");Sound.bad();return false}if(tkCount(prog)+tkCount([o])>80){say("That's the most blocks Tock can remember.","bad");return false}L.splice(i,0,o);Sound.wake();Sound.good(2);return true}
  function change(f){stop();mark();f();save();render()}
  function open(i){stop();li=i;lv=TK_LV[i];store.set("tk_level",i);undo=[];tips=0;paint={};load(store.get("tk_p"+i,"[]"));reset();fit();chips();render();say(lv.tip)}
  function chips(){$(".tk-lv",root).innerHTML=TK_LV.map((l,i)=>`<button data-l="${i}" class="${i===li?"on":""} ${done[i]?"ok":""}" aria-label="${l.free?"Free garden":"Level "+(i+1)+(done[i]?", done":"")}">${l.free?"Free":i+1}${done[i]===2?"<i></i>":""}</button>`).join("");const on=$(".tk-lv .on",root);on.parentNode.scrollLeft=on.offsetLeft-120}
  function reset(){const[x,y,d]=lv.s||[0,0,0];bot={x,y,z:+lv.m[y][x],h:0,d,p:0,a:1,sq:1};seeds=(lv.seeds||[]).map(()=>1);status=""}
  function stop(){if(run){run=null;root.querySelectorAll(".live").forEach(e=>e.classList.remove("live"));$('[data-a="run"]',root).textContent="Run"}}
  function start(){Sound.wake();if(!prog.length){say("Add a block first. Tap one of the coloured buttons.","bad");return}reset();if(lv.free)paint={};run={...tkRun(lv,prog),i:0,t:0,hold:0};say("Running");$('[data-a="run"]',root).textContent="Stop"}
  function finish(){const r=run;stop();if(r.win){const n=tkCount(prog),par=tkCount(tkParse(lv.sol)),best=n<=par;done[li]=Math.max(done[li]||0,best?2:1);store.set("tk_done",JSON.stringify(done));saveBest(g.id,Object.keys(done).length);chips();status="win";[0,4,7].forEach((q,i)=>setTimeout(()=>Sound.good(q),i*110));for(let i=0;i<50;i++)parts.push({x:rnd(-1,1),y:rnd(-2.4,-.4),l:rnd(.7,1.5),c:TK_PAINT[i%5]});
      say(best?`Solved in ${n} block${n>1?"s":""}. That's a gold star!`:`Solved in ${n} blocks. Can you do it in ${par} for a gold star?`,"good");const b=document.createElement("button");b.className="btn";b.textContent=li<TK_LV.length-1?"Next level":"Play again";b.onclick=()=>open((li+1)%TK_LV.length);msg.append(b)}
    else if(r.done)say("Finished. Change a block and run it again.","good");else{status="lost";Sound.bad();say(r.why,"bad")}}
  // ----- drawing -----
  let tw=90,ox=0,oy=0,W=0,HH=0;
  function fit(){const r=cv.getBoundingClientRect(),dpr=Math.min(devicePixelRatio||1,2);W=r.width;HH=r.height;if(!W)return;const vh=HH-58;cv.width=W*dpr;cv.height=HH*dpr;let a=1e9,b=-1e9,t=1e9,u=-1e9;lv.m.forEach((row,y)=>[...row].forEach((h,x)=>{if(h===".")return;a=Math.min(a,(x-y)/2-.5);b=Math.max(b,(x-y)/2+.5);t=Math.min(t,(x+y)/4-h*.306-1.0);u=Math.max(u,(x+y)/4+.62)}));tw=Math.min(W*.94/(b-a),vh*.95/(u-t),150);ox=W/2-(a+b)/2*tw;oy=vh/2-(t+u)/2*tw;c.setTransform(dpr,0,0,dpr,0,0)}
  const at=(x,y,z)=>[ox+(x-y)/2*tw,oy+(x+y)/4*tw-z*.306*tw];
  const sp=(n,X,Y,k=1,sy=1)=>{const s=1.5*tw/1.4142*k;stamp(c,n,X-s/2,Y-s/2*sy,s,s*sy)};
  function draw(dt){
    const gr=c.createLinearGradient(0,0,0,HH);gr.addColorStop(0,"#16323f");gr.addColorStop(1,"#3d6b70");c.fillStyle=gr;c.fillRect(0,0,W,HH);const T=performance.now()/1000;c.fillStyle="rgba(255,255,255,.05)";for(let i=0;i<6;i++){const x=((i*211+T*(5+i))%(W+260))-130,y=HH*(.15+i*.14);c.beginPath();c.ellipse(x,y,90+i*9,13+i%3*4,0,0,TAU);c.fill()}
    const cells=[];lv.m.forEach((r,y)=>[...r].forEach((h,x)=>{if(h!==".")cells.push([x,y,+h])}));const items=[];
    for(const[x,y,h]of cells)items.push([x+y,0,()=>{for(let k=0;k<=h;k++)sp("tk-tile"+(x+y)%2,...at(x,y,k));const p=paint[x+","+y];if(p){const[X,Y]=at(x,y,h),s=tw*.4;c.fillStyle=TK_PAINT[p-1];c.globalAlpha=.85;c.beginPath();c.moveTo(X,Y-s/2);c.lineTo(X+s,Y);c.lineTo(X,Y+s/2);c.lineTo(X-s,Y);c.fill();c.globalAlpha=1}}]);
    if(lv.go)items.push([lv.go[0]+lv.go[1],.5,()=>{const[X,Y]=at(...lv.go,+lv.m[lv.go[1]][lv.go[0]]),ready=seeds.every(s=>!s);c.globalAlpha=ready?1:.55;if(ready)dot(c,X,Y-tw*.3,tw*(.42+Math.sin(T*3)*.03),"rgba(127,214,232,.2)");sp("tk-door",X,Y-tw*.2755);c.globalAlpha=1}]);
    (lv.seeds||[]).forEach(([x,y,hi],i)=>{if(!seeds[i])return;const h=lv.m[y][x]==="."?0:+lv.m[y][x];items.push([x+y,.6,()=>{const[X,Y]=at(x,y,h);if(!hi||lv.m[y][x]!=="."){c.fillStyle="rgba(0,0,0,.25)";c.beginPath();c.ellipse(X,Y,tw*.09,tw*.045,0,0,TAU);c.fill()}sp("tk-seed",X,Y-tw*(.2755+(hi?.56:0)+Math.sin(T*2.6+i)*.025))}])});
    if(bot.a>0)items.push([bot.k??bot.x+bot.y,.8,()=>{const[X,Y]=at(bot.x,bot.y,bot.z);if(!bot.fall){c.fillStyle="rgba(0,0,0,.3)";c.beginPath();c.ellipse(X,Y,tw*(.17-bot.h*.05),tw*(.085-bot.h*.025),0,0,TAU);c.fill()}const i=pic("tock"),s=1.5*tw/1.4142,f=((Math.round(bot.d*2)%8)+8)%8;c.globalAlpha=bot.a;if(i.complete&&i.naturalWidth){const sy=bot.sq,Yt=Y-bot.h*tw;c.drawImage(i,f*150,bot.p*150,150,150,X-s/2*(2-sy),Yt-tw*.2755*sy-s/2*sy,s*(2-sy),s*sy)}c.globalAlpha=1}]);
    items.sort((a,b)=>a[0]-b[0]||a[1]-b[1]).forEach(i=>i[2]());
    if(status==="win"){parts=parts.filter(p=>(p.l-=dt)>0);const[X,Y]=at(bot.x,bot.y,bot.z);for(const p of parts){p.y+=dt*1.3;c.globalAlpha=Math.min(1,p.l);c.fillStyle=p.c;c.fillRect(X+p.x*tw*1.6,Y+p.y*tw*.8,8,8)}c.globalAlpha=1}}
  function step(dt){
    if(!run){if(status!=="lost"){bot.p=0;bot.sq=1+Math.sin(performance.now()/420)*.012}if(status==="win"){bot.h=Math.abs(Math.sin(performance.now()/170))*.16;bot.p=3}return}
    dt*=fast?2.4:1;const s=run.segs[run.i];if(!s){run.hold+=dt;if(run.hold>.35){const lost=!run.win&&!run.done;finish();if(lost)setTimeout(()=>{if(!dead&&!run)reset()},900)}return}
    if(!run.t)enter(s);run.t+=dt/s.dur;const t=Math.min(1,run.t);
    if(s.k!=="paint"){const e=s.k==="walk"?t:t*t*(3-2*t),[x0,y0,z0]=s.from,[x1,y1,z1]=s.to,air=s.k==="leap"||s.k==="hop";bot.x=lerp(x0,x1,e);bot.y=lerp(y0,y1,e);bot.k=Math.max(x0+y0,x1+y1);bot.z=air?lerp(z0,z1,e):z1<z0?(t<.5?z0:lerp(z0,z1,(t-.5)*2)):z0;bot.d=lerp(s.d0,s.d1,e);bot.h=air?Math.sin(t*Math.PI)*.52:s.k==="walk"?Math.abs(Math.sin(t*Math.PI*2))*.03:0;bot.p=air?(t>.06&&t<.94?3:0):s.k==="walk"||s.k==="bump"?1+Math.floor(t*4)%2:0;bot.sq=air?1+.1*Math.sin(t*Math.PI)-(t<.1||t>.9?.12:0):1;
      if(s.k==="bump"){const q=Math.sin(t*Math.PI)*.22;bot.x+=s.v[0]*q;bot.y+=s.v[1]*q}if(s.fall&&t>.6){const q=(t-.6)/.4;bot.fall=1;bot.k=s.from[0]+s.from[1];bot.z-=q*q*5;bot.a=1-q}
      if(s.got.length&&t>.5){s.got.forEach(i=>{if(seeds[i]){seeds[i]=0;Sound.good(4+i)}})}}
    if(t>=1){run.t=0;run.i++;if(!s.fall)bot.k=undefined}}
  function enter(s){if(s.k==="paint"){paint[s.x+","+s.y]=s.n;Sound.good(s.n)}else if(s.k==="leap"||s.k==="hop")Sound.tone(260,.22,"triangle",.1,0,560);else if(s.k==="walk")Sound.tick();
    root.querySelectorAll(".live").forEach(e=>e.classList.remove("live"));const e=root.querySelector(`[data-id="${s.id}"]`);if(e){e.classList.add("live");const b=e.getBoundingClientRect(),p=P.getBoundingClientRect();if(b.bottom>p.bottom||b.top<p.top)P.scrollTop+=b.top-p.top-70}}
  function frame(t){const dt=Math.min((t-last)/1000||0,.05);last=t;step(dt);draw(dt);raf=requestAnimationFrame(frame)}
  // ----- taps and dragging -----
  let drag=null;const mk=document.createElement("div");mk.className="tk-mark";
  root.onclick=e=>{const q=s=>e.target.closest(s);let b;
    if(b=q("[data-l]"))return open(+b.dataset.l);
    if(b=q("[data-a]")){const a=b.dataset.a;if(a==="run"){if(run){stop();reset();say("Stopped")}else start()}
      if(a==="fast"){fast=!fast;store.set("tk_fast",fast?"1":"0");render()}
      if(a==="undo"){if(undo.length){stop();load(undo.pop());save();render()}else say("Nothing to undo")}
      if(a==="clear"&&prog.length)change(()=>{prog=[];sel=prog});
      if(a==="help"){tips++;if(tips<2)say(lv.tip+" Tap Help again to see an answer.");else{change(()=>{prog=tkParse(lv.sol);sel=prog});reset();tips=0;say("Here's one answer. Press Run to watch it. Undo brings your blocks back.")}}return}
    if(q("[data-main]")){sel=prog;return render()}
    if(b=q("[data-x]")){const id=+b.closest(".tk-b").dataset.id;return change(()=>{const[o,L]=find(id);L.splice(L.indexOf(o),1);let ok=sel===prog;walkAll(prog,z=>{if(z.kids===sel||z.other===sel)ok=true});if(!ok)sel=prog;Sound.tick()})}
    if(b=q("[data-v]")){const[o]=find(+b.closest(".tk-b").dataset.id),v=b.dataset.v;return change(()=>{if(v==="t")o.n*=-1;else if(v==="p")o.n=o.n%5+1;else o.n=clamp(o.n+(v==="+"?1:-1),1,TK[o.t].max);Sound.wake();Sound.tick()})}
    if(b=q("[data-pal]")){stop();const o=tkNode(b.dataset.pal);mark();if(put(o,sel,sel.length)){if(o.kids)sel=o.kids;save();render();const n=root.querySelector(`[data-id="${o.id}"]`);if(n){n.classList.add("new");P.scrollTop+=n.getBoundingClientRect().bottom-P.getBoundingClientRect().bottom+60}}else undo.pop();return}
    if(b=q(".tk-b")){const f=find(+b.dataset.id),l=q("[data-list]");sel=e.target.closest(".tk-h")&&f[0].kids?f[0].kids:lists[+l.dataset.list];return render()}
    if(b=q("[data-list]")){sel=lists[+b.dataset.list];render()}};
  let eat=false;root.addEventListener("click",e=>{if(eat){eat=false;e.stopPropagation();e.preventDefault()}},true);
  const pd=e=>{eat=false;if(e.button||e.target.closest("[data-x],[data-v]"))return;const p=e.target.closest("[data-pal]"),b=e.target.closest(".tk-h");if(p)drag={pal:p.dataset.pal,el:p};else if(b)drag={id:+b.parentNode.dataset.id,el:b.parentNode};else return;drag.x=e.clientX;drag.y=e.clientY;drag.pid=e.pointerId};
  const pm=e=>{if(!drag||e.pointerId!==drag.pid)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(!drag.on){if(Math.hypot(dx,dy)<9)return;stop();drag.on=1;const r=drag.el.getBoundingClientRect(),h=drag.el.cloneNode(true);h.classList.add("tk-ghost");h.style.width=r.width+"px";h.style.left=r.left+"px";h.style.top=r.top+"px";document.body.append(h);drag.g=h;if(drag.id){drag.el.classList.add("away");drag.node=find(drag.id)[0]}else drag.node=tkNode(drag.pal);Sound.wake();Sound.tick()}
    e.preventDefault();drag.g.style.transform=`translate(${dx}px,${dy}px) rotate(2deg)`;const pr=P.getBoundingClientRect();if(e.clientY>pr.bottom-36)P.scrollTop+=9;if(e.clientY<pr.top+36)P.scrollTop-=9;
    mk.remove();drag.to=null;const u=document.elementFromPoint(e.clientX,e.clientY);if(!u||!root.contains(u))return;drag.bin=!!u.closest(".tk-pal")&&!!drag.id;let l=u.closest("[data-list]")||(u.closest(".tk-prog")&&P.querySelector('[data-list="0"]'));
    while(l&&(drag.el.contains(l)&&drag.id||l.classList.contains("row")&&!leaf(drag.node.t)))l=l.parentNode.closest("[data-list]");if(!l)return;
    const ks=[...l.children].filter(k=>k.classList.contains("tk-b")&&k!==drag.el),row=l.classList.contains("row");let i=ks.findIndex(k=>{const r=k.getBoundingClientRect();return row?e.clientY<r.top||e.clientY<r.bottom&&e.clientX<r.left+r.width/2:e.clientY<r.top+r.height/2});if(i<0)i=ks.length;drag.to=[lists[+l.dataset.list],i];mk.classList.toggle("v",row);l.insertBefore(mk,ks[i]||l.querySelector(":scope>.tk-empty"))};
  const pu=e=>{if(!drag||e.pointerId!==drag.pid)return;const d=drag;drag=null;if(!d.on)return;eat=e.type==="pointerup";setTimeout(()=>eat=false,60);mk.remove();d.g.remove();if(d.to||d.bin){mark();if(d.id){const[o,L]=find(d.id);L.splice(L.indexOf(o),1)}if(d.to){put(d.node,...d.to);sel=d.node.kids||d.to[0]}else{sel=prog;Sound.tick()}save()}render()};
  root.addEventListener("pointerdown",pd);addEventListener("pointermove",pm,{passive:false});addEventListener("pointerup",pu);addEventListener("pointercancel",pu);addEventListener("resize",fit);
  open(li);requestAnimationFrame(fit);raf=requestAnimationFrame(frame);
  return()=>{dead=true;run=null;cancelAnimationFrame(raf);root.onclick=null;removeEventListener("pointermove",pm);removeEventListener("pointerup",pu);removeEventListener("pointercancel",pu);removeEventListener("resize",fit);document.querySelectorAll(".tk-ghost").forEach(e=>e.remove())}}
