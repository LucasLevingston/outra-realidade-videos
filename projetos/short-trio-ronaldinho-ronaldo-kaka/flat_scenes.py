"""Short #113: E se Ronaldinho, Ronaldo Fenômeno e Kaká tivessem jogado juntos no auge? (2D flat, engine/py/flat2d.py). Caricaturas cartoon, sem escudo nem marca."""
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

SUBS = {'onze': '11', 'três': '3', 'nove': '9', 'setenta mil': '70 MIL', 'cinco': '5', 'quinze': '15'}
KEYS = ['RONALDINHO', 'RONALDO', 'KAKÁ', 'AUGE', 'BELO', 'HORIZONTE', 'JUCA', '11', 'KAKÁ', 'FENÔMENO', '3', '9', '70 MIL', 'PADARIA', 'SECRETO', '5', '15', 'FINAL', 'PEDALA', 'DISPARA', 'DRIBLA', 'REDE', 'FURA', 'MARCAR']
TRIO = ('#ffd23f', '#2fbf71', '#4a9be8', '#ffffff')

import cenario as CN
AMARELO = dict(shirt='#ffd23f', pants='#3a6fd0', trim='#1f7a45', meia='#f4f0e8')
F.CAST['dinho'] = F.jogador('ronaldinho', **AMARELO)
F.CAST['fenomeno'] = F.jogador('ronaldo', **AMARELO)
F.CAST['kaka'] = F.jogador('kaka', **AMARELO)
F.CAST['juca'] = dict(skin='b', hair='curly', hc='#8a3a2e', shirt='#8f6cc9', pants='#2a2a3a', shoe='#1d1a26', roupa='uni', barba='rala', sobr='grossa', larg=1.02)
for k, b in enumerate(('p1', 'p2', 'beto', 'p3', 'caio')):
    F.CAST[f'zg{k}'] = dict(F.CAST[b], roupa='uni', shirt='#e8483a', pants='#2a2a3a', estampa=None, cilios=False)
F.CAST['tecnico'] = dict(F.CAST['chefe'], shirt='#3c3c5a', pants='#3c3c5a', gravata='#ffd23f')
F.CAST['padeira'] = dict(F.CAST['tia'], avental='#fff6e0')

def jg(cid, who, x, y, s, pose, face, n, **k): return num(char(cid, who, x, y, s, pose, face, **k), cid, n, size=84)
def trio(p, y, s, poses, faces):
    return [jg(p + 'd', 'dinho', 200, y, s * 0.94, poses[0], faces[0], 10), jg(p + 'k', 'kaka', 880, y, s * 0.92, poses[2], faces[2], 8),
            jg(p + 'r', 'fenomeno', 540, y + 70, s, poses[1], faces[1], 9)]
def vidas(p, t0, t1, ids='drk'):
    for c in ids: C.life(p + c, t0, t1)

def bg_ct(light='day'):
    """campo de treino em Belo Horizonte: serra, igrejinha de curvas azuis, prédios, alambrado"""
    g = F.gid('ct'); sky = {'day': ('#7fd0f5', '#e4f6fc'), 'sunset': ('#f58a6a', '#ffd79a')}[light]
    b = (f'<defs>{F.grad(g, *sky)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="180" cy="300" r="88" fill="#fff0b0"/>'
         f'<path d="M-40,1010 L150,760 L330,900 L520,700 L760,920 L930,790 L1120,960 L1120,1300 L-40,1300Z" fill="#7aa89a" stroke="{OL}" stroke-width="5"/>'
         + ''.join(f'<rect x="{x}" y="{y}" width="110" height="{1200 - y}" fill="{c}" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<rect x="{x + 18 + j * 44}" y="{y + 20 + i * 48}" width="28" height="30" fill="#c6eefc"/>' for j in range(2) for i in range(int((1150 - y) / 48))) for x, y, c in ((30, 930, '#ffd36a'), (160, 990, '#ff9a86'), (940, 900, '#9db8ff'))))
    b += (f'<path d="M560,1140 Q610,900 700,1010 Q760,930 820,1010 Q900,950 920,1140Z" fill="#f4f0e8" stroke="{OL}" stroke-width="7"/><path d="M600,1140 Q640,1000 700,1050 Q760,990 810,1050 Q860,1030 880,1140Z" fill="#4a7fd0"/>')
    b += f'<rect x="0" y="1140" width="{W}" height="780" fill="#3f9e4d"/>' + ''.join(f'<rect x="{x}" y="1140" width="135" height="780" fill="#37914a"/>' for x in range(0, W, 270)) + CN.grama()
    b += ''.join(f'<path d="M{x},1150 V1060" stroke="#c9c9d6" stroke-width="9"/>' for x in range(20, W, 100)) + f'<path d="M0,1070 H{W} M0,1110 H{W}" stroke="#c9c9d6" stroke-width="5"/>'
    b += CN.arvore(40, 1200, .9) + CN.arvore(1030, 1190, .85, '#ffd23f') + CN.cachorro(930, 1300, .7)
    b += ''.join(f'<path d="M{x},1500 l24,-66 24,66Z" fill="#ff8a2a" stroke="{OL}" stroke-width="5"/>' for x in (30, 100, 950, 1010))
    return F.svg(b + CN.tag('campo'))
