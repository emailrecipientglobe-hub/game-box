// Game Box originals

// BEACON: turn a lighthouse beam to burn away the dark
function beacon(root,_,g){return arcade(root,g,480,600,A=>{
  let X=A.W/2,Y=A.H/2,ang,aim,E,wave,left,sp,w,pow,twin,slow,keys,rest;
  const next=()=>{wave++;left=5+wave*3;sp=1;A.pop("Wave "+wave,X,Y-130);Sound.sfx("bell",{vol:.6})};
  return{bg:"#0a1218",resize(){X=A.W/2;Y=A.H/2},start(){X=A.W/2;Y=A.H/2;ang=aim=-Math.PI/2;E=[];wave=0;w={easy:.34,normal:.27,hard:.21}[DIFF];pow=1;twin=false;slow=1;keys={};rest=0;A.setLives({easy:6,normal:4,hard:3}[DIFF]);next()},
    down(x,y){aim=Math.atan2(y-Y,x-X)},move(x,y){aim=Math.atan2(y-Y,x-X)},key(d){keys[d]=1},keyup(d){keys[d]=0},
    step(dt){if(keys.left)aim-=3.4*dt;if(keys.right)aim+=3.4*dt;let d=((aim-ang)%TAU+TAU*1.5)%TAU-Math.PI;ang+=d*(1-Math.exp(-13*dt));
      sp-=dt;if(left>0&&sp<0){left--;sp=Math.max(.35,1.5-wave*.09)/A.k;const a=rnd(0,TAU),big=wave>2&&Math.random()<.2;E.push({a,d:300,h:big?2.4:1,m:big?2.4:1,r:big?24:15,v:(big?26:38)+wave*2,o:rnd(0,9)})}
      for(const e of E){e.d-=e.v*A.k*slow*dt;e.a+=Math.sin(A.time*1.4+e.o)*.12*dt;e.lit=[0,...(twin?[Math.PI]:[])].some(o=>Math.abs(((e.a-ang-o)%TAU+TAU*1.5)%TAU-Math.PI)<w);
        if(e.lit){e.h-=dt*2.6*pow}const x=X+Math.cos(e.a)*e.d,y=Y+Math.sin(e.a)*e.d;if(e.h<=0){e.x=1;A.add(e.m>1?3:1,x,y);A.burst(x,y,"#ffd27a",16);Sound.good(rand(5))}else if(e.d<46){e.x=1;A.burst(x,y,"#7b6cf0",20);A.lose("The light went out")}}
      E=E.filter(e=>!e.x);
      if(!left&&!E.length&&A.lives>0){const o=shuffle([{name:"Wider beam",text:"Covers more of the sea",f(){w*=1.25}},{name:"Hotter beam",text:"Burns shadows faster",f(){pow*=1.4}},{name:"Thick fog",text:"Shadows move slower",f(){slow*=.86}},...(twin?[]:[{name:"Second beam",text:"Shines out the back too",f(){twin=true}}]),...(A.lives<A.max?[{name:"Repair",text:"Win back one life",f(){A.lives++}}]:[])]).slice(0,3);A.choose("Wave "+wave+" clear",o,x=>{x.f();next()})}},
    draw(c){const bg=c.createRadialGradient(X,Y,20,X,Y,460);bg.addColorStop(0,"#1b3a4a");bg.addColorStop(1,"#0a1218");fillV(c,A,bg);c.strokeStyle="rgba(127,214,232,.09)";c.lineWidth=2;for(let i=1;i<8;i++){c.beginPath();c.arc(X,Y,(i*55+A.time*9)%400,0,TAU);c.stroke()}
      for(const o of[0,...(twin?[Math.PI]:[])]){const gr=c.createRadialGradient(X,Y,10,X,Y,390);gr.addColorStop(0,"rgba(255,226,150,.85)");gr.addColorStop(1,"rgba(255,190,90,.05)");c.fillStyle=gr;c.beginPath();c.moveTo(X,Y);c.arc(X,Y,400,ang+o-w,ang+o+w);c.fill()}
      for(const e of E){const x=X+Math.cos(e.a)*e.d,y=Y+Math.sin(e.a)*e.d,n=e.m>1?9:7;c.globalAlpha=clamp((302-e.d)/45,0,1);c.fillStyle=e.lit?"#a493ff":"#3d3472";c.beginPath();for(let i=0;i<n*2;i++){const a=i/n*Math.PI+A.time+e.o,r=e.r*(i%2?.55:1)*(.55+.45*e.h/e.m);c.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r)}c.fill();dot(c,x,y,3,"#fff")}c.globalAlpha=1;
      stamp(c,"beacon",X-62,Y-62,124,124);dot(c,X,Y,15+Math.sin(A.time*5)*2,"rgba(255,200,100,.35)");dot(c,X,Y,7,"#ffe6ab")}}},{p:[480,560],l:[480,470],max:2.6})}

