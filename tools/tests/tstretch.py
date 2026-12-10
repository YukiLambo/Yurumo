# Wax toy: pull with two fingers -> slow, soft stretch that stays (no rebound); the wax cracks and falls while stretching
import asyncio,os,pathlib,sys
from playwright.async_api import async_playwright
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None;OUT=os.environ.get('OUT','/tmp')
TOY=sys.argv[1] if len(sys.argv)>1 else 'Mango';PRE=sys.argv[2] if len(sys.argv)>2 else 'st'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate(f"[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==={TOY!r}).click()");await pg.wait_for_timeout(3000)
        await pg.screenshot(path=f'{OUT}/{PRE}0.png')
        cdp=await ctx.new_cdp_session(pg)
        async def touch(kind,pts):await cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i,'radiusX':10,'radiusY':10,'force':.5} for (i,x,y) in pts]})
        await touch('touchStart',[(1,160,440)]);await pg.wait_for_timeout(30);await touch('touchStart',[(1,160,440),(2,230,440)])
        for k in range(1,31):
            dx=k*3.2;await touch('touchMove',[(1,160-dx,440),(2,230+dx,440)]);await pg.wait_for_timeout(70)
            if k in (10,20,30):await pg.screenshot(path=f'{OUT}/{PRE}{k//10}.png')
        await pg.wait_for_timeout(500);await pg.screenshot(path=f'{OUT}/{PRE}4.png')
        await touch('touchEnd',[]);await pg.wait_for_timeout(1200);await pg.screenshot(path=f'{OUT}/{PRE}5.png')
        n=await pg.evaluate("Object.keys(localStorage).filter(k=>k.includes('crk3_')).map(k=>JSON.parse(localStorage[k]).map(c=>c[4]).join(''))")
        lab=await pg.evaluate("[...document.querySelectorAll('.nchip span,.sub')].map(e=>e.textContent).join(' | ')")
        print('actions',n,'label',lab,'errors',errs[:3]);await b.close()
asyncio.run(main())
