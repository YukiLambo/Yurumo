import asyncio
from playwright.async_api import async_playwright
import os,pathlib
# Screenshots of the main screens for checking type (font, sizes, spacing).
# OUT = folder, TAG = file prefix (e.g. before / after)
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None
OUT=os.environ.get('OUT','/tmp');TAG=os.environ.get('TAG','font')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
        await pg.goto(URL);await pg.wait_for_timeout(3000)
        async def shot(n):await pg.screenshot(path=f'{OUT}/{TAG}_{n}.png')
        await shot('toys')
        await pg.click('[data-t4=soft]');await pg.wait_for_timeout(1500);await shot('soft')
        await pg.click('[data-n=play]');await pg.wait_for_timeout(1500);await shot('diy')
        await pg.click('[data-n=listen]');await pg.wait_for_timeout(1200);await shot('listen')
        await pg.click('[data-n=me]');await pg.wait_for_timeout(1000);await shot('me')
        fam=await pg.evaluate("getComputedStyle(document.querySelector('#ynav button')).fontFamily")
        ok=await pg.evaluate("document.fonts.check('700 13px \"Zen Maru Gothic\"')")
        print('FONT',fam,'| zen available:',ok)
        print('ERR',[e for e in errs if 'ERR_FILE' not in e and 'google' not in e and 'ERR_' not in e][:10])
        await b.close()
asyncio.run(main())
