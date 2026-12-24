"""Ambientação do modo 2D flat: peças de cenário, figurantes detalhados e a camada que se mexe (vida).

Um cenário pede movimento com a marca `tag('estadio'|'cidade'|'rua'|'campo'|'interior'|'praca')` dentro do SVG; o
Comp.scene do flat2d coloca a camada entre o fundo e os personagens. Nada de escudo, logo ou marca.
"""
import numpy as np
import flat2d as F

OL = F.OL
W, H = 1080, 1920
CORES = ['#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2', '#ffb347', '#f4f0e8', '#8f6cc9']
PELES = ['#f2c49b', '#e0a878', '#c98a5e', '#8d5a3b', '#f7d7b8', '#a86e48']
CABELOS = ['#1d1a26', '#3a2616', '#6b3f22', '#b98a3a', '#9a96a8', '#8a3a2e']

def tag(kind): return f'<!--cen:{kind}-->'

# ------------------------------------------------------------------ figurantes
def pessoa(x, y, r, rng, shirt, bracos=False, costas=False, sw=None):
    """busto de figurante: cabeça (centro x, y; raio r), com cabelo, rosto, roupa e às vezes boné, óculos, barba"""
    sk = PELES[int(rng.integers(len(PELES)))]; hc = CABELOS[int(rng.integers(len(CABELOS)))]
    est = int(rng.integers(6)); sw = sw or max(3, r * .12); b = ''
    if bracos:
        for q in (-1, 1):
            hx, hy = x + q * r * (1.5 + rng.uniform(-.2, .3)), y - r * rng.uniform(.3, 1.3)
            d = f'M{x + q * r * .8:.0f},{y + r * 1.6:.0f} L{x + q * r * 1.5:.0f},{y + r * .9:.0f} L{hx:.0f},{hy:.0f}'
            b += (f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{r * .55:.0f}" stroke-linecap="round" stroke-linejoin="round"/>'
                  f'<path d="{d}" fill="none" stroke="{sk}" stroke-width="{r * .32:.0f}" stroke-linecap="round" stroke-linejoin="round"/>')
    if est == 1:  # cabelo comprido atrás
        b += f'<path d="M{x - r * 1.2:.0f},{y + r * 1.4:.0f} Q{x - r * 1.35:.0f},{y - r * 1.5:.0f} {x:.0f},{y - r * 1.3:.0f} Q{x + r * 1.35:.0f},{y - r * 1.5:.0f} {x + r * 1.2:.0f},{y + r * 1.4:.0f}Z" fill="{hc}" stroke="{OL}" stroke-width="{sw:.1f}"/>'
    corpo = f'M{x - r * 1.25:.0f},{y + r * 5:.0f} L{x - r * 1.15:.0f},{y + r * 1.8:.0f} Q{x:.0f},{y + r * .55:.0f} {x + r * 1.15:.0f},{y + r * 1.8:.0f} L{x + r * 1.25:.0f},{y + r * 5:.0f}Z'
    b += f'<path d="{corpo}" fill="{shirt}" stroke="{OL}" stroke-width="{sw:.1f}"/>'
    b += f'<path d="M{x - r * .42:.0f},{y + r * 1.12:.0f} Q{x:.0f},{y + r * 1.6:.0f} {x + r * .42:.0f},{y + r * 1.12:.0f}" fill="none" stroke="{OL}" stroke-width="{sw * .8:.1f}"/>'
    if int(rng.integers(3)) == 0:  # listras na camisa
        b += f'<path d="M{x - r * .55:.0f},{y + r * 1.6:.0f} v{r * 3:.0f} M{x + r * .55:.0f},{y + r * 1.6:.0f} v{r * 3:.0f}" stroke="#fff" stroke-width="{r * .28:.0f}" opacity=".6"/>'
    b += ''.join(f'<circle cx="{x + q * r:.0f}" cy="{y + r * .1:.0f}" r="{r * .22:.1f}" fill="{sk}" stroke="{OL}" stroke-width="{sw * .8:.1f}"/>' for q in (-1, 1))
    b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{sk}" stroke="{OL}" stroke-width="{sw:.1f}"/>'
    if not costas:
        b += ''.join(f'<circle cx="{x + q * r * .34:.0f}" cy="{y + r * .06:.0f}" r="{r * .12:.1f}" fill="{OL}"/>' for q in (-1, 1))
        b += ''.join(f'<path d="M{x + q * r * .18:.0f},{y - r * .2:.0f} l{q * r * .34:.0f},{-r * .04:.0f}" stroke="{OL}" stroke-width="{sw * .8:.1f}" stroke-linecap="round"/>' for q in (-1, 1))
        if int(rng.integers(2)):
            b += f'<path d="M{x - r * .34:.0f},{y + r * .42:.0f} Q{x:.0f},{y + r * .86:.0f} {x + r * .34:.0f},{y + r * .42:.0f}Z" fill="#7a2a3a" stroke="{OL}" stroke-width="{sw * .6:.1f}"/>'
        else:
            b += f'<path d="M{x - r * .28:.0f},{y + r * .5:.0f} Q{x:.0f},{y + r * .72:.0f} {x + r * .28:.0f},{y + r * .5:.0f}" fill="none" stroke="{OL}" stroke-width="{sw * .8:.1f}" stroke-linecap="round"/>'
    topo = f'M{x - r:.0f},{y - r * .05:.0f} Q{x - r * .95:.0f},{y - r * 1.25:.0f} {x:.0f},{y - r * 1.15:.0f} Q{x + r * .95:.0f},{y - r * 1.25:.0f} {x + r:.0f},{y - r * .05:.0f} Q{x + r * .4:.0f},{y - r * .8:.0f} {x - r:.0f},{y - r * .05:.0f}Z'
    if est == 2:  # cacheado
        b += ''.join(f'<circle cx="{x + dx * r:.0f}" cy="{y + dy * r:.0f}" r="{r * .42:.0f}" fill="{hc}" stroke="{OL}" stroke-width="{sw * .7:.1f}"/>' for dx, dy in ((-.8, -.45), (-.42, -.9), (.08, -1.02), (.55, -.85), (.85, -.4)))
    elif est == 3:  # boné
        c = CORES[int(rng.integers(len(CORES)))]
        b += f'<path d="{topo}" fill="{c}" stroke="{OL}" stroke-width="{sw:.1f}"/><path d="M{x - r * .1:.0f},{y - r * .62:.0f} h{r * 1.4:.0f}" stroke="{OL}" stroke-width="{r * .24:.0f}" stroke-linecap="round"/>'
    elif est == 4:  # coque
        b += f'<circle cx="{x:.0f}" cy="{y - r * 1.25:.0f}" r="{r * .45:.0f}" fill="{hc}" stroke="{OL}" stroke-width="{sw:.1f}"/><path d="{topo}" fill="{hc}" stroke="{OL}" stroke-width="{sw:.1f}"/>'
    else:
        b += f'<path d="{topo}" fill="{hc}" stroke="{OL}" stroke-width="{sw:.1f}"/>'
    if not costas and int(rng.integers(7)) == 0:
        b += ''.join(f'<circle cx="{x + q * r * .34:.0f}" cy="{y + r * .06:.0f}" r="{r * .27:.1f}" fill="none" stroke="{OL}" stroke-width="{sw * .7:.1f}"/>' for q in (-1, 1))
    return b

