"""Short #117: E se Pelé, Maradona, Messi e CR7 jogassem na mesma época? (2D flat, engine/py/flat2d.py). Caricaturas cartoon, sem escudo nem marca."""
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

SUBS = {'dois mil e doze': '2012', 'vinte e cinco': '25', 'dez televisões': '10 TELEVISÕES', 'três voltas': '3 VOLTAS', 'cinco gols': '5 GOLS', 'sete assistências': '7 ASSISTÊNCIAS', 'quatro pedaços': '4 PEDAÇOS'}
KEYS = ['PELÉ', 'MARADONA', 'MESSI', 'CRISTIANO', 'RONALDO', '2012', '25', 'QUARTA', 'NONATO', '10', '3', '5', '7', 'BICICLETA', 'EMPATA', 'SERRAR', '4', 'COPA', 'BRASIL', 'ARGENTINA', 'PORTUGAL', 'PÊNALTIS', 'CAMISA', 'DEZ']
QUATRO = ('#ffd23f', '#6cc4f0', '#a5123f', '#d8232a')
F.CAST['pele'] = F.jogador('pele', 'adulto', shirt='#ffd23f', pants='#1f4fa0', trim='#1f8a4c', meia='#f4f0e8')
F.CAST['diego'] = F.jogador('maradona', 'adulto', shirt='#8fd0f4', cor2='#ffffff', estampa='listras', pants='#1d1a26', trim='#ffffff', meia='#8fd0f4')
F.CAST['messi'] = F.jogador('messi', 'adulto', shirt='#1f4fa0', cor2='#a5123f', estampa='listras', pants='#22306a', trim='#ffd23f', meia='#1f4fa0')
F.CAST['cr7'] = F.jogador('cr7', 'adulto', shirt='#d8232a', pants='#1f7a45', trim='#ffd23f', meia='#d8232a')
F.CAST['nonato'] = dict(skin='a', hair='calvo', hc='#8a86a0', shirt='#2f9e8a', pants='#3c3c5a', shoe='#1d1a26', bigode=True, sobr='grossa', avental='#f4ead6', roupa='polo', larg=1.18, rugas=True)

def ten(cid, who, x, y, s, pose, face, **k): return num(char(cid, who, x, y, s, pose, face, **k), cid, {'cr7': 7}.get(who, 10), col={'pele': '#1f8a4c', 'diego': '#1d1a26'}.get(who, '#ffd23f'), size=88)
def quarteto(p, y, s):
    return [ten(p + 'mm', 'messi', 385, y - 250, s * .9, 'wave', 'happy'), ten(p + 'cr', 'cr7', 700, y - 250, s * .9, 'hip', 'happy'),
            ten(p + 'pl', 'pele', 230, y, s, 'cheer', 'laugh'), ten(p + 'md', 'diego', 840, y, s, 'up', 'laugh')]

def bg_bar(night=True):
    b = f'<rect width="{W}" height="{H}" fill="#2f6b6a"/>' + ''.join(f'<path d="M{x},0 V1450" stroke="#fff" stroke-width="20" opacity=".08"/>' for x in range(40, W, 110))
    b += bandeira_varal(120) + rect(150, 420, 780, 110, '#ffd23f', 20, 8) + txt(540, 500, 62, 'BAR DO NONATO')
    b += rect(0, 1280, W, 240, '#8a5a3c') + rect(-10, 1250, 1100, 46, '#c98f5e', 8) + ''.join(f'<path d="M{x},1300 V1520" stroke="{OL}" stroke-width="5" opacity=".4"/>' for x in range(60, W, 120))
    for x in range(40, 1040, 90):
        b += f'<path d="M{x},1250 v-70 q0,-18 14,-26 v-34 h18 v34 q14,8 14,26 v70Z" fill="{("#2fbf71", "#c9854a", "#4a9be8")[(x // 90) % 3]}" stroke="{OL}" stroke-width="5"/>'
    b += rect(0, 1520, W, 400, '#d8d0c0') + ''.join(rect(x, y, 135, 100, '#b8b0a4', 0, 3) for k, y in enumerate((1520, 1620, 1720, 1820)) for x in range((k % 2) * 135, W, 270))
    return F.svg(b + CN.tag('interior'))
