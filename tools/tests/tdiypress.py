# DIY liquid: glue + colours, then press & hold on the surface (dent), release (ripples), poke twice
import asyncio,os,pathlib
from playwright.async_api import async_playwright
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None;OUT=os.environ.get('OUT','/tmp')
async def mat(pg,name):
    await pg.click(f'.d2mat:has(b:text-is("{name}"))')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1200)
        await pg.click('#ynav [data-n=play]');await pg.wait_for_timeout(600)
        for k in ('White glue','White glue','Clear glue','Water'):await mat(pg,k);await pg.wait_for_timeout(250)
        await pg.wait_for_timeout(800);await pg.click('[data-grp="1"]');await pg.wait_for_timeout(400)
        for k in ('Red','Blue','Yellow','Pink'):await mat(pg,k);await pg.wait_for_timeout(160)
        await pg.wait_for_timeout(120);await pg.screenshot(path=f'{OUT}/p0.png')   # drops landing
        await pg.wait_for_timeout(1500);await pg.screenshot(path=f'{OUT}/p1.png')
        box=await pg.locator('.d2stage canvas').bounding_box();cx=box['x']+box['width']/2
        sy=await pg.evaluate("(()=>{const c=document.querySelector('.d2stage canvas');return c.getBoundingClientRect().height})()")
        cy=box['y']+box['height']*.62
        await pg.mouse.move(cx-20,cy);await pg.mouse.down();await pg.wait_for_timeout(700);await pg.screenshot(path=f'{OUT}/p2.png')
        await pg.mouse.up();await pg.wait_for_timeout(180);await pg.screenshot(path=f'{OUT}/p3.png')
        await pg.wait_for_timeout(250);await pg.screenshot(path=f'{OUT}/p4.png')
        for dx in (40,-50):await pg.mouse.move(cx+dx,cy+8);await pg.mouse.down();await pg.wait_for_timeout(90);await pg.mouse.up();await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(200);await pg.screenshot(path=f'{OUT}/p5.png')
        print('errors',errs[:5]);await b.close()
asyncio.run(main())
