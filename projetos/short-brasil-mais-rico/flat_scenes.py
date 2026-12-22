"""Short #118: E se o Brasil fosse o país mais rico do mundo? (2D flat, engine/py/flat2d.py). Caricaturas cartoon, sem escudo nem marca."""
import os, sys, json, re, unicodedata, difflib
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
from flat2d import char, esc, OL, W, H

# ---------- roteiro alinhado (difflib) aos tempos do words.json: legenda e âncoras usam SEMPRE o texto do roteiro
fold = lambda w: ''.join(c for c in unicodedata.normalize('NFD', re.sub(r'[^\wà-ú]', '', w.lower())) if unicodedata.category(c) != 'Mn')
ASR = [w for w in json.load(open(os.path.join(PROJ, 'audio', 'words.json'), encoding='utf-8'))['short'] if fold(w[0])]
TXT = [t for t in open(os.path.join(PROJ, 'script', 'short.txt'), encoding='utf-8').read().split() if fold(t)]
N_TXT = [fold(t) for t in TXT]

def _align():
    out = [None] * len(TXT)
    def spread(i1, i2, a, b):
        ln = [len(N_TXT[i]) + 1.5 for i in range(i1, i2)]; t = a
        for i, l in zip(range(i1, i2), ln):
            d = (b - a) * l / sum(ln); out[i] = [TXT[i], t, t + d]; t += d
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, N_TXT, [fold(w[0]) for w in ASR], autojunk=False).get_opcodes():
        if tag == 'equal':
            for i, j in zip(range(i1, i2), range(j1, j2)): out[i] = [TXT[i], ASR[j][1], ASR[j][2]]
        elif tag == 'replace':
            spread(i1, i2, ASR[j1][1], ASR[j2 - 1][2])
        elif tag == 'delete':  # o Whisper pulou: usa a pausa entre os vizinhos; se não couber, divide o tempo do vizinho
            a = ASR[j1 - 1][2] if j1 else 0.0; b = ASR[j1][1] if j1 < len(ASR) else ASR[-1][2]
            if b - a >= 0.12 * (i2 - i1): spread(i1, i2, a, b)
            elif i1: spread(i1 - 1, i2, out[i1 - 1][1], max(b, out[i1 - 1][2]))
            else: spread(i1, i2, 0.0, max(b, 0.1 * (i2 - i1)))
    return out
WORDS = _align()
END = WORDS[-1][2]
TOTAL = round(END + 0.62, 2)
C = F.Comp(PROJ, TOTAL)

def _find(phrase, n=1):
    p = [fold(x) for x in phrase.split()]
    hits = [i for i in range(len(N_TXT) - len(p) + 1) if N_TXT[i:i + len(p)] == p]
    if len(hits) < n: raise KeyError(phrase)
    return hits[n - 1], len(p)
def at(phrase, n=1):
    """início da frase do roteiro (2 quadros antes da palavra)"""
    return max(0.0, WORDS[_find(phrase, n)[0]][1] - 0.06)
def end(phrase, n=1):
    i, l = _find(phrase, n); return WORDS[i + l - 1][2]

def legenda(subs, keys):
    """subs: {'mil novecentos': '1900'} — números em algarismos quando fica melhor"""
    pats = sorted(((tuple(fold(x) for x in k.split()), v) for k, v in subs.items()), key=lambda p: -len(p[0]))
    cap = []; i = 0
    while i < len(WORDS):
        for p, rep in pats:
            if tuple(N_TXT[i:i + len(p)]) == p:
                cap.append((rep + ('?' if WORDS[i + len(p) - 1][0].endswith('?') else ''), WORDS[i][1], WORDS[i + len(p) - 1][2])); i += len(p); break
        else:
            cap.append((WORDS[i][0].strip(',.'), WORDS[i][1], WORDS[i][2])); i += 1
    k0 = len(C.els); C.caption(cap, keys, y=830)
    for j in range(k0, len(C.els)):  # palavra comprida demais para 1080 px: reduz a fonte
        n = len(re.sub(r'<[^>]+>', '', C.els[j]))
        if n > 12: C.els[j] = C.els[j].replace('style="', f'style="font-size:{int(106 * 12 / n)}px;', 1)

# ---------- elementos de tela
def centered(): C.els[-1] = C.els[-1].replace('style="', 'style="left:540px;translate:-50% 0;', 1)
def _fit(text, size, wmax=940): return min(size, int(wmax / (max(1, len(str(text))) * 0.70)))
def tilt(text, size=74, col='#ffd23f'): return f'<div class="tilt" style="font-size:{_fit(text, size)}px;color:{col}">{esc(text)}</div>'
def pillv(label, value, size=96):
    return (f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:{_fit(value, size, 860)}px">'
            f'<span class="l">{esc(label)}</span>{esc(value)}</div>')
def card(icon, title, sub=''):
    ic = F.ICONS.get(icon, icon)
    return f'<div class="card">{ic}<div>{esc(title)}</div><div class="s" style="font-size:28px">{esc(sub)}</div></div>'
def bubble(name, text, col='#2fa86a', size=54, w=860):
    return (f'<div class="bubble" style="position:relative;left:0;translate:none;font-size:{size}px;width:{w}px"><div class="tag" style="background:{col}">{esc(name)}</div>'
            f'{esc(text)}<div class="tail"></div></div>')
def cen(html_, t0, t1, y, **k): C.add(html_, t0, t1, x=None, y=y, **k); centered()
def pos(s, x, y, id_='', extra=''): return f'<div {f"""id="{id_}" """ if id_ else ""}style="position:absolute;left:{x}px;top:{y}px;{extra}">{s}</div>'

# ---------- objetos e personagens locais
def num(ch, cid, n, col='#1f7a45', size=92):
    """número no peito da camisa (sem escudo nem marca)"""
    return ch.replace(f'<g id="{cid}-h"', f'<text x="0" y="-275" font-family="Pop" font-size="{size}" font-weight="700" text-anchor="middle" fill="{col}">{n}</text><g id="{cid}-h"', 1)
def ball(size=130):
    return (f'<svg viewBox="0 0 100 100" width="{size}" height="{size}" style="display:block;overflow:visible"><circle cx="50" cy="50" r="45" fill="#fff" stroke="{OL}" stroke-width="6"/>'
            f'<polygon points="50,32 67,45 60,65 40,65 33,45" fill="{OL}"/>'
            f'<path d="M50,32 L50,8 M67,45 L90,37 M60,65 L74,85 M40,65 L26,85 M33,45 L10,37" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M82,20 Q100,52 78,84 Q90,50 82,20Z" fill="#14101c" opacity=".15"/></svg>')