// NIGHT COURIER: pick up parcels, then bank them at a green dock
function courier(root,_,g){return arcade(root,g,480,600,A=>{
  let lane,x,O,sp,next,dist,load,safe,sx,CX=240,HZ=210,BT=560;const P=z=>1/(1+z*.052),pos=(l,z)=>{const p=P(z);return[CX+l*150*p,HZ+(BT-HZ)*p,p]},fitR=()=>{CX=A.W/2;HZ=A.H*.35;BT=A.H-40};
  const go=d=>{const n=clamp(lane+d,-1,1);if(n!==lane){lane=n;Sound.sfx("arrow",{vol:.5})}};
  function row(){const free=rand(3)-1,r=Math.random();for(const l of[-1,0,1]){if(l===free){if(load&&(r<.3||load>4))O.push({l,z:95,t:"dock"});else if(r<.85)O.push({l,z:95,t:"box"})}else if(Math.random()<{easy:.42,normal:.6,hard:.78}[DIFF])O.push({l,z:95,t:"car",c:"van"+(1+rand(3))})}}
  return{bg:"#161b1e",resize:fitR,start(){fitR();lane=0;x=0;O=[];sp=27*A.k;next=0;dist=0;load=0;safe=0;A.setLives({easy:5,normal:3,hard:2}[DIFF])},
    down(px){sx=px;go(px<CX?-1:1)},key(d){if(d==="left")go(-1);if(d==="right")go(1)},
    step(dt){sp=Math.min(sp+dt*.3,54*A.k);dist+=sp*dt;safe=Math.max(0,safe-dt);x=lerp(x,lane,1-Math.exp(-13*dt));next-=sp*dt;if(next<0){row();next=30}
      for(const o of O){o.z-=sp*dt;if(!o.done&&o.z<1.5&&o.z>-2.5&&Math.abs(o.l-x)<.5){if(o.t==="car"){if(safe)continue;o.done=1;safe=1.4;load=0;A.burst(CX+x*150,BT-40,"#ff6a3d",26);Sound.sfx("boom2");A.lose("Van wrecked")}else if(o.t==="box"){o.done=1;load=Math.min(9,load+1);A.pop("Parcel "+load,CX+x*150,BT-90);Sound.good(load)}else{o.done=1;const n=load*load*10;if(n){A.add(n,CX+x*150,BT-110);A.burst(CX+x*150,BT-60,"#a5d66f",26);Sound.sfx("coins",{vol:.8})}load=0}}}
      O=O.filter(o=>o.z>-4)},
    draw(c){const s=c.createLinearGradient(0,0,0,HZ);s.addColorStop(0,"#0c1524");s.addColorStop(1,"#c2573a");c.fillStyle=s;const V=A.V,VW=V.r-V.l;c.fillRect(V.l-20,V.t-20,VW+40,HZ-V.t+20);for(let i=0;i<VW/42+3;i++){const h=40+(i*53%85),bx=V.l+i*42-40-x*12;c.fillStyle="#10161d";c.fillRect(bx,HZ-h,36,h);c.fillStyle="#e8b25b";for(let j=0;j<h/16-1;j++)if((i*7+j*3)%4)c.fillRect(bx+6+(i+j)%3*9,HZ-h+8+j*15,4,6)}
      c.fillStyle="#161b1e";c.fillRect(V.l-20,HZ,VW+40,V.b-HZ+20);const re=4+286*(V.b-HZ)/(A.H-HZ);c.fillStyle="#262c32";c.beginPath();c.moveTo(CX-4,HZ);c.lineTo(CX+4,HZ);c.lineTo(CX+re,V.b);c.lineTo(CX-re,V.b);c.fill();
      c.fillStyle="#77828b";for(let z=(8-dist%8);z<100;z+=8)for(const l of[-.5,.5]){const a=pos(l,z),b=pos(l,z+3);c.beginPath();c.moveTo(a[0]-3*a[2],a[1]);c.lineTo(a[0]+3*a[2],a[1]);c.lineTo(b[0]+3*b[2],b[1]);c.lineTo(b[0]-3*b[2],b[1]);c.fill()}
      const van=(X,Y,p,n)=>{const i=pic(n),w=104*p,h=w*(i.naturalHeight/i.naturalWidth||1.3);c.fillStyle="rgba(0,0,0,.45)";c.beginPath();c.ellipse(X,Y-3*p,56*p,10*p,0,0,TAU);c.fill();stamp(c,n,X-w/2,Y-h+4*p,w,h)};
      for(const o of[...O].sort((a,b)=>b.z-a.z)){if(o.done&&o.t!=="car"||o.z<-3)continue;const[X,Y,p]=pos(o.l,o.z);if(o.t==="car")van(X,Y,p,o.c);else if(o.t==="box"){const b=Math.sin(A.time*5)*5*p;c.fillStyle="#d99a55";c.fillRect(X-23*p,Y-50*p+b,46*p,38*p);c.fillStyle="#fff";c.fillRect(X-4*p,Y-50*p+b,8*p,38*p)}else{c.strokeStyle="#a5d66f";c.lineWidth=9*p;c.strokeRect(X-60*p,Y-110*p,120*p,110*p);c.fillStyle="rgba(165,214,111,.25)";c.fillRect(X-60*p,Y-110*p,120*p,110*p);if(p>.2)text(c,"DOCK",X,Y-128*p,28*p,"#a5d66f")}}
      if(!safe||Math.sin(A.time*30)>0){c.save();c.translate(CX+x*150,BT);c.rotate((lane-x)*.13);van(0,0,1,"van");c.restore()}
      text(c,load?`${load} parcel${load>1?"s":""} on board. Bank ${load*load*10} at a dock`:"Pick up parcels",CX,28,21)}}},{p:[480,560],l:[620,470]})}

