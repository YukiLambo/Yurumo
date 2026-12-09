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
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate("[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==='Avocado').click()");await pg.wait_for_timeout(2500)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'avo1.png'))
        await pg.mouse.move(100,420);await pg.mouse.down();await pg.mouse.move(300,420,steps=10);await pg.mouse.up();await pg.wait_for_timeout(1200)
        await pg.screenshot(path=os.path.join(os.environ.get('OUT','/tmp'),'avo2.png'))
        await b.close()
asyncio.run(main())