def trophy(size=300, label='', c1='#ffd23f', c2='#e0a020'):
    return (f'<svg viewBox="0 0 200 240" width="{size}" height="{size * 1.2:.0f}" style="display:block;overflow:visible">'
            f'<path d="M45,40 Q5,40 14,82 Q22,112 62,112 M155,40 Q195,40 186,82 Q178,112 138,112" fill="none" stroke="{OL}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M45,40 Q5,40 14,82 Q22,112 62,112 M155,40 Q195,40 186,82 Q178,112 138,112" fill="none" stroke="{c2}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M40,20 L160,20 Q160,130 100,140 Q40,130 40,20Z" fill="{c1}" stroke="{OL}" stroke-width="7"/>'
            f'<path d="M125,24 L156,24 Q154,120 104,136 Q128,96 125,24Z" fill="{c2}"/><path d="M56,34 Q56,88 76,112" fill="none" stroke="#fff6c8" stroke-width="8" stroke-linecap="round"/>'
            f'<rect x="88" y="138" width="24" height="40" fill="{c2}" stroke="{OL}" stroke-width="6"/><rect x="52" y="176" width="96" height="46" rx="8" fill="#6a4632" stroke="{OL}" stroke-width="7"/>'
            f'<text x="100" y="92" font-family="Pop" font-size="52" text-anchor="middle" fill="{OL}">{esc(label)}</text></svg>')
def bunting(y=1010, cols=('#ffd23f', '#2fbf71', '#4a9be8'), sag=70):
    out = f'<path d="M-20,{y} Q540,{y + sag * 2} 1100,{y}" fill="none" stroke="{OL}" stroke-width="5"/>'
    for k in range(12):
        x = 10 + k * 94; u = (x + 20) / 1120; yy = y + 4 * sag * u * (1 - u)
        out += f'<path d="M{x},{yy:.0f} h62 v74 l-31,-22 l-31,22Z" fill="{cols[k % len(cols)]}" stroke="{OL}" stroke-width="5"/>'
    return F.svg(out)
def confete(sid, t0, t1, n=26, cols=('#ffd23f', '#2fbf71', '#4a9be8', '#ffffff')):
    """papel picado caindo (dentro da câmera)"""
    out = ''
    for k in range(n):
        x = (k * 173 + 40) % 1060; y = (k * 311) % 1700 - 200
        out += f'<div id="{sid}cf{k}" style="position:absolute;left:{x}px;top:{y}px;width:18px;height:28px;background:{cols[k % len(cols)]};border:3px solid {OL}"></div>'
        C.tween(f'#{sid}cf{k}', {'y': -300, 'rotation': k * 40}, {'y': 500, 'x': (k % 5 - 2) * 40, 'rotation': k * 40 + 360, 'duration': round(t1 - t0 + 0.4, 3), 'ease': 'none'}, max(0, t0 - 0.2))
    return out
def quica(id_, t0, t1, h=130, d=0.34):
    """objeto quicando no chão"""
    C.tween('#' + id_, {'y': 0}, {'y': -h, 'duration': d, 'repeat': max(1, int((t1 - t0) / d)), 'yoyo': True, 'ease': 'power2.out'}, t0)