// LIGHTPATH: turn mirrors to lead light to the crystal
const LP_D=[[1,0],[0,1],[-1,0],[0,-1]], lpTurn=(d,m)=>m?[1,0,3,2][d]:[3,2,1,0][d]; // m=1 is "\", m=0 is "/"
function lpTrace(n,sy,M,t){let x=0,y=sy,d=0;const pts=[[-1,sy]];for(let i=0;i<200;i++){if(x<0||y<0||x>=n||y>=n){pts.push([x,y]);return{pts,hit:false}}if(x===t[0]&&y===t[1]){pts.push([x,y]);return{pts,hit:true}}const m=M.find(m=>m.x===x&&m.y===y);if(m){pts.push([x,y]);d=lpTurn(d,m.m)}x+=LP_D[d][0];y+=LP_D[d][1]}return{pts,hit:false}}
function lpMake(level){const n=Math.min(5+Math.floor(level/4),7),want=Math.min(1+Math.ceil(level/2),7);
  for(let tr=0;;tr++){const k=tr>400?1:want,sy=rand(n),used=new Set(),M=[];let x=0,y=sy,d=0,ok=true,first=true;
    for(let s=0;s<=k&&ok;s++){const len=1+rand(3);for(let i=0;i<len;i++){if(!(first&&i===0)){x+=LP_D[d][0];y+=LP_D[d][1]}if(x<0||y<0||x>=n||y>=n||M.some(m=>m.x===x&&m.y===y)){ok=false;break}if(i<len-1)used.add(x+","+y)}first=false;
      if(!ok||used.has(x+","+y)){ok=false;break}if(s<k){const m=rand(2);M.push({x,y,m,sol:m});d=lpTurn(d,m)}}
    if(!ok)continue;const t=[x,y];if(!lpTrace(n,sy,M,t).hit)continue;
    for(let i=0;i<Math.min(level/2,5);i++){const a=rand(n),b=rand(n);if(!used.has(a+","+b)&&!M.some(m=>m.x===a&&m.y===b)&&!(a===t[0]&&b===t[1])){const m=rand(2);M.push({x:a,y:b,m,sol:m})}}
    for(let q=0;q<30;q++){M.forEach(m=>m.m=rand(2));if(!lpTrace(n,sy,M,t).hit)return{n,sy,M,t}}}}
function lightpath(root,_,g){return arcade(root,g,480,600,A=>{let L,lvl,R,win,S,gx=24,gy=64,sideways=false;const fitL=()=>{sideways=A.W/A.H>1.05;gx=sideways?A.W/2-340+24:A.W/2-216;gy=sideways?A.H/2-216:A.H/2-236},hx=()=>sideways?[gx+480,gy+186]:[A.W/2-75,gy+462];
  const load=()=>{L=lpMake(lvl);S=432/L.n;fitL();L.M.forEach(m=>m.a=m.m);R=lpTrace(L.n,L.sy,L.M,L.t);win=0};
  const flip=m=>{m.m=1-m.m;Sound.sfx("glass",{vol:.4});R=lpTrace(L.n,L.sy,L.M,L.t);if(R.hit){win=1.1;A.add(1,gx+(L.t[0]+.5)*S,gy-24+L.t[1]*S);A.burst(gx+(L.t[0]+.5)*S,gy+(L.t[1]+.5)*S,"#7fd6e8",34);Sound.sfx("sparkle");Sound.sfx("match",{at:.12})}};
  return{bg:"#0e1519",resize:fitL,start(){lvl=1;load()},mid:()=>`<small>Level</small><b>${lvl}</b>`,
    down(x,y){if(win)return;const[ux,uy]=hx();if(x>ux-10&&x<ux+160&&y>uy-12&&y<uy+72){const m=L.M.find(m=>m.m!==m.sol);if(m)flip(m);return}const a=Math.floor((x-gx)/S),b=Math.floor((y-gy)/S),m=L.M.find(m=>m.x===a&&m.y===b);if(m)flip(m)},
    step(dt){if(win&&(win-=dt)<=0){lvl++;load()}},
    draw(c){fillV(c,A,"#0e1519");const P=([x,y])=>[gx+(x+.5)*S,gy+(y+.5)*S];for(let y=0;y<L.n;y++)for(let x=0;x<L.n;x++){c.fillStyle="#172127";c.fillRect(gx+x*S+2,gy+y*S+2,S-4,S-4)}
      const[ux,uy]=hx();if(sideways){text(c,"Tap a mirror",ux+75,uy-64,23,"#9aa5af");text(c,"to turn it",ux+75,uy-36,23,"#9aa5af")}else text(c,"Tap a mirror to turn it",A.W/2,gy-26,23,"#9aa5af");c.lineJoin="round";for(const[w,col]of[[13,"rgba(255,106,61,.22)"],[5,"#ff8a5f"],[2,"#fff"]]){c.lineWidth=w;c.strokeStyle=col;c.beginPath();R.pts.forEach((p,i)=>{const q=P(p);i?c.lineTo(clamp(q[0],gx-20,gx+452),clamp(q[1],gy-12,gy+444)):c.moveTo(gx-20,q[1])});c.stroke()}
      for(const m of L.M){m.a=lerp(m.a,m.m,.28);const[x,y]=P([m.x,m.y]);c.save();c.translate(x,y);c.rotate(-Math.PI/4+m.a*Math.PI/2);c.fillStyle="#dfe8ec";rr(c,-S*.36,-4,S*.72,8,4);c.fill();c.restore()}
      const[tx,ty]=P(L.t),q=1+Math.sin(performance.now()/300)*.03+(win?.18:0),h=S*.94*q,ci=pic("crystal"),w=h*(ci.naturalWidth/ci.naturalHeight||.5);dot(c,tx,ty,S*.42*q,R.hit?"rgba(150,230,255,.45)":"rgba(127,214,232,.13)");stamp(c,"crystal",tx-w/2,ty-h/2,w,h);
      c.fillStyle="#323a43";rr(c,ux,uy,150,60,14);c.fill();text(c,"Hint",ux+75,uy+31,25)}}},{p:[480,600],l:[680,470]})}