def bandeira_varal(y):
    out = f'<path d="M-20,{y} Q540,{y+60} 1100,{y}" fill="none" stroke="{OL}" stroke-width="5"/>'
    for k in range(12):
        x = 10 + k * 92; yy = y + 4 * 30 * (x / 1100) * (1 - x / 1100)
        out += f'<path d="M{x},{yy:.0f} h60 v66 l-30,-20 l-30,20Z" fill="{QUATRO[k % 4]}" stroke="{OL}" stroke-width="5"/>'
    return out
def tv(s=1.0, tela='#3fae66'):
    return (f'<svg viewBox="0 0 220 160" width="{220*s:.0f}" height="{160*s:.0f}" style="display:block">{rect(8,8,204,132,"#14101c",12,7)}{rect(22,22,176,104,tela,4,4)}<path d="M110,22 v104" stroke="#fff" stroke-width="4"/><circle cx="110" cy="74" r="24" fill="none" stroke="#fff" stroke-width="4"/><circle cx="{60 + 17}" cy="86" r="9" fill="#ffd23f" stroke="{OL}" stroke-width="3"/><circle cx="150" cy="60" r="9" fill="#d8232a" stroke="{OL}" stroke-width="3"/><path d="M80,140 l-14,16 h88 l-14,-16Z" fill="{OL}"/></svg>')
def calendario():
    return (f'<svg viewBox="0 0 300 320" width="300" height="320" style="display:block">{rect(10,30,280,280,"#fff",26,9)}{rect(10,30,280,80,"#e8483a",26,9)}<path d="M80,10 v50 M220,10 v50" stroke="{OL}" stroke-width="18" stroke-linecap="round"/>{txt(150,195,54,"QUARTA")}{txt(150,265,40,"TODO MUNDO","#e8483a")}</svg>')
def serra():
    d = 'M10,60 H250 L250,100 ' + ' '.join(f'L{x-10},122 L{x-20},100' for x in range(250, 30, -20)) + ' L10,100Z'
    return f'<svg viewBox="0 0 360 140" width="360" height="140" style="display:block"><path d="{d}" fill="#d8dce8" stroke="{OL}" stroke-width="6"/>{rect(250,30,100,100,"#a26b45",30,7)}</svg>'