def pulsa(t0, t1, sel, s=1.06):
    C.tween(sel, {'scale': 1}, {'scale': s, 'duration': 0.45, 'repeat': max(1, int((t1 - t0) / 0.45)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def contador(vals, t0, t1, tf, label, y, size=110, sound='tick'):
    """pílula que conta: um valor por passo entre t0 e tf; o último fica até t1"""
    st = (tf - t0) / max(1, len(vals) - 1)
    for k, v in enumerate(vals):
        a = t0 + st * k; b = t1 if k == len(vals) - 1 else a + st
        cen(pillv(label, v, size), a, b, y, anim='pop' if k in (0, len(vals) - 1) else 'none', sound='ting' if k == len(vals) - 1 else sound, vol=0.6)

def bg_vila(mode='day', igreja=True, placa=None, portas=None):
    """rua de cidade do interior: casas baixas coloridas, telhado de barro, igreja ao fundo. mode: day | sepia | sunset"""
    pal = {'day': ('#7fd0f5', '#d3f0fb', '#8cc98a', ['#ff9a86', '#ffd36a', '#8fd0c0', '#f2a6c4', '#9db8ff'], '#c9704a', '#cfa97c', '#ffffff'),
           'sepia': ('#e8cf9e', '#f6e8c8', '#c4b182', ['#dcc090', '#e8d4a6', '#cdb081', '#e0c79a', '#d2b688'], '#a87a50', '#c9a877', '#fbf2dc'),
           'sunset': ('#f58a6a', '#ffd79a', '#a08a5a', ['#e8806a', '#f0b85a', '#b8a08a', '#e08aa0', '#a892c8'], '#a8553c', '#b98a62', '#fff0d0')}[mode]
    s1, s2, hill, hs, roof, chao, white = pal; g = F.gid('vl')
    b = f'<defs>{F.grad(g, s1, s2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="850" cy="330" r="85" fill="#fff0b0"/>'
    b += ''.join(f'<g transform="translate({x},{y})"><ellipse rx="90" ry="42" fill="{white}"/><ellipse cx="66" cy="-20" rx="66" ry="46" fill="{white}"/><ellipse cx="-66" cy="8" rx="56" ry="32" fill="{white}"/></g>' for x, y in ((250, 430), (640, 640)))
    b += f'<path d="M-40,1120 Q200,860 480,1010 T1120,930 L1120,1500 L-40,1500Z" fill="{hill}" stroke="{OL}" stroke-width="5"/>'
    if igreja:
        b += (f'<rect x="455" y="850" width="170" height="500" fill="{white}" stroke="{OL}" stroke-width="6"/><path d="M435,855 L540,700 L645,855Z" fill="{roof}" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M540,700 V640 M518,662 H562" stroke="{OL}" stroke-width="9"/><circle cx="540" cy="910" r="28" fill="{s1}" stroke="{OL}" stroke-width="6"/>')
    for k, (x, w, top) in enumerate(((-30, 250, 1150), (215, 225, 1190), (640, 225, 1185), (862, 250, 1140))):
        c = hs[k % len(hs)]
        b += (f'<rect x="{x}" y="{top}" width="{w}" height="{1500 - top}" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x - 16},{top + 8} L{x + 26},{top - 70} L{x + w - 26},{top - 70} L{x + w + 16},{top + 8}Z" fill="{roof}" stroke="{OL}" stroke-width="6"/>'
              + ''.join(f'<line x1="{x + 30 + j * 34}" y1="{top - 66}" x2="{x + 18 + j * 37}" y2="{top + 4}" stroke="{OL}" stroke-width="3" opacity=".5"/>' for j in range(int(w / 40)))
              + f'<rect x="{x + 40}" y="{top + 130}" width="72" height="{1500 - top - 130}" rx="6" fill="#7a5138" stroke="{OL}" stroke-width="5"/>'
              f'<rect x="{x + w - 95}" y="{top + 120}" width="66" height="80" rx="4" fill="{white}" stroke="{OL}" stroke-width="5"/><path d="M{x + w - 62},{top + 120} v80 M{x + w - 95},{top + 160} h66" stroke="{OL}" stroke-width="4"/>')
    b += f'<rect x="-10" y="1490" width="1100" height="30" fill="{white}" stroke="{OL}" stroke-width="5"/><rect x="0" y="1520" width="{W}" height="400" fill="{chao}"/>'
    b += ''.join(f'<path d="M{(r % 2) * 60 + k * 120 - 30},{1550 + r * 62} q45,-18 90,0" fill="none" stroke="{OL}" stroke-width="4" opacity=".22"/>' for r in range(6) for k in range(10))
    return F.svg(b + CN.rua_detalhes(mode))
def bg_estadio(light='night', cols=None, seed=11):
    """bg_stadium do motor, com torcida nas cores da história e sem o sol à noite"""
    s = F.bg_stadium(light, seed)
    if cols:
        k = [0]
        def rep(m): k[0] += 1; return f'r="16" fill="{cols[(k[0] * 7 + k[0] // 5) % len(cols)]}"'
        s = re.sub(r'r="16" fill="#\w+"', rep, s)
    if light == 'night': s = re.sub(r'<circle cx="880" cy="300" r="80"[^>]+/>', '', s)
    return s
def fachos(): return F.beams_svg(200, 90, 2, '#fff6d8', -14, 0.30) + F.beams_svg(900, 90, 2, '#fff6d8', 14, 0.30)

def golsvg(s=1.0):
    net = ''.join(f'<line x1="{x}" y1="20" x2="{x}" y2="330" stroke="#fff" stroke-width="4" opacity=".75"/>' for x in range(50, 690, 40)) + ''.join(f'<line x1="20" y1="{y}" x2="700" y2="{y}" stroke="#fff" stroke-width="4" opacity=".75"/>' for y in range(50, 330, 40))
    return (f'<svg viewBox="0 0 720 340" width="{720 * s:.0f}" height="{340 * s:.0f}" style="overflow:visible;display:block">{net}'
            f'<path d="M20,336 V20 H700 V336" fill="none" stroke="{OL}" stroke-width="30"/><path d="M20,336 V20 H700 V336" fill="none" stroke="#fff" stroke-width="17"/></svg>')
def bg_barna(mode='day', loja=True):
    """rua mediterrânea: torres em forma de espiga ao fundo, prédios com sacadas, palmeiras, piso de ladrilho; loja: fachada da padaria"""
    g = F.gid('bn'); s1, s2 = {'day': ('#6ccbf5', '#fdeecb'), 'sunset': ('#f0785a', '#ffd79a'), 'night': ('#1b1840', '#5a3f7a')}[mode]; night = mode == 'night'
    b = f'<defs>{F.grad(g, s1, s2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="160" cy="270" r="84" fill="#fff0b0"/>'
    for x, h in ((360, 520), (450, 640), (570, 610), (670, 480)):
        b += (f'<path d="M{x},1150 V{1150 - h + 140} Q{x + 36},{1150 - h - 90} {x + 72},{1150 - h + 140} V1150Z" fill="#c9a06a" stroke="{OL}" stroke-width="6"/>'
              + ''.join(f'<ellipse cx="{x + 36}" cy="{y}" rx="15" ry="22" fill="#6a4a3a"/>' for y in range(int(1150 - h + 170), 1100, 70))
              + f'<circle cx="{x + 36}" cy="{1150 - h - 4}" r="13" fill="#e8483a" stroke="{OL}" stroke-width="5"/>')
    for k, (x, w, top) in enumerate(((-30, 290, 960), (260, 220, 1090), (600, 220, 1080), (820, 290, 950))):
        c = ('#f2b272', '#f6d79a', '#e8917a', '#e9c27a')[k]
        b += f'<rect x="{x}" y="{top}" width="{w}" height="{1520 - top}" fill="{c}" stroke="{OL}" stroke-width="6"/><rect x="{x - 8}" y="{top - 22}" width="{w + 16}" height="26" fill="#a85a3c" stroke="{OL}" stroke-width="5"/>'
        for r in range(3):
            y = top + 40 + r * 130
            if y > 1330: break
            for j in range(int(w // 100)):
                xx = x + 30 + j * 100
                b += (f'<rect x="{xx}" y="{y}" width="58" height="80" rx="6" fill="{"#ffd98a" if night else "#7fb8d8"}" stroke="{OL}" stroke-width="5"/>'
                      f'<path d="M{xx - 10},{y + 82} h78 M{xx - 8},{y + 60} v22 M{xx + 12},{y + 60} v22 M{xx + 34},{y + 60} v22 M{xx + 64},{y + 60} v22 M{xx - 10},{y + 60} h78" stroke="{OL}" stroke-width="5"/>')
    if loja:
        b += (f'<rect x="190" y="1220" width="700" height="300" fill="#8a4a32" stroke="{OL}" stroke-width="8"/><rect x="230" y="1150" width="620" height="96" rx="18" fill="#22306a" stroke="{OL}" stroke-width="7"/><text x="540" y="1219" font-family="Pop" font-size="58" text-anchor="middle" fill="#ffd23f">FORN DEL JORDI</text>'
              + ''.join(f'<path d="M{x},1250 h70 v40 q-35,32 -70,0Z" fill="{"#e8483a" if i % 2 else "#fff6e0"}" stroke="{OL}" stroke-width="5"/>' for i, x in enumerate(range(190, 890, 70)))
              + f'<rect x="240" y="1340" width="330" height="150" fill="#ffe2a0" stroke="{OL}" stroke-width="6"/>' + ''.join(f'<ellipse cx="{x}" cy="1450" rx="42" ry="24" fill="#e8a848" stroke="{OL}" stroke-width="5"/>' for x in (290, 390, 490))
              + f'<rect x="640" y="1330" width="200" height="190" fill="#5a3426" stroke="{OL}" stroke-width="6"/>')
    b += f'<rect x="0" y="1520" width="{W}" height="400" fill="#c9c4cc" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{x},{y} l50,-28 50,28 -50,28Z" fill="#aaa4b2" stroke="{OL}" stroke-width="2" opacity=".7"/>' for y in (1570, 1690, 1810) for x in range((y // 120) % 2 * 60 - 40, W, 150))
    for x in (30, 1050):
        b += (f'<path d="M{x},1540 V900" stroke="{OL}" stroke-width="34"/><path d="M{x},1540 V900" stroke="#a26b45" stroke-width="20"/>'
              + ''.join(f'<path d="M{x},900 q{dx * .6},{dy - 60} {dx},{dy}" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round"/><path d="M{x},900 q{dx * .6},{dy - 60} {dx},{dy}" fill="none" stroke="#2f9e56" stroke-width="18" stroke-linecap="round"/>' for dx, dy in ((-130, 40), (-90, -40), (10, -80), (100, -36), (140, 46))))
    b += CN.bandeirinhas(850, cores=('#a5123f', '#1f4fa0', '#ffd23f'), sag=30, n=18) + CN.luminaria(160, 1220, night) + CN.vaso(120, 1525, 1.1) + CN.bicicleta(980, 1540, .8, '#1f4fa0')
    return F.svg(b + CN.tag('cidade' if mode == 'night' else 'rua'))

import cenario as CN
def bal(sel, t0, t1, dy=-20, d=0.3):
    C.tween(sel, {'y': 0}, {'y': dy, 'duration': d, 'repeat': max(1, int((t1 - t0) / d)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def gira(sel, t0, t1, a=10, d=0.3, origin='50% 100%'):
    C.tween(sel, {'rotation': -a}, {'rotation': a, 'duration': d, 'transformOrigin': origin, 'repeat': max(1, int((t1 - t0) / d)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def mover(sel, x0_, x1_, t, d, ease='power1.inOut'):
    C.tween(sel, {'x': x0_}, {'x': x1_, 'duration': d, 'ease': ease}, t)
def surge(sel, t, d=0.3):
    C.tween(sel, {'scale': 0, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': d, 'ease': 'back.out(2.2)'}, t)
def txt(x, y, s, t, col=OL, anchor='middle'):
    return f'<text x="{x}" y="{y}" font-family="Pop" font-size="{s}" text-anchor="{anchor}" fill="{col}">{t}</text>'
def rect(x, y, w, h, fill, r=0, sw=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'

SUBS = {'vinte mil reais': 'R$ 20 MIL', 'cinquenta centavos': '50 CENTAVOS', 'quinhentas': '500', 'nove horas': '9 HORAS', 'cinco minutos': '5 MINUTOS', 'três toneladas': '3 TONELADAS', 'quarenta metros': '40 METROS'}
KEYS = ['BRASIL', 'RICO', '20', 'MIL', '50', 'NALVA', 'CARUARU', '500', 'GRINGOS', 'TREM-BALA', 'RECIFE', '9', 'FORRÓ', 'PISCINA', '5', 'REAL', 'PARIS', 'LANCHE', '3', 'MILHO', '40', 'FOGUEIRA', 'PRIMEIRO']
BR = ('#2fbf71', '#ffd23f', '#1f4fa0', '#ffffff')
F.CAST['nalva'] = dict(skin='c', hair='bigcurly', hc='#2a1a16', shirt='#e8483a', pants='#3c3c5a', shoe='#3a2a4a', roupa='vestido', estampa='flores', avental='#fff4d6', brinco='argola', earrings=True, cilios=True, batom='#c8304a')
F.CAST['gringo'] = dict(skin='d', hair='short', hc='#e8c15a', shirt='#f4f0e8', pants='#8a7a5a', shoe='#ffffff', glasses=True, sardas=True, roupa='polo', bone='#d8232a')
F.CAST['gringa'] = dict(skin='#f7d7b8', hair='bob', hc='#c8602a', shirt='#4a9be8', pants='#3c3c5a', shoe='#1d1a26', cilios=True, sardas=True, roupa='manga')
F.CAST['dr'] = dict(skin='c', hair='bun', hc='#1d1a26', shirt='#f4f0e8', pants='#8fd0c0', shoe='#ffffff', roupa='manga', glasses=True, cilios=True)
F.CAST['crianca1'] = dict(F.CAST['irmao'], shirt='#2fbf71')
F.CAST['crianca2'] = dict(F.CAST['p3'], rosto='crianca', larg=0.82, shirt='#ffd23f')
F.CAST['sanfona'] = dict(skin='a', hair='short', hc='#3a2616', shirt='#4a9be8', pants='#3c3c5a', shoe='#1d1a26', bone='#c9854a', bigode=True, estampa='listras', roupa='manga')

def bandeira_br(w=260):
    return (f'<svg viewBox="0 0 200 140" width="{w}" height="{w*.7:.0f}" style="display:block">{rect(4,4,192,132,"#2fa050",8,7)}<path d="M100,18 L182,70 L100,122 L18,70Z" fill="#ffd23f" stroke="{OL}" stroke-width="5"/><circle cx="100" cy="70" r="30" fill="#1f4fa0" stroke="{OL}" stroke-width="5"/><path d="M72,62 q30,-6 57,18" stroke="#fff" stroke-width="6" fill="none"/></svg>')
def nota(s=1.0, v='100'):
    return f'<svg viewBox="0 0 160 90" width="{160*s:.0f}" height="{90*s:.0f}" style="display:block">{rect(5,5,150,80,"#7fd8b0",10,6)}<circle cx="80" cy="45" r="24" fill="#4fbf90" stroke="{OL}" stroke-width="4"/>{txt(80,55,28,v)}</svg>'
def chuva_dinheiro(sid, t0, t1, n=16):
    out = ''
    for k in range(n):
        x = (k * 193 + 30) % 940; y = (k * 277) % 1300 - 150
        out += pos(nota(0.75, 'R$'), x, y, f'{sid}n{k}')
        C.tween(f'#{sid}n{k}', {'y': -260, 'rotation': k * 33}, {'y': 620, 'x': (k % 5 - 2) * 50, 'rotation': k * 33 + 220, 'duration': round(t1 - t0 + 0.3, 3), 'ease': 'none'}, max(0, t0 - 0.15))
    return out
def celular_saldo():
    return (f'<svg viewBox="0 0 420 620" width="420" height="620" style="display:block">{rect(10,10,400,600,"#22213a",60,10)}{rect(34,50,352,530,"#f4f0e8",30,5)}{rect(34,50,352,110,"#2fbf71",30,5)}{txt(210,122,44,"SALÁRIO MÍNIMO","#fff")}'
            f'{txt(210,280,40,"caiu na conta","#6b6890")}{txt(210,380,88,"R$ 20 MIL","#2fa86a")}<circle cx="210" cy="480" r="55" fill="#2fbf71" stroke="{OL}" stroke-width="7"/><path d="M185,480 l18,18 36,-38" fill="none" stroke="#fff" stroke-width="12"/></svg>')
def pao(s=1.0): return f'<svg viewBox="0 0 160 90" width="{160*s:.0f}" height="{90*s:.0f}" style="display:block"><path d="M8,55 Q20,8 80,8 Q140,8 152,55 Q150,82 120,82 H40 Q10,82 8,55Z" fill="#e8a848" stroke="{OL}" stroke-width="7"/><path d="M55,18 q25,20 50,0" fill="none" stroke="#fff0c0" stroke-width="9"/></svg>'
def bg_padaria():
    b = f'<rect width="{W}" height="{H}" fill="#f6d79a"/>' + ''.join(f'<path d="M{x},0 V1300" stroke="#fff" stroke-width="22" opacity=".25"/>' for x in range(40, W, 120))
    b += rect(190, 250, 700, 120, '#a85a3c', 20, 8) + txt(540, 335, 58, 'PADARIA DA ESQUINA', '#fff')
    for y in (520, 720):
        b += rect(80, y, 920, 24, '#8a5a3c', 6)
        for x in range(100, 960, 120): b += f'<ellipse cx="{x+45}" cy="{y-32}" rx="54" ry="30" fill="#e8a848" stroke="{OL}" stroke-width="6"/><path d="M{x+25},{y-42} q20,14 40,0" stroke="#fff0c0" stroke-width="7" fill="none"/>'
    b += rect(-10, 1330, 1100, 50, '#c98f5e', 8) + rect(0, 1380, W, 180, '#8a5a3c') + rect(0, 1560, W, 360, '#d8d0c0')
    return F.svg(b + CN.tag('vapor'))
def placa(t, sub, w=380, col='#ffd23f'):
    return f'<svg viewBox="0 0 {w} 200" width="{w}" height="200" style="display:block">{rect(8,8,w-16,184,col,24,9)}{txt(w/2,70,36,sub)}{txt(w/2,155,70,t)}</svg>'
def bg_feira():
    base = bg_vila('day')
    b = ''.join(f'<path d="M{x},1010 h200 l-24,70 h-152Z" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x+40},1080 V1400 M{x+160},1080 V1400" stroke="{OL}" stroke-width="10"/>' + rect(x + 20, 1330, 160, 80, '#a26b45', 8) for x, c in ((-20, '#4a9be8'), (890, '#ffd23f')))
    return base + F.svg(b + txt(540, 640, 44, 'FEIRA DE CARUARU', '#22306a'))
def barraca_vidro():
    b = rect(130, 1000, 820, 90, '#1f4fa0', 24, 8) + txt(540, 1066, 52, 'TAPIOCA DA NALVA', '#ffd23f')
    b += rect(150, 1090, 780, 480, '#bfe8ff55', 10, 8) + f'<path d="M200,1300 L330,1130 M230,1420 L450,1130" stroke="#fff" stroke-width="14" opacity=".6"/>'
    b += rect(720, 1110, 180, 80, '#f4f0e8', 14) + ''.join(f'<path d="M740,{y} h140" stroke="{OL}" stroke-width="5"/>' for y in (1130, 1150, 1170))
    b += rect(130, 1570, 820, 200, '#e8483a', 14, 8) + ''.join(f'<path d="M{x},1655 q40,-50 80,0Z" fill="#fff6e0" stroke="{OL}" stroke-width="6"/>' for x in range(190, 880, 130))
    return F.svg(b)
def bg_trem():
    b = f'<defs>{F.grad("skytr", "#6ccbf5", "#fdeecb")}</defs><rect width="{W}" height="{H}" fill="url(#skytr)"/><circle cx="880" cy="330" r="80" fill="#fff0b0"/>'
    b += f'<path d="M-40,1100 Q200,860 480,1010 T1120,930 L1120,1600 L-40,1600Z" fill="#8cc98a" stroke="{OL}" stroke-width="6"/>'
    b += ''.join(f'<path d="M{x},1200 q-6,-80 6,-150" stroke="{OL}" stroke-width="14" fill="none"/>' + ''.join(f'<path d="M{x+6},1050 q{dx*.6},-50 {dx},{dy}" fill="none" stroke="#2f9e56" stroke-width="18" stroke-linecap="round"/>' for dx, dy in ((-90, 30), (-50, -40), (50, -40), (90, 30))) for x in (110, 960))
    b += rect(-10, 1560, 1100, 360, '#c9a877') + f'<path d="M-10,1600 H1100 M-10,1660 H1100" stroke="{OL}" stroke-width="16"/>' + ''.join(f'<path d="M{x},1590 l-20,80" stroke="#8a5a3c" stroke-width="24"/>' for x in range(30, W + 60, 90))
    return F.svg(b + CN.tag('campo'))
def trem():
    b = f'<path d="M20,80 H1350 Q1560,90 1600,300 L1590,420 H20Z" fill="#f4f0e8" stroke="{OL}" stroke-width="10"/><path d="M20,330 H1596" stroke="#2fbf71" stroke-width="46"/><path d="M20,380 H1592" stroke="#ffd23f" stroke-width="24"/><path d="M1390,130 Q1500,160 1540,260 H1380Z" fill="#7fb8d8" stroke="{OL}" stroke-width="8"/>'
    b += ''.join(rect(x, 140, 190, 140, '#ffe2a0', 30, 8) for x in range(70, 1300, 230))
    import numpy as np
    rng = np.random.default_rng(4)
    b += ''.join(f'<svg x="{x}" y="145" width="190" height="135" viewBox="-95 -60 190 135">{CN.pessoa(0, 0, 38, rng, CN.CORES[k % 8])}</svg>' for k, x in enumerate(range(70, 1300, 230)))
    b += ''.join(f'<circle cx="{x}" cy="430" r="34" fill="#22213a" stroke="{OL}" stroke-width="8"/>' for x in (130, 260, 700, 830, 1280, 1410))
    return f'<svg viewBox="0 0 1620 470" width="1620" height="470" style="display:block">{b}</svg>'
def rede(): return f'<svg viewBox="0 0 420 200" width="420" height="200" style="display:block"><path d="M10,10 Q210,260 410,10 Q210,140 10,10Z" fill="#ef6fa2" stroke="{OL}" stroke-width="8"/>' + ''.join(f'<path d="M{x},{40} l0,80" stroke="#fff" stroke-width="9"/>' for x in (130, 210, 290)) + '</svg>'
def nota_musical(c='#ffd23f'): return f'<svg viewBox="0 0 70 90" width="90" height="116" style="display:block"><path d="M30,66 V10 q30,6 30,30" fill="none" stroke="{OL}" stroke-width="14" stroke-linecap="round"/><path d="M30,66 V10 q30,6 30,30" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round"/><ellipse cx="20" cy="68" rx="17" ry="13" fill="{c}" stroke="{OL}" stroke-width="6"/></svg>'
def bg_piscina():
    b = f'<defs>{F.grad("skypi", "#7fd0f5", "#e8f8ff")}</defs><rect width="{W}" height="{H}" fill="url(#skypi)"/>'
    b += rect(80, 720, 920, 620, '#ffd36a', 14, 8) + f'<path d="M50,730 L540,520 L1030,730Z" fill="#c9704a" stroke="{OL}" stroke-width="8"/>' + rect(340, 750, 400, 100, '#fff', 14) + txt(540, 820, 54, 'ESCOLA')
    for x in (140, 330, 620, 810): b += rect(x, 900, 130, 140, '#7fb8d8', 8) + rect(x, 1100, 130, 140, '#7fb8d8', 8)
    b += rect(0, 1330, W, 590, '#e9e2d4') + rect(70, 1430, 940, 420, '#48c4ea', 60, 12) + ''.join(f'<path d="M{x},{y} q30,-24 60,0 t60,0" fill="none" stroke="#fff" stroke-width="10" opacity=".8"/>' for x, y in ((160, 1540), (640, 1610), (300, 1750), (760, 1780)))
    b += f'<path d="M930,1340 v200 M1000,1340 v200 M930,1400 h70 M930,1470 h70" stroke="{OL}" stroke-width="12"/>'
    return F.svg(b + CN.tag('campo'))
def bg_hospital():
    b = f'<rect width="{W}" height="{H}" fill="#e2f4ee"/>' + rect(0, 1520, W, 400, '#b8d8d0')
    b += rect(280, 450, 520, 120, '#fff', 20, 8) + txt(590, 535, 60, 'HOSPITAL') + f'<path d="M335,485 h24 v24 h24 v24 h-24 v24 h-24 v-24 h-24 v-24 h24Z" fill="#e8483a"/>'
    b += rect(80, 620, 320, 360, '#bfe8ff', 14) + f'<path d="M240,620 v360 M80,800 h320" stroke="{OL}" stroke-width="7"/>'
    b += rect(560, 1150, 460, 130, '#fff', 30) + rect(540, 1050, 60, 380, '#8fd0c0', 14) + rect(560, 1270, 480, 60, '#8fd0c0', 14) + ''.join(f'<path d="M{x},1330 v180" stroke="{OL}" stroke-width="18"/>' for x in (600, 1000))
    return F.svg(b + CN.tag('interior'))
def relogio(): return f'<svg viewBox="0 0 220 220" width="240" height="240" style="display:block"><circle cx="110" cy="110" r="98" fill="#fff" stroke="{OL}" stroke-width="14"/>' + ''.join(f'<path d="M110,24 v18" stroke="{OL}" stroke-width="9" transform="rotate({a} 110 110)"/>' for a in range(0, 360, 30)) + f'<path d="M110,110 V52 M110,110 L150,130" stroke="#e8483a" stroke-width="12" stroke-linecap="round"/></svg>'
def torre(): return f'<svg viewBox="0 0 200 320" width="260" height="416" style="display:block"><path d="M100,10 L112,120 L150,230 L185,305 H140 Q100,245 60,305 H15 L50,230 L88,120Z" fill="#8a86a8" stroke="{OL}" stroke-width="7"/><path d="M80,130 h40 M58,220 h84" stroke="{OL}" stroke-width="10"/></svg>'
def aviao(): return f'<svg viewBox="0 0 220 110" width="300" height="150" style="display:block"><path d="M10,60 Q20,40 60,42 L100,42 L130,6 h22 l-10,36 h40 l18,-20 h14 l-8,32 q10,16 -20,18 H148 l-20,32 h-22 l12,-32 H50 Q14,72 10,60Z" fill="#f4f0e8" stroke="{OL}" stroke-width="6"/></svg>'
def bg_saojoao():
    b = f'<defs>{F.grad("skysj", "#151238", "#4a3278")}</defs><rect width="{W}" height="{H}" fill="url(#skysj)"/>'
    b += ''.join(f'<circle cx="{(k*173)%1070}" cy="{60+(k*97)%700}" r="{2+k%3}" fill="#fff"/>' for k in range(46))
    for y in (560, 700):
        b += f'<path d="M-20,{y} Q540,{y+120} 1100,{y}" fill="none" stroke="{OL}" stroke-width="5"/>'
        for k in range(12):
            x = 10 + k * 92; yy = y + 4 * 60 * (x / 1100) * (1 - x / 1100)
            b += f'<path d="M{x},{yy:.0f} h58 v62 l-29,-20 l-29,20Z" fill="{("#e8483a", "#ffd23f", "#2fbf71", "#4a9be8")[k%4]}" stroke="{OL}" stroke-width="5"/>'
    for x in (-30, 830): b += rect(x, 1150, 280, 360, '#8a5a8a') + f'<path d="M{x-20},1160 L{x+140},1030 L{x+300},1160Z" fill="#a8553c" stroke="{OL}" stroke-width="6"/>' + rect(x + 100, 1300, 90, 110, '#ffd98a', 8)
    b += rect(0, 1500, W, 420, '#5a3a3a')
    return F.svg(b)
def fogueira(s=1.0):
    lenha = ''.join(f'<path d="M{x1},{y} L{x2},{y-22}" stroke="{OL}" stroke-width="40" stroke-linecap="round"/><path d="M{x1},{y} L{x2},{y-22}" stroke="#8a5a3c" stroke-width="26" stroke-linecap="round"/>' for x1, x2, y in ((40, 320, 420), (320, 40, 385), (70, 290, 350)))
    fogo = f'<path d="M180,20 Q250,120 265,190 Q300,170 296,130 Q350,230 300,330 Q260,385 180,385 Q90,385 60,320 Q20,230 85,150 Q85,200 120,210 Q110,110 180,20Z" fill="#ff7a2a" stroke="{OL}" stroke-width="8"/><path d="M185,150 Q240,230 232,300 Q222,370 175,370 Q118,370 122,300 Q125,250 155,230 Q150,270 175,280 Q165,210 185,150Z" fill="#ffd23f"/>'
    return f'<svg viewBox="0 0 360 450" width="{360*s:.0f}" height="{450*s:.0f}" style="display:block;overflow:visible">{fogo}{lenha}</svg>'
def fogo_art(c): return '<svg viewBox="-100 -100 200 200" width="300" height="300" style="display:block">' + ''.join(f'<path d="M0,-30 V-90" stroke="{c}" stroke-width="10" stroke-linecap="round" transform="rotate({a})"/><circle cx="0" cy="-60" r="6" fill="#fff" transform="rotate({a+18})"/>' for a in range(0, 360, 36)) + '</svg>'
def milho(): return f'<svg viewBox="0 0 80 160" width="90" height="180" style="display:block"><ellipse cx="40" cy="70" rx="24" ry="60" fill="#ffd23f" stroke="{OL}" stroke-width="6"/><path d="M24,45 h32 M20,70 h40 M22,95 h36 M40,14 v110" stroke="#e0a020" stroke-width="4"/><path d="M40,150 Q0,130 12,60 Q22,110 40,120 Q58,110 68,60 Q80,130 40,150Z" fill="#3fae66" stroke="{OL}" stroke-width="6"/></svg>'

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffd23f', '#1f8a4c'), [chuva_dinheiro(p, t0, t1), pos(bandeira_br(440), 320, 640, p + 'f'), char(p + 'n', 'nalva', 540, 1960, 1.12, 'up', 'laugh')], cam='push', amount=0.07, whoosh=not first, amb='street')
    C.life(p + 'n', t0, t1); gira('#' + p + 'f', t0, t1, 5, 0.6, '0% 50%')
    cen(tilt('E SE O BRASIL', 112, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None)
    cen(tilt('FOSSE O MAIS RICO?', 94), at('fosse') if first else t0 + 0.1, t1, 440, rot=4, sound='cash' if first else None)

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('rico'))

# salário de 20 mil
t0, t1 = t1, at('e o pão')
C.scene(t0, t1, F.bg_room('bedroom', 'dawn'), [pos(celular_saldo(), 330, 1010, 'cel'), CN.figurantes('b1', 1790, 3, 80, 71, list(BR), x0=60, x1=1020)], cam='push', amount=0.1, amb='room', dust=10)
surge('#cel', t0 + 0.1, 0.35); gira('#cel', at('vira'), t1, 4, 0.12, '50% 50%'); bal('#b1', at('vira'), t1, -30, 0.25)
C.sfx(at('vira'), 'notif', 1.0); C.sfx(at('vira') + 0.35, 'coin', 0.8); C.sfx(at('vira') + 0.6, 'coin', 0.8)
cen(pillv('DIA', 'SEGUNDA', 120), t0 + 0.1, at('o salário'), 260, sound='tick')
contador(['1.500', '6 MIL', '12 MIL', 'R$ 20 MIL'], at('o salário'), t1, at('reais'), 'SALÁRIO MÍNIMO', 260, 140, 'coin')

# pão a 50 centavos
t0, t1 = t1, at('dona nalva')
C.scene(t0, t1, bg_padaria(), [char('c1', 'caixa', 270, 1900, 0.96, 'wave', 'happy'), pos(placa('R$ 0,50', 'PÃO FRANCÊS', 430), 560, 880, 'pl'), pos(pao(1.7), 620, 1220, 'pa'), pos(pao(1.5), 800, 1240, 'pb')], cam='panL', amb='room', dust=8)
C.life('c1', t0, t1); surge('#pl', at('cinquenta'), 0.35); quica('pa', t0, t1, 40, 0.3); quica('pb', t0 + 0.15, t1, 36, 0.3)
C.sfx(at('cinquenta'), 'coin', 0.9)
cen(tilt('MESMO PREÇO!', 110), at('continua'), t1, 300, rot=-5, sound='boing')

# Dona Nalva: barraca de vidro
t0, t1 = t1, at('e atende')
C.scene(t0, t1, bg_feira(), [char('d1', 'nalva', 500, 1700, 1.0, 'wave', 'laugh'), barraca_vidro()], cam='push', amount=0.08, amb='street', dust=8)
C.life('d1', t0, t1)
cen(pillv('TAPIOQUEIRA', 'DONA NALVA', 100), at('dona nalva') + 0.05, at('troca'), 260, sound='bell')
cen(tilt('BARRACA DE VIDRO!', 88), at('barraca'), at('com ar-condicionado'), 330, rot=-5, sound='sparkle')
cen(tilt('COM AR-CONDICIONADO', 76, '#bfe8ff'), at('com ar-condicionado'), t1, 420, rot=4, sound='swish')

# 500 por dia, gringos
t0, t1 = t1, at('o trem-bala')
C.scene(t0, t1, bg_feira(), [CN.figurantes('e0', 1360, 11, 40, 72, list(BR)), char('e1', 'gringo', 250, 1900, 0.95, 'phone', 'surprise', props=('phone',)), char('e2', 'gringa', 560, 1930, 0.92, 'wave', 'laugh'), char('e3', 'chefe', 870, 1900, 0.9, 'hip', 'happy'), pos(bandeira_br(170), 30, 1620, 'eb')], cam='panR', amb='street', dust=8)
for c_ in ('e1', 'e2', 'e3'): C.life(c_, t0, t1)
bal('#e0', t0, t1, -16, 0.35)
contador(['80', '210', '390', '500'], t0 + 0.1, t1, at('por dia'), 'CLIENTES POR DIA', 260, 150, 'coin')
cen(tilt('ATÉ GRINGOS!', 120), at('até gringos'), t1, 540, rot=-6, sound='stamp')
C.sfx(at('gringos') + 0.3, 'camera', 0.8)

# trem-bala
t0, t1 = t1, at('com rede')
C.scene(t0, t1, bg_trem(), [pos(trem(), -270, 1120, 'tr')], cam='push', amount=0.07, amb='street', dust=8, trans='cut', shake=(at('sai'),))
C.tween('#tr', {'x': -1500}, {'x': 80, 'duration': 0.9, 'ease': 'power3.out'}, t0)
C.tween('#tr', {'x': 80}, {'x': 420, 'duration': max(0.3, t1 - t0 - 0.9), 'ease': 'none'}, t0 + 0.9)
bal('#tr', t0 + 0.9, t1, -7, 0.14)
C.sfx(t0 + 0.05, 'horn', 1.0); C.sfx(t0 + 0.3, 'whoosh', 1.0); C.sfx(at('recife'), 'swish', 0.7)
cen(pillv('SAI DE', 'RECIFE', 130), at('sai de'), at('e chega'), 280, sound='ting')
cen(pillv('CHEGA A', 'PORTO ALEGRE', 100), at('e chega'), at('em nove'), 280, sound='ting')
cen(pillv('VIAGEM', '9 HORAS', 140), at('em nove'), t1, 280, sound='bell')

# vagão com rede e forró
t0, t1 = t1, at('as escolas')
def vagao():
    b = f'<rect width="{W}" height="{H}" fill="#f2b272"/>' + rect(0, 1520, W, 400, '#8a5a3c')
    b += ''.join(rect(x, 700, 280, 380, '#8fd8f4', 60, 10) + f'<path d="M{x+40},1000 q60,-70 120,-10 t80,-20" stroke="#2f9e56" stroke-width="30" fill="none"/>' for x in (60, 400, 740))
    b += rect(-10, 560, 1100, 40, '#f4f0e8') + ''.join(f'<circle cx="{x}" cy="640" r="24" fill="#fff0b0" stroke="{OL}" stroke-width="5"/>' for x in range(80, W, 190))
    return F.svg(b)
notas_m = [pos(nota_musical(c), x, y, f'mu{k}') for k, (x, y, c) in enumerate(((90, 560, '#ffd23f'), (480, 500, '#ef6fa2'), (860, 570, '#4a9be8'), (700, 720, '#2fbf71')))]
C.scene(t0, t1, vagao(), [pos(rede(), 40, 1180, 'rd'), char('f0', 'pai', 250, 1500, 0.62, 'temple', 'sleepy'), char('f1', 'sanfona', 790, 1900, 1.0, 'hug', 'laugh'),
        pos(f'<svg width="220" height="140" viewBox="0 0 220 140">{rect(8,20,60,100,"#e8483a",8)}<path d="M68,30 l14,80 14,-80 14,80 14,-80 14,80 14,-80" fill="#f4f0e8" stroke="{OL}" stroke-width="6"/>{rect(152,20,60,100,"#e8483a",8)}</svg>', 680, 1520, 'sf')] + notas_m, cam='push', amount=0.08, amb='room', dust=8)
C.life('f1', t0, t1, bob=18); C.life('f0', t0, t1)
gira('#rd', t0, t1, 6, 0.6, '50% 0%'); gira('#f0', t0, t1, 6, 0.6); C.tween('#sf', {'scaleX': 0.75}, {'scaleX': 1.2, 'duration': 0.25, 'repeat': max(1, int((t1 - t0) / 0.25)), 'yoyo': True}, t0)
for k in range(4): bal(f'#mu{k}', t0, t1, -40 - 8 * k, 0.3); C.sfx(t0 + 0.2 + 0.3 * k, 'drumroll' if k % 2 else 'pop', 0.55)
cen(tilt('REDE PRA DEITAR', 90, '#fff'), at('rede'), at('e forró'), 290, rot=-4, sound='boing')
cen(tilt('E FORRÓ!', 140), at('e forró'), t1, 290, rot=5, sound='applause')

# escola com piscina
t0, t1 = t1, at('o hospital')
C.scene(t0, t1, bg_piscina(), [char('g1', 'crianca1', 300, 1760, 0.8, 'up', 'laugh'), char('g2', 'crianca2', 750, 1780, 0.8, 'cheer', 'laugh'), pos(ball(120), 470, 1560, 'gb')], cam='push', amount=0.1, amb='street', dust=10)
C.life('g1', t0, t1, bob=30); C.life('g2', t0, t1, bob=24); quica('gb', t0, t1, 220, 0.36)
C.sfx(at('piscina'), 'thud', 0.8); C.sfx(at('piscina') + 0.15, 'swish', 0.9)
cen(tilt('ESCOLA COM PISCINA!', 82), at('as escolas') + 0.1, t1, 310, rot=-5, sound='cheer')

# hospital em 5 minutos
t0, t1 = t1, at('e o real')
C.scene(t0, t1, bg_hospital(), [char('h1', 'dr', 340, 1900, 1.02, 'wave', 'happy'), pos(relogio(), 620, 560, 'rl'), char('h2', 'vo', 830, 1880, 0.8, 'up', 'laugh')], cam='panL', amb='room', dust=8)
C.life('h1', t0, t1); C.life('h2', t0, t1, bob=16); gira('#rl', t0, t1, 6, 0.2, '50% 50%')
for k in range(4): C.sfx(at('atende') + 0.3 * k, 'tick', 0.9)
cen(pillv('ATENDIMENTO EM', '5 MINUTOS', 120), at('em cinco'), t1, 280, sound='chime')

# Paris x lanche
t0, t1 = t1, at('no são joão')
C.scene(t0, t1, F.bg_city('sunset', 9), [pos(torre(), 40, 960, 'tw'), pos(aviao(), 400, 640, 'av'), char('i1', 'nalva', 560, 1960, 0.9, 'shrug', 'surprise', props=('sunglasses',)),
        pos(placa('R$ 30', 'SEMANA EM PARIS', 390, '#7fe0a0'), 40, 1420, 'p1'), pos(placa('R$ 45', 'LANCHE', 320, '#ff9a86'), 720, 1420, 'p2')], cam='push', amount=0.07, amb='street', dust=8)
C.life('i1', t0, t1); mover('#av', -700, 500, t0 + 0.1, t1 - t0 - 0.1, 'none'); C.tween('#av', {'y': 120}, {'y': -80, 'duration': t1 - t0, 'ease': 'none'}, t0)
surge('#p1', at('paris'), 0.35); surge('#p2', at('lanche'), 0.35)
C.sfx(t0 + 0.3, 'swish', 0.8); C.sfx(at('paris'), 'cash', 0.9); C.sfx(at('lanche'), 'coin', 0.9)
cen(tilt('PARIS SAI MAIS BARATO!', 70), at('mais barata'), t1, 300, rot=-5, sound='stamp')

# São João
t0, t1 = t1, at('e acende')
art = [pos(fogo_art(c), x, y, f'fa{k}') for k, (x, y, c) in enumerate(((40, 620, '#ffd23f'), (380, 520, '#ef6fa2'), (730, 640, '#2fbf71'), (200, 840, '#4a9be8'), (590, 850, '#ff7a3a')))]
mi = [pos(milho(), 40 + 200 * k, 1090, f'mi{k}') for k in range(5)]
C.scene(t0, t1, bg_saojoao(), art + mi + [CN.figurantes('j1', 1560, 9, 48, 81, ['#e8483a', '#ffd23f', '#4a9be8']), CN.figurantes('j2', 1800, 6, 68, 82, ['#2fbf71', '#ef6fa2', '#ffb347'])], cam='push', amount=0.08, amb='street', dust=14, dust_col='#ffd27a')
bal('#j1', t0, t1, -24, 0.3); bal('#j2', t0, t1, -30, 0.27)
for k in range(5):
    a = at('solta') + 0.27 * k; surge(f'#fa{k}', a, 0.3); C.sfx(a, 'thunder' if k == 0 else 'sparkle', 0.55)
    C.tween(f'#fa{k}', {'rotation': 0}, {'rotation': 60, 'transformOrigin': '50% 50%', 'duration': max(0.3, t1 - a - 0.3), 'ease': 'none'}, a + 0.3)
    b_ = at('distribui') + 0.14 * k; surge(f'#mi{k}', b_, 0.25); C.sfx(b_, 'pop', 0.6)
cen(pillv('FOGOS', '3 TONELADAS', 100), at('três toneladas'), at('distribui'), 260, sound='ting')
cen(tilt('MILHO DE GRAÇA!', 100), at('distribui'), t1, 310, rot=-5, sound='cheer')

# fogueira de 40 metros — corte seco
t0, t1 = t1, at('e você')
C.silence(t0, 0.5)
C.scene(t0, t1, bg_saojoao(), [pos(fogueira(2.2), 144, 700, 'fg'), CN.figurantes('k0', 1830, 10, 46, 91, ['#e8483a', '#ffd23f', '#4a9be8', '#2fbf71'])], cam='drama', rot=3, amount=0.08, trans='cut', amb='street', shake=(t0 + 0.05,), dust=24, dust_col='#ffb347')
C.tween('#fg', {'scaleY': 0.3, 'scaleX': 0.7}, {'scaleY': 1, 'scaleX': 1, 'transformOrigin': '50% 100%', 'duration': 0.6, 'ease': 'back.out(1.6)'}, t0)
C.tween('#fg', {'rotation': -1.5}, {'rotation': 1.5, 'duration': 0.13, 'transformOrigin': '50% 100%', 'repeat': max(1, int((t1 - t0 - 0.6) / 0.13)), 'yoyo': True}, t0 + 0.6)
bal('#k0', t0, t1, -22, 0.28)
C.flash(t0); C.sfx(t0, 'thunder', 0.9); C.sfx(t0 + 0.4, 'crowd', 0.9)
cen(pillv('FOGUEIRA DE', '40 METROS', 130), at('quarenta'), t1, 280, sound='horn')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffd23f', '#1f4fa0'), [chuva_dinheiro('q', t0, t2, 10), char('q1', 'nalva', 540, 2040, 1.36, 'point', 'happy')], cam='push', amount=0.08, amb='street')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('DONA NALVA', 'O que ia fazer primeiro?', '#c8304a', 58), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
C.add(card(F.ICONS['check'], 'VIAJAR', ''), at('esse dinheiro'), t2, x=80, y=520, rot=-7, sound='pop')
C.add(card(F.ICONS['check'], 'CASA', 'PRA MÃE'), at('na conta'), t2, x=720, y=520, rot=7, sound='click')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'epic'), (at('numa'), at('o trem-bala'), 'day'), (at('o trem-bala'), at('as escolas'), 'sport'), (at('as escolas'), at('no são joão'), 'day'), (at('no são joão'), at('e você'), 'epic'), (at('e você'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('e se', 'bell', .7), ('brasil', 'applause', .6), ('país', 'coin', .8), ('do mundo', 'cheer', .6), ('numa', 'bird', .7), ('o salário', 'click', .7), ('mil reais', 'cash', 1.0),
    ('pão francês', 'bell', .5), ('padaria', 'bird', .5), ('da esquina', 'dog', .5), ('dona nalva', 'bird', .6), ('em caruaru', 'dog', .5), ('o carrinho', 'thud', .6), ('quinhentas', 'crowd', .7), ('pessoas', 'horn', .5),
    ('trem-bala', 'whistle', .9), ('porto alegre', 'bell', .5), ('nove', 'applause', .5), ('no vagão', 'whistle', .6), ('ganham', 'whistle', .6), ('hospital', 'click', .7), ('minutos', 'applause', .5), ('o real', 'coin', .8), ('valer', 'cash', .7), ('aeroporto', 'horn', .5),
    ('no são joão', 'drumroll', .8), ('o país', 'cheer', .7), ('de graça', 'applause', .7), ('e acende', 'riser', .8), ('metros', 'applause', .8),
    ('e você', 'swish', .6), ('dinheiro', 'cash', .8), ('o que', 'click', .5), ('primeiro', 'cheer', .8))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)
F.main(C, MUSIC)