def figurantes(id_, y, n=9, r=44, seed=1, shirts=CORES, bracos=True, x0=-20, x1=1100):
    """fileira de figurantes/torcedores (mesma assinatura do antigo crowd dos projetos)"""
    rng = np.random.default_rng(seed); b = ''
    for k in range(n):
        x = x0 + (x1 - x0) * (k + .5) / n; yy = y + int(rng.integers(-16, 16))
        b += pessoa(x, yy, r, rng, shirts[int(rng.integers(len(shirts)))], bracos=bracos and rng.random() < .8)
    return f'<svg id="{id_}" class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:visible">{b}</svg>'

# ------------------------------------------------------------------ peças soltas (fragmentos SVG)
def arvore(x, y, s=1.0, fruta='#ffb347'):
    b = (f'<path d="M{x - 18 * s},{y} Q{x - 8 * s},{y - 110 * s} {x - 16 * s},{y - 200 * s} L{x + 18 * s},{y - 200 * s} Q{x + 8 * s},{y - 100 * s} {x + 22 * s},{y}Z" fill="#8a5a3c" stroke="{OL}" stroke-width="5"/>'
         f'<path d="M{x},{y - 140 * s} l{-44 * s},{-60 * s} M{x + 4},{y - 120 * s} l{46 * s},{-70 * s}" stroke="{OL}" stroke-width="6" fill="none"/>')
    for dx, dy, r, c in ((-70, -220, 62, '#2f8f52'), (70, -228, 60, '#2f8f52'), (0, -290, 78, '#3fae66'), (-34, -212, 58, '#37a05c'), (40, -214, 54, '#37a05c')):
        b += f'<circle cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" r="{r * s:.0f}" fill="{c}" stroke="{OL}" stroke-width="5"/>'
        b += f'<path d="M{x + (dx - r * .5) * s:.0f},{y + (dy - r * .1) * s:.0f} q{14 * s:.0f},{-20 * s:.0f} {32 * s:.0f},{-12 * s:.0f}" fill="none" stroke="#8fe0a0" stroke-width="6" stroke-linecap="round" opacity=".7"/>'
    if fruta:
        b += ''.join(f'<ellipse cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" rx="{10 * s:.0f}" ry="{14 * s:.0f}" fill="{fruta}" stroke="{OL}" stroke-width="3"/>' for dx, dy in ((-80, -190), (-20, -270), (48, -250), (90, -200), (10, -196)))
    return b

def vaso(x, y, s=1.0, flor='#e8483a'):
    b = ''.join(f'<path d="M{x},{y - 30 * s} q{dx * s:.0f},{-30 * s:.0f} {dx * 1.6 * s:.0f},{-44 * s:.0f}" fill="none" stroke="#2f8f52" stroke-width="{6 * s:.0f}" stroke-linecap="round"/>'
                f'<circle cx="{x + dx * 1.6 * s:.0f}" cy="{y - 76 * s:.0f}" r="{9 * s:.0f}" fill="{flor}" stroke="{OL}" stroke-width="3"/>' for dx in (-16, 0, 16))
    return b + f'<path d="M{x - 26 * s},{y - 34 * s} h{52 * s} l{-8 * s},{34 * s} h{-36 * s}Z" fill="#c9704a" stroke="{OL}" stroke-width="4"/>'

def poste_fios(x, y0=760, y1=1510, fios=True):
    b = (f'<rect x="{x - 9}" y="{y0}" width="18" height="{y1 - y0}" fill="#8a7a6a" stroke="{OL}" stroke-width="5"/><path d="M{x - 46},{y0 + 24} h92 M{x - 36},{y0 + 62} h72" stroke="{OL}" stroke-width="9"/>'
         + ''.join(f'<circle cx="{x + d}" cy="{y0 + 14}" r="7" fill="#7fd6ff" stroke="{OL}" stroke-width="3"/>' for d in (-40, 0, 40)))
    if fios:
        b += ''.join(f'<path d="M-20,{y0 + d} Q{x / 2},{y0 + d + 70} {x},{y0 + d} T{W + 40},{y0 + d + 30}" fill="none" stroke="{OL}" stroke-width="3" opacity=".75"/>' for d in (22, 60))
    return b

def luminaria(x, y, aceso=False):
    halo = f'<circle cx="{x + 46}" cy="{y + 18}" r="70" fill="#ffe9a0" opacity=".28"/>' if aceso else ''
    return (halo + f'<path d="M{x},1516 V{y} q0,-24 46,-10" fill="none" stroke="{OL}" stroke-width="16"/><path d="M{x},1516 V{y} q0,-24 46,-10" fill="none" stroke="#5a5a78" stroke-width="7"/>'
            f'<path d="M{x + 28},{y - 2} h38 l-6,26 h-26Z" fill="{"#fff3a0" if aceso else "#e9e2d4"}" stroke="{OL}" stroke-width="4"/>')

