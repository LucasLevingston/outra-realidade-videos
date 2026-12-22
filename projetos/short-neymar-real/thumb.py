"""Thumb 1080x1920 (mesmo estilo 2D flat, padrão do canal)."""
import os, sys, re, asyncio, glob, types
from pathlib import Path
from playwright.async_api import async_playwright
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], 'nada']  # importa flat_scenes sem montar nem mixar
sys.path.insert(0, PROJ)
import flat_scenes as S
F = S.F
T = '/tmp/thumb_' + os.path.basename(PROJ); os.makedirs(T, exist_ok=True)
font = Path(PROJ, '..', '..', 'engine', 'fonts', 'Poppins-Bold.ttf').resolve().as_uri()
FUNDO = F.bg_sunburst(*S.SKY)
TITULO = [('E SE NEYMAR TIVESSE', '#fff'), ('JOGADO NO', '#ffd23f'), ('REAL MADRID?', '#ffd23f')]
ETIQUETA = ('NA FINAL DA EUROPA', '3 GOLS')
CENA = S.ch('ta', 'taina', 290, 1770, .92, 'cheer', 'surprise', apron='#f4f0e8') + S.ch('tb', 'onze', 770, 1770, 1.0, 'up', 'laugh', num=11) + S.obj('tc', S.ball(1.1), 474, 1590)
linhas = ''.join(f'<div class="t" style="top:{290 + 118 * k}px;color:{c};font-size:{S.fit(t, 116, 940, .7)}px">{t}</div>' for k, (t, c) in enumerate(TITULO))
html = f"""<html><head><meta charset="utf-8"><style>@font-face{{font-family:Pop;src:url({font})}}
body{{margin:0}}#r{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Pop}}
.ch{{position:absolute;overflow:visible}} .bg{{position:absolute;left:0;top:0}}
.t{{position:absolute;left:0;width:1080px;text-align:center;line-height:1.02;white-space:nowrap;-webkit-text-stroke:18px #14101c;paint-order:stroke fill;text-shadow:0 10px 0 rgba(20,16,28,.45)}}
.pill{{position:absolute;left:50%;translate:-50% 0;background:#22213a;border:8px solid #f4f0e8;border-radius:70px;padding:8px 46px 14px;color:#3ee08a;font-size:84px;white-space:nowrap;box-shadow:0 10px 0 rgba(20,16,28,.35);text-align:center}}
.pill span{{display:block;color:#f4f0e8;font-size:28px;letter-spacing:3px}}
.ft{{position:absolute;left:50%;translate:-50% 0;bottom:120px;background:#14101c;color:#fff;font-size:40px;letter-spacing:4px;padding:10px 34px;border-radius:16px;white-space:nowrap}}
</style></head><body><div id="r">{FUNDO}{linhas}
<div class="pill" style="top:675px;rotate:-4deg"><span>{ETIQUETA[0]}</span>{ETIQUETA[1]}</div>
{CENA}<div class="ft">OUTRA REALIDADE</div></div></body></html>"""
Path(T, 'thumb.html').write_text(html, encoding='utf-8')
async def main():
    async with async_playwright() as p:
        c = sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))
        b = await p.chromium.launch(args=['--allow-file-access-from-files'], **({'executable_path': c[-1]} if c else {}))
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.goto(Path(T, 'thumb.html').as_uri()); await pg.wait_for_timeout(500)
        await pg.screenshot(path=f'{T}/thumb.png'); await b.close()
asyncio.run(main())
os.system(f'ffmpeg -v error -y -i {T}/thumb.png -q:v 2 {PROJ}/thumb.jpg')
print('thumb ok')
