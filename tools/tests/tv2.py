import asyncio
from playwright.async_api import async_playwright
import os,pathlib
# Game URL: defaults to the repo's index.html; set YURUMO_URL to test a served copy (e.g. http://localhost:8000/)
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None  # optional path to a Chrome binary
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
        await pg.goto(URL);await pg.wait_for_timeout(2500)
        await pg.screenshot(path='/tmp/v2_toys.png')
        await pg.click('[data-t4=soft]');await pg.wait_for_timeout(1500);await pg.screenshot(path='/tmp/v2_soft.png')
        await pg.click('[data-t4=slime]');await pg.wait_for_timeout(800)
        await pg.mouse.move(195,420);await pg.mouse.down();await pg.mouse.move(300,350,steps=8);await pg.wait_for_timeout(100);await pg.screenshot(path='/tmp/v2_slime.png');await pg.mouse.up()
        await pg.click('[data-t4=tangle]');await pg.wait_for_timeout(1200);await pg.screenshot(path='/tmp/v2_tangle.png')
        await pg.click('#yWall');await pg.wait_for_timeout(2500);await pg.screenshot(path='/tmp/v2_wall.png')
        await pg.click('[data-n=play]');await pg.wait_for_timeout(1200);await pg.screenshot(path='/tmp/v2_play.png')
        # Play tab is now DIY (slime maker); the old mini-game cards are gone
        if await pg.locator('.gcard').count():
            await pg.click('.gcard >> nth=0');await pg.wait_for_timeout(1200);await pg.screenshot(path='/tmp/v2_game.png')
            await pg.click('#back');await pg.wait_for_timeout(500)
        await pg.click('[data-n=listen]');await pg.wait_for_timeout(1200);await pg.screenshot(path='/tmp/v2_listen.png')
        await pg.click('[data-n=me]');await pg.wait_for_timeout(1000);await pg.screenshot(path='/tmp/v2_me.png')
        print('ERR',[e for e in errs if 'ERR_FILE' not in e][:10])
        await b.close()
asyncio.run(main())