def golsvg(s=1.0, furo=False):
    net = ''.join(f'<line x1="{x}" y1="20" x2="{x}" y2="330" stroke="#fff" stroke-width="4" opacity=".75"/>' for x in range(50, 690, 40)) + ''.join(f'<line x1="20" y1="{y}" x2="700" y2="{y}" stroke="#fff" stroke-width="4" opacity=".75"/>' for y in range(50, 330, 40))
    if furo: net += f'<path d="M520,70 l40,50 60,-20 -30,56 50,40 -66,6 -10,66 -40,-52 -62,30 24,-62 -46,-40 64,-6Z" fill="#3f9e4d" stroke="#fff" stroke-width="10"/>'
    return (f'<svg viewBox="0 0 720 340" width="{720 * s:.0f}" height="{340 * s:.0f}" style="overflow:visible;display:block">{net}'
            f'<path d="M20,336 V20 H700 V336" fill="none" stroke="{OL}" stroke-width="30"/><path d="M20,336 V20 H700 V336" fill="none" stroke="#fff" stroke-width="17"/></svg>')
def porta(noite=True):
    b = bg_estadio('night' if noite else 'day', TRIO)
    rng = F.np.random.default_rng(9)
    f = f'<rect x="-30" y="1130" width="1140" height="330" fill="#f4f0e8" stroke="{OL}" stroke-width="8"/><rect x="330" y="1220" width="420" height="240" rx="200" fill="#3a3a5a" stroke="{OL}" stroke-width="9"/><rect x="350" y="1150" width="380" height="66" rx="12" fill="#ffd23f" stroke="{OL}" stroke-width="6"/><text x="540" y="1200" font-family="Pop" font-size="46" text-anchor="middle" fill="{OL}">PORTÃO 9</text>'
    f += f'<rect x="0" y="1460" width="{W}" height="460" fill="#5d5f73"/>'
    for x, c in ((30, '#e8483a'), (300, '#4a9be8'), (600, '#2fbf71'), (850, '#ffd23f')):
        f += f'<path d="M{x},1600 L{x + 110},1470 L{x + 220},1600Z" fill="{c}" stroke="{OL}" stroke-width="7"/><path d="M{x + 80},1600 L{x + 110},1520 L{x + 140},1600Z" fill="{OL}"/>'
    f += ''.join(CN.pessoa(x, y, 46, rng, c, bracos=False) for x, y, c in ((90, 1720, '#ffd23f'), (320, 1760, '#2fbf71'), (760, 1750, '#4a9be8'), (990, 1710, '#ffd23f')))
    f += ''.join(f'<ellipse cx="{x}" cy="1860" rx="190" ry="60" fill="{c}" stroke="{OL}" stroke-width="7"/><circle cx="{x - 110}" cy="1840" r="44" fill="#c98a5e" stroke="{OL}" stroke-width="6"/><path d="M{x - 130},1840 q10,8 20,0 M{x - 100},1840 q10,8 20,0" stroke="{OL}" stroke-width="5" fill="none"/>' for x, c in ((270, '#4a9be8'), (780, '#e8483a')))
    return b + F.svg(f)

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#2fbf71'), [confete(p + 'cf', t0, t1, 22, TRIO)] + trio(p, 1890, 0.96, ('wave', 'up', 'wave'), ('laugh', 'laugh', 'happy')), cam='push', amount=0.07, whoosh=not first, amb='stadium')
    vidas(p, t0, t1)
    C.add(ball(150), t0, t1, x=465, y=170, rot=-10, anim='none' if first else 'pop', sound=None)
    cen(tilt('E SE OS 3', 110, '#fff'), t0 if first else t0 + 0.05, t1, 370, rot=-4, sound='pop' if first else None)
    cen(tilt('NO AUGE, JUNTOS?', 100), at('tivessem jogado') if first else t0 + 0.1, t1, 530, rot=4, sound='sparkle' if first else None)

