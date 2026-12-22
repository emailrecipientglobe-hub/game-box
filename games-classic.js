// Classic games, rebuilt with smoother motion and easier settings
function snake(root,_,g){return arcade(root,g,480,600,A=>{
  const S=30,NX=16,NY=20,V={up:[0,-1],down:[0,1],left:[-1,0],right:[1,0]};let b,old,dir,q,food,t,sx,sy;
  const place=()=>{do food=[rand(NX),rand(NY)];while(b.some(p=>p[0]===food[0]&&p[1]===food[1]))};
  const turn=d=>{const v=V[d];if(!v)return;const l=q[q.length-1]||dir;if(v[0]===-l[0]&&v[1]===-l[1]||v===l)return;if(q.length<3)q.push(v)};
  return{start(){b=[[7,10],[6,10],[5,10],[4,10]];old=b.map(p=>[...p]);dir=V.right;q=[];t=0;place()},key:turn,
    down(x,y){sx=x;sy=y},move(x,y,on){if(!on||sx==null)return;const dx=x-sx,dy=y-sy;if(Math.max(Math.abs(dx),Math.abs(dy))>22){turn(Math.abs(dx)>Math.abs(dy)?dx>0?"right":"left":dy>0?"down":"up");sx=x;sy=y}},
    mid:()=>DIFF==="easy"?"<small>Walls are open</small>":"",
    step(dt){t+=dt*(6.5+Math.min(A.score,40)*.06)*A.k;if(t<1)return;t-=1;if(q.length)dir=q.shift();let h=[b[0][0]+dir[0],b[0][1]+dir[1]];
      if(DIFF==="easy")h=[(h[0]+NX)%NX,(h[1]+NY)%NY];
      const eat=h[0]===food[0]&&h[1]===food[1];
      if(h[0]<0||h[1]<0||h[0]>=NX||h[1]>=NY||b.slice(0,eat?undefined:-1).some(p=>p[0]===h[0]&&p[1]===h[1])){A.shake(14);Sound.bad();b.forEach(p=>A.burst(p[0]*S+15,p[1]*S+15,"#a5d66f",3));t=0;old=b.map(p=>[...p]);return A.end("Crashed")}
      old=b.map(p=>[...p]);b.unshift(h);if(eat){old.push(old[old.length-1]);A.add(1,h[0]*S+15,h[1]*S);A.burst(h[0]*S+15,h[1]*S+15,"#ff6a3d");Sound.good(A.score);place()}else b.pop()},
    draw(c){c.fillStyle="#12171a";c.fillRect(0,0,480,600);c.fillStyle="#171d21";for(let y=0;y<NY;y++)for(let x=y%2;x<NX;x+=2)c.fillRect(x*S,y*S,S,S);
      const pu=1+Math.sin(performance.now()/200)*.1;dot(c,food[0]*S+15,food[1]*S+15,10*pu,"#ff6a3d");dot(c,food[0]*S+15,food[1]*S+15,4,"#ffd9cc");
      const mix=(o,p)=>Math.abs(o[0]-p[0])+Math.abs(o[1]-p[1])>1?p:[lerp(o[0],p[0],t),lerp(o[1],p[1],t)],n=b.length-1;
      const P=[mix(old[0],b[0]),...b.slice(1),mix(old[n]||b[n],b[n])].map(p=>[p[0]*S+15,p[1]*S+15]);P.splice(P.length-2,1);
      c.lineCap=c.lineJoin="round";c.lineWidth=21;c.strokeStyle="#a5d66f";c.beginPath();P.forEach((p,i)=>{const o=P[i-1];if(!o||Math.hypot(p[0]-o[0],p[1]-o[1])>S*1.6){c.moveTo(...p);c.lineTo(p[0]+.1,p[1])}else c.lineTo(...p)});c.stroke();
      dot(c,...P[0],13,"#d6f0b4");dot(c,P[0][0]+dir[0]*5,P[0][1]+dir[1]*5,4,"#12171a")}}})}