def bicicleta(x, y, s=1.0, cor='#e8483a'):
    R = 46 * s
    b = ''.join(f'<circle cx="{x + q * 66 * s:.0f}" cy="{y - R:.0f}" r="{R:.0f}" fill="none" stroke="{OL}" stroke-width="10"/><circle cx="{x + q * 66 * s:.0f}" cy="{y - R:.0f}" r="5" fill="{OL}"/>'
                + ''.join(f'<path d="M{x + q * 66 * s:.0f},{y - R:.0f} l{R * .8 * np.cos(a):.0f},{R * .8 * np.sin(a):.0f}" stroke="{OL}" stroke-width="2"/>' for a in np.linspace(0, 6.28, 8)) for q in (-1, 1))
    d = f'M{x - 66 * s},{y - R} L{x - 18 * s},{y - 100 * s} L{x + 40 * s},{y - 100 * s} L{x + 2 * s},{y - R}Z M{x - 18 * s},{y - 100 * s} L{x + 2 * s},{y - R} M{x + 40 * s},{y - 100 * s} L{x + 66 * s},{y - R}'
    return b + (f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="9" stroke-linejoin="round"/>'
                f'<path d="M{x - 34 * s},{y - 112 * s} h{30 * s} M{x + 34 * s},{y - 100 * s} l{-2 * s},{-24 * s} h{24 * s}" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>')

def cachorro(x, y, s=1.0, cor='#c98a4a'):
    """vira-lata caramelo olhando para a direita, patas em y"""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<ellipse cx="0" cy="2" rx="70" ry="9" fill="#000" opacity=".15"/>'
    g += ''.join(f'<rect x="{px}" y="-46" width="16" height="46" rx="8" fill="{cor}" stroke="{OL}" stroke-width="5"/>' for px in (-52, -28, 16, 40))
    g += f'<path d="M-56,-70 q-36,-16 -26,-46" fill="none" stroke="{OL}" stroke-width="18" stroke-linecap="round"/><path d="M-56,-70 q-36,-16 -26,-46" fill="none" stroke="{cor}" stroke-width="9" stroke-linecap="round"/>'
    g += f'<ellipse cx="0" cy="-58" rx="66" ry="34" fill="{cor}" stroke="{OL}" stroke-width="5"/><ellipse cx="14" cy="-44" rx="30" ry="14" fill="#f2d7a8"/>'
    g += f'<circle cx="64" cy="-100" r="34" fill="{cor}" stroke="{OL}" stroke-width="5"/><ellipse cx="90" cy="-88" rx="22" ry="15" fill="#f2d7a8" stroke="{OL}" stroke-width="4"/><circle cx="108" cy="-92" r="7" fill="{OL}"/>'
    g += f'<path d="M42,-124 q-20,6 -12,40 q18,-2 24,-30Z M70,-132 q22,-6 26,22 q-16,6 -28,-10Z" fill="#8a5a32" stroke="{OL}" stroke-width="4"/><circle cx="70" cy="-108" r="5" fill="{OL}"/>'
    g += f'<path d="M84,-76 q6,12 14,2" fill="#ea6f82" stroke="{OL}" stroke-width="3"/>'
    return g + '</g>'

def galinha(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-6,-10 v12 M10,-10 v12" stroke="#e89020" stroke-width="5"/><path d="M-34,-36 q-22,-10 -16,-32 q14,4 24,18Z" fill="#f4f0e8" stroke="{OL}" stroke-width="4"/>'
            f'<ellipse cx="0" cy="-30" rx="32" ry="24" fill="#f4f0e8" stroke="{OL}" stroke-width="4"/><circle cx="26" cy="-58" r="15" fill="#f4f0e8" stroke="{OL}" stroke-width="4"/>'
            f'<path d="M18,-72 q4,-12 9,-2 q8,-8 8,6" fill="#e8483a" stroke="{OL}" stroke-width="3"/><path d="M40,-60 l16,5 -15,7Z" fill="#ffb02e" stroke="{OL}" stroke-width="3"/><circle cx="30" cy="-62" r="3.5" fill="{OL}"/></g>')

def bandeirinhas(y, cores=('#ffd23f', '#2fbf71', '#4a9be8', '#e8483a'), sag=60, x0=-20, x1=1100, n=14):
    out = f'<path d="M{x0},{y} Q{(x0 + x1) / 2},{y + sag * 2} {x1},{y}" fill="none" stroke="{OL}" stroke-width="4"/>'
    for k in range(n):
        u = (k + .35) / n; x = x0 + (x1 - x0) * u; yy = y + 4 * sag * u * (1 - u)
        out += f'<path d="M{x:.0f},{yy:.0f} h46 l-23,50Z" fill="{cores[k % len(cores)]}" stroke="{OL}" stroke-width="4"/>'
    return out

