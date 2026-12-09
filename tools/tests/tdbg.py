import asyncio
from playwright.async_api import async_playwright
import os,pathlib
# Game URL: defaults to the repo's index.html; set YURUMO_URL to test a served copy (e.g. http://localhost:8000/)
URL=os.environ.get('YURUMO_URL',pathlib.Path(__file__).resolve().parents[2].joinpath('index.html').as_uri())
CHROME=os.environ.get('CHROME') or None  # optional path to a Chrome binary
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':390,'height':844})
        await pg.add_init_script("""const o=WebGLRenderingContext.prototype.compileShader;WebGLRenderingContext.prototype.compileShader=function(s){o.call(this,s);if(!this.getShaderParameter(s,this.COMPILE_STATUS))console.error('SHADER',this.getShaderInfoLog(s))};const l=WebGLRenderingContext.prototype.linkProgram;WebGLRenderingContext.prototype.linkProgram=function(p){l.call(this,p);if(!this.getProgramParameter(p,this.LINK_STATUS))console.error('LINK',this.getProgramInfoLog(p))}""")
        msgs=[];pg.on('console',lambda m:m.type=='error' and 'ERR_FILE' not in m.text and msgs.append(m.text));pg.on('pageerror',lambda e:msgs.append(str(e)))
        await pg.goto(URL);await pg.wait_for_timeout(2500)
        print(msgs)
        await b.close()
asyncio.run(main())
