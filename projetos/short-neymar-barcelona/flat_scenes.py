"""Short #115: E se Neymar nunca tivesse saído do Barcelona? (2D flat, engine/py/flat2d.py). Caricaturas cartoon, sem escudo nem marca."""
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

SUBS = {'dois mil e dezessete': '2017', 'quarenta': '40', 'três mil': '3 MIL', 'cinco': '5', 'trinta e quatro': '34', 'noventa mil': '90 MIL', 'vinte metros': '20 METROS'}
KEYS = ['NEYMAR', 'NUNCA', 'BARCELONA', '2017', 'MILIONÁRIA', 'RASGA', '40', 'JORDI', 'MOICANO', '3 MIL', '5', 'CHAMPIONS', 'FAIXA', 'DORMIR', 'PANDEIRO', 'SAMBA', '34', '90 MIL', 'CARRETILHA', 'LETRA', '20 METROS', 'MELHOR', 'MUNDO']
BARCA = ('#a5123f', '#1f4fa0', '#ffd23f', '#ffffff')

import cenario as CN
CAMISA = dict(shirt='#1f4fa0', cor2='#a5123f', estampa='listras', pants='#22306a', trim='#ffd23f', meia='#1f4fa0')
F.CAST['ney'] = F.jogador('neymar', 'jovem', **CAMISA)
F.CAST['ney34'] = F.jogador('neymar', 'adulto', **CAMISA)
F.CAST['ney_est'] = F.jogador('neymar', 'adulto', shirt='#b9b1a2', pants='#aaa294', pedra=True, tattoo=())
F.CAST['jordi'] = dict(skin='d', hair='calvo', hc='#6b6878', shirt='#f4f0e8', pants='#3c3c5a', shoe='#1d1a26', bigode=True, sobr='grossa', avental='#e8c890', larg=1.14, roupa='polo', rugas=True)
F.CAST['kid1'] = dict(F.CAST['irmao'], faixa='#f7f5ee')
F.CAST['kid2'] = dict(F.CAST['p3'], rosto='crianca', larg=0.82, faixa='#f7f5ee')
F.CAST['kid3'] = dict(F.CAST['p2'], rosto='crianca', larg=0.82, faixa='#f7f5ee')
F.CAST['guarda'] = dict(skin='b', hair='short', hc='#3a2616', shirt='#2f6b4f', pants='#1d1a26', shoe='#1d1a26', bone='#2f6b4f', bigode=True, roupa='manga')
F.CAST['zag'] = dict(skin='d', hair='short', hc='#e0b040', shirt='#f4f0e8', pants='#f4f0e8', shoe='#1d1a26', roupa='uni', barba='rala', larg=1.14)

def craque(cid, x, y, s, pose, face, who='ney', n=11, **k): return num(char(cid, who, x, y, s, pose, face, **k), cid, n, col='#ffd23f', size=88)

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
def proposta():
    ln = ''.join(f'<rect x="60" y="{y}" width="{w}" height="12" rx="6" fill="#6b6890"/>' for y, w in ((180, 300), (218, 260), (256, 310)))
    return (f'<svg viewBox="0 0 420 440" width="420" height="440" style="display:block"><rect x="10" y="10" width="400" height="420" rx="14" fill="#fffdf6" stroke="{OL}" stroke-width="8"/>'
            f'<text x="210" y="100" font-family="Pop" font-size="60" text-anchor="middle" fill="{OL}">PROPOSTA</text>{ln}<text x="210" y="380" font-family="Pop" font-size="76" text-anchor="middle" fill="#2fa86a">€€€€€</text></svg>')
def metade(lado):
    d = 'M0,0 H210 L185,70 215,140 180,220 215,300 188,380 210,440 H0Z' if lado == 'e' else 'M210,0 H420 V440 H210 L188,380 215,300 180,220 215,140 185,70Z'
    return (f'<svg viewBox="0 0 420 440" width="420" height="440" style="display:block"><path d="{d}" fill="#fffdf6" stroke="{OL}" stroke-width="8"/>'
            + (f'<path d="M50,100 h120 M50,200 h100 M50,260 h90" stroke="#6b6890" stroke-width="14"/>' if lado == 'e' else f'<path d="M250,100 h120 M260,200 h110 M250,260 h100" stroke="#6b6890" stroke-width="14"/>') + '</svg>')
