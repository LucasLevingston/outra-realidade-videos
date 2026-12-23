"""Thumb 1080x1920 do Short #127 (mesmo estilo 2D flat)."""
import os, sys, asyncio, runpy
from pathlib import Path
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
from playwright.async_api import async_playwright
F.main = lambda *a: None                                   # só reaproveita os desenhos e o elenco do vídeo
S = runpy.run_path(os.path.join(PROJ, 'flat_scenes.py'))
T = os.path.join(PROJ, '_thumb_tmp'); os.makedirs(T, exist_ok=True)
at = lambda s, x, y, r=0: f'<div style="position:absolute;left:{x}px;top:{y}px;rotate:{r}deg">{s}</div>'
LINHAS = [('E SE O MAIOR', '#fff', 122), ('ASTRO DO POP', '#ffd23f', 132), ('FOSSE DO BRASIL?', '#ffd23f', 108)]
PILL_Y, PILL = 750, ('PRIMEIRO SHOW', 'NO TANQUE!')
FUNDO = (F.bg_sunburst('#8a5ae0', '#3a2a90') + at(S['nota']('#ffd23f', 1.9), 70, 1030, -12) + at(S['nota']('#4ad0e0', 1.6), 900, 980, 12)
         + at(S['nota']('#ef4f9a', 1.4), 950, 1270, 8) + at(S['faisca'](1.5), 120, 1270))
FRENTE = (S['lelo']('ct', 440, 1900, 1.04, 'phone', 'laugh') + at(S['concha'](1.05), 500, 1320)
          + at(S['S_'](160, 120, 2.4, S['CN'].galinha(70, 90, 1.3)), 680, 1480))
font = Path(PROJ, '..', '..', 'engine', 'fonts', 'Poppins-Bold.ttf').resolve().as_uri()
ln = ''.join(f'<div class="t" style="top:{270 + 132 * k}px;color:{c};font-size:{sz}px">{t}</div>' for k, (t, c, sz) in enumerate(LINHAS))
html = f'''<html><head><meta charset="utf-8"><style>@font-face{{font-family:Pop;src:url({font})}}
body{{margin:0}}#r{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Pop}}
.ch{{position:absolute;overflow:visible}} .bg{{position:absolute;left:0;top:0}}
.t{{position:absolute;left:0;width:1080px;text-align:center;line-height:1.02;white-space:nowrap;-webkit-text-stroke:18px #14101c;paint-order:stroke fill;text-shadow:0 10px 0 rgba(20,16,28,.45)}}
.pill{{position:absolute;left:50%;translate:-50% 0;background:#22213a;border:8px solid #f4f0e8;border-radius:70px;padding:8px 46px 14px;color:#ffd23f;font-size:84px;line-height:1.15;text-align:center;white-space:nowrap;box-shadow:0 10px 0 rgba(20,16,28,.35)}}
.pill span{{display:block;color:#f4f0e8;font-size:28px;letter-spacing:3px;text-align:center}}
.ft{{position:absolute;left:50%;translate:-50% 0;bottom:120px;background:#14101c;color:#fff;font-size:40px;letter-spacing:4px;padding:10px 34px;border-radius:16px;white-space:nowrap}}
</style></head><body><div id="r">{FUNDO}{ln}
<div class="pill" style="top:{PILL_Y}px;rotate:-4deg"><span>{PILL[0]}</span>{PILL[1]}</div>
{FRENTE}<div class="ft">OUTRA REALIDADE</div></div></body></html>'''
open(os.path.join(T, 'thumb.html'), 'w', encoding='utf-8').write(html)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.goto(Path(T, 'thumb.html').as_uri()); await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(T, 'thumb.png')); await b.close()
asyncio.run(main())
os.system(f'ffmpeg -v error -y -i "{os.path.join(T, "thumb.png")}" -q:v 2 "{os.path.join(PROJ, "thumb.jpg")}"')
print('thumb ok')
