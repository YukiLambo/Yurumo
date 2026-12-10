# Soft squishy: bigger on screen; several fingers each make their own dent, lifting one doesn't reset the others
import asyncio,os,pathlib
from playwright.async_api import async_playwright
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None;OUT=os.environ.get('OUT','/tmp')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate("document.querySelector('[data-t4=soft]').click()");await pg.wait_for_timeout(3500)
        await pg.screenshot(path=f'{OUT}/sm0.png')
        cdp=await ctx.new_cdp_session(pg)
        async def touch(kind,pts):await cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i,'radiusX':12,'radiusY':12,'force':.6} for (i,x,y) in pts]})
        A=(1,165,420);B=(2,235,470);C=(3,200,360)
        await touch('touchStart',[A]);await pg.wait_for_timeout(450)
        await touch('touchStart',[A,B]);await pg.wait_for_timeout(450)
        await touch('touchStart',[A,B,C]);await pg.wait_for_timeout(500)
        await pg.screenshot(path=f'{OUT}/sm1.png')
        await touch('touchEnd',[A,C]);await pg.wait_for_timeout(350)   # lift B
        await pg.screenshot(path=f'{OUT}/sm2.png')
        await touch('touchEnd',[]);await pg.wait_for_timeout(600)
        await pg.screenshot(path=f'{OUT}/sm3.png')
        # quick multi-finger taps
        for k in range(3):
            await touch('touchStart',[A]);await pg.wait_for_timeout(60);await touch('touchStart',[A,B]);await pg.wait_for_timeout(80);await touch('touchEnd',[A]);await pg.wait_for_timeout(40);await touch('touchEnd',[]);await pg.wait_for_timeout(120)
        await pg.screenshot(path=f'{OUT}/sm4.png')
        print('errors',errs[:5]);await b.close()
asyncio.run(main())