def pao_moicano(s=1.0):
    return (f'<svg viewBox="0 0 160 140" width="{160 * s:.0f}" height="{140 * s:.0f}" style="display:block;overflow:visible"><path d="M12,108 Q12,48 80,48 Q148,48 148,108 Q148,128 126,128 H34 Q12,128 12,108Z" fill="#e8a848" stroke="{OL}" stroke-width="7"/>'
            f'<path d="M48,54 L52,14 L66,36 L76,4 L90,32 L104,12 L112,56Z" fill="#f2d060" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/><circle cx="56" cy="88" r="6" fill="{OL}"/><circle cx="104" cy="88" r="6" fill="{OL}"/><path d="M60,104 q20,16 40,0" stroke="{OL}" stroke-width="6" fill="none" stroke-linecap="round"/></svg>')
def pandeiro(s=1.0):
    return (f'<svg viewBox="0 0 120 120" width="{120 * s:.0f}" height="{120 * s:.0f}" style="display:block"><circle cx="60" cy="60" r="52" fill="#c9854a" stroke="{OL}" stroke-width="7"/><circle cx="60" cy="60" r="36" fill="#fff6e0" stroke="{OL}" stroke-width="5"/>'
            + ''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#ffd23f" stroke="{OL}" stroke-width="4"/>' for x, y in ((60, 14), (104, 60), (60, 106), (16, 60))) + '</svg>')
def ped():
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="340" y="1520" width="400" height="200" fill="#d8d0c0" stroke="{OL}" stroke-width="8"/><rect x="290" y="1480" width="500" height="52" rx="8" fill="#e9e2d4" stroke="{OL}" stroke-width="8"/><rect x="290" y="1710" width="500" height="56" rx="8" fill="#e9e2d4" stroke="{OL}" stroke-width="8"/>'
            f'<rect x="420" y="1570" width="240" height="100" rx="10" fill="#c9a03a" stroke="{OL}" stroke-width="6"/><text x="540" y="1640" font-family="Pop" font-size="60" text-anchor="middle" fill="{OL}">NEY</text></svg>')

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffd23f', '#a5123f'), [confete(p + 'cf', t0, t1, 22, BARCA), craque(p + 'n', 540, 1940, 1.18, 'up', 'laugh'), pos(ball(170), 830, 1080, p + 'b')], cam='push', amount=0.07, whoosh=not first, amb='stadium')
    C.life(p + 'n', t0, t1); quica(p + 'b', t0, t1, 120, 0.4)
    cen(tilt('E SE NEY', 130, '#fff'), t0 if first else t0 + 0.05, t1, 300, rot=-4, sound='pop' if first else None)
    cen(tilt('NUNCA SAÍSSE?', 110), at('nunca') if first else t0 + 0.1, t1, 500, rot=4, sound='sparkle' if first else None)

# 1 GANCHO
t1 = at('em dois mil')
gancho(0, t1)
C.sfx(0.0, 'riser', 0.5); C.flash(at('barcelona')); C.sfx(at('barcelona') + 0.1, 'cheer', 0.6)

# 2 — 2017: rasga a proposta
t0, t1 = t1, at('seu jordi')
rg = at('rasga')
C.scene(t0, t1, F.bg_room('office'), [craque('b1', 540, 1940, 1.08, 'hug', 'laugh'), CN.figurantes('b2', 1830, 6, 58, 21, ['#22213a', '#4a9be8', '#6a5a7a'], x0=-40, x1=1120)], cam='push', amount=0.08, amb='room', dust=8)
C.life('b1', t0, t1)
cen(pillv('ANO', '2017', 140), t0 + 0.1, at('chega uma'), 240, sound='tick')
C.add(proposta(), at('chega uma'), rg, x=330, y=260, rot=-5, sound='swish')
C.add(metade('e'), rg, t1, x=250, y=280, anim='none', sound='swish')
C.add(metade('d'), rg, t1, x=410, y=280, anim='none', sound=None)
for i, dx, rot in ((len(C.els) - 2, -200, -28), (len(C.els) - 1, 200, 28)):
    cid = re.search(r'id="(\w+)"', C.els[i]).group(1)
    C.tween('#' + cid, {'x': 0, 'rotation': 0, 'y': 0}, {'x': dx, 'rotation': rot, 'y': 60, 'duration': 0.4, 'ease': 'power2.out'}, rg)
C.flash(rg)
cen(tilt('RASGOU!', 130, '#ff6a5a'), rg + 0.1, at('e assina'), 760 - 90, rot=-6, sound='stamp')
cen(pillv('CONTRATO ATÉ OS', '40 ANOS', 120), at('pra ficar'), t1, 180, sound='ting')
for k, a in enumerate((rg + 0.1, rg + 0.35, rg + 0.6, at('câmeras'))): C.sfx(a, 'camera', 0.6)