// PULSE RING: your taps play the tune
function pulse(root,_,g){return arcade(root,g,480,600,A=>{
  let pos,pat,ev,lvl,good,lastBeat,fl,lap,rest;const ahead=l=>pat.map(s=>({at:l*16+s,s:0}));let X=240,Y=300;const R=165,fitP=()=>{X=A.W/2;Y=A.H/2-(A.W>A.H?14:0)},N=[0,3,5,7,10,12,15,17];
  const newPat=()=>{const n=Math.min(3+lvl,11);pat=shuffle([...Array(16).keys()]).filter((s,i,a)=>a.slice(0,i).every(q=>DIFF==="hard"||lvl>6||Math.min(Math.abs(q-s),16-Math.abs(q-s))>1)).slice(0,n).sort((a,b)=>a-b)};
  const tol=()=>({easy:.85,normal:.62,hard:.45}[DIFF]);
  return{bg:"#15121c",resize:fitP,start(){fitP();pos=0;rest=0;lvl=1;good=0;lastBeat=-1;lap=0;fl=0;newPat();ev=ahead(1);A.setLives({easy:8,normal:5,hard:4}[DIFF])},
    down(){let b;for(const e of ev)if(!e.s&&(!b||Math.abs(e.at-pos)<Math.abs(b.at-pos)))b=e;if(b&&Math.abs(b.at-pos)<=tol()){b.s=1;fl=1;const q=Math.abs(b.at-pos)<.3,a=b.at%16/16*TAU-Math.PI/2;A.add(q?2:1,X+Math.cos(a)*R,Y+Math.sin(a)*R);A.burst(X+Math.cos(a)*R,Y+Math.sin(a)*R,"#d9c25d",12);GBAudio.sfx("note",{rate:2**((N[pat.indexOf(b.at%16)%8]-5)/12),gap:.01});GBAudio.sfx("pluck",{rate:2**((N[pat.indexOf(b.at%16)%8]-17)/12),vol:.5,gap:.01})}else if(lap!==rest&&DIFF!=="easy")A.lose("Lost the beat")},
    key(d){this.down()},
    step(dt){pos+=dt*(5.6+lvl*.25)*A.k;fl*=.9;const bt=Math.floor(pos/4);if(bt!==lastBeat){lastBeat=bt;Sound.sfx("kick",{vol:bt%4?.55:.85})}
      const l=Math.floor(pos/16);if(l>lap){lap=l;const done=ev.filter(e=>e.at<l*16);if(done.length&&done.every(e=>e.s===1))good++;
        if(good>=2){good=0;lvl++;A.add(5);A.pop("New tune",X,Y-50);Sound.sfx("sparkle");newPat();ev=ahead(l+1);rest=l}else ev=[...ev.filter(e=>e.at>pos-3),...ahead(l+1)]}
      for(const e of ev)if(!e.s&&pos>e.at+tol()){e.s=2;A.lose("Lost the beat")}},
    mid:null,
    draw(c){fillV(c,A,"#15121c");stamp(c,"machine",X-226,Y-226,452,452);for(let s=0;s<16;s++){const a=s/16*TAU-Math.PI/2,x=X+Math.cos(a)*R,y=Y+Math.sin(a)*R,on=pat.includes(s),e=on&&ev.filter(e=>e.at%16===s).sort((a,b)=>Math.abs(a.at-pos)-Math.abs(b.at-pos))[0],st=e?e.s:0,near=e&&!st&&Math.abs(e.at-pos)<=tol();
        if(!on)dot(c,x,y,21,"rgba(24,8,4,.74)");else{if(near)dot(c,x,y,34,"rgba(255,220,130,.5)");dot(c,x,y,near?23:18,st===1?"rgba(165,214,111,.85)":st===2?"rgba(110,30,45,.9)":near?"rgba(255,246,205,.95)":"rgba(255,205,60,.6)")}}
      const a=pos/16*TAU-Math.PI/2;c.strokeStyle="#fff";c.lineWidth=5;c.lineCap="round";c.beginPath();c.moveTo(X+Math.cos(a)*44,Y+Math.sin(a)*44);c.lineTo(X+Math.cos(a)*(R+18),Y+Math.sin(a)*(R+18));c.stroke();dot(c,X,Y,24+fl*14,`rgba(255,240,200,${.35+fl*.4})`);text(c,lvl,X,Y+2,34,"#1a0b05");
      text(c,lap===rest?"Listen. Tap on the next lap":"Tap as the hand crosses each dot",X,A.W>A.H?A.H-15:Math.min(A.H-22,Y+274),23,"#d8d0e4")}}},{p:[480,590],l:[560,496]})}

