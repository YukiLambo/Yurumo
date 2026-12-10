# One long press goes all the way: slight press = crack, holding = harder crack, pushing to the limit = pieces fall.
# Then three short taps on another spot: crack, more cracks, falls.
import asyncio,os,pathlib,sys
from playwright.async_api import async_playwright
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None;OUT=os.environ.get('OUT','/tmp')
TOY=sys.argv[1] if len(sys.argv)>1 else 'Mango';PRE=sys.argv[2] if len(sys.argv)>2 else 'ch'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate(f"[...document.querySelectorAll('.mini')].find(m=>m.getAttribute('aria-label')==={TOY!r}).click()");await pg.wait_for_timeout(3000)
        acts="Object.keys(localStorage).filter(k=>k.includes('crk3_')).map(k=>JSON.parse(localStorage[k]).map(c=>c[4]||'-').join(','))"
        await pg.mouse.move(195,430);await pg.mouse.down();t=0
        for ms,tag in ((350,'a'),(1150,'b'),(1750,'c'),(2600,'d')):
            await pg.wait_for_timeout(ms-t);t=ms;await pg.screenshot(path=f'{OUT}/{PRE}{tag}.png')
        await pg.mouse.up();await pg.wait_for_timeout(900);await pg.screenshot(path=f'{OUT}/{PRE}e.png')
        print('long hold:',await pg.evaluate(acts))
        for n in range(3):
            await pg.mouse.move(150,520);await pg.mouse.down();await pg.wait_for_timeout(170);await pg.mouse.up();await pg.wait_for_timeout(500)
            print('tap',n+1,await pg.evaluate(acts))
        await pg.wait_for_timeout(600);await pg.screenshot(path=f'{OUT}/{PRE}f.png')
        print('errors',errs[:4]);await b.close()
asyncio.run(main())
