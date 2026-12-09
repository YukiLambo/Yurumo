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
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and 'ERR_FILE' not in m.text and errs.append(m.text))
        await pg.goto(URL);await pg.wait_for_timeout(3000)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'d1.png'))
        await pg.mouse.move(195,420);await pg.mouse.down();await pg.mouse.up();await pg.wait_for_timeout(300)
        await pg.mouse.move(195,380);await pg.mouse.down();await pg.wait_for_timeout(3200);await pg.mouse.up();await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'d2.png'))
        await pg.mouse.move(150,380);await pg.mouse.down();await pg.mouse.move(260,420,steps=6);await pg.mouse.up();await pg.wait_for_timeout(60)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'d3.png'))
        await pg.click('[data-t4=soft]');await pg.wait_for_timeout(2500)
        await pg.mouse.move(195,420);await pg.mouse.down();await pg.wait_for_timeout(500);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'d4.png'));await pg.mouse.up()
        print(errs)
        await b.close()
asyncio.run(main())
