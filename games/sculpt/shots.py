import sys,asyncio,io,base64,json
from playwright.async_api import async_playwright
from PIL import Image
G="/home/claude/game-box/games/"
def run(sets): # {folder:[(name,spec)...]} -> art.webp + art.js
    async def m():
        async with async_playwright() as p:
            b=await p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);g=await b.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.goto("http://localhost:8766/clay/sprite.html");await g.wait_for_selector("body[data-ok]",timeout=60000)
            for f,L in sets.items():
                ims=[]
                for n,o in L:
                    try:u=await g.evaluate("o=>shoot(o)",o)
                    except Exception as e:print("bad",n,end=" ");continue
                    ims.append((n,Image.open(io.BytesIO(base64.b64decode(u.split(",")[1])))))
                W=2048 if sum(i.width*i.height for _,i in ims)>900*900 else 1024;x=y=h=0;pos={};q=sorted(ims,key=lambda t:-t[1].height)
                for n,i in q:
                    if x+i.width>W:x=0;y+=h+2;h=0
                    pos[n]=[x,y,i.width,i.height];x+=i.width+2;h=max(h,i.height)
                s=Image.new("RGBA",(W,y+h));[s.paste(i,tuple(pos[n][:2])) for n,i in q];s.save(G+f+"/art.webp",quality=88,method=6);open(G+f+"/art.js","w").write("// where each picture sits on art.webp\nexport default "+json.dumps(pos,separators=(",",":"))+";\n");s2=Image.new("RGB",s.size,"#7fb060");s2.paste(s,(0,0),s);s2.save(f"/tmp/art_{f}.png");print(f,s.size,len(ims))
            await b.close()
    asyncio.run(m())
