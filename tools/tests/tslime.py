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
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('requestfailed',lambda r:errs.append(r.url[-60:]))
        await pg.goto(URL);await pg.evaluate("localStorage.clear();localStorage.setItem('tidytouch_toyTab','\"slime\"')");await pg.reload();await pg.wait_for_timeout(2500)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'sl0.png'))
        has=await pg.evaluate("!!window.__slime");print('slime engine',has)
        if not has:
            # find toys entry
            btns=await pg.evaluate("[...document.querySelectorAll('button,[data-go]')].map(b=>b.textContent.trim()+'|'+(b.dataset.go||b.dataset.nav||'')).slice(0,30)");print(btns)
        cdp=await ctx.new_cdp_session(pg)
        async def touch(t,pts):await cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
        await touch('touchStart',[(150,380)]);await pg.wait_for_timeout(600)
        for s in range(1,20):
            await touch('touchMove',[(150+s*6,380+s*9)]);await pg.wait_for_timeout(25)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'sl1.png'))
        await touch('touchEnd',[]);await pg.wait_for_timeout(150)
        await touch('touchStart',[(260,560)]);await pg.wait_for_timeout(700);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'sl2.png'));await touch('touchEnd',[])
        await touch('touchStart',[(170,500),(220,500)])
        for s in range(1,12):
            await touch('touchMove',[(170-s*8,500),(220+s*8,500)]);await pg.wait_for_timeout(30)
        await touch('touchEnd',[]);await pg.wait_for_timeout(300);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'sl3.png'))
        print(errs[:8]);await b.close()
asyncio.run(main())