# padaria do Seu Jordi
t0, t1 = t1, at('e vende')
C.scene(t0, t1, bg_barna(), [char('c1', 'jordi', 300, 1900, 1.04, 'wave', 'laugh'), pos(pao_moicano(2.0), 620, 1430, 'c2')], cam='panR', amb='street', dust=8)
C.life('c1', t0, t1); quica('c2', at('lança'), t1, 60, 0.35)
cen(pillv('PADEIRO', 'SEU JORDI', 110), at('seu jordi') + 0.05, t1, 250, sound='bell')
cen(tilt('PÃO MOICANO!', 108), at('um pão'), t1, 520, rot=-5, sound='boing')

# três mil unidades
t0, t1 = t1, at('com ele')
pz = [pos(pao_moicano(1.1), 60 + (k % 4) * 260, 1700 - (k // 4) * 135, f'pz{k}') for k in range(8)]
C.scene(t0, t1, bg_barna(), [char('d1', 'jordi', 540, 1640, 0.88, 'cheer', 'surprise')] + pz, cam='push', amount=0.09, amb='street', dust=8)
C.life('d1', t0, t1)
for k in range(8):
    a = t0 + 0.15 * k; C.tween(f'#pz{k}', {'scale': 0, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': 0.25, 'ease': 'back.out(2)'}, a); C.sfx(a, 'pop', 0.5)
contador(['200', '900', '1.800', '2.500', '3 MIL'], t0 + 0.1, t1, at('três mil') + 0.2, 'PÃES VENDIDOS', 250, 150, 'coin')
cen(tilt('NO PRIMEIRO DIA', 82), at('no primeiro'), t1, 530, rot=-4, sound='cash')

# cinco Champions
t0, t1 = t1, at('e as crianças')
tr = [pos(trophy(150), 40 + 205 * k, 640, f'tr{k}') for k in range(5)]
C.scene(t0, t1, bg_estadio('night', BARCA), tr + [craque('e1', 540, 1940, 1.04, 'up', 'laugh'), confete('ecf', t0, t1, 22, BARCA)], cam='push', amount=0.07, amb='stadium', beams=fachos())
C.life('e1', t0, t1, bob=16)
g5 = at('cinco')
for k in range(5):
    a = g5 + 0.22 * k; C.tween(f'#tr{k}', {'scale': 0, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': 0.3, 'ease': 'back.out(2.4)'}, a); C.sfx(a, 'ting', 0.6)
cen(pillv('CHAMPIONS SEGUIDAS', '5 SEGUIDAS', 100), g5, t1, 250, sound='applause')

# crianças de faixa até pra dormir
t0, t1 = t1, at('a festa')
C.scene(t0, t1, F.bg_room('bedroom', 'night'), [char('f1', 'kid1', 230, 1890, 0.86, 'cheer', 'happy', props=('pajama',)), char('f2', 'kid2', 540, 1910, 0.84, 'hug', 'sleepy', props=('pajama',)), char('f3', 'kid3', 850, 1890, 0.86, 'wave', 'laugh', props=('pajama',))], cam='panL', amb='room', dust=10, dust_col='#c6d8ff')
for c in ('f1', 'f2', 'f3'): C.life(c, t0, t1)
cen(tilt('TODO MUNDO', 90, '#fff'), t0 + 0.1, t1, 250, rot=-4, sound='pop')
cen(tilt('DE FAIXA!', 120), at('faixa'), t1, 420, rot=4, sound='sparkle')
cen(tilt('ATÉ PRA DORMIR', 80, '#c6d8ff'), at('dormir') - 0.2, t1, 630, rot=-3, sound='boing')
for k, a in enumerate((at('dormir'), at('dormir') + 0.4)):
    C.add('<div class="money" style="color:#fff">Zzz</div>', a, t1, x=560 + 90 * k, y=1020 - 60 * k, anim='float', sound='pop', vol=0.3)

# violão vira pandeiro
t0, t1 = t1, at('e até')
C.scene(t0, t1, bg_barna('sunset', loja=False), [CN.figurantes('g1', 1500, 9, 46, 31, list(BARCA), x0=-30, x1=1110), CN.figurantes('g2', 1760, 6, 66, 32, list(BARCA), x0=-30, x1=1110),
        pos(pandeiro(1.8), 130, 1050, 'gp1'), pos(pandeiro(1.8), 730, 1050, 'gp2'), confete('gcf', t0, t1, 24, BARCA)], cam='panR', amb='street', dust=8)
for i, dy in (('#g1', -28), ('#g2', -18)): C.tween(i, {'y': 0}, {'y': dy, 'duration': 0.28, 'repeat': max(1, int((t1 - t0) / 0.28)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
for i in ('#gp1', '#gp2'): C.tween(i, {'rotation': -20}, {'rotation': 20, 'duration': 0.2, 'repeat': max(1, int((t1 - t0) / 0.2)), 'yoyo': True}, t0)
cen(tilt('A AVENIDA SAMBA!', 92), at('a avenida'), t1, 260, rot=-5, sound='drumroll')
cen(pillv('SAI VIOLÃO, ENTRA', 'PANDEIRO', 100), at('troca'), t1, 480, sound='ting')

# guarda apita samba
t0, t1 = t1, at('aos trinta')
C.scene(t0, t1, bg_barna('sunset', loja=False), [char('h1', 'guarda', 540, 1930, 1.14, 'knock', 'happy'), pos(pandeiro(1.3), 110, 1350, 'hp')], cam='push', amount=0.12, origin='50% 65%', amb='street', dust=8)
C.life('h1', t0, t1, bob=18)
C.tween('#h1', {'rotation': -5}, {'rotation': 5, 'duration': 0.3, 'transformOrigin': '50% 100%', 'repeat': max(1, int((t1 - t0) / 0.3)), 'yoyo': True}, t0)
C.tween('#hp', {'y': 0}, {'y': -60, 'duration': 0.3, 'repeat': max(1, int((t1 - t0) / 0.3)), 'yoyo': True}, t0)
cen(tilt('PRI-PRI-PRI!', 120), at('apita'), t1, 290, rot=-7, sound='whistle')
cen(tilt('NO RITMO DO SAMBA', 76, '#fff'), at('no ritmo'), t1, 560, rot=3, sound='applause')

# final: carretilha
t0, t1 = t1, at('chuta de letra')
ca = at('carretilha')
C.scene(t0, t1, bg_estadio('night', BARCA), [char('i1', 'zag', 720, 1860, 0.96, 'shrug', 'surprise'), craque('i2', 300, 1900, 1.0, 'run', 'laugh', 'ney34'), pos(ball(115), 440, 1770, 'ib')], cam='push', amount=0.08, amb='stadium', beams=fachos(), dust=10)
C.life('i1', t0, t1); C.life('i2', t0, t1, bob=16)
C.tween('#ib', {'x': 0, 'rotation': 0}, {'x': 520, 'rotation': 900, 'duration': 0.8, 'ease': 'none'}, ca)
C.tween('#ib', {'y': 0}, {'y': -880, 'duration': 0.4, 'yoyo': True, 'repeat': 1, 'ease': 'power2.out'}, ca)
C.tween('#i2', {'x': 0}, {'x': 190, 'duration': 0.8, 'ease': 'power1.inOut'}, ca + 0.15)
cen(pillv('AOS', '34 ANOS', 120), t0 + 0.1, at('numa final'), 240, sound='whistle')
cen(pillv('PÚBLICO NA FINAL', '90 MIL', 140), at('numa final'), ca, 240, sound='tick')
cen(tilt('CARRETILHA!', 120), ca, t1, 300, rot=-7, sound='whoosh')

# gol de letra — corte seco
def golsvg(s=1.0):
    net = ''.join(f'<line x1="{x}" y1="20" x2="{x}" y2="330" stroke="#fff" stroke-width="4" opacity=".75"/>' for x in range(50, 690, 40)) + ''.join(f'<line x1="20" y1="{y}" x2="700" y2="{y}" stroke="#fff" stroke-width="4" opacity=".75"/>' for y in range(50, 330, 40))
    return (f'<svg viewBox="0 0 720 340" width="{720 * s:.0f}" height="{340 * s:.0f}" style="overflow:visible;display:block">{net}'
            f'<path d="M20,336 V20 H700 V336" fill="none" stroke="{OL}" stroke-width="30"/><path d="M20,336 V20 H700 V336" fill="none" stroke="#fff" stroke-width="17"/></svg>')
t0, t1 = t1, at('e a cidade')
C.silence(t0, 0.5)
C.scene(t0, t1, bg_estadio('night', BARCA), [pos(golsvg(1.35), 54, 1000), craque('j1', 560, 1930, 1.02, 'up', 'laugh', 'ney34'), pos(ball(140), 300, 1150, 'jb'), confete('jcf', t0, t1, 26, BARCA)],
        cam='drama', rot=3, amount=0.07, trans='cut', amb='stadium', beams=fachos(), shake=(t0 + 0.05,))
C.life('j1', t0, t1, bob=16)
C.tween('#jb', {'x': 320, 'y': 600, 'scale': 1.3}, {'x': 0, 'y': 0, 'scale': 0.85, 'duration': 0.35, 'ease': 'power2.out'}, t0)
C.flash(t0); C.sfx(t0, 'kick', 1.0); C.sfx(t0 + 0.3, 'cheer', 0.9)
cen(tilt('DE LETRA!', 140), t0 + 0.1, at('no último'), 320, rot=-6, sound='stamp')
cen(pillv('ÚLTIMO MINUTO', 'GOOOL!', 150), at('no último'), t1, 260, sound='horn')

# estátua de 20 metros
t0, t1 = t1, at('e você')
C.scene(t0, t1, bg_barna('day', loja=False) + ped(), [craque('k1', 540, 1500, 1.0, 'up', 'laugh', 'ney_est', 11), CN.figurantes('k2', 1780, 8, 52, 41, list(BARCA), x0=-30, x1=1110)], cam='pull', amount=0.14, origin='50% 60%', amb='street', dust=10)
C.tween('#k1', {'y': 420}, {'y': 0, 'duration': 0.8, 'ease': 'power2.out'}, at('ergue') - 0.15); C.sfx(at('ergue'), 'riser', 0.5)
C.tween('#k2', {'y': 0}, {'y': -18, 'duration': 0.3, 'repeat': max(1, int((t1 - t0) / 0.3)), 'yoyo': True}, t0)
cen(pillv('ESTÁTUA', '20 METROS', 120), at('vinte metros'), t1, 250, sound='bell')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffd23f', '#1f4fa0'), [char('q1', 'jordi', 540, 2040, 1.4, 'point', 'happy')], cam='push', amount=0.08, amb='stadium')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('SEU JORDI', 'Ficando, ele seria o melhor?', '#a5123f', 58), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
C.add(card(F.ICONS['check'], 'SIM', 'O MELHOR'), at('teria sido'), t2, x=80, y=520, rot=-7, sound='pop')
C.add(card(F.ICONS['x'], 'NÃO', 'DUVIDO'), at('do mundo'), t2, x=720, y=520, rot=7, sound='click')
gancho(t2, TOTAL, first=False)

# ---------- efeitos ligados a cada acontecimento
legenda(SUBS, KEYS)
for quando, nome_, vol in (
    ('e se', 'whistle', .7), ('neymar', 'applause', .5), ('saído', 'swish', .5), ('em dois', 'bell', .6), ('chega uma', 'notif', .8), ('milionária', 'cash', .8), ('o papel', 'swish', .9), ('na frente', 'camera', .7), ('assina', 'stamp', .9), ('quarenta', 'applause', .7),
    ('seu jordi', 'dog', .5), ('da padaria', 'bird', .6), ('estádio', 'bell', .4), ('moicano', 'sparkle', .6), ('e vende', 'cash', .8), ('unidades', 'coin', .7), ('primeiro dia', 'applause', .5),
    ('com ele', 'whistle', .5), ('o time', 'kick', .8), ('champions', 'cheer', .7), ('seguidas', 'horn', .5), ('as crianças', 'baby', .4), ('da cidade', 'swish', .5), ('cabelo', 'pop', .6), ('dormir', 'cough', .4),
    ('a festa', 'crowd', .8), ('cresce', 'drumroll', .6), ('principal', 'horn', .5), ('violão', 'wrong', .4), ('pandeiro', 'applause', .7), ('o guarda', 'whistle', .6), ('trânsito', 'horn', .6), ('samba', 'drumroll', .6),
    ('aos trinta', 'drumroll', .5), ('noventa', 'crowd', .8), ('ele dá', 'swish', .7), ('uma carretilha', 'kick', .9), ('zagueiro', 'boing', .7), ('chuta', 'kick', 1.0), ('de letra', 'camera', .6), ('minuto', 'applause', 1.0), ('e a cidade', 'bell', .7), ('estátua', 'thud', .6), ('metros', 'camera', .7),
    ('e você', 'swish', .6), ('ficando', 'click', .6), ('ele teria', 'whistle', .5), ('melhor', 'applause', .7), ('do mundo', 'cheer', .8)):
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)

MUSIC = [(0, at('em dois mil'), 'sport'), (at('em dois mil'), at('com ele'), 'day'), (at('com ele'), at('aos trinta'), 'sport'), (at('aos trinta'), at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]
F.main(C, MUSIC)
