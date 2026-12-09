import asyncio
from playwright.async_api import async_playwright
import os,pathlib
# Game URL: defaults to the repo's index.html; set YURUMO_URL to test a served copy (e.g. http://localhost:8000/)
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None  # optional path to a Chrome binary
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.wait_for_timeout(1500)
        await pg.evaluate("localStorage.setItem('tidytouch_toyTab',JSON.stringify('soft'))")
        idx=await pg.evaluate("(()=>{for(const k in localStorage){} return 0})()")
        await pg.click('[data-t4=crackle]') if False else None
        await pg.click('[data-t4=soft]');await pg.wait_for_timeout(800)
        # find cream puff mini
        await pg.evaluate("[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==='Cream puff').click()");await pg.wait_for_timeout(2500)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'p0.png'))
        for (x,y) in [(170,420),(220,430),(195,470),(180,390),(215,400),(200,440)]*3:
            await pg.mouse.move(x,y);await pg.mouse.down();await pg.wait_for_timeout(500);await pg.mouse.up();await pg.wait_for_timeout(60)
        await pg.mouse.move(195,430);await pg.mouse.down();await pg.wait_for_timeout(900);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'p1.png'));await pg.mouse.up()
        await pg.wait_for_timeout(600);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'p2.png'))
        print(errs);await b.close()
asyncio.run(main())