def quarto_trofeu(k):
    """um dos quatro pedaços do troféu"""
    cx, cy = (k % 2), (k // 2)
    return f'<div style="width:190px;height:228px;overflow:hidden"><div style="margin-left:{-190*cx}px;margin-top:{-228*cy}px">{trophy(380)}</div></div>'
def bg_palco():
    b = f'<rect width="{W}" height="{H}" fill="#2a1a4a"/>' + ''.join(f'<path d="M{x},0 q50,600 -10,1300 h90 q-50,-700 0,-1300Z" fill="#a5123f" stroke="{OL}" stroke-width="5"/>' for x in (-20, 80, 920, 1020))
    b += rect(190, 250, 700, 130, '#ffd23f', 20, 8) + txt(540, 340, 60, 'MELHOR DO MUNDO')
    b += ''.join(f'<circle cx="{x}" cy="430" r="16" fill="#fff3c4" stroke="{OL}" stroke-width="5"/>' for x in range(200, 900, 68))
    b += rect(-10, 1520, 1100, 400, '#6a4632') + rect(-10, 1500, 1100, 40, '#ffd23f')
    return F.svg(b + CN.tag('flashes'))
def mesa_trofeu(): return F.svg(rect(250, 1330, 580, 60, '#f4f0e8', 12, 8) + rect(300, 1390, 480, 180, '#22213a', 8, 8) + txt(540, 1500, 50, '4 x 4', '#ffd23f'))
def bg_copa():
    b = rect(70, 640, 940, 0, '#000', 0, 0)
    b = ''.join(f'<path d="M-20,{y} Q540,{y+90} 1100,{y}" fill="none" stroke="{OL}" stroke-width="5"/>' for y in (640, 760))
    for k in range(20):
        x = 10 + (k % 10) * 108; y = (662 if k < 10 else 782) + (30 if k % 10 in (3, 4, 5, 6) else 6)
        b += rect(x, y, 70, 48, ('#2fbf71', '#8fd0f4', '#d8232a')[k % 3], 4, 4) + (f'<path d="M{x+8},{y+24} l27,-18 27,18 -27,18Z" fill="#ffd23f"/>' if k % 3 == 0 else '')
    return bg_vila('day') + F.svg(b + ''.join(f'<path d="M{x},1720 l90,-46 90,46 -90,46Z" fill="#ffd23f" stroke="#2fbf71" stroke-width="14"/>' for x in (40, 450, 860)))

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffd23f', '#1f4fa0'), [confete(p + 'cf', t0, t1, 24, QUATRO)] + quarteto(p, 1920, 0.86) + [pos(ball(170), 455, 1650, p + 'b')], cam='push', amount=0.07, whoosh=not first, amb='stadium')
    for c_ in ('mm', 'cr', 'pl', 'md'): C.life(p + c_, t0, t1)
    quica(p + 'b', t0, t1, 130, 0.4)
    cen(tilt('E SE OS 4', 130, '#fff'), t0 if first else t0 + 0.05, t1, 300, rot=-4, sound='pop' if first else None)
    cen(tilt('JOGASSEM JUNTOS?', 100), at('jogassem') if first else t0 + 0.1, t1, 500, rot=4, sound='sparkle' if first else None)

# 1 GANCHO
t1 = at('em dois mil')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5)
for k, nm in enumerate(('pelé', 'maradona', 'messi', 'cristiano')): C.sfx(at(nm), 'stamp', 0.7)
C.flash(at('jogassem'))

# 2012, quarta-feira
t0, t1 = t1, at('seu nonato')
C.scene(t0, t1, F.bg_city('day', 5), [pos(calendario(), 390, 1000, 'cal'), CN.figurantes('b1', 1600, 9, 48, 7, list(QUATRO)), CN.figurantes('b2', 1830, 6, 66, 8, list(QUATRO))], cam='push', amount=0.08, amb='street', dust=8)
bal('#b1', t0, t1, -18, 0.34); bal('#b2', t0, t1, -26, 0.3)
surge('#cal', at('o mundo'), 0.4)
cen(pillv('ANO', '2012', 140), t0 + 0.1, at('os quatro'), 260, sound='tick')
cen(pillv('OS QUATRO COM', '25 ANOS', 120), at('os quatro'), at('e o mundo'), 260, sound='ting')
cen(tilt('O MUNDO PARA!', 108), at('e o mundo'), t1, 330, rot=-5, sound='slam')