# ------------------------------------------------------------------ estádio e cidade (usados pelo flat2d)
def arquibancada(seed=7, cores=('#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2', '#ffb347', '#f4f0e8', '#1d1a26')):
    """torcida com ombros, cabeça e cabelo; a cor da camisa fica no círculo r="16" (os projetos a trocam)"""
    rng = np.random.default_rng(seed); b = ''
    for row, y in enumerate((752, 816, 880, 944, 1008)):
        b += f'<rect x="0" y="{y + 30}" width="{W}" height="12" fill="#3f3170" opacity=".8"/>'
        for k in range(20):
            x = 4 + k * 57 + (row % 2) * 28 + int(rng.integers(-6, 7)); yy = y + int(rng.integers(-5, 6))
            c = cores[int(rng.integers(len(cores)))]; sk = PELES[int(rng.integers(len(PELES)))]; hc = CABELOS[int(rng.integers(len(CABELOS)))]
            if rng.random() < .3:
                b += f'<path d="M{x - 12},{yy + 18} L{x - 26},{yy - 16} M{x + 12},{yy + 18} L{x + 26},{yy - 16}" stroke="{sk}" stroke-width="8" stroke-linecap="round"/>'
            b += f'<circle cx="{x}" cy="{yy + 26}" r="16" fill="{c}" stroke="{OL}" stroke-width="3"/>'
            b += f'<circle cx="{x}" cy="{yy}" r="13" fill="{sk}" stroke="{OL}" stroke-width="3"/><path d="M{x - 13},{yy - 1} Q{x - 12},{yy - 17} {x},{yy - 15} Q{x + 12},{yy - 17} {x + 13},{yy - 1} Q{x},{yy - 10} {x - 13},{yy - 1}Z" fill="{hc}"/>'
            b += f'<circle cx="{x - 4}" cy="{yy + 1}" r="2" fill="{OL}"/><circle cx="{x + 4}" cy="{yy + 1}" r="2" fill="{OL}"/>'
            if rng.random() < .35: b += f'<ellipse cx="{x}" cy="{yy + 7}" rx="4" ry="3" fill="#7a2a3a"/>'
    return b

def cobertura():
    """marquise do estádio, faixas da torcida"""
    b = f'<path d="M-20,668 Q540,612 1100,668 L1100,712 Q540,668 -20,712Z" fill="#c9c9d6" stroke="{OL}" stroke-width="6"/>'
    b += ''.join(f'<path d="M{x},{655 - 28 * (1 - ((x - 540) / 560) ** 2):.0f} v34" stroke="{OL}" stroke-width="4" opacity=".6"/>' for x in range(30, W, 85))
    return b

def faixas_e_placas():
    b = ''
    for x, w, c, t, tc in ((40, 250, '#f4f0e8', 'VAMOS!', '#24203a'), (792, 250, '#ffd23f', 'É HOJE', '#24203a')):
        b += f'<path d="M{x},718 h{w} v54 q-{w / 2},16 -{w},0Z" fill="{c}" stroke="{OL}" stroke-width="5"/><text x="{x + w / 2}" y="760" font-family="Pop" font-size="36" text-anchor="middle" fill="{tc}">{t}</text>'
    for k, x in enumerate(range(-10, W, 182)):  # placas de publicidade sem marca: só formas
        c = ('#4a9be8', '#e8483a', '#2fbf71', '#8f6cc9', '#ffb347', '#22213a')[k]
        b += f'<rect x="{x}" y="1070" width="178" height="50" fill="{c}" stroke="{OL}" stroke-width="5"/>'
        b += f'<circle cx="{x + 36}" cy="1095" r="14" fill="#fff" opacity=".9"/><path d="M{x + 66},1088 h80 M{x + 66},1104 h54" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".85"/>'
    for x in (70, 180, 905, 1010):  # fotógrafos na beira do campo
        b += (f'<path d="M{x - 30},1122 q4,-44 30,-44 q26,0 30,44Z" fill="#3a3a5a" stroke="{OL}" stroke-width="4"/><circle cx="{x}" cy="1068" r="15" fill="#c98a5e" stroke="{OL}" stroke-width="4"/>'
              f'<rect x="{x - 18}" y="1064" width="36" height="22" rx="4" fill="#22213a" stroke="{OL}" stroke-width="3"/><circle cx="{x}" cy="1076" r="8" fill="#7fd6ff" stroke="{OL}" stroke-width="3"/>')
    return b

def grama():
    rng = np.random.default_rng(3); b = ''
    for _ in range(150):
        x, y = int(rng.integers(0, W)), int(rng.integers(1150, 1900))
        b += f'<path d="M{x},{y} l4,-12 l4,11 l5,-9" fill="none" stroke="#2c7a3e" stroke-width="3" stroke-linecap="round"/>'
    for x, q in ((34, 1), (1046, -1)):  # bandeirinhas de escanteio
        b += f'<path d="M{x},1230 v-130" stroke="{OL}" stroke-width="8"/><path d="M{x},1100 l{q * 56},18 l{-q * 56},22Z" fill="#ffd23f" stroke="{OL}" stroke-width="4"/>'
    return b

def cidade_detalhes(mode, seed=3):
    """lojas com toldo, árvores, postes, fios e gente na calçada"""
    night = mode == 'night'; rng = np.random.default_rng(seed + 40); b = ''
    for k, x in enumerate(range(10, W, 270)):
        c = CORES[(k + seed) % 6]
        b += f'<rect x="{x}" y="1392" width="220" height="120" fill="{"#4a4478" if night else "#f4ead6"}" stroke="{OL}" stroke-width="5"/>'
        b += f'<rect x="{x + 18}" y="1424" width="80" height="88" fill="{"#ffd98a" if night else "#a8dcf0"}" stroke="{OL}" stroke-width="4"/><rect x="{x + 126}" y="1420" width="70" height="92" rx="6" fill="#8a5a3c" stroke="{OL}" stroke-width="4"/>'
        b += ''.join(f'<path d="M{x - 8 + i * 39},1378 h39 v28 q-19,18 -39,0Z" fill="{c if i % 2 == 0 else "#fff6e0"}" stroke="{OL}" stroke-width="4"/>' for i in range(6))
    b += luminaria(150, 1200, night) + luminaria(830, 1180, night) + arvore(330, 1514, .62, None) + arvore(1000, 1514, .7)
    for x in (80, 560, 660, 900):
        b += pessoa(x, 1446 + int(rng.integers(-8, 8)), 22, rng, CORES[int(rng.integers(8))])
    b += poste_fios(590, 830, 1512)
    return b

def passaros(y, cor=OL, n=3):
    return ''.join(f'<path d="M{i * 62},{y + (i % 2) * 34} q14,-18 26,0 q12,-18 26,0" fill="none" stroke="{cor}" stroke-width="6" stroke-linecap="round"/>' for i in range(n))

