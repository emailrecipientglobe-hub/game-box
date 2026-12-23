// Shared by every page. Adds the back arrow, and on play pages locks zooming and scrolling.
//   <html data-gb="play">  a game page: fills the screen, no zoom, no scroll, back arrow
//   <html data-gb="page">  a normal page: people can still zoom, back arrow
// A game with its own menus can answer the arrow first: GB.onBack=()=>{...;return true}
(()=>{const D=document,H=D.documentElement,home=new URL("./",D.currentScript.src).href,KEY="gb_path";
const read=()=>{try{return JSON.parse(sessionStorage.getItem(KEY))||[]}catch{return[]}},write=p=>{try{sessionStorage.setItem(KEY,JSON.stringify(p.slice(-40)))}catch{}};
const here=()=>location.href.replace(/index\.html(?=$|[?#])/,"").replace(/#\/?$/,"");
// remember the way here, so Back never leaves Game Box
function visit(){const p=read(),u=here(),i=p.lastIndexOf(u);if(p.at(-1)===u)return;if(i>=0&&i===p.length-2)p.pop();else p.push(u);write(p)}
const GB=window.GB={home,onBack:null,visit,back(){if(GB.onBack?.())return;const p=read();if(p.length>1&&history.length>1&&p.at(-1)===here()){history.back();setTimeout(()=>{if(here()===p.at(-1)&&!D.hidden)location.href=p.at(-2)},2500)}else location.replace(home)},
 arrow(on=true){let b=D.querySelector(".gb-back");if(!on){b?.remove();return}if(b)return b;b=D.createElement("button");b.className="gb-back";b.type="button";b.setAttribute("aria-label","Back");b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>';b.onclick=e=>{e.stopPropagation();window.GBAudio?.sfx("back");GB.back()};(D.body||H).append(b);return b},
 touch:matchMedia("(pointer:coarse)").matches,
 locked:false,lock(on=true){GB.locked=on;H.classList.toggle("gb-play",on);if(GB.set)return;GB.set=1;const no=e=>{if(GB.locked&&e.cancelable)e.preventDefault()},o={passive:false,capture:true};for(const e of["gesturestart","gesturechange","gestureend"])D.addEventListener(e,no,o);D.addEventListener("touchmove",e=>{if(e.touches.length>1||e.scale&&e.scale!==1)no(e)},o);D.addEventListener("dblclick",no,o);addEventListener("wheel",e=>{if(e.ctrlKey)no(e)},o);
  // a second quick tap must not zoom, but it still has to count as a tap
  D.addEventListener("contextmenu",e=>{if(!e.target.closest?.("input,textarea"))no(e)});
  // Android can hide the browser bars. iPhone and iPad do it when Game Box is added to the Home Screen.
  const apple=/iPhone|iPad|Macintosh/.test(navigator.userAgent);if(GB.touch&&!apple&&D.fullscreenEnabled&&!matchMedia("(display-mode:fullscreen),(display-mode:standalone)").matches)D.addEventListener("click",()=>H.requestFullscreen?.({navigationUI:"hide"}).catch(()=>{}),{once:true})}};
const kind=H.dataset.gb;if(kind==="play")try{const f=location.pathname.split("/").filter(x=>x&&!x.endsWith(".html")&&x!=="play").pop(),id=new URLSearchParams(location.search).get("g")||f;if(id&&id!=="studio"&&!new URLSearchParams(location.search).has("shot")){const R=JSON.parse(localStorage.getItem("gb_recent")||"[]").filter(x=>x!==id);R.unshift(id);localStorage.setItem("gb_recent",JSON.stringify(R.slice(0,24)));const P=JSON.parse(localStorage.getItem("gb_plays")||"{}");P[id]=(P[id]||0)+1;localStorage.setItem("gb_plays",JSON.stringify(P))}}catch{}visit();addEventListener("hashchange",visit);addEventListener("pageshow",visit);if(kind==="play")GB.lock();const go=()=>{if(kind==="play"||kind==="page")GB.arrow()};if(D.body)go();else D.addEventListener("DOMContentLoaded",go)})();