# bar do Nonato: dez televisões
t0, t1 = t1, at('e a fila')
tvs = [pos(tv(1.0), 40 + (k % 4) * 260 + (130 if k >= 8 else 0), 560 + (k // 4) * 175, f'tv{k}') for k in range(10)]
C.scene(t0, t1, bg_bar(), tvs + [char('c1', 'nonato', 540, 1960, 1.02, 'up', 'laugh')], cam='push', amount=0.08, amb='room', dust=8)
C.life('c1', t0, t1, bob=14)
g = at('compra')
for k in range(10): surge(f'#tv{k}', g + 0.17 * k, 0.25); C.sfx(g + 0.17 * k, 'click' if k % 2 else 'pop', 0.6)
cen(pillv('DONO DO BAR', 'SEU NONATO', 100), at('seu nonato') + 0.05, at('compra'), 180, sound='bell')
contador(['2', '4', '6', '8', '10'], g, t1, g + 1.7, 'TELEVISÕES', 180, 130)

# fila de três voltas
t0, t1 = t1, at('num único')
C.scene(t0, t1, bg_vila('sunset'), [CN.figurantes('f1', 1380, 13, 34, 15, list(QUATRO)), CN.figurantes('f2', 1560, 10, 46, 16, list(QUATRO)), CN.figurantes('f3', 1790, 7, 62, 18, list(QUATRO)),
        pos(f'<svg width="300" height="220" viewBox="-90 -110 180 130">{CN.cachorro(0, 0, 1.0)}</svg>', 380, 1650, 'dg')], cam='panL', amb='street', dust=8)
mover('#f1', 90, -90, t0, t1 - t0, 'none'); mover('#f2', -80, 80, t0, t1 - t0, 'none'); mover('#f3', 60, -60, t0, t1 - t0, 'none')
mover('#dg', -620, 200, t0 + 0.2, t1 - t0 - 0.2, 'none'); bal('#dg', t0, t1, -26, 0.17)
cen(pillv('FILA DO BAR', '3 VOLTAS', 130), at('três voltas'), t1, 260, sound='ting')
cen(tilt('NO QUARTEIRÃO', 90, '#fff'), at('no quarteirão'), t1, 510, rot=-3, sound='pop')
cen(tilt('CADEIRA E CACHORRO', 74), at('levando'), t1, 690, rot=3, sound='boing')

# Pelé: 5 gols de cabeça
t0, t1 = t1, at('maradona responde')
C.scene(t0, t1, bg_estadio('night', QUATRO), [pos(golsvg(1.0), 320, 900), ten('g1', 'pele', 360, 1960, 1.1, 'cheer', 'laugh'), pos(ball(130), 300, 1050, 'gb')], cam='push', amount=0.08, amb='stadium', beams=fachos(), dust=10)
C.life('g1', t0, t1)
st = (t1 - t0 - 0.2) / 5
for k in range(5):
    a = t0 + 0.1 + st * k
    C.tween('#g1', {'y': 0}, {'y': -150, 'duration': st / 2.2, 'yoyo': True, 'repeat': 1, 'ease': 'power2.out'}, a)
    C.tween('#gb', {'x': 0, 'y': -200}, {'x': 420, 'y': 40, 'rotation': 360, 'duration': st * 0.9, 'ease': 'power2.in'}, a)
    C.sfx(a + st * 0.4, 'kick', 0.9)
    cen(pillv('PELÉ · GOLS DE CABEÇA', f'{k + 1}', 150), a + st * 0.4, t1 if k == 4 else a + st * 1.4, 260, anim='pop' if k == 4 else 'none', sound='cheer' if k == 4 else 'coin', vol=0.7)

# Maradona: dribla o time inteiro
t0, t1 = t1, at('messi distribui')
adv = [CN.figurantes('h1', 1480, 6, 46, 41, ['#f4f0e8'], x0=40, x1=1040), CN.figurantes('h2', 1680, 4, 58, 42, ['#f4f0e8'], x0=60, x1=1060)]
C.scene(t0, t1, bg_estadio('day', QUATRO), adv + [ten('h3', 'diego', 450, 1970, 1.08, 'run', 'laugh'), pos(ball(125), 720, 1800, 'hb')], cam='panR', amb='stadium', dust=10)
C.life('h3', t0, t1, bob=22)
mover('#h3', -600, 260, t0, t1 - t0, 'power1.inOut'); mover('#hb', -600, 260, t0, t1 - t0, 'power1.inOut')
gira('#hb', t0, t1, 60, 0.13, '50% 50%'); gira('#h3', t0, t1, 7, 0.22); gira('#h1', t0, t1, 7, 0.24); gira('#h2', t0, t1, 9, 0.2)
cen(tilt('O TIME INTEIRO!', 100), at('driblando'), t1, 320, rot=-6, sound='swish')
for k in range(5): C.sfx(at('driblando') + 0.22 * k, 'swish' if k % 2 else 'boing', 0.6)

# Messi: 7 assistências
t0, t1 = t1, at('e cristiano', 2)
pes = [pos(ball(90), 90 + k * 135, 760 + (k % 2) * 90, f'as{k}') for k in range(7)]
C.scene(t0, t1, bg_estadio('night', QUATRO), pes + [ten('i1', 'messi', 540, 1960, 1.1, 'point', 'happy')], cam='push', amount=0.1, amb='stadium', beams=fachos(), dust=10)
C.life('i1', t0, t1)
for k in range(7):
    a = at('distribui') + 0.17 * k; C.tween(f'#as{k}', {'x': 450 - k * 135, 'y': 900 - (k % 2) * 90, 'scale': 0.5, 'opacity': 0}, {'x': 0, 'y': 0, 'scale': 1, 'opacity': 1, 'duration': 0.3, 'ease': 'power2.out'}, a); C.sfx(a, 'kick', 0.55)
contador(['1', '3', '5', '7'], at('distribui'), t1, at('assistências'), 'MESSI · ASSISTÊNCIAS', 250, 150, 'coin')

# Cristiano: bicicleta
t0, t1 = t1, at('na premiação')
C.scene(t0, t1, bg_estadio('night', QUATRO), [ten('j1', 'cr7', 540, 1800, 0.95, 'up', 'surprise'), pos(ball(140), 620, 700, 'jb')], cam='drama', rot=4, amount=0.08, trans='cut', amb='stadium', beams=fachos(), shake=(at('bicicleta') + 0.45,))
C.tween('#j1', {'y': 0, 'rotation': 0}, {'y': -330, 'rotation': 200, 'transformOrigin': '50% 55%', 'duration': 0.8, 'ease': 'power2.out'}, at('acerta') - 0.1)
C.tween('#jb', {'x': 0, 'y': 0}, {'x': -760, 'y': 620, 'rotation': -720, 'duration': 0.6, 'ease': 'power1.in'}, at('bicicleta') + 0.45)
C.flash(at('bicicleta') + 0.45); C.sfx(at('bicicleta') + 0.45, 'kick', 1.0); C.sfx(at('bicicleta') + 0.9, 'cheer', 0.9)
cen(tilt('DE BICICLETA!', 120), at('bicicleta'), t1, 280, rot=-7, sound='stamp')
cen(pillv('LÁ NO', 'ALTO!', 130), at('lá no alto'), t1, 480, sound='whoosh')

# premiação: serrar o troféu
t0, t1 = t1, at('depois vem')
inteiro = pos(trophy(380), 350, 874, 'tw')
ped_ = [pos(quarto_trofeu(k), 350 + 190 * (k % 2), 874 + 228 * (k // 2), f'qt{k}') for k in range(4)]
C.scene(t0, t1, bg_palco(), [ten('k1', 'pele', 130, 1950, 0.66, 'shrug', 'surprise'), ten('k2', 'diego', 380, 1960, 0.66, 'hip', 'angry'), ten('k3', 'messi', 690, 1960, 0.66, 'hug', 'worried'), ten('k4', 'cr7', 950, 1950, 0.66, 'shrug', 'surprise'),
        mesa_trofeu(), inteiro] + ped_ + [pos(serra(), 340, 950, 'sr')], cam='push', amount=0.07, amb='room', dust=10)
for c_ in ('k1', 'k2', 'k3', 'k4'): C.life(c_, t0, t1)
cut = at('quatro pedaços')
for k in range(4): C.tween(f'#qt{k}', {'opacity': 0}, {'opacity': 1, 'duration': 0.01}, cut); C.tween(f'#qt{k}', {'x': 0, 'y': 0, 'rotation': 0}, {'x': (-1 if k % 2 == 0 else 1) * 110, 'y': (-70 if k < 2 else 30), 'rotation': (-18 if k % 2 == 0 else 18), 'duration': 0.35, 'ease': 'back.out(2)'}, cut + 0.02)
C.tween('#tw', {'opacity': 1}, {'opacity': 0, 'duration': 0.01}, cut)
C.tween('#sr', {'opacity': 0}, {'opacity': 1, 'duration': 0.1}, at('serrar') - 0.1)
C.tween('#sr', {'x': -110}, {'x': 110, 'duration': 0.14, 'repeat': max(1, int((cut - at('serrar')) / 0.14)), 'yoyo': True}, at('serrar'))
C.tween('#sr', {'y': 0}, {'y': 190, 'duration': max(0.2, cut - at('serrar')), 'ease': 'none'}, at('serrar'))
C.tween('#sr', {'scale': 1}, {'scale': 0, 'duration': 0.15}, cut + 0.05)
for k in range(5): C.sfx(at('serrar') + 0.2 * k, 'swish', 0.8)
C.sfx(cut, 'thud', 0.9); C.sfx(cut + 0.2, 'applause', 0.8)
cen(tilt('EMPATE!', 140), at('empata'), at('serrar'), 540, rot=-6, sound='wrong')
cen(pillv('TROFÉU SERRADO EM', '4 PEDAÇOS', 110), cut, t1, 450, sound='ting')

# Copa
t0, t1 = t1, at('e brasil argentina')
C.scene(t0, t1, bg_copa(), [CN.figurantes('l1', 1450, 11, 40, 51, ['#ffd23f', '#2fbf71']), CN.figurantes('l2', 1660, 8, 52, 52, ['#ffd23f', '#1f4fa0']), CN.figurantes('l3', 1880, 6, 70, 53, ['#ffd23f', '#2fbf71']), confete('lcf', t0, t1, 30, ('#ffd23f', '#2fbf71', '#1f4fa0', '#ffffff'))], cam='pull', amount=0.14, amb='street', dust=10)
bal('#l1', t0, t1, -22, 0.29); bal('#l2', t0, t1, -30, 0.33); bal('#l3', t0, t1, -36, 0.27)
cen(tilt('CHEGOU A COPA!', 110), at('a copa'), t1, 280, rot=-5, sound='horn')
for k, a in enumerate((t0 + 0.2, at('a copa') + 0.4, at('a copa') + 0.9)): C.sfx(a, ('drumroll', 'cheer', 'whistle')[k], 0.7)

# triangular
t0, t1 = t1, at('que vai')
C.scene(t0, t1, bg_estadio('night', QUATRO), [ten('m1', 'pele', 200, 1940, 0.84, 'hip', 'happy'), ten('m2', 'diego', 540, 1960, 0.9, 'hug', 'angry'), ten('m3', 'cr7', 880, 1940, 0.84, 'hip', 'happy'), pos(trophy(220), 430, 720, 'mt')], cam='push', amount=0.09, amb='stadium', beams=fachos(), dust=10)
for c_ in ('m1', 'm2', 'm3'): C.life(c_, t0, t1)
surge('#mt', at('decidem'), 0.4)
cen(tilt('BRASIL', 90, '#ffd23f'), at('brasil argentina'), t1, 250, rot=-4, sound='stamp')
cen(tilt('ARGENTINA', 90, '#8fd0f4'), at('argentina e'), t1, 370, rot=3, sound='stamp')
cen(tilt('PORTUGAL', 90, '#ff6a5a'), at('portugal'), t1, 490, rot=-3, sound='stamp')
C.sfx(at('num triangular'), 'riser', 0.6)

# pênaltis
t0, t1 = t1, at('e você')
C.silence(t0, 0.5)
C.scene(t0, t1, bg_estadio('night', QUATRO), [pos(golsvg(1.35), 54, 900), CN.figurantes('n0', 1220, 1, 62, 61, ['#2fbf71'], x0=580, x1=780),
        ten('n1', 'messi', 270, 1960, 1.02, 'hip', 'worried'), pos(ball(120), 560, 1720, 'nb')], cam='drama', rot=3, amount=0.09, trans='cut', amb='stadium', beams=fachos(), shake=(t0 + 0.05,))
C.life('n1', t0, t1)
chute = at('pênaltis') + 0.1
C.tween('#nb', {'x': 0, 'y': 0, 'scale': 1}, {'x': 200, 'y': -620, 'scale': 0.6, 'rotation': 720, 'duration': 0.45, 'ease': 'power1.out'}, chute)
gira('#n0', t0, t1, 14, 0.3)
C.sfx(t0 + 0.2, 'whistle', 0.9); C.sfx(chute, 'kick', 1.0); C.sfx(chute + 0.45, 'crowd', 0.9)
cen(tilt('PÊNALTIS!', 140), at('pênaltis'), t1, 300, rot=-6, sound='stamp')
cen(pillv('DE MADRUGADA', '03:00', 140), at('de madrugada'), t1, 530, sound='bell')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffd23f', '#a5123f'), [char('q1', 'nonato', 540, 2040, 1.4, 'point', 'happy'), pos(tv(1.2), 30, 1560, 'qtv')], cam='push', amount=0.08, amb='room')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('SEU NONATO', 'Quem é o seu camisa dez?', '#2f9e8a', 58), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
for k, (nm, frase, x, y) in enumerate((('PELÉ', 'pudesse', 70, 510), ('DIEGO', 'escolher', 320, 560), ('MESSI', 'só um', 570, 560), ('CR7', 'quem seria', 820, 510))):
    C.add(f'<div class="pillv" style="position:relative;left:0;translate:none;font-size:52px;padding:8px 24px;color:{("#ffd23f", "#8fd0f4", "#ff9ac0", "#ff6a5a")[k]}">{nm}</div>', at(frase), t2, x=x - 20, y=y, rot=(-6, -2, 2, 6)[k], sound='pop')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('em dois mil'), 'sport'), (at('em dois mil'), at('num único'), 'day'), (at('num único'), at('na premiação'), 'sport'), (at('na premiação'), at('depois vem'), 'day'), (at('depois vem'), at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('e se', 'whistle', .7), ('na mesma', 'cheer', .7), ('em dois', 'bell', .6), ('os quatro', 'applause', .5), ('quarta', 'tick', .8), ('assistir', 'horn', .5),
    ('seu nonato', 'dog', .4), ('em belém', 'bird', .7), ('televisões', 'applause', .6), ('e a fila', 'crowd', .7), ('dá três', 'horn', .5), ('cadeira', 'thud', .5), ('cachorro', 'dog', .9),
    ('num único', 'drumroll', .6), ('de cabeça', 'applause', .6), ('maradona responde', 'whistle', .7), ('inteiro', 'cheer', .8), ('messi distribui', 'sparkle', .7), ('cristiano acerta', 'riser', .7), ('lá no', 'camera', .8),
    ('na premiação', 'chime', .7), ('votação', 'click', .7), ('e o jeito', 'cough', .5), ('troféu', 'camera', .6), ('depois vem', 'cheer', .7), ('a copa', 'applause', .6),
    ('e brasil argentina', 'whistle', .6), ('tudo num', 'drumroll', .7), ('que vai', 'boing', .5), ('madrugada', 'bird', .5),
    ('e você', 'swish', .6), ('se pudesse', 'click', .6), ('camisa dez', 'applause', .7), ('do seu time', 'cheer', .8))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)
F.main(C, MUSIC)