def nuvem(x, y, s=1.0, c='#ffffff', sombra='#cfe3f2'):
    d = f'M{x - 110 * s:.0f},{y:.0f} q{-34 * s:.0f},{-6 * s:.0f} {-26 * s:.0f},{-40 * s:.0f} q{16 * s:.0f},{-32 * s:.0f} {52 * s:.0f},{-20 * s:.0f} q{22 * s:.0f},{-56 * s:.0f} {82 * s:.0f},{-34 * s:.0f} q{46 * s:.0f},{-34 * s:.0f} {78 * s:.0f},{14 * s:.0f} q{52 * s:.0f},{-6 * s:.0f} {46 * s:.0f},{42 * s:.0f} q{-4 * s:.0f},{38 * s:.0f} {-40 * s:.0f},{38 * s:.0f}Z'
    return (f'<path d="{d}" fill="{c}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/><path d="M{x - 104 * s:.0f},{y - 9 * s:.0f} q{60 * s:.0f},{-22 * s:.0f} {110 * s:.0f},{-6 * s:.0f} t{104 * s:.0f},{-10 * s:.0f}" fill="none" stroke="{sombra}" stroke-width="{12 * s:.0f}" stroke-linecap="round"/>'
            f'<path d="M{x - 52 * s:.0f},{y - 62 * s:.0f} q{22 * s:.0f},{-34 * s:.0f} {54 * s:.0f},{-20 * s:.0f}" fill="none" stroke="#fff" stroke-width="{7 * s:.0f}" stroke-linecap="round" opacity=".8"/>')