function game2048(root,_,g){return arcade(root,g,480,560,A=>{
  const X=c=>24+c*110,Y=r=>24+r*110,COL=["#313a43","#3f5561","#4d7480","#5b96a0","#7fd6e8","#d9c25d","#f0a04b","#ff6a3d","#e8452f","#c62f52","#93308f"];let T,undo,sx,sy,won;
  const spawn=()=>{const f=[];for(let r=0;r<4;r++)for(let c=0;c<4;c++)if(!T.some(t=>!t.dead&&t.r===r&&t.c===c))f.push([r,c]);if(!f.length)return;const[r,c]=f[rand(f.length)];T.push({r,c,x:X(c),y:Y(r),v:Math.random()<.9?2:4,s:0})};
  const at=(r,c)=>T.find(t=>!t.dead&&t.r===r&&t.c===c);
  function can(){for(let r=0;r<4;r++)for(let c=0;c<4;c++){const t=at(r,c);if(!t)return true;const a=at(r,c+1),b=at(r+1,c);if(a&&a.v===t.v||b&&b.v===t.v)return true}return false}
  function go(d){const hor=d==="left"||d==="right",rev=d==="right"||d==="down";let moved=false;const snap={s:A.score,t:T.filter(t=>!t.dead).map(t=>[t.r,t.c,t.v])};
    for(let i=0;i<4;i++){const L=T.filter(t=>!t.dead&&(hor?t.r:t.c)===i).sort((a,b)=>(hor?a.c-b.c:a.r-b.r)*(rev?-1:1));let n=0,prev=null;
      for(const t of L){const join=prev&&prev.v===t.v&&!prev.m;const k=join?n-1:n,p=rev?3-k:k;if((hor?t.c:t.r)!==p){moved=true;if(hor)t.c=p;else t.r=p}
        if(join){moved=true;t.dead=.13;prev.m=true;prev.nv=t.v*2}else{prev=t;n++}}}
    if(!moved)return;undo=snap;let gain=0;for(const t of T)if(t.m){t.v=t.nv;t.m=false;t.s=1.22;gain+=t.v;A.burst(X(t.c)+50,Y(t.r)+50,COL[Math.min(10,Math.log2(t.v)-1)],7);if(t.v===2048&&!won){won=true;A.pop("2048 reached. Keep going!",240,240)}}
    if(gain){A.add(gain);Sound.good(Math.log2(gain)|0)}else Sound.tick();spawn();if(!can())A.end("No moves left")}
  return{start(){T=[];undo=null;won=false;spawn();spawn()},key:d=>d!=="space"&&go(d),
    down(x,y){if(y>475){if(undo){A.score=undo.s;A.add(0);T=undo.t.map(([r,c,v])=>({r,c,v,x:X(c),y:Y(r),s:.8}));undo=null}return}sx=x;sy=y},
    move(x,y,on){if(!on||sx==null)return;const dx=x-sx,dy=y-sy;if(Math.max(Math.abs(dx),Math.abs(dy))>34){go(Math.abs(dx)>Math.abs(dy)?dx>0?"right":"left":dy>0?"down":"up");sx=null}},up(){sx=null},
    step(){},
    draw(c){c.fillStyle="#12171a";c.fillRect(0,0,480,560);c.fillStyle="#1c2227";for(let r=0;r<4;r++)for(let q=0;q<4;q++){rr(c,X(q),Y(r),102,102,6);c.fill()}
      T=T.filter(t=>!t.dead||(t.dead-=.016)>0);for(const t of[...T].sort((a,b)=>!!b.dead-!!a.dead)){t.x+=(X(t.c)-t.x)*.34;t.y+=(Y(t.r)-t.y)*.34;t.s+=(1-t.s)*.2;const w=102*t.s;c.fillStyle=COL[Math.min(10,Math.log2(t.v)-1)];rr(c,t.x+51-w/2,t.y+51-w/2,w,w,6);c.fill();text(c,t.v,t.x+51,t.y+53,(t.v>999?36:46)*t.s,"#fff")}
      c.fillStyle=undo?"#323a43":"#1c2227";rr(c,170,484,140,52,4);c.fill();text(c,"Undo",240,511,23,undo?"#eef1f3":"#5d6770")}}})}