// SWITCHYARD: send every wagon to its own dock
function switchyard(root,_,g){return arcade(root,g,480,600,A=>{
  const J=[[240,150],[125,300],[355,300]],D=[[65,500],[185,500],[295,500],[415,500]],COL=["#ff6a3d","#7fd6e8","#d9c25d","#a5d66f"];let sw,an,T,next,sp;const sideways=()=>A.W/A.H>1.05,M=p=>sideways()?[p[1]*(A.W-96)/500,p[0]*A.H/480]:[p[0]*A.W/480,p[1]*(A.H-90)/510];
  const tog=i=>{sw[i]=1-sw[i];Sound.sfx("latch")};
  return{bg:"#1a1f1c",resize(){},start(){sw=[0,0,1];an=[0,0,1];T=[];next=.3;sp=72*A.k;A.setLives({easy:6,normal:4,hard:3}[DIFF])},
    down(x,y){let b=0,m=1e9;J.map(M).forEach((j,i)=>{const d=Math.hypot(x-j[0],y-j[1]);if(d<m)m=d,b=i});if(m<120)tog(b)},key(d){if(d==="up"||d==="space")tog(0);if(d==="left")tog(1);if(d==="right")tog(2)},
    step(dt){sp+=dt*.5;next-=dt;if(next<0){T.push({k:rand(4),x:240,y:-20,seg:0,to:J[0]});next=Math.max(1.05,({easy:3.5,normal:2.8,hard:2.2}[DIFF])-A.score*.03)}
      an=an.map((a,i)=>lerp(a,sw[i],1-Math.exp(-16*dt)));
      for(const t of T){const dx=t.to[0]-t.x,dy=t.to[1]-t.y,d=Math.hypot(dx,dy),m=sp*dt;const a0=M([t.x,t.y]),b0=M(t.to);if(d>.5)t.r=Math.atan2(b0[1]-a0[1],b0[0]-a0[0]);if(d>m){t.x+=dx/d*m;t.y+=dy/d*m}else{[t.x,t.y]=t.to;if(t.seg===0){t.j=1+sw[0];t.to=J[t.j];t.seg=1}else if(t.seg===1){t.d=(t.j-1)*2+sw[t.j];t.to=D[t.d];t.seg=2}else{t.x0=1;if(t.d===t.k){const e=M([t.x,t.y]);A.add(1,e[0],e[1]-30);A.burst(...e,COL[t.k],20);Sound.good(t.k*2)}else{const e=M([t.x,t.y]);A.pop("Wrong dock",clamp(e[0],70,A.W-70),e[1]-30,"#ff9d7f");Sound.sfx("clang2");A.lose("Yard jammed")}}}}
      T=T.filter(t=>!t.x0)},
    draw(c){fillV(c,A,"#1a1f1c");c.lineCap="round";const far=A.V.t<-10||A.V.l<-10?-200:-20,seg=(a,b,on)=>{a=M(a);b=M(b);c.strokeStyle="#0f1311";c.lineWidth=24;c.beginPath();c.moveTo(...a);c.lineTo(...b);c.stroke();c.strokeStyle=on?"#c9d3cd":"#48524c";c.lineWidth=5;c.beginPath();c.moveTo(...a);c.lineTo(...b);c.stroke()};
      seg([240,far],J[0],1);for(const on of[0,1]){for(const s of[0,1]){if((sw[0]===s)==on)seg(J[0],J[1+s],on);for(const j of[0,1])if((sw[1+j]===s)==on)seg(J[1+j],D[j*2+s],on)}}
      D.forEach((d,i)=>{c.fillStyle=COL[i];const e=M(d),L=sideways();rr(c,L?e[0]:e[0]-46,L?e[1]-37:e[1],L?82:92,L?74:70,10);c.fill();text(c,"ABCD"[i],e[0]+(L?41:0),e[1]+(L?2:37),42,"#141816")});
      for(const t of T){const e=M([t.x,t.y]);c.save();c.translate(...e);c.rotate((t.r??Math.PI/2)-Math.PI/2);c.rotate(Math.PI/2);c.fillStyle="#0008";c.fillRect(-36,-13,78,36);stamp(c,"wagon"+t.k,-43,-20,86,40);c.restore();dot(c,...e,16,"#141816");text(c,"ABCD"[t.k],e[0],e[1]+1,25,COL[t.k])}
      J.forEach((j,i)=>{const L=(i?[D[(i-1)*2],D[(i-1)*2+1]]:[J[1],J[2]]).map(M);j=M(j);const a=L.map(p=>Math.atan2(p[1]-j[1],p[0]-j[0])),r=lerp(a[0],a[1],an[i]);dot(c,...j,34,"#eef1f3");c.save();c.translate(...j);c.rotate(r);c.fillStyle="#1a1f1c";c.beginPath();c.moveTo(23,0);c.lineTo(-10,-15);c.lineTo(-10,15);c.fill();c.restore()})}}},{p:[480,560],l:[700,470]})}