def ceu_estadio(light):
    """céu com profundidade: nuvens (dia e tarde) ou estrelas, lua e prédios acesos (noite), halo nos refletores"""
    rng = np.random.default_rng(29); b = ''
    if light == 'night':
        b += ''.join(f'<circle cx="{int(rng.integers(0, W))}" cy="{int(rng.integers(10, 560))}" r="{1.5 + rng.random() * 2.5:.1f}" fill="#fff" opacity="{.35 + rng.random() * .6:.2f}"/>' for _ in range(85))
        x = -10
        while x < W:
            w, h = int(rng.integers(50, 105)), int(rng.integers(50, 170)); b += f'<rect x="{x}" y="{668 - h}" width="{w}" height="{h}" fill="#2b2358" stroke="#1b1640" stroke-width="4"/>'
            b += ''.join(f'<rect x="{x + 9 + i * 17}" y="{680 - h + j * 24}" width="8" height="11" fill="#ffd98a" opacity="{(.15, .85)[int(rng.random() < .5)]}"/>' for i in range((w - 14) // 17) for j in range(max(1, (h - 24) // 24)))
            x += w + 4
        b += ''.join(f'<circle cx="{x}" cy="95" r="{r}" fill="#fff3c4" opacity="{o}"/>' for x in (128, 954) for r, o in ((210, .07), (140, .1), (90, .16)))
    else:
        c, so = ('#ffffff', '#cfe3f2') if light == 'day' else ('#ffd9b8', '#f0a58c')
        b += nuvem(250, 260, 1.0, c, so) + nuvem(700, 190, .7, c, so) + nuvem(560, 560, 1.15, c, so) + nuvem(980, 480, .8, c, so) + nuvem(60, 520, .7, c, so)
    return b

def campo_vivo(light):
    """gramado com corte, luz, bancos de reserva, câmera de TV, gandulas, irrigação e marcas de jogo"""
    rng = np.random.default_rng(41); b = ''
    b += f'<path d="M0,1134 H{W} V1190 Q540,1164 0,1190Z" fill="#14101c" opacity=".2"/>'                                                     # sombra da arquibancada
    b += ''.join(f'<path d="M0,{y} H{W}" stroke="#ffffff" stroke-width="{h}" opacity=".045"/>' for y, h in ((1230, 34), (1330, 46), (1460, 62), (1630, 80), (1830, 96)))
    if light == 'night': b += ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .28:.0f}" fill="#eaffc8" opacity=".12"/>' for x, y, r in ((250, 1500, 330), (850, 1500, 330), (540, 1740, 460)))
    for _ in range(26):                                                                                                                      # torrões e falhas
        x, y = int(rng.integers(20, W - 20)), int(rng.integers(1240, 1890)); b += f'<path d="M{x},{y} q9,-7 20,-1 q8,7 -4,9 q-13,2 -16,-8Z" fill="{("#2f7d42", "#58b562", "#6a4a2e")[int(rng.integers(3))]}" opacity=".65"/>'
    for _ in range(60):
        x, y = int(rng.integers(0, W)), int(rng.integers(1420, 1910)); b += f'<path d="M{x},{y} q-3,-15 -9,-20 M{x},{y} q1,-17 3,-25 M{x},{y} q5,-13 12,-17" fill="none" stroke="#5fbf66" stroke-width="3" stroke-linecap="round" opacity=".8"/>'
    for q, x in ((1, 226), (-1, 854)):                                                                                                       # bancos de reserva com gente
        b += f'<path d="M{x - 92},1196 v-58 q0,-28 28,-28 h128 q28,0 28,28 v58Z" fill="#7fc4e8" fill-opacity=".8" stroke="{OL}" stroke-width="6"/>'
        b += ''.join(f'<path d="M{x - 66 + k * 44 - 17},1192 q2,-34 17,-34 t17,34Z" fill="{("#ffd23f", "#e8483a")[q < 0]}" stroke="{OL}" stroke-width="4"/><circle cx="{x - 66 + k * 44}" cy="1146" r="13" fill="{PELES[k % len(PELES)]}" stroke="{OL}" stroke-width="4"/><path d="M{x - 79 + k * 44},1144 q2,-16 13,-15 t13,15Z" fill="{CABELOS[k % len(CABELOS)]}"/>' for k in range(4))
        b += f'<path d="M{x - 96},1198 h192" stroke="{OL}" stroke-width="9" stroke-linecap="round"/><path d="M{x - 78},1126 q24,-10 60,-8" stroke="#fff" stroke-width="6" fill="none" opacity=".8" stroke-linecap="round"/>'
    b += (f'<path d="M540,1206 l-34,44 M540,1206 l34,44 M540,1206 v44" stroke="{OL}" stroke-width="7" stroke-linecap="round"/><rect x="500" y="1164" width="76" height="42" rx="8" fill="#3a3a5a" stroke="{OL}" stroke-width="6"/>'
          f'<rect x="478" y="1174" width="26" height="24" rx="4" fill="#7fd6ff" stroke="{OL}" stroke-width="5"/><circle cx="560" cy="1176" r="6" fill="#ff4a4a"/>')
    for x, y in ((388, 1218), (694, 1220)):                                                                                                  # gandulas com bola
        b += (f'<path d="M{x - 15},{y + 30} v-22 q0,-20 15,-20 t15,20 v22Z" fill="#8f6cc9" stroke="{OL}" stroke-width="4"/><circle cx="{x}" cy="{y - 24}" r="13" fill="#c98a5e" stroke="{OL}" stroke-width="4"/><path d="M{x - 13},{y - 26} q3,-15 13,-14 t13,14Z" fill="#2a1a14"/>'
              f'<circle cx="{x}" cy="{y + 6}" r="10" fill="#fff" stroke="{OL}" stroke-width="4"/>')
    b += ''.join(f'<path d="M{x},{y} l{q * 13},-3 M{x + q * 18},{y + 9} l{q * 13},-3" stroke="#2c6e3c" stroke-width="6" stroke-linecap="round" opacity=".7"/>' for x, y, q in ((180, 1700, 1), (300, 1660, 1), (760, 1720, -1), (880, 1650, -1), (470, 1840, 1)))
    return b

# ------------------------------------------------------------------ camada que se mexe
_n = [0]
def vida(C, kind, t0, t1):
    _n[0] += 1; p = f'vd{_n[0]}'; d = round(t1 - t0, 3); b = ''; rng = np.random.default_rng(_n[0] * 17)
    def g(i, body): return f'<g id="{p}{i}">{body}</g>'
    def voa(i, y, dx=420, col=OL):
        C.tween(f'#{p}{i}', {'x': -260}, {'x': -260 + dx + d * 90, 'y': -50, 'duration': d, 'ease': 'none'}, t0)
        return g(i, passaros(y, col))
    def balanca(sel, a, dur, origin, t=t0):
        C.tween(sel, {'rotation': -a}, {'rotation': a, 'svgOrigin': origin, 'duration': dur, 'repeat': max(1, int(d / dur)), 'yoyo': True, 'ease': 'sine.inOut'}, t)
    if kind == 'estadio':
        for i in range(16):  # flashes das câmeras
            x, y = int(rng.integers(20, 1060)), int(rng.integers(745, 1035))
            b += g(f'f{i}', f'<path d="M{x},{y - 20} l5,15 15,5 -15,5 -5,15 -5,-15 -15,-5 15,-5Z" fill="#fff"/>')
            C.tween(f'#{p}f{i}', {'opacity': 0}, {'opacity': 1, 'duration': 0.09, 'yoyo': True, 'repeat': max(1, int(d / 0.9)) * 2 - 1, 'repeatDelay': 0.36}, t0 + (i % 8) * 0.11)
        for i, (x, c) in enumerate(((110, '#e8483a'), (330, '#ffd23f'), (760, '#f4f0e8'), (975, '#2fbf71'))):  # bandeiras
            b += g(f'b{i}', f'<path d="M{x},1010 V790" stroke="{OL}" stroke-width="9"/><path d="M{x},792 q34,-20 64,0 t64,0 v70 q-34,20 -64,0 t-64,0Z" fill="{c}" stroke="{OL}" stroke-width="5"/><path d="M{x},824 q34,-20 64,0 t64,0" fill="none" stroke="#fff" stroke-width="12" opacity=".75"/>')
            balanca(f'#{p}b{i}', 11, 0.55 + 0.07 * i, f'{x} 1010')
    elif kind in ('cidade', 'rua', 'praca', 'campo'):
        b += voa('v', 620 if kind != 'campo' else 520)
        for i in range(7):  # folhas no vento
            x, y = int(rng.integers(0, 1000)), int(rng.integers(900, 1500))
            b += g(f'l{i}', f'<ellipse cx="{x}" cy="{y}" rx="13" ry="7" fill="{("#3fae66", "#c9a03a")[i % 2]}" stroke="{OL}" stroke-width="3"/>')
            C.tween(f'#{p}l{i}', {'x': -60, 'y': 0, 'rotation': 0}, {'x': 90 + d * 25, 'y': 60 + i * 12, 'rotation': 220, 'transformOrigin': '50% 50%', 'duration': d, 'ease': 'sine.inOut'}, t0)
        if kind == 'cidade':
            b += g('c', f'<path d="M0,1648 q6,-44 52,-48 l26,-44 h122 l42,44 q58,6 62,48 v30 h-304Z" fill="#4a9be8" stroke="{OL}" stroke-width="7"/><path d="M90,1598 l18,-30 h38 v30Z M160,1568 h32 l30,30 h-62Z" fill="#c6eefc" stroke="{OL}" stroke-width="5"/>'
                       + ''.join(f'<circle cx="{x}" cy="1680" r="30" fill="#22213a" stroke="{OL}" stroke-width="6"/><circle cx="{x}" cy="1680" r="11" fill="#c9c9d6"/>' for x in (70, 236)))
            C.tween(f'#{p}c', {'x': 1120}, {'x': 1120 - 260 - d * 260, 'duration': d, 'ease': 'none'}, t0)
        elif kind in ('rua', 'praca'):
            b += g('dog', cachorro(0, 1590, .9))
            C.tween(f'#{p}dog', {'x': 60}, {'x': 60 + d * 55, 'duration': d, 'ease': 'none'}, t0)
            C.tween(f'#{p}dog', {'y': 0}, {'y': -9, 'duration': 0.18, 'repeat': max(1, int(d / 0.18)), 'yoyo': True}, t0)
        if kind == 'campo':  # pipa no céu
            b += g('pipa', f'<path d="M820,250 l62,74 -62,100 -62,-100Z" fill="#e8483a" stroke="{OL}" stroke-width="6"/><path d="M820,250 v174 M758,324 h124" stroke="{OL}" stroke-width="4"/>'
                           f'<path d="M820,424 q-40,50 0,90 t-6,100" fill="none" stroke="{OL}" stroke-width="4"/>' + ''.join(f'<path d="M{x - 13},{y - 9} l26,18 v-18 l-26,18Z" fill="#ffd23f" stroke="{OL}" stroke-width="3"/>' for x, y in ((800, 468), (820, 525), (816, 592))))
            balanca(f'#{p}pipa', 7, 0.8, '820 700')
    elif kind == 'ceu':  # revoada ao longe
        b += voa('v', 640, col='#4a3a5a') + voa('w', 760, 300, '#4a3a5a')
    elif kind == 'flashes':
        for i in range(12):
            x, y = int(rng.integers(160, 920)), int(rng.integers(1620, 1880))
            b += g(f'f{i}', f'<path d="M{x},{y - 22} l6,16 16,6 -16,6 -6,16 -6,-16 -16,-6 16,-6Z" fill="#fff"/>')
            C.tween(f'#{p}f{i}', {'opacity': 0}, {'opacity': 1, 'duration': 0.1, 'yoyo': True, 'repeat': max(1, int(d / 0.8)) * 2 - 1, 'repeatDelay': 0.3}, t0 + (i % 6) * 0.13)
    elif kind == 'interior':  # samambaias penduradas nos cantos, balançando
        for i, x in enumerate((48, 1032)):
            folhas = ''.join(f'<path d="M{x},250 q{dx * .5},-44 {dx},{h}" fill="none" stroke="{OL}" stroke-width="17" stroke-linecap="round"/><path d="M{x},250 q{dx * .5},-44 {dx},{h}" fill="none" stroke="{c}" stroke-width="9" stroke-linecap="round"/>'
                             for dx, h, c in ((-70, 66, '#3fae66'), (-42, 130, '#2f8f52'), (-12, 96, '#3fae66'), (20, 148, '#2f8f52'), (48, 84, '#3fae66'), (74, 44, '#2f8f52')))
            b += g(f'p{i}', f'<path d="M{x},-30 L{x - 40},236 M{x},-30 L{x + 40},236 M{x},-30 V236" stroke="{OL}" stroke-width="4"/>{folhas}<path d="M{x - 46},236 h92 l-18,54 h-56Z" fill="#c9704a" stroke="{OL}" stroke-width="5"/>')
            balanca(f'#{p}p{i}', 4, 1.1 + .2 * i, f'{x} 0')
    elif kind == 'vapor':  # fumaça subindo dos salgados e do fogão
        for i in range(9):
            x, y = (130, 470, 930)[i % 3] + i * 6, 1360 - (i % 3) * 20
            b += g(f's{i}', f'<path d="M{x},{y} q-22,-28 0,-54 q22,-28 0,-56" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/>')
            C.tween(f'#{p}s{i}', {'y': 40, 'opacity': 0}, {'y': -80, 'opacity': 0.75, 'duration': 0.9, 'repeat': max(1, int(d / 0.9)), 'ease': 'sine.out'}, t0 + (i % 4) * 0.22)
    return f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{b}</svg>'

# ------------------------------------------------------------------ cômodos (bg_room do flat2d)
def _quadro(x, y, w, h, c):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fff6e0" stroke="{OL}" stroke-width="7"/><circle cx="{x + w * .36}" cy="{y + h * .42}" r="{w * .17}" fill="{c}" stroke="{OL}" stroke-width="4"/>'
            f'<path d="M{x + 10},{y + h - 16} l{w * .3},{-h * .3} l{w * .2},{h * .16} l{w * .16},{-h * .14} l{w * .2},{h * .28}Z" fill="#7ec8a0" stroke="{OL}" stroke-width="4"/>')