function bricks(root,_,g){return arcade(root,g,480,600,A=>{
  let px,tx,pw,balls,wall,lvl,drops,keys,wide;const COL=["#ff6a3d","#f0a04b","#d9c25d","#7fd6e8","#5b96a0","#a5d66f"];
  // Own layouts: diamond, towers, chevron, gate
  const L=[(r,c)=>Math.abs(c-3.5)+Math.abs(r-2.5)<4.2,(r,c)=>c%3!==2||r===5,(r,c)=>Math.abs(c-3.5)<=r+.6&&Math.abs(c-3.5)>r-3,(r,c)=>r===0||r===5||c<2||c>5];
  const build=()=>{wall=[];for(let r=0;r<6;r++)for(let c=0;c<8;c++)if(L[lvl%4](r,c))wall.push({x:12+c*57.5,y:54+r*27,r,s:0,d:(r+c)*.04});serve()};
  const serve=()=>{balls=[{x:px,y:536,vx:0,vy:0,stuck:true,tr:[]}];drops=[]};
  return{start(){lvl=0;px=tx=240;wide=0;keys={};A.setLives({easy:5,normal:3,hard:2}[DIFF]);pw={easy:128,normal:96,hard:74}[DIFF];build()},
    down(x){tx=x;for(const b of balls)if(b.stuck){b.stuck=false;const s=330*A.k;b.vx=s*.35*(Math.random()<.5?-1:1);b.vy=-s;Sound.good(2)}},move(x){tx=x},
    key(d){if(d==="space")this.down(tx);keys[d]=1},keyup(d){keys[d]=0},
    step(dt){if(keys.left)tx-=560*dt;if(keys.right)tx+=560*dt;wide=Math.max(0,wide-dt);const w=pw*(wide?1.45:1);tx=clamp(tx,w/2,480-w/2);px=clamp(lerp(px,tx,1-Math.exp(-22*dt)),w/2,480-w/2);
      for(const b of wall){b.d-=dt;if(b.d<0)b.s=lerp(b.s,1,.2)}
      for(const b of balls){if(b.stuck){b.x=px;continue}b.tr.push([b.x,b.y]);if(b.tr.length>12)b.tr.shift();b.x+=b.vx*dt;b.y+=b.vy*dt;
        if(b.x<8)b.vx=Math.abs(b.vx),b.x=8;if(b.x>472)b.vx=-Math.abs(b.vx),b.x=472;if(b.y<8)b.vy=Math.abs(b.vy),b.y=8;
        if(b.vy>0&&b.y>540&&b.y<568&&Math.abs(b.x-px)<w/2+8){const a=clamp((b.x-px)/(w/2),-1,1)*1.05,s=Math.min(Math.hypot(b.vx,b.vy)*1.015,560*A.k);b.vx=Math.sin(a)*s;b.vy=-Math.cos(a)*s;b.y=540;Sound.tick()}
        for(const k of wall)if(b.x+8>k.x&&b.x-8<k.x+53&&b.y+8>k.y&&b.y-8<k.y+22){k.gone=1;const ox=Math.min(b.x+8-k.x,k.x+61-b.x),oy=Math.min(b.y+8-k.y,k.y+30-b.y);if(ox<oy)b.vx*=-1;else b.vy*=-1;A.add(10);A.burst(k.x+26,k.y+11,COL[k.r],12);Sound.good(5-k.r);if(Math.random()<.14)drops.push({x:k.x+26,y:k.y,t:Math.random()<.5?"W":"2"});break}}
      wall=wall.filter(k=>!k.gone);
      for(const d of drops){d.y+=130*dt;if(d.y>540&&d.y<570&&Math.abs(d.x-px)<w/2+14){d.y=999;Sound.good(7);if(d.t==="W"){wide=12;A.pop("Wide paddle",px,510)}else{const b=balls.find(b=>!b.stuck);if(b)balls.push({x:b.x,y:b.y,vx:-b.vx||120,vy:-Math.abs(b.vy),tr:[]});A.pop("Extra ball",px,510)}}}
      drops=drops.filter(d=>d.y<620);balls=balls.filter(b=>b.y<620);if(!balls.length){A.lose();if(A.lives>0)serve()}
      if(!wall.length){lvl++;A.add(100,240,300);A.pop("Level "+(lvl+1),240,250);build()}},
    draw(c){c.fillStyle="#12171a";c.fillRect(0,0,480,600);for(const k of wall){c.globalAlpha=k.s;c.fillStyle=COL[k.r];const s=k.s;rr(c,k.x+26-26*s,k.y+11-11*s,53*s,22*s,3);c.fill()}c.globalAlpha=1;
      const w=pw*(wide?1.45:1);c.fillStyle=wide?"#2f86b3":"#eef1f3";rr(c,px-w/2,548,w,13,3);c.fill();
      for(const b of balls){b.tr.forEach((p,i)=>{c.globalAlpha=i/30;dot(c,...p,i*.6,"#ff6a3d")});c.globalAlpha=1;dot(c,b.x,b.y,8,"#fff");if(b.stuck)text(c,"Tap to launch",240,420,26,"#9aa5af")}
      for(const d of drops){c.fillStyle="#eef1f3";rr(c,d.x-15,d.y-12,30,24,3);c.fill();text(c,d.t,d.x,d.y+1,18,"#101316")}}}})}