// CORE RUN: drill deep without overheating
function corerun(root,_,g){return arcade(root,g,480,600,A=>{
  let x,tx,O,depth,heat,next,tr,keys,m,hurt,Y=190;const fitC=()=>{Y=Math.max(150,Math.min(A.H*.317,230))};
  return{bg:"#2b1a16",resize(ow){fitC();x*=A.W/ow;tx=x;tr=[];for(const o of O)o.x*=A.W/ow},start(){fitC();x=tx=A.W/2;O=[];depth=0;heat=20;next=0;tr=[];keys={};m=0;hurt=0},down(a){tx=a},move(a){tx=a},key(d){keys[d]=1},keyup(d){keys[d]=0},
    mid:()=>`<small>Depth</small><b>${Math.floor(depth/10)}</b>`,
    step(dt){if(keys.left)tx-=430*dt;if(keys.right)tx+=430*dt;tx=clamp(tx,24,A.W-24);const v=(175+Math.min(depth*.012,150))*A.k;x=lerp(x,tx,1-Math.exp(-8*dt));depth+=v*dt;heat+=dt*(3.6+depth*.0004)*A.k;hurt=Math.max(0,hurt-dt);
      tr.push([x,depth+Y]);if(tr.length>60)tr.shift();const f=Math.floor(depth/500);if(f>m){m=f;A.add(5);A.pop(f*50+" m",A.W/2,Y+140);Sound.sfx("ding")}
      next-=v*dt;if(next<0){next=rnd(62,95);const r=Math.random(),t=r<.45?"rock":r<.8?"ore":"ice";const n=A.W/480,q=depth+Math.max(650,A.H+50);O.push({t,x:rnd(36,A.W-36),y:q,r:t==="rock"?rnd(26,44):17,s:rnd(0,9)});for(let i=0;i<n-1;i++)if(Math.random()<n-1-i){const u=Math.random();O.push({t:u<.6?"rock":u<.85?"ore":"ice",x:rnd(36,A.W-36),y:q+rnd(10,50),r:u<.6?rnd(26,40):16,s:rnd(0,9)})}if(Math.random()<.5)O.push({t:"ore",x:rnd(36,A.W-36),y:q+40,r:15,s:rnd(0,9)})}
      for(const o of O){const y=o.y-depth;if(Math.hypot(o.x-x,y-Y)<o.r+15){if(o.t==="rock"){if(!hurt){heat+={easy:13,normal:19,hard:25}[DIFF];hurt=.7;o.x0=1;A.shake(10);Sound.sfx("rock");Sound.sfx("boom2",{vol:.7});A.burst(o.x,y,"#77706a",22)}}else{o.x0=1;if(o.t==="ore"){A.add(3,o.x,y);A.burst(o.x,y,"#f0a04b");Sound.sfx("coin",{rate:rnd(.95,1.15)})}else{heat-=26;A.pop("Cooler",o.x,y,"#7fd6e8");A.burst(o.x,y,"#7fd6e8",20);Sound.sfx("drip")}}}}
      O=O.filter(o=>!o.x0&&o.y-depth>-60);heat=Math.max(0,heat);if(heat>=100){A.burst(x,Y,"#ff6a3d",50);A.shake(18);Sound.sfx("boom");A.end("Overheated")}},
    draw(c){const h=Math.min(depth/9000,1);fillV(c,A,`rgb(${lerp(64,60,h)},${lerp(47,20,h)},${lerp(38,24,h)})`);const V=A.V,l=V.l-20,w=V.r-V.l+40,NB=Math.ceil((V.b-V.t+150)/83),MB=NB*83;for(let i=0;i<NB;i++){const y=((i*83-depth*.98)%MB+MB)%MB-90+V.t;c.fillStyle="rgba(0,0,0,.13)";c.beginPath();c.moveTo(l,y);c.lineTo(l+w/3,y+22+i%9*3);c.lineTo(l+w*.69,y-8);c.lineTo(l+w,y+16);c.lineTo(l+w,y+48);c.lineTo(l,y+42);c.fill()}
      c.strokeStyle="#140d0b";c.lineWidth=40;c.lineCap=c.lineJoin="round";c.beginPath();tr.forEach(p=>c.lineTo(p[0],p[1]-depth));c.stroke();
      for(const o of O){const y=o.y-depth,n=o.t==="rock"?7:o.t==="ore"?4:6;c.fillStyle={rock:"#8b847d",ore:"#f0a04b",ice:"#7fd6e8"}[o.t];c.beginPath();for(let i=0;i<n;i++){const a=i/n*TAU+o.s,r=o.r*(o.t==="rock"?.82+(i*37%10)*.03:1);c.lineTo(o.x+Math.cos(a)*r,y+Math.sin(a)*r)}c.fill()}
      if(!hurt||Math.sin(A.time*40)>0){c.save();c.translate(x,Y);c.rotate(clamp((x-tx)*.004,-.5,.5));{const i=pic("drill");if(i.complete&&i.naturalWidth){const w=i.naturalWidth/8,h=i.naturalHeight,H=128,W=H*w/h;c.drawImage(i,Math.floor(A.time*26)%8*w,0,w,h,-W/2,36-H,W,H)}}c.restore()}
      c.fillStyle="#0009";c.fillRect(18,16,A.W-36,26);c.fillStyle=heat>70?"#ff4530":"#f0a04b";c.fillRect(21,19,(A.W-42)*Math.min(1,heat/100),20);text(c,"Heat",A.W/2,30,19)}}},{p:[480,560],l:[640,470]})}

