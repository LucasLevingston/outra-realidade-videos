"""Thumb 1080x1920 do Short #130 (mesmo estilo 2D flat)."""
import os, sys, asyncio, runpy
from pathlib import Path
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
from playwright.async_api import async_playwright
F.main = lambda *a: None                                   # só reaproveita os desenhos e o elenco do vídeo
S = runpy.run_path(os.path.join(PROJ, 'flat_scenes.py'))
T = os.path.join(PROJ, '_thumb_tmp'); os.makedirs(T, exist_ok=True)
at = lambda s, x, y, r=0: f'<div style="position:absolute;left:{x}px;top:{y}px;rotate:{r}deg">{s}</div>'
LINHAS = [('E SE VOCÊ', '#fff', 132), ('REBOLASSE', '#ffd23f', 158), ('DE ESTRESSE?', '#ffd23f', 118)]
PILL_Y, PILL = 730, ('SEGUNDA-FEIRA, 08:00', 'IMPRESSORA: ERRO')
def boneco(cid, who, x, y, sc, pose, face, extra='', rot=0):
    ch = S['char'](cid, who, x, y, sc, pose, face)
    if extra: ch = ch.replace(f'</g><g id="{cid}-al">', extra + f'</g><g id="{cid}-al">', 1)
    return f'<div style="position:absolute;left:0;top:0;transform-origin:{x}px {y - 260}px;rotate:{rot}deg">{ch}</div>'
def riscos(cx, cy):
    return ''.join(f'<svg style="position:absolute;left:{cx + q * (230 + 48 * k) - 60}px;top:{cy - 90}px" width="120" height="180" viewBox="-60 -90 120 180"><path d="M0,-{70 - 16 * k} q{q * 44},{70 - 16 * k} 0,{140 - 32 * k}" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round"/></svg>' for q in (-1, 1) for k in range(2))
FUNDO = F.bg_sunburst('#27c4c9', '#0f5c78')
FRENTE = (at(S['impressora']('tp'), 20, 1270, -7) + riscos(630, 1500) + boneco('tv', 'valdir', 640, 1760, 1.12, 'hip', 'surprise', S['gravata_cracha'](), 6)
          + at(S['nota_svg']('#ffd23f') if 'nota_svg' in S and S['nota_svg'].__code__.co_argcount == 1 else '', 150, 1010, -12)
          + at(S['veia'](1.5), 880, 990, 8))
font = Path(PROJ, '..', '..', 'engine', 'fonts', 'Poppins-Bold.ttf').resolve().as_uri()
ln = ''.join(f'<div class="t" style="top:{(250, 385, 570)[k]}px;color:{c};font-size:{sz}px">{t}</div>' for k, (t, c, sz) in enumerate(LINHAS))
html = f'''<html><head><meta charset="utf-8"><style>@font-face{{font-family:Pop;src:url({font})}}
body{{margin:0}}#r{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Pop}}
.ch{{position:absolute;overflow:visible}} .bg{{position:absolute;left:0;top:0}}
.t{{position:absolute;left:0;width:1080px;text-align:center;line-height:1.02;white-space:nowrap;-webkit-text-stroke:18px #14101c;paint-order:stroke fill;text-shadow:0 10px 0 rgba(20,16,28,.45)}}
.pill{{position:absolute;left:50%;translate:-50% 0;background:#22213a;border:8px solid #f4f0e8;border-radius:70px;padding:8px 46px 14px;color:#ffd23f;font-size:84px;line-height:1.15;text-align:center;white-space:nowrap;box-shadow:0 10px 0 rgba(20,16,28,.35)}}
.pill span{{display:block;color:#f4f0e8;font-size:28px;letter-spacing:3px;text-align:center}}
.ft{{position:absolute;left:50%;translate:-50% 0;bottom:70px;background:#14101c;color:#fff;font-size:40px;letter-spacing:4px;padding:10px 34px;border-radius:16px;white-space:nowrap}}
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