function ticTacToe(root,room,g){
  root.innerHTML=`<div class="info"><span id="inf"></span></div>${room?"":`<div style="text-align:center"><div class="seg"><button id="cpu" class="on">Computer</button><button id="two">Two players</button></div></div>`}<div class="board ttt"></div><p class="msg"></p><div style="text-align:center"><button class="btn" id="new">New round</button></div>`;
  const L=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]],B=$(".board",root),msg=$(".msg",root);
  const SV={X:`<svg viewBox="0 0 100 100"><path stroke="#ff6a3d" d="M10 10 90 90M90 10 10 90"/></svg>`,O:`<svg viewBox="0 0 100 100"><path stroke="#2f86b3" d="M50 10a40 40 0 1 1-.1 0"/></svg>`};
  const cells=[...Array(9)].map((_,i)=>{const b=document.createElement("button");b.setAttribute("aria-label","Square "+(i+1));b.onclick=()=>play(i);B.append(b);return b});
  let b,turn,over,wl,cpu=!room,wins={X:0,O:0,draw:0},peers=room?room.peers:2,tm;const me=room?(room.host?"X":"O"):null;
  const winner=d=>{for(const l of L)if(d[l[0]]&&d[l[0]]===d[l[1]]&&d[l[0]]===d[l[2]])return{who:d[l[0]],l};return d.every(Boolean)?{who:"draw",l:[]}:null};
  function mm(d,p){const w=winner(d);if(w)return{s:w.who==="O"?1:w.who==="X"?-1:0};let best;for(let i=0;i<9;i++)if(!d[i]){d[i]=p;const r=mm(d,p==="O"?"X":"O");d[i]="";if(!best||(p==="O"?r.s>best.s:r.s<best.s))best={s:r.s,i}}return best}
  function reset(){clearTimeout(tm);b=Array(9).fill("");turn="X";over=false;wl=[];cells.forEach(e=>{e.innerHTML="";e.className=""});say()}
  function play(i){Sound.wake();if(over||b[i])return;if(room){if(peers<2||turn!==me)return;place(i);room.send({t:"move",i,mark:me});return}if(cpu&&turn==="O")return;place(i);if(!over&&cpu)tm=setTimeout(()=>{const e=b.map((v,i)=>v?-1:i).filter(i=>i>=0);place(Math.random()<{easy:.55,normal:.2,hard:0}[DIFF]?e[rand(e.length)]:mm([...b],"O").i)},450)}
  function place(i){b[i]=turn;cells[i].innerHTML=SV[turn];Sound.good(turn==="X"?0:3);const w=winner(b);if(w){over=true;wins[w.who]++;w.l.forEach(k=>cells[k].classList.add("win"));wl=w}else turn=turn==="X"?"O":"X";say()}
  function say(){let t;if(room){const th=me==="X"?"O":"X";$("#inf",root).textContent=`Room ${room.code}. You ${wins[me]}, friend ${wins[th]}, draws ${wins.draw}`;t=peers<2?`Waiting for your friend. Code: ${room.code}`:over?(wl.who==="draw"?"It's a draw":wl.who===me?"You win!":"Your friend wins"):turn===me?`Your turn (${me})`:"Your friend's turn"}
    else{$("#inf",root).textContent=`X ${wins.X}, O ${wins.O}, draws ${wins.draw}`;t=over?(wl.who==="draw"?"It's a draw":wl.who+" wins!"):cpu&&turn==="O"?"Computer is thinking":turn+"'s turn"}msg.textContent=t}
  $("#new",root).onclick=()=>{reset();if(room)room.send({t:"reset"})};
  if(room){room.onMsg=m=>{if(m.t==="move"&&!over&&!b[m.i]&&m.mark===turn&&m.mark!==me)place(m.i);if(m.t==="reset")reset()};room.onPeers=n=>{const j=n>1&&peers<2;peers=n;if(j&&room.host){reset();room.send({t:"reset"})}say()}}
  else{const mode=v=>{cpu=v;$("#cpu",root).classList.toggle("on",v);$("#two",root).classList.toggle("on",!v);wins={X:0,O:0,draw:0};reset()};$("#cpu",root).onclick=()=>mode(true);$("#two",root).onclick=()=>mode(false)}
  reset();return()=>clearTimeout(tm)}