# 1 GANCHO
t1 = at('o primeiro treino')
gancho(0, t1)
C.sfx(0.0, 'riser', 0.5); C.flash(at('no auge')); C.sfx(at('no auge') + 0.1, 'cheer', 0.6)

# 2 — primeiro treino: o goleiro leva onze antes do almoço
t0, t1 = t1, at('na estreia')
C.scene(t0, t1, bg_ct(), [pos(golsvg(1.15), 126, 1180), char('b1', 'juca', 700, 1760, 0.78, 'shrug', 'surprise'), jg('b1d', 'dinho', 220, 1940, 0.82, 'point', 'laugh', 10), pos(ball(110), 420, 1760, 'b1b')], cam='push', amount=0.08, amb='stadium', dust=6, shake=(at('onze') + 0.3,))
C.life('b1', t0, t1); C.life('b1d', t0, t1)
C.tween('#b1b', {'x': 0, 'y': 0, 'rotation': 0}, {'x': 430, 'y': -460, 'rotation': 720, 'duration': 0.5, 'ease': 'power2.out'}, at('leva') - 0.05)
cen(tilt('BELO HORIZONTE', 90, '#fff'), at('belo'), at('leva'), 230, rot=-4, sound='pop')
cen(pillv('GOLEIRO', 'JUCA', 110), at('juca'), at('leva'), 420, sound='ting')
contador(['1', '3', '5', '7', '9', '11'], at('leva'), t1, at('onze') + 0.25, 'GOLS SOFRIDOS', 250, 140)
cen(tilt('ANTES DO ALMOÇO', 84), at('antes do almoço'), t1, 530, rot=-4, sound='boing')

# estreia: arrancada de Kaká
t0, t1 = t1, at('ronaldinho recebe')
C.scene(t0, t1, bg_estadio('night', TRIO), [char('c0', 'zg0', 250, 1600, 0.5, 'shrug', 'surprise'), char('c1', 'zg1', 850, 1640, 0.55, 'temple', 'surprise'),
        jg('c2', 'kaka', 300, 1900, 1.05, 'run', 'happy', 8), pos(ball(120), 480, 1760, 'c2b')], cam='panL', amb='stadium', beams=fachos(), dust=8)
C.life('c2', t0, t1, bob=18)
for i in ('#c2', '#c2b'): C.tween(i, {'x': -250}, {'x': 420, 'duration': round(t1 - t0, 3), 'ease': 'power1.in'}, t0)
quica('c2b', t0, t1, 90, 0.24)
cen(tilt('A ESTREIA!', 110, '#fff'), t0 + 0.05, at('kaká arranca'), 260, rot=-5, sound='pop')
cen(pillv('CAMISA 8', 'KAKÁ', 130), at('kaká arranca'), t1, 240, sound='ting')
cen(tilt('DA PRÓPRIA ÁREA', 84), at('da própria'), t1, 500, rot=4, sound='swish')

# Ronaldinho recebe olhando pro outro lado
t0, t1 = t1, at('e o fenômeno')
C.scene(t0, t1, bg_estadio('night', TRIO), [jg('d1', 'dinho', 540, 1930, 1.18, 'point', 'laugh', 10), pos(ball(140), 250, 1750, 'd1b')], cam='push', amount=0.12, origin='50% 60%', amb='stadium', beams=fachos(), dust=8)
C.life('d1', t0, t1, bob=12)
C.tween('#d1b', {'x': -380, 'rotation': 0}, {'x': 0, 'rotation': 540, 'duration': 0.45, 'ease': 'power2.out'}, t0); quica('d1b', t0 + 0.45, t1, 70, 0.3)
cen(pillv('CAMISA 10', 'RONALDINHO', 96), t0 + 0.1, t1, 230, sound='pop')
cen(tilt('SEM NEM OLHAR!', 90), at('olhando'), t1, 500, rot=-6, sound='sparkle')