def _prateleira(x, y, w, seed=1):
    rng = np.random.default_rng(seed); b = f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="6" fill="#a26b45" stroke="{OL}" stroke-width="5"/>'
    cx = x + 14
    while cx < x + w - 40:
        hh = int(rng.integers(52, 92)); ww = int(rng.integers(18, 30))
        b += f'<rect x="{cx}" y="{y - hh}" width="{ww}" height="{hh}" fill="{CORES[int(rng.integers(6))]}" stroke="{OL}" stroke-width="4"/><path d="M{cx + 4},{y - hh + 14} h{ww - 8}" stroke="#fff" stroke-width="4"/>'
        cx += ww + int(rng.integers(2, 14))
    return b

def comodo(kind, light):
    """(atrás dos móveis, na frente dos móveis)"""
    atras = ''.join(f'<path d="M{x},0 V1370" stroke="#fff" stroke-width="22" opacity=".12"/>' for x in range(40, W, 120)) if kind in ('bedroom', 'living', 'kitchen') else ''
    frente = ''.join(f'<path d="M0,{y} H{W}" stroke="{OL}" stroke-width="3" opacity=".18"/>' for y in (1470, 1580, 1720, 1880)) \
             + ''.join(f'<path d="M{(x + k * 170) % W},{y} v100" stroke="{OL}" stroke-width="3" opacity=".18"/>' for k, y in enumerate((1470, 1580, 1720)) for x in range(60, W, 340))
    cortina = lambda x, y, h, q, c: f'<path d="M{x},{y} q{q * 16},{h * .5} {q * -6},{h} h{q * 66} q{-q * 40},{-h * .45} {-q * 6},{-h}Z" fill="{c}" stroke="{OL}" stroke-width="6"/>'
    if kind == 'bedroom':
        atras += _prateleira(90, 870, 390, 4) + vaso(520, 870, 1.0, '#ffd23f')
        atras += cortina(566, 306, 480, 1, '#ef6fa2') + cortina(994, 306, 480, -1, '#ef6fa2') + f'<rect x="540" y="292" width="480" height="20" rx="8" fill="#8a5a3c" stroke="{OL}" stroke-width="5"/>'
        frente += f'<ellipse cx="540" cy="1640" rx="420" ry="120" fill="#ef9a6a" stroke="{OL}" stroke-width="6"/><ellipse cx="540" cy="1640" rx="330" ry="90" fill="none" stroke="#ffd23f" stroke-width="14"/>'
        frente += f'<circle cx="900" cy="1470" r="46" fill="#fff" stroke="{OL}" stroke-width="6"/><path d="M900,1450 l18,13 -7,21 h-22 l-7,-21Z" fill="{OL}"/>'
    elif kind == 'living':
        atras += cortina(532, 280, 530, 1, '#6a8ad0') + cortina(1008, 280, 530, -1, '#6a8ad0') + _prateleira(90, 800, 340, 9)
        frente += vaso(70, 1440, 1.9, '#ef6fa2') + f'<ellipse cx="540" cy="1680" rx="460" ry="120" fill="#e9c27a" stroke="{OL}" stroke-width="6"/><ellipse cx="540" cy="1680" rx="360" ry="88" fill="none" stroke="#b8323a" stroke-width="14"/>'
        frente += ''.join(f'<rect x="{x}" y="1080" width="160" height="130" rx="40" fill="{c}" stroke="{OL}" stroke-width="6" transform="rotate({a} {x + 80} 1145)"/>' for x, c, a in ((150, '#ffd23f', -9), (770, '#7ec8a0', 8)))
    elif kind == 'kitchen':
        atras += f'<path d="M30,520 H330" stroke="{OL}" stroke-width="10"/>' + ''.join(f'<path d="M{x},524 v40" stroke="{OL}" stroke-width="6"/><circle cx="{x}" cy="600" r="{r}" fill="#9aa3b8" stroke="{OL}" stroke-width="6"/>' for x, r in ((80, 40), (180, 32), (268, 44)))
        atras += _prateleira(760, 600, 290, 12) + f'<circle cx="900" cy="410" r="62" fill="#fff" stroke="{OL}" stroke-width="8"/><path d="M900,410 v-38 M900,410 l28,12" stroke="{OL}" stroke-width="7"/>'
        atras += ''.join(f'<path d="M0,{y} H{W}" stroke="{OL}" stroke-width="3" opacity=".2"/>' for y in (740, 800)) + ''.join(f'<path d="M{x},690 v170" stroke="{OL}" stroke-width="3" opacity=".2"/>' for x in range(30, W, 90))
        frente += ''.join(f'<circle cx="{x}" cy="{y}" r="28" fill="{c}" stroke="{OL}" stroke-width="5"/>' for x, y, c in ((120, 832, '#ff9f1c'), (168, 836, '#e8483a'), (146, 804, '#ffd23f'))) + f'<path d="M70,846 h160 q-10,34 -80,34 t-80,-34Z" fill="#c9704a" stroke="{OL}" stroke-width="5"/>'
        frente += f'<rect x="800" y="772" width="150" height="90" rx="18" fill="#e8483a" stroke="{OL}" stroke-width="6"/><path d="M790,780 h170 M875,772 v-20" stroke="{OL}" stroke-width="10"/><path d="M850,740 q-20,-26 0,-50 M900,740 q20,-26 0,-50" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".8"/>'
    elif kind == 'classroom':
        atras += (f'<rect x="20" y="800" width="230" height="170" rx="8" fill="#7fd6ff" stroke="{OL}" stroke-width="7"/><path d="M50,840 q40,-24 60,12 t-20,60 q-34,-10 -40,-72Z M140,850 q50,-20 80,14 q-20,48 -56,34 t-24,-48Z" fill="#7ec8a0" stroke="{OL}" stroke-width="4"/>'
                  + _quadro(820, 790, 210, 170, '#ffd23f') + bandeirinhas(160, sag=34) + ''.join(f'<rect x="{x}" y="800" width="90" height="116" rx="4" fill="#fff" stroke="{OL}" stroke-width="5"/><path d="M{x + 16},{880} l30,-44 30,44Z" fill="{c}" stroke="{OL}" stroke-width="4"/>' for x, c in ((300, '#ef6fa2'), (430, '#4a9be8'), (560, '#ffb347'), (690, '#2fbf71'))))
        rng = np.random.default_rng(31)
        atras += ''.join(pessoa(x, 1270, 46, rng, CORES[k % 6]) for k, x in enumerate((130, 330, 750, 950)))
        atras += ''.join(f'<rect x="{x - 80}" y="1350" width="160" height="34" rx="8" fill="#a26b45" stroke="{OL}" stroke-width="5"/>' for x in (130, 330, 750, 950))
    return atras, frente