// COMET RELAY: let go at the right moment to reach the next station
function relay(root,_,g){return arcade(root,g,480,600,A=>{
  let S,cur,o,p,cam,fly;const X0=()=>(A.W-480)/2,CY=()=>A.H*.72,add=()=>{const l=S[S.length-1];S.push({x:clamp(l.x+rnd(-170,170),90,390),y:l.y-rnd(165,205),r:Math.max(40,58-S.length*.4),c:["#7fd6e8","#d9c25d","#a5d66f","#ff6a3d"][S.length%4]})};
  const xy=()=>[S[cur].x+Math.cos(o.a)*S[cur].r,S[cur].y+Math.sin(o.a)*S[cur].r],tan=()=>[-Math.sin(o.a)*o.d,Math.cos(o.a)*o.d];
  const tap=()=>{if(fly)return;const[a,b]=xy(),t=tan();p={x:a,y:b,vx:t[0]*430,vy:t[1]*430,tr:[]};fly=true;Sound.sfx("whoosh",{vol:.6})};
  return{bg:"#0b0f1a",resize(){cam=S[cur].y-CY()},start(){S=[{x:240,y:0,r:58,c:"#ff6a3d"}];cur=0;for(let i=0;i<5;i++)add();o={a:0,d:-1};fly=false;p=null;cam=-CY();A.setLives({easy:6,normal:4,hard:2}[DIFF])},down:tap,key:tap,
    step(dt){if(!fly)o.a+=o.d*dt*2.5*A.k;else{p.tr.push([p.x,p.y]);if(p.tr.length>16)p.tr.shift();p.x+=p.vx*dt;p.y+=p.vy*dt;
        for(let i=cur+1;i<S.length;i++){const s=S[i],d=Math.hypot(p.x-s.x,p.y-s.y);if(d<s.r+{easy:18,normal:9,hard:3}[DIFF]){const n=i-cur;o={a:Math.atan2(p.y-s.y,p.x-s.x),d:((p.x-s.x)*p.vy-(p.y-s.y)*p.vx)>0?1:-1};cur=i;fly=false;A.add(n>1?n*3:1,s.x+X0(),s.y-cam);A.burst(p.x+X0(),p.y-cam,s.c,20);Sound.good(cur);while(S.length<cur+6)add();break}}
        if(fly&&(p.x<-30-X0()||p.x>510+X0()||p.y>cam+A.H+40||p.y<cam-60)){fly=false;A.lose("Lost in space")}}
      cam=lerp(cam,S[cur].y-CY(),1-Math.exp(-5*dt))},
    draw(c){fillV(c,A,"#0b0f1a");const V=A.V,VW=V.r-V.l,VH=V.b-V.t+20;for(let i=0;i<70*Math.max(1,VW*VH/3e5);i++){const y=((i*97-cam*(.2+i%3*.15))%VH+VH)%VH+V.t-10;c.fillStyle=`rgba(255,255,255,${.2+i%4*.15})`;c.fillRect(V.l+i*71.3%VW,y,1+i%3,1+i%3)}c.save();c.translate(X0(),-cam);
      S.forEach((s,i)=>{if(s.y>cam+A.V.b+80||s.y<cam+A.V.t-100)return;c.globalAlpha=i<cur?.25:1;c.strokeStyle=s.c;c.lineWidth=i===cur+1?6:3;c.setLineDash(i===cur?[]:[12,9]);c.lineDashOffset=-A.time*22;c.beginPath();c.arc(s.x,s.y,s.r,0,TAU);c.stroke();c.setLineDash([]);c.fillStyle=s.c;c.beginPath();for(let k=0;k<6;k++)c.lineTo(s.x+Math.cos(k*TAU/6+A.time*.5)*17,s.y+Math.sin(k*TAU/6+A.time*.5)*17);c.fill()});c.globalAlpha=1;
      const q=fly?[p.x,p.y]:xy();if(!fly&&DIFF!=="hard"){const t=tan(),n=S[cur+1];let ok=false;for(let k=0;k<500;k+=8)if(Math.hypot(q[0]+t[0]*k-n.x,q[1]+t[1]*k-n.y)<n.r)ok=true;c.strokeStyle=ok?"#a5d66f":"rgba(255,255,255,.3)";c.lineWidth=ok?5:3;c.setLineDash([9,11]);c.beginPath();c.moveTo(...q);c.lineTo(q[0]+t[0]*(DIFF==="easy"?210:110),q[1]+t[1]*(DIFF==="easy"?210:110));c.stroke();c.setLineDash([])}
      if(fly)p.tr.forEach((t,i)=>{c.globalAlpha=i/22;dot(c,...t,i*.6,"#ffb48f")});c.globalAlpha=1;dot(c,...q,10,"#fff");c.restore()}}},{p:[480,560],l:[560,470]})}