function memory(root,_,g){
  root.innerHTML=`<div class="info"><span id="inf"></span></div><div class="board mem"></div><p class="msg"></p><div style="text-align:center"><button class="btn" id="new">New game</button></div>`;
  const SH=[["#ff6a3d","M50 5 95 90H5z"],["#23788a","M8 8h84v84H8z"],["#93308f","M50 2 98 50 50 98 2 50z"],["#4d7a22","M50 6a44 44 0 1 1-.1 0"],["#b38a00","M35 5h30v30h30v30H65v30H35V65H5V35h30z"],["#c62f52","M5 30 50 5l45 25v40L50 95 5 70z"],["#3657b0","M5 20h90L70 50l25 30H5l25-30z"],["#20262c","M50 6a44 44 0 1 0 44 44H50z"]];
  const B=$(".board",root),msg=$(".msg",root);let first,lock,moves,found,tm=[];
  const inf=()=>$("#inf",root).textContent=`Moves ${moves}. Best ${getBest("memory")||"none yet"}`;
  function reset(){tm.forEach(clearTimeout);tm=[];B.innerHTML="";first=null;lock=false;moves=found=0;const cards=[];shuffle([...SH.keys(),...SH.keys()]).forEach((k,i)=>{const e=document.createElement("button");e.setAttribute("aria-label","Card "+(i+1));e.innerHTML=`<span class="f"></span><span class="b"><svg viewBox="0 0 100 100"><path fill="${SH[k][0]}" d="${SH[k][1]}"/></svg></span>`;const o={k,e};e.onclick=()=>flip(o);B.append(e);cards.push(o)});
    const look={easy:2600,normal:1100,hard:0}[DIFF];if(look){lock=true;msg.textContent="Take a look and remember";tm.push(setTimeout(()=>cards.forEach(o=>o.e.classList.add("open")),60),setTimeout(()=>{cards.forEach(o=>o.e.classList.remove("open"));lock=false;msg.textContent="Now find the pairs"},look))}else msg.textContent="Find the pairs";inf()}
  function flip(o){Sound.wake();if(lock||o.done||o===first)return;o.e.classList.add("open");Sound.tick();if(!first){first=o;return}moves++;const a=first;first=null;
    if(a.k===o.k){a.done=o.done=true;found++;Sound.good(found);tm.push(setTimeout(()=>[a,o].forEach(x=>x.e.classList.add("done")),250));if(found===8){saveBest("memory",moves,true);msg.textContent=`All pairs found in ${moves} moves!`}}
    else{lock=true;tm.push(setTimeout(()=>{a.e.classList.remove("open");o.e.classList.remove("open");lock=false},850))}inf()}
  $("#new",root).onclick=reset;reset();return()=>tm.forEach(clearTimeout)}