# ------------------------------------------------------------------ rua de interior (bg_vila dos projetos)
def rua_detalhes(mode='day'):
    """postes e fios, mangueira, vasos, bicicleta, vizinho na janela, bandeirinhas; termina com a marca de vida"""
    sep = mode == 'sepia'; flor = '#b06a3a' if sep else '#e8483a'; rng = np.random.default_rng(12); b = ''
    b += poste_fios(238, 900, 1520) + arvore(1030, 1520, 1.05, '#c9a03a' if sep else '#ffb347') + arvore(40, 1520, .8, None)
    for x, y in ((145, 1262), (370, 1300), (790, 1296), (990, 1258)):
        b += f'<rect x="{x - 44}" y="{y}" width="88" height="14" fill="#8a5a3c" stroke="{OL}" stroke-width="4"/>' + vaso(x, y, .7, flor)
    b += f'<svg x="686" y="1305" width="90" height="80" viewBox="290 1180 90 80" overflow="hidden">{pessoa(335, 1218, 24, rng, "#c9a03a" if sep else "#ef6fa2", bracos=False)}</svg>'
    b += bicicleta(175, 1520, .95, '#8a5a3c' if sep else '#e8483a') + vaso(440, 1522, 1.1, flor) + vaso(650, 1522, 1.1, flor)
    if not sep:
        b += bandeirinhas(1045, sag=34, n=18)
    return b + tag('rua')
