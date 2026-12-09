# Press-and-release test for a bread squishy in the three squishy versions (A now, B before d376022, C springy).
import asyncio,os,pathlib
from playwright.async_api import async_playwright
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None;OUT=os.environ.get('OUT','/tmp')
ITEM=os.environ.get('ITEM','Pineapple bun')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for v in 'abc':
            pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
            await pg.goto(URL);await pg.evaluate("localStorage.clear();localStorage.setItem('tidytouch_toyTab',JSON.stringify('soft'))");await pg.reload();await pg.wait_for_timeout(1500)
            await pg.click('[data-t4=soft]');await pg.wait_for_timeout(600)
            await pg.evaluate(f"[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==='{ITEM}').click()");await pg.wait_for_timeout(2500)
            await pg.evaluate(f"window.__SQV='{v}'")
            shots=[]
            await pg.mouse.move(195,430);await pg.mouse.down()
            for t in (300,1000):
                await pg.wait_for_timeout(t-(shots[-1][0] if shots else 0));shots.append((t,'press'))
                await pg.screenshot(path=f'{OUT}/sv_{v}_p{t}.png',clip={'x':40,'y':260,'width':310,'height':330})
            await pg.mouse.up();last=0
            for t in (150,500,1000,2000,4000):
                await pg.wait_for_timeout(t-last);last=t
                await pg.screenshot(path=f'{OUT}/sv_{v}_r{t}.png',clip={'x':40,'y':260,'width':310,'height':330})
            await pg.close()
        await b.close()
asyncio.run(main())
