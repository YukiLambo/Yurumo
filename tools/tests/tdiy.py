# DIY slime: glue -> colours -> mix-ins -> activator -> stir -> save -> appears in Toys > Slime
import asyncio,os,pathlib
from playwright.async_api import async_playwright
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None;OUT=os.environ.get('OUT','/tmp')
async def mat(pg,name):
    await pg.click(f'.d2mat:has(b:text-is("{name}"))')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=False)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1200)
        await pg.click('#ynav [data-n=play]');await pg.wait_for_timeout(600);await pg.screenshot(path=f'{OUT}/d0.png')
        await mat(pg,'Pink');await pg.wait_for_timeout(300);print('toast on colour before glue:',await pg.evaluate("(document.querySelector('.toast')||{}).textContent"))
        for k in ('White glue','White glue','Clear glue','Water'):await mat(pg,k);await pg.wait_for_timeout(250)
        await pg.wait_for_timeout(700);await pg.screenshot(path=f'{OUT}/d1.png')
        await pg.click('[data-grp="1"]');await pg.wait_for_timeout(500)
        for k in ('Pink','Pink','Pink','Blue','White'):await mat(pg,k);await pg.wait_for_timeout(220)
        await pg.wait_for_timeout(600);await pg.screenshot(path=f'{OUT}/d1b.png')
        await mat(pg,'Foam beads');await mat(pg,'Glitter');await pg.wait_for_timeout(900)
        for i in range(4):await mat(pg,'Activator');await pg.wait_for_timeout(200)
        await pg.wait_for_timeout(500)
        # finger stir
        box=await pg.locator('.d2stage canvas').bounding_box();cx=box['x']+box['width']/2;cy=box['y']+box['height']*.72
        import math
        await pg.mouse.move(cx+40,cy);await pg.mouse.down()
        for i in range(40):a=i/8*math.pi;await pg.mouse.move(cx+math.cos(a)*50,cy+math.sin(a)*50);await pg.wait_for_timeout(16)
        await pg.mouse.up();await pg.wait_for_timeout(300);await pg.screenshot(path=f'{OUT}/d2.png')
        # hold mix
        mb=await pg.locator('.diymix').bounding_box();await pg.mouse.move(mb['x']+20,mb['y']+10);await pg.mouse.down();await pg.wait_for_timeout(1500);await pg.screenshot(path=f'{OUT}/d3.png');await pg.wait_for_timeout(4500);await pg.mouse.up();await pg.wait_for_timeout(900)
        await pg.screenshot(path=f'{OUT}/d4.png')
        print('step:',await pg.inner_text('.d2step'),'| save enabled:',not await pg.locator('.diysave').is_disabled())
        if not await pg.locator('.diysave').is_disabled():
            await pg.click('.diysave');await pg.wait_for_timeout(400);await pg.screenshot(path=f'{OUT}/d5.png')
            await pg.click('.dsy');await pg.wait_for_timeout(600);await pg.screenshot(path=f'{OUT}/d6.png')
            await pg.click('.dsy');await pg.wait_for_timeout(2500)
            print('slime engine:',await pg.evaluate("!!window.__slime"),'| name:',await pg.inner_text('.nchip b'))
            await pg.mouse.move(195,450);await pg.mouse.down();await pg.wait_for_timeout(500);await pg.mouse.move(250,520,steps=8);await pg.screenshot(path=f'{OUT}/d7.png');await pg.mouse.up()
            print('saved items:',await pg.evaluate("JSON.parse(localStorage.getItem('tidytouch_diy')).map(x=>[x.n,x.snd,x.gloss,x.clear,(x.url||'').length,x.glue,x.water])"))
        print('errors',errs[:5]);await b.close()
asyncio.run(main())
