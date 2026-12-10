import asyncio
from playwright.async_api import async_playwright
import os,pathlib,sys
# 3 presses on the same spot: 1st = big plates, 2nd = plates split, 3rd = pieces break off (bare clay), 4th = clay only, no crack.
# usage: python3 tcrack3.py [ToyLabel] [prefix]
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None
TOY=sys.argv[1] if len(sys.argv)>1 else 'Mango'
PRE=sys.argv[2] if len(sys.argv)>2 else 'c3'
OUT=os.environ.get('OUT','/tmp')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and errs.append(m.text))
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate(f"[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==={TOY!r}).click()");await pg.wait_for_timeout(3000)
        lab=lambda: pg.evaluate("(document.querySelector('.p3sub,.sub,#sub')||{}).textContent||''")
        for n in range(1,5):
            await pg.mouse.move(195,430);await pg.mouse.down()
            if n==3:
                await pg.wait_for_timeout(330);await pg.screenshot(path=os.path.join(OUT,f'{PRE}{n}a.png'));await pg.wait_for_timeout(820)
            else:
                await pg.wait_for_timeout(1150)
            await pg.screenshot(path=os.path.join(OUT,f'{PRE}{n}p.png'))
            await pg.mouse.up();await pg.wait_for_timeout(900)
            await pg.screenshot(path=os.path.join(OUT,f'{PRE}{n}.png'))
            cr=await pg.evaluate("Object.keys(localStorage).filter(k=>k.includes('crk3_')).map(k=>JSON.parse(localStorage[k]).map(c=>c[4]||'-').join(''))")
            print('press',n,'actions',cr)
        # reopen: saved state must look the same
        await pg.reload();await pg.wait_for_timeout(1200)
        await pg.evaluate(f"[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==={TOY!r}).click()");await pg.wait_for_timeout(3000)
        await pg.screenshot(path=os.path.join(OUT,f'{PRE}re.png'))
        print('errors:',errs)
        await b.close()
asyncio.run(main())
