"""Thumb 1080x1920 do Short #33 (mesmo estilo 2D flat). Adaptado para Windows."""
import os, sys, asyncio
from pathlib import Path
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
from playwright.async_api import async_playwright
T = os.path.join(PROJ, '_thumb_tmp'); os.makedirs(T, exist_ok=True)
bg = F.bg_sunburst()
rafa = F.char('ct', 'rafa', 540, 1790, 1.05, 'up', 'surprise')
font = os.path.abspath(os.path.join(PROJ, '..', '..', 'engine', 'fonts', 'Poppins-Bold.ttf'))
html = f'''<html><head><style>@font-face{{font-family:Pop;src:url(file:///{font.replace(os.sep, "/")})}}
body{{margin:0}}#r{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Pop}}
.ch{{position:absolute;overflow:visible}} .bg{{position:absolute;left:0;top:0}}
.t{{position:absolute;left:0;width:1080px;text-align:center;font-size:112px;line-height:1.02;white-space:nowrap;-webkit-text-stroke:18px #14101c;paint-order:stroke fill;text-shadow:0 10px 0 rgba(20,16,28,.45)}}
.pill{{position:absolute;left:50%;translate:-50% 0;background:#22213a;border:8px solid #f4f0e8;border-radius:70px;padding:8px 46px 14px;color:#ffd23f;font-size:90px;white-space:nowrap;box-shadow:0 10px 0 rgba(20,16,28,.35)}}
.pill span{{display:block;color:#f4f0e8;font-size:28px;letter-spacing:3px;text-align:center}}
.ft{{position:absolute;left:50%;translate:-50% 0;bottom:120px;background:#14101c;color:#fff;font-size:40px;letter-spacing:4px;padding:10px 34px;border-radius:16px}}
</style></head><body><div id="r">{bg}
<div class="t" style="top:290px;color:#fff">E SE VOCÊ OUVISSE</div>
<div class="t" style="top:405px;color:#ffd23f">OS PENSAMENTOS</div>
<div class="t" style="top:520px;color:#ffd23f">DO SEU CHEFE?</div>
<div class="pill" style="top:665px;rotate:-4deg"><span>SEGUNDA-FEIRA · 08:00</span>ELE OUVE TUDO</div>
{rafa}<div class="ft">OUTRA REALIDADE</div></div></body></html>'''
open(os.path.join(T, 'thumb.html'), 'w', encoding='utf-8').write(html)
CHROME = os.environ.get('CHROME_PATH') or ''  # vazio = chromium do Playwright (cache D:); o Chrome do sistema trava quando o Lucas está com ele aberto
async def main():
    async with async_playwright() as p:
        kw = {'args': ['--allow-file-access-from-files']}
        if os.path.exists(CHROME): kw['executable_path'] = CHROME
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.goto(Path(os.path.join(T, 'thumb.html')).as_uri()); await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(T, 'thumb.png')); await b.close()
asyncio.run(main())
os.system(f'ffmpeg -v error -y -i "{os.path.join(T, "thumb.png")}" -q:v 2 "{os.path.join(PROJ, "thumb.jpg")}"')
print('thumb ok')