function targets(root,room,g){
  root.innerHTML=`<div class="info"><span id="inf"></span></div><div class="board pads"></div><p class="msg"></p><div style="text-align:center"><button class="btn" id="go">Start</button></div>`;
  const msg=$(".msg",root),P=[...Array(9)].map((_,i)=>{const b=document.createElement("button");b.innerHTML="<i></i>";b.setAttribute("aria-label","Pad "+(i+1));b.onpointerdown=()=>hit(i);$(".board",root).append(b);return b});
  let up=-1,score=0,left=30,pt,ck=null,peers=room?room.peers:1,fs=0,mine=null,theirs=null;
  const inf=()=>$("#inf",root).textContent=room?`Room ${room.code}. You ${score}, friend ${fs}. ${left} seconds`:`Score ${score}. ${left} seconds. Best ${getBest("whack")||0}`;
  const hide=()=>{if(up>=0)P[up].classList.remove("up");up=-1};
  function pop(){hide();up=rand(9);P[up].classList.add("up");pt=setTimeout(pop,Math.max(520,({easy:1350,normal:1050,hard:800}[room?"normal":DIFF])-score*12))}
  function stop(){clearInterval(ck);clearTimeout(pt);ck=null}
  function start(){stop();score=fs=0;left=30;mine=theirs=null;msg.textContent="Go!";$("#go",root).textContent="Restart";inf();ck=setInterval(()=>{left--;inf();if(left<=0){stop();hide();if(room){mine=score;room.send({t:"final",s:score});res()}else{saveBest("whack",score);msg.textContent=`Time's up. You hit ${score}`;inf()}}},1000);pop()}
  function hit(i){if(i!==up||!ck)return;score++;hide();P[i].classList.remove("hit");void P[i].offsetWidth;P[i].classList.add("hit");Sound.good(score);inf();if(room)room.send({t:"score",s:score});clearTimeout(pt);pt=setTimeout(pop,180)}
  function res(){if(mine===null)return;msg.textContent=theirs===null?"Waiting for your friend's score":mine>theirs?`You win, ${mine} to ${theirs}!`:mine<theirs?`Your friend wins, ${theirs} to ${mine}`:`A tie at ${mine}`}
  const wait=()=>{if(!ck)msg.textContent=peers<2?`Waiting for your friend. Code: ${room.code}`:"Your friend is here. Press Start"};
  $("#go",root).onclick=()=>{Sound.wake();if(room){if(peers<2)return;room.send({t:"start"})}start()};
  if(room){room.onMsg=m=>{if(m.t==="start")start();if(m.t==="score"){fs=m.s;inf()}if(m.t==="final"){fs=theirs=m.s;inf();res()}};room.onPeers=n=>{peers=n;wait()};wait()}else msg.textContent="Hit each target before it closes";
  inf();return stop}
