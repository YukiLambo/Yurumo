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
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(3000)
        for i,(x,y) in enumerate([(180,400),(210,430),(170,450),(220,390),(195,470),(160,420),(230,450),(200,410)]*3):
            await pg.mouse.move(x,y);await pg.mouse.down();await pg.wait_for_timeout(700);await pg.mouse.up();await pg.wait_for_timeout(120)
        await pg.mouse.move(195,430);await pg.mouse.down();await pg.wait_for_timeout(2200);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'e1.png'));await pg.mouse.up()
        await pg.wait_for_timeout(250);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'e2.png'))
        await pg.wait_for_timeout(1500);await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'e3.png'))
        print(errs, await pg.evaluate("document.querySelector('.nchip span').textContent"))
        await b.close()
asyncio.run(main())