# Fenômeno: 3 gols em 9 minutos
t0, t1 = t1, at('a torcida')
g1 = at('marca três'); gs = [g1, g1 + 0.5, g1 + 1.0]
C.scene(t0, t1, bg_estadio('night', TRIO), [pos(golsvg(1.05), 160, 1130), jg('e1', 'fenomeno', 360, 1900, 1.0, 'up', 'laugh', 9), pos(ball(120), 620, 1750, 'e1b')], cam='push', amount=0.08, amb='stadium', beams=fachos(), shake=gs[-1:], dust=8)
C.life('e1', t0, t1, bob=16)
for a in gs:
    C.tween('#e1b', {'x': 0, 'y': 0, 'scale': 1}, {'x': 100, 'y': -470, 'scale': 0.65, 'duration': 0.32, 'ease': 'power2.out'}, a); C.sfx(a, 'kick', 0.9); C.sfx(a + 0.3, 'cheer', 0.5)
for k, a in enumerate(gs): C.add(f'<div class="stamp" style="font-size:72px;color:#2fa86a;border-color:#2fa86a">GOL {k + 1}</div>', a, t1, x=60 + 325 * k, y=280, anim='stamp', rot=(-6, 4, -4)[k], sound='stamp', vol=0.6)
cen(pillv('EM APENAS', '9 MINUTOS', 100), at('em nove'), t1, 520, sound='tick')