// EMBER CAVE: hold to rise, and keep your flame alive
function ember(root,_,g){return arcade(root,g,640,480,A=>{
  let y,v,hold,d,light,E,next,hurt,mile;
  const mid=x=>240+Math.sin(x*.0042)*78+Math.sin(x*.0113+2)*32,gap=()=>({easy:148,normal:120,hard:98}[DIFF])-Math.min(d*.0025,24);
  const YS=()=>Math.min(1.75,A.H/480),YO=()=>(A.H-480*YS())/2,YY=v=>YO()+v*YS();
  return{bg:"#17111d",resize(){},start(){y=mid(150);v=0;hold=false;d=0;light=100;E=[];next=300;hurt=0;mile=0},down(){hold=true},up(){hold=false},key(){hold=true},keyup(){hold=false},
    mid:()=>`<small>Distance</small><b>${Math.floor(d/10)}</b>`,
    step(dt){const s=(170+Math.min(d*.008,90))*A.k;d+=s*dt;v=clamp(v+(hold?-560:480)*dt,-230,230);y+=v*dt;light-=dt*4.4*A.k;hurt=Math.max(0,hurt-dt);const X=d+150,m=mid(X),h=gap();
      if(y<m-h+14||y>m+h-14){const up=y<m;y=up?m-h+15:m+h-15;v=up?120:-160;if(!hurt){light-={easy:5,normal:12,hard:20}[DIFF];hurt=.6;A.shake(9);Sound.sfx("thump");A.burst(150,YY(y),"#ff6a3d",16)}}
      if(d+Math.max(700,A.V.r+80)>next){E.push({x:next+60,y:mid(next+60)+rnd(-.55,.55)*gap()});next+=rnd(150,250)}
      for(const e of E)if(Math.hypot(e.x-X,e.y-y)<34){e.g=1;light=Math.min(100,light+17);A.add(5,150,YY(y)-28);A.burst(150,YY(y),"#ffd27a",18);Sound.good(rand(6))}E=E.filter(e=>!e.g&&e.x>d-160);
      if(Math.floor(d/1000)>mile){mile++;A.add(10);A.pop(mile*100+" m",A.W/2,90);Sound.sfx("ding")}if(light<=0){light=0;Sound.sfx("powerdown");A.end("Flame out")}},
    draw(c){fillV(c,A,"#3b2a45");const V=A.V,n=Math.ceil((V.r-V.l+220)/120),W=n*120;c.fillStyle="#4a3557";for(let i=0;i<n;i++){const x=((i*120-d*.4)%W+W)%W-110+V.l;c.beginPath();c.moveTo(x,V.b);c.lineTo(x+40,YY(180+i*23%90));c.lineTo(x+85,V.b);c.fill()}
      for(const s of[-1,1]){c.fillStyle="#17111d";c.beginPath();const e=s<0?V.t-20:V.b+20,x0=Math.floor(V.l/16)*16-16;c.moveTo(x0,e);for(let x=x0;x<=V.r+32;x+=16){const j=(((Math.floor((x+d)/16)*57)%9+9)%9)*1.2;c.lineTo(x,YY(mid(x+d)+s*(gap()+j)))}c.lineTo(V.r+32,e);c.fill()}
      for(const e of E){const q=1+Math.sin(A.time*7+e.x)*.2;dot(c,e.x-d,YY(e.y),17*q,"rgba(255,170,80,.25)");dot(c,e.x-d,YY(e.y),7,"#ffbf4a")}
      const y1=YY(y),r=(130+light*3.6)*Math.max(1,YS()*.85)+Math.sin(performance.now()/90)*5,gr=c.createRadialGradient(150,y1,20,150,y1,r);gr.addColorStop(0,"rgba(255,190,110,.3)");gr.addColorStop(.45,"rgba(30,15,25,.12)");gr.addColorStop(1,"rgba(9,6,12,.95)");fillV(c,A,gr);
      const f=16+Math.sin(performance.now()/60)*2;c.fillStyle="#ff6a3d";c.beginPath();c.moveTo(150-26-v*.02,y1);c.quadraticCurveTo(150,y1-f,150+f,y1);c.quadraticCurveTo(150,y1+f,150-26,y1);c.fill();dot(c,154,y1,8,"#ffe9b8");
      c.fillStyle="#0008";c.fillRect(20,16,A.W-40,18);c.fillStyle=light<30?"#ff4530":"#ffbf4a";c.fillRect(22,18,(A.W-44)*light/100,14)}}},{p:[470,480],l:[640,470]})}
