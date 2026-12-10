import asyncio
from playwright.async_api import async_playwright
import os,pathlib,sys
# Crack look test: opens a wax toy, makes a few big (hold) cracks and taps, screenshots while pressing and after.
# usage: python3 tcrack.py [ToyLabel] [prefix]
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None
TOY=sys.argv[1] if len(sys.argv)>1 else 'Mango'
PRE=sys.argv[2] if len(sys.argv)>2 else 'crk'
OUT=os.environ.get('OUT','/tmp')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and 'ERR_FILE' not in m.text and errs.append(m.text))
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate(f"[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==={TOY!r}).click()");await pg.wait_for_timeout(3000)
        await pg.screenshot(path=os.path.join(OUT,PRE+'0.png'))
        # one big hold crack in the middle
        await pg.mouse.move(195,430);await pg.mouse.down();await pg.wait_for_timeout(1300)
        await pg.screenshot(path=os.path.join(OUT,PRE+'1.png'))
        await pg.mouse.up();await pg.wait_for_timeout(900)
        await pg.screenshot(path=os.path.join(OUT,PRE+'2.png'))
        # a few more holds and taps around it
        for (x,y,t) in [(150,380,1200),(240,470,1200),(170,480,300),(230,380,300),(200,520,1200)]:
            await pg.mouse.move(x,y);await pg.mouse.down();await pg.wait_for_timeout(t);await pg.mouse.up();await pg.wait_for_timeout(250)
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=os.path.join(OUT,PRE+'3.png'))
        await pg.mouse.move(195,440);await pg.mouse.down();await pg.wait_for_timeout(1500)
        await pg.screenshot(path=os.path.join(OUT,PRE+'4.png'))
        await pg.mouse.up()
        print('errors:',errs)
        await b.close()
asyncio.run(main())