# 70 mil dormem na porta
t0, t1 = t1, at('e a padaria')
C.scene(t0, t1, porta(), [CN.figurantes('f1', 1420, 10, 36, 4, list(TRIO), x0=-30, x1=1110)], cam='panR', amb='street', dust=8)
C.tween('#f1', {'y': 0}, {'y': -16, 'duration': 0.35, 'repeat': max(1, int((t1 - t0) / 0.35)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
contador(['10 MIL', '25 MIL', '40 MIL', '55 MIL', '70 MIL'], t0 + 0.1, t1, at('dormem'), 'NA PORTA DO ESTÁDIO', 240, 130, 'tick')
cen(tilt('ACAMPADOS!', 100), at('dormem') + 0.1, t1, 520, rot=-5, sound='boing')
for k, (x, y) in enumerate(((250, 680), (720, 620), (820, 760))):
    C.add('<div class="money" style="color:#fff">Zzz</div>', at('dormem') + 0.25 * k, t1, x=x, y=y, anim='float', sound='pop', vol=0.35)

# padaria de madrugada
PAO = f'<svg viewBox="0 0 120 80" width="150" height="100"><path d="M8,60 Q8,12 60,12 Q112,12 112,60 Q112,72 96,72 H24 Q8,72 8,60Z" fill="#e8a848" stroke="{OL}" stroke-width="7"/><path d="M34,28 l12,20 M58,24 l12,22 M84,30 l8,16" stroke="#fff0c0" stroke-width="8" stroke-linecap="round"/></svg>'
def bg_padaria():
    b = (f'<rect width="{W}" height="{H}" fill="#23204a"/><circle cx="900" cy="230" r="70" fill="#fff3c4"/>' + ''.join(f'<circle cx="{(k * 131) % 1060}" cy="{60 + (k * 89) % 500}" r="4" fill="#fff"/>' for k in range(30))
         + f'<rect x="40" y="640" width="1000" height="870" fill="#ffd98a" stroke="{OL}" stroke-width="9"/><rect x="80" y="670" width="920" height="120" rx="20" fill="#e8483a" stroke="{OL}" stroke-width="8"/><text x="540" y="758" font-family="Pop" font-size="72" text-anchor="middle" fill="#fff">PADARIA 24H</text>'
         + ''.join(f'<path d="M{x},810 h116 v50 q-58,50 -116,0Z" fill="{"#e8483a" if i % 2 else "#fff6e0"}" stroke="{OL}" stroke-width="5"/>' for i, x in enumerate(range(80, 1000, 116)))
         + ''.join(f'<rect x="90" y="{y}" width="900" height="18" fill="#a26b45" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{x},{y} q0,-44 40,-44 q40,0 40,44Z" fill="#e8a848" stroke="{OL}" stroke-width="5"/>' for x in range(110, 960, 104)) for y in (1000, 1110))
         + f'<rect x="0" y="1510" width="{W}" height="410" fill="#3b3a52"/>')
    return F.svg(b + CN.luminaria(20, 1250, True) + CN.luminaria(1060, 1250, True) + CN.cachorro(870, 1600, .8) + CN.tag('vapor'))
t0, t1 = t1, at('os zagueiros')
rng = F.np.random.default_rng(3)
C.scene(t0, t1, bg_padaria(), [char('h1', 'padeira', 330, 1900, 1.0, 'wave', 'laugh'), pos(PAO, 420, 1420, 'h1p'),
        F.svg(''.join(CN.pessoa(x, 1560, 58, rng, c, bracos=False, costas=True) for x, c in ((690, '#ffd23f'), (850, '#2fbf71'), (1010, '#4a9be8'))))], cam='push', amount=0.09, amb='street', dust=8)
C.life('h1', t0, t1); quica('h1p', t0, t1, 40, 0.4)
cen(pillv('A PADARIA DA ESQUINA', 'ABRE 3 DA MANHÃ', 76), at('abrir'), t1, 250, sound='ting')
cen(tilt('FILA DO PÃO!', 90, '#fff'), at('de madrugada'), t1, 500, rot=-4, sound='pop')

# plano secreto dos zagueiros
def quadro():
    xs = ''.join(f'<path d="M{x},{y} l50,50 M{x + 50},{y} l-50,50" stroke="#ff6a5a" stroke-width="13" stroke-linecap="round"/>' for cx in (170, 390, 610) for x, y in ((cx - 25, 290), (cx - 90, 340), (cx + 40, 340), (cx - 70, 440), (cx + 20, 440)))
    os_ = ''.join(f'<circle cx="{cx}" cy="385" r="34" fill="none" stroke="#ffd23f" stroke-width="12"/>' for cx in (170, 390, 610))
    return F.bg_room('classroom') if False else F.svg(f'<rect width="{W}" height="{H}" fill="#6a5a7a"/>' + ''.join(f'<rect x="{x}" y="1000" width="130" height="330" rx="10" fill="#9aa3b8" stroke="{OL}" stroke-width="7"/><path d="M{x + 30},1050 h70 M{x + 30},1080 h70" stroke="{OL}" stroke-width="7"/>' for x in range(20, 1060, 150))
        + f'<rect x="0" y="1340" width="{W}" height="580" fill="#a26b45"/><rect x="60" y="1280" width="960" height="34" rx="10" fill="#8a5a3c" stroke="{OL}" stroke-width="6"/>'
        + f'<g transform="translate(150,150)"><rect x="0" y="130" width="780" height="560" rx="22" fill="#2f6b4f" stroke="{OL}" stroke-width="14"/><text x="390" y="220" font-family="Pop" font-size="54" text-anchor="middle" fill="#fff">PLANO SECRETO</text>{os_}{xs}</g>' + CN.tag('interior'))
t0, t1 = t1, at('na grande final')
C.scene(t0, t1, quadro(), [char('i0', 'zg2', 190, 1920, 0.78, 'temple', 'worried'), char('i1', 'tecnico', 540, 1940, 0.86, 'point', 'happy'), char('i2', 'zg3', 890, 1920, 0.78, 'shrug', 'surprise')], cam='push', amount=0.07, amb='room', dust=8)
for c in ('i0', 'i1', 'i2'): C.life(c, t0, t1)
cen(pillv('EM CADA CRAQUE', '5 HOMENS', 100), at('cinco homens'), at('mas isso'), 920 - 40, sound='tick')
C.els[-1] = C.els[-1].replace('top:880px', 'top:1010px')
cen(tilt('5 + 5 + 5 = 15', 100), at('dá quinze'), t1, 1000, rot=-4, sound='wrong')
cen(tilt('O TIME TEM 11!', 92, '#ff6a5a'), at('só tem onze'), t1, 1160, rot=4, sound='buzz')

# grande final
t0, t1 = t1, at('e a rede')
C.scene(t0, t1, bg_estadio('night', TRIO), trio('j', 1880, 0.88, ('hip', 'run', 'run'), ('laugh', 'happy', 'happy')) + [pos(ball(100), 640, 1840, 'jb')], cam='push', amount=0.1, amb='stadium', beams=fachos(), dust=10)
vidas('j', t0, t1); quica('jb', t0, t1, 120, 0.26)
C.tween('#jk', {'x': -200}, {'x': 40, 'duration': round(t1 - t0, 3), 'ease': 'power2.in'}, at('kaká dispara') - 0.1)
cen(tilt('GRANDE FINAL', 110, '#fff'), t0 + 0.05, at('ronaldinho pedala'), 260, rot=-4, sound='pop')
cen(tilt('PEDALA!', 130), at('ronaldinho pedala'), at('kaká dispara'), 280, rot=-8, sound='swish')
cen(tilt('DISPARA!', 130, '#7fd6ff'), at('kaká dispara'), at('ronaldo dribla'), 280, rot=6, sound='whoosh')
cen(tilt('DRIBLOU!', 130), at('ronaldo dribla'), t1, 280, rot=-6, sound='boing')

# a rede fura — plano forte
t0, t1 = t1, at('e você')
C.silence(t0, 0.5)
C.scene(t0, t1, bg_estadio('night', TRIO), [pos(golsvg(1.4, furo=True), 36, 1000), char('k0', 'juca', 250, 1900, 0.8, 'temple', 'surprise'), jg('k1', 'fenomeno', 730, 1910, 0.98, 'up', 'laugh', 9), pos(ball(150), 700, 1130, 'kb'), confete('kcf', t0, t1, 24, TRIO)],
        cam='drama', rot=3, amount=0.07, trans='cut', amb='stadium', beams=fachos(), shake=(t0 + 0.05,))
C.life('k0', t0, t1); C.life('k1', t0, t1, bob=16)
C.tween('#kb', {'x': -300, 'y': 500, 'scale': 1.4}, {'x': 90, 'y': -40, 'scale': 0.8, 'duration': 0.3, 'ease': 'power2.out'}, t0)
C.flash(t0); C.sfx(t0, 'cheer', 0.9); C.sfx(t0 + 0.15, 'horn', 0.5)
cen(tilt('FUROU A REDE!', 104), t0 + 0.1, t1, 330, rot=-5, sound='stamp')

# 3 PERGUNTA FINAL
t0, t1 = t1, at('mandasse') 
t2 = TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffe36a', '#4a9be8'), [char('q1', 'juca', 540, 2060, 1.45, 'point', 'worried')], cam='push', amount=0.08, amb='stadium')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('JUCA', 'Qual dos três você marcava?', '#8f6cc9', 56), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
for k, (n, x) in enumerate((('10', 110), ('9', 450), ('8', 790))):
    C.add(card(ball(110), ('RONALDINHO', 'FENÔMENO', 'KAKÁ')[k], 'CAMISA ' + n), at('qual dos três') + 0.2 * k, t2, x=x - 20, y=500, rot=(-6, 3, 7)[k], sound='pop')
gancho(t2, TOTAL, first=False)

# ---------- efeitos ligados a cada acontecimento
legenda(SUBS, KEYS)
for quando, nome, vol in (
    ('e se', 'whistle', .7), ('ronaldinho', 'ting', .5), ('fenômeno', 'ting', .5), ('kaká', 'sparkle', .5), ('jogado', 'applause', .6), ('os três', 'drumroll', .5),
    ('o primeiro treino', 'whistle', .7), ('horizonte', 'bird', .6), ('e o goleiro', 'dog', .5), ('nunca', 'swish', .5), ('um gol', 'kick', .8), ('leva', 'kick', 1.0), ('onze', 'wrong', .6), ('almoço', 'bell', .6),
    ('na estreia', 'whistle', .8), ('arranca', 'swish', .8), ('área', 'kick', .8), ('com a bola', 'crowd', .7), ('recebe', 'kick', .9), ('outro lado', 'applause', .7),
    ('e o fenômeno', 'drumroll', .6), ('gols', 'horn', .6), ('minutos', 'whistle', .5),
    ('a torcida', 'applause', .9), ('tão grande', 'crowd', .7), ('setenta', 'drumroll', .5), ('porta', 'slam', .6), ('estádio', 'cough', .5), ('e a padaria', 'bell', .8), ('esquina', 'dog', .6), ('madrugada', 'chicken', .7),
    ('os zagueiros', 'swish', .6), ('criam', 'typing', .5), ('secreto', 'glitch', .5), ('cada craque', 'click', .7), ('jogadores', 'pop', .7), ('e o time', 'cough', .5),
    ('na grande', 'whistle', .9), ('país', 'applause', .8), ('parado', 'drumroll', .7), ('pedala', 'kick', .8), ('dispara', 'horn', .5), ('dribla', 'swish', .9), ('o goleiro', 'kick', 1.0),
    ('tanta força', 'applause', 1.0), ('força', 'camera', .7),
    ('e você', 'swish', .6), ('ia querer', 'click', .6), ('o técnico', 'whistle', .5), ('escolher', 'cheer', .8)):
    try: C.sfx(max(0.0, at(quando) - 0.04), nome, vol)
    except KeyError: raise SystemExit('ancora de efeito nao achada: ' + quando)

MUSIC = [(0, at('o primeiro treino'), 'sport'), (at('o primeiro treino'), at('na grande final'), 'day'), (at('na grande final'), at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]
F.main(C, MUSIC)
