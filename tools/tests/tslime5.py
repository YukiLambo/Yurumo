import asyncio
from playwright.async_api import async_playwright
import os,pathlib
# Game URL: defaults to the repo's index.html; set YURUMO_URL to test a served copy (e.g. http://localhost:8000/)
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None  # optional path to a Chrome binary
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.evaluate("localStorage.clear();localStorage.setItem('tidytouch_toyTab','\"slime\"');localStorage.setItem('tidytouch_slimeI2','1')");await pg.reload();await pg.wait_for_timeout(2500)
        cdp=await ctx.new_cdp_session(pg)
        async def touch(t,pts):await cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
        c=[(195,330),(110,460),(280,460),(140,620),(250,620)]
        await touch('touchStart',c);await pg.wait_for_timeout(400)
        for s in range(1,14):
            await touch('touchMove',[(195,330-s*5),(110-s*5,460),(280+s*5,460),(140-s*3,620+s*5),(250+s*3,620+s*5)]);await pg.wait_for_timeout(30)
        n=await pg.evaluate("window.__slime.ptr.size");print('fingers',n)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'sl5.png'));await touch('touchEnd',[]);await pg.wait_for_timeout(200)
        print(errs);await b.close()
asyncio.run(main())
