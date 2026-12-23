import sys,asyncio,urllib.parse
from playwright.async_api import async_playwright
# v.py out w h models [views] [colours] [zoom] [pose]
a=sys.argv
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);g=await b.new_page(viewport={"width":int(a[2]),"height":int(a[3])});g.on("pageerror",lambda e:print("ERR",e));g.on("console",lambda c:print("LOG",c.text[:300]) if c.type=="error" else 0)
        q={"m":a[4]}
        for i,k in enumerate(("v","c","z","pose","y")):
            if len(a)>5+i and a[5+i]:q[k]=a[5+i]
        await g.goto("http://localhost:8766/clay/view.html?"+urllib.parse.urlencode(q));await g.wait_for_selector("body[data-ok]",timeout=110000);await g.screenshot(path=a[1]);await b.close()
asyncio.run(m())
