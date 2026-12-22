"""Short #114: E se Messi e CR7 fossem brasileiros? (2D flat, engine/py/flat2d.py). Caricaturas cartoon, sem escudo nem marca."""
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

SUBS = {'sete anos': '7 ANOS', 'treze': '13', 'vinte': '20', 'dois metros e meio': '2,5 METROS', 'sete a zero': '7 A 0', 'camisa dez': 'CAMISA 10'}
KEYS = ['MESSI', 'CRISTIANO', 'RONALDO', 'BRASILEIROS', 'RECIFE', '7 ANOS', 'DRIBLA', 'CABECEIA', '13', 'DIVIDIDA', 'AZUL', 'CRIS', 'VERMELHO', 'TAPIOCA', 'TAMANHO', '20', 'SELEÇÃO', '2,5 METROS', '7 A 0', 'PÊNALTI', 'JUNTOS', 'DESMAIA', 'GOL', 'CAMISA 10', 'QUEM']
CORES2 = ('#4a9be8', '#e8483a', '#ffd23f', '#ffffff')

import cenario as CN
AMAR = dict(shirt='#ffd23f', pants='#3a6fd0', trim='#1f7a45', meia='#f4f0e8')
F.CAST['leo_m'] = F.jogador('messi', 'crianca', shirt='#4a9be8', pants='#f4f0e8', descalco=True)
F.CAST['cris_m'] = F.jogador('cr7', 'crianca', shirt='#e8483a', pants='#f4f0e8', descalco=True)
F.CAST['leo_j'] = F.jogador('messi', 'jovem', shirt='#4a9be8', pants='#3c3c5a', shoe='#1d1a26')
F.CAST['cris_j'] = F.jogador('cr7', 'jovem', shirt='#e8483a', pants='#3c3c5a', shoe='#1d1a26')
F.CAST['leo_a'] = F.jogador('messi', 'adulto', **AMAR)
F.CAST['cris_a'] = F.jogador('cr7', 'adulto', **AMAR)
F.CAST['neide'] = dict(skin='c', hair='bun', hc='#1d1a26', shirt='#2fbf71', pants='#6a3a5a', shoe='#3a2a4a', roupa='vestido', estampa='flores', cilios=True, brinco='argola', avental='#fff6e0', lenco='#ffd23f')
F.CAST['tecnico'] = dict(F.CAST['chefe'], shirt='#3c3c5a', pants='#3c3c5a', gravata='#2fbf71')
F.CAST['gol'] = dict(skin='b', hair='curly', hc='#1d1a26', shirt='#2fbf71', pants='#2a2a3a', shoe='#1d1a26', roupa='uni', bigode=True, sobr='grossa')

def dez(cid, who, x, y, s, pose, face, n, **k): return num(char(cid, who, x, y, s, pose, face, **k), cid, n, size=84)

def bg_recife(mode='day', divide=False):
    """rua do Recife: sobrados coloridos, ponte sobre o rio, coqueiros, fios e bandeirinhas. divide: metade azul, metade vermelha"""
    g = F.gid('rc'); s1, s2 = {'day': ('#6ccbf5', '#dff5fc'), 'sunset': ('#f58a6a', '#ffd79a')}[mode]
    b = (f'<defs>{F.grad(g, s1, s2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="870" cy="300" r="90" fill="#fff0b0"/>'
         + ''.join(f'<g transform="translate({x},{y})"><ellipse rx="90" ry="40" fill="#fff"/><ellipse cx="62" cy="-20" rx="62" ry="44" fill="#fff"/></g>' for x, y in ((220, 420), (640, 620)))
         + f'<rect x="0" y="960" width="{W}" height="120" fill="#4a9be8" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{x},{1000 + (x % 3) * 18} q24,-12 48,0" fill="none" stroke="#fff" stroke-width="5"/>' for x in range(30, W, 90))
         + f'<path d="M0,960 H{W}" stroke="#c9a877" stroke-width="30"/>' + ''.join(f'<path d="M{x},1060 q90,-110 180,0" fill="none" stroke="#c9a877" stroke-width="22"/>' for x in range(0, W, 180)))
    cores = ['#ffd36a', '#8fd0c0', '#f2a6c4', '#9db8ff', '#ff9a86', '#c6e08a']
    for k, x in enumerate(range(-20, W, 186)):
        c = cores[k]
        if divide: c = '#4a7fe0' if x + 90 < 540 else '#e8483a'
        top = 1070 + (k % 3) * 34
        b += (f'<rect x="{x}" y="{top}" width="180" height="{1500 - top}" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x},{top} q45,-58 90,-22 q45,-36 90,22Z" fill="#fff6e0" stroke="{OL}" stroke-width="6"/>'
              + ''.join(f'<path d="M{x + 22 + j * 80},{top + 130} v-52 q28,-34 56,0 v52Z" fill="#c6eefc" stroke="{OL}" stroke-width="5"/>' for j in range(2))
              + f'<rect x="{x + 58}" y="{top + 190}" width="66" height="{1500 - top - 190}" rx="30" fill="#7a5138" stroke="{OL}" stroke-width="5"/>')
    def coco(x, s):
        return (f'<path d="M{x},1500 q{-24 * s},-260 {10 * s},-520" fill="none" stroke="{OL}" stroke-width="{34 * s}"/><path d="M{x},1500 q{-24 * s},-260 {10 * s},-520" fill="none" stroke="#a26b45" stroke-width="{20 * s}"/>'
                + ''.join(f'<path d="M{x + 10 * s},{980 + 520 * (1 - s) * 0} q{dx * .6},{dy - 60} {dx},{dy}" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round"/><path d="M{x + 10 * s},980 q{dx * .6},{dy - 60} {dx},{dy}" fill="none" stroke="#2f9e56" stroke-width="18" stroke-linecap="round"/>' for dx, dy in ((-130, 40), (-90, -40), (10, -80), (100, -36), (140, 46)))
                + f'<circle cx="{x + 2}" cy="1000" r="18" fill="#8a5a3c" stroke="{OL}" stroke-width="4"/>')
    b += coco(24, 1) + coco(1052, 1)
    b += f'<rect x="0" y="1500" width="{W}" height="420" fill="#cfa97c" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{(r % 2) * 60 + k * 120 - 30},{1530 + r * 66} q45,-18 90,0" fill="none" stroke="{OL}" stroke-width="4" opacity=".22"/>' for r in range(6) for k in range(10))
    cb = ('#4a9be8',) if divide else ('#ffd23f', '#2fbf71', '#4a9be8', '#e8483a')
    b += CN.bandeirinhas(870, cores=cb if not divide else ('#4a9be8', '#e8483a'), sag=30, n=18)
    b += CN.cachorro(930, 1600, .8) + CN.galinha(110, 1640, .8) + CN.vaso(250, 1505, 1.0) + CN.vaso(800, 1505, 1.0, '#ffd23f')
    return F.svg(b + CN.tag('rua'))
def barraca():
    return (f'<svg viewBox="0 0 460 460" width="470" height="470" style="display:block;overflow:visible"><path d="M30,130 V300 M430,130 V300" stroke="{OL}" stroke-width="18"/>'
            f'<path d="M0,130 L40,20 H420 L460,130Z" fill="#e8483a" stroke="{OL}" stroke-width="9"/>' + ''.join(f'<path d="M{x},22 h60 l{(x - 180) * .16:.0f},106 h-70Z" fill="#fff6e0"/>' for x in (90, 210, 330))
            + f'<rect x="0" y="280" width="460" height="170" rx="14" fill="#ffd23f" stroke="{OL}" stroke-width="9"/><text x="230" y="390" font-family="Pop" font-size="72" text-anchor="middle" fill="{OL}">TAPIOCA</text></svg>')
def tapioca(cor):
    return f'<svg viewBox="0 0 160 110" width="220" height="152"><path d="M12,82 Q14,14 80,14 Q146,14 148,82Z" fill="#fff6e0" stroke="{OL}" stroke-width="7"/><path d="M26,76 q22,-18 54,-4 q30,14 54,-4" fill="none" stroke="{cor}" stroke-width="13" stroke-linecap="round"/><path d="M8,86 H152 L140,102 H20Z" fill="#9db8ff" stroke="{OL}" stroke-width="6"/></svg>'
def golsvg(s=1.0):
    net = ''.join(f'<line x1="{x}" y1="20" x2="{x}" y2="330" stroke="#fff" stroke-width="4" opacity=".75"/>' for x in range(50, 690, 40)) + ''.join(f'<line x1="20" y1="{y}" x2="700" y2="{y}" stroke="#fff" stroke-width="4" opacity=".75"/>' for y in range(50, 330, 40))
    return (f'<svg viewBox="0 0 720 340" width="{720 * s:.0f}" height="{340 * s:.0f}" style="overflow:visible;display:block">{net}'
            f'<path d="M20,336 V20 H700 V336" fill="none" stroke="{OL}" stroke-width="30"/><path d="M20,336 V20 H700 V336" fill="none" stroke="#fff" stroke-width="17"/></svg>')
def nome(label, value, x, y, t0, t1, col):
    C.add(f'<div class="stamp" style="font-size:62px;color:{col};border-color:{col}">{esc(value)}</div>', t0, t1, x=x, y=y, anim='pop', rot=-5 if x < 500 else 5, sound='pop')

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#2fbf71'), [confete(p + 'cf', t0, t1, 22, CORES2), dez(p + 'l', 'leo_a', 280, 1930, 1.04, 'hip', 'laugh', 10), dez(p + 'c', 'cris_a', 800, 1930, 1.04, 'up', 'laugh', 7),
                                                         pos(ball(150), 465, 1700, p + 'b')], cam='push', amount=0.07, whoosh=not first, amb='stadium')
    C.life(p + 'l', t0, t1); C.life(p + 'c', t0, t1); quica(p + 'b', t0, t1, 110, 0.36)
    cen(tilt('E SE FOSSEM', 104, '#fff'), t0 if first else t0 + 0.05, t1, 290, rot=-4, sound='pop' if first else None)
    cen(tilt('BRASILEIROS?', 118), at('fossem') if first else t0 + 0.1, t1, 460, rot=4, sound='sparkle' if first else None)

# 1 GANCHO
t1 = at('em recife')
gancho(0, t1)
C.sfx(0.0, 'riser', 0.5); C.flash(at('brasileiros')); C.sfx(at('brasileiros') + 0.1, 'cheer', 0.6)

# 2 — 7 anos em Recife
t0, t1 = t1, at('então o baixinho')
C.scene(t0, t1, bg_recife(), [char('b1', 'leo_m', 300, 1850, 0.9, 'hang', 'happy'), char('b2', 'cris_m', 790, 1850, 0.96, 'hip', 'happy'), pos(ball(120), 480, 1700, 'b1b')], cam='panR', amb='street', dust=8)
C.life('b1', t0, t1); C.life('b2', t0, t1); quica('b1b', t0, t1, 120, 0.4)
cen(tilt('RECIFE · PE', 104, '#fff'), at('recife'), t1, 220, rot=-4, sound='pop')
cen(pillv('OS DOIS', '7 ANOS', 120), at('sete anos'), t1, 430, sound='ting')
cen(tilt('1 BOLA DE MEIA', 80), at('uma bola'), t1, 700 - 60, rot=4, sound='boing')

# dribla e cabeceia
t0, t1 = t1, at('e ninguém')
C.scene(t0, t1, bg_recife(), [char('c1', 'leo_m', 280, 1880, 1.0, 'run', 'laugh'), char('c2', 'cris_m', 800, 1880, 1.04, 'up', 'laugh'), pos(ball(120), 420, 1760, 'c1b')], cam='push', amount=0.08, amb='street', dust=8)
C.life('c1', t0, t1, bob=18); C.life('c2', t0, t1)
C.tween('#c1', {'x': -90}, {'x': 90, 'duration': round(t1 - t0, 3), 'ease': 'sine.inOut'}, t0)
C.tween('#c1b', {'x': 0, 'y': 0, 'rotation': 0}, {'x': 310, 'y': -840, 'rotation': 700, 'duration': 0.6, 'ease': 'power2.out'}, at('o grandão'))
C.tween('#c2', {'y': 0}, {'y': -170, 'duration': 0.28, 'yoyo': True, 'repeat': 1, 'ease': 'power2.out'}, at('cabeceia') - 0.1)
cen(tilt('DRIBLA!', 130), at('dribla'), at('o grandão'), 330, rot=-7, sound='swish')
cen(tilt('CABECEIA!', 130, '#7fd6ff'), at('o grandão'), t1, 330, rot=6, sound='pop')

# ninguém quer jantar
t0, t1 = t1, at('aos treze')
C.scene(t0, t1, bg_recife('sunset'), [char('j0', 'mae', 850, 1800, 0.86, 'wave', 'angry'), char('j1', 'leo_m', 230, 1890, 0.82, 'shrug', 'happy'), char('j2', 'cris_m', 480, 1900, 0.86, 'shrug', 'happy')], cam='push', amount=0.1, amb='street', dust=8, dust_col='#ffd9a0')
for c in ('j0', 'j1', 'j2'): C.life(c, t0, t1)
C.add(bubble('MÃE', 'JÁ PRA DENTRO!', '#8f6cc9', 62, 660), t0 + 0.1, t1, x=360, y=330, anim='up', sound='notif')
cen(tilt('NEM PENSAR!', 96), at('quer entrar'), t1, 620, rot=-5, sound='wrong')

# rua dividida
t0, t1 = t1, at('dona neide')
C.scene(t0, t1, bg_recife(divide=True), [char('d1', 'leo_j', 270, 1900, 0.94, 'point', 'happy'), char('d2', 'cris_j', 810, 1900, 0.94, 'hip', 'happy'),
        CN.figurantes('d3', 1660, 3, 40, 5, ['#4a9be8'], x0=-20, x1=300), CN.figurantes('d4', 1660, 3, 40, 8, ['#e8483a'], x0=780, x1=1100)], cam='pull', amount=0.1, amb='street', dust=8)
C.life('d1', t0, t1); C.life('d2', t0, t1)
for i in ('#d3', '#d4'): C.tween(i, {'y': 0}, {'y': -16, 'duration': 0.3, 'repeat': max(1, int((t1 - t0) / 0.3)), 'yoyo': True}, t0)
cen(pillv('IDADE', '13 ANOS', 110), t0 + 0.1, at('com metade'), 260, sound='pop')
cen(tilt('RUA RACHADA!', 100, '#fff'), at('dividida'), at('com metade'), 520, rot=-5, sound='glitch')
nome('LADO', 'TIME MESSI', 60, 330, at('azul'), t1, '#2f6fd0')
nome('LADO', 'TIME CRIS', 640, 330, at('vermelha'), t1, '#c8303a')

# tapioca da Dona Neide
t0, t1 = t1, at('e precisa')
C.scene(t0, t1, bg_recife(), [char('n1', 'neide', 330, 1780, 0.96, 'wave', 'laugh'), pos(barraca(), 90, 1450), pos(tapioca('#4a9be8'), 610, 1450, 'n2'), pos(tapioca('#e8483a'), 840, 1450, 'n3')], cam='push', amount=0.08, amb='street', dust=8)
C.life('n1', t0, t1)
for i, a in (('#n2', at('um sabor')), ('#n3', at('pra cada'))):
    C.tween(i, {'scale': 0, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': 0.3, 'ease': 'back.out(2)'}, a); C.sfx(a, 'pop', 0.7)
cen(pillv('TAPIOCA DA ESQUINA', 'DONA NEIDE', 100), t0 + 0.2, t1, 250, sound='bell')
cen(tilt('UM PRA CADA!', 90), at('um sabor'), t1, 530, rot=-4, sound='sparkle')

# do mesmo tamanho
t0, t1 = t1, at('aos vinte')
C.scene(t0, t1, bg_recife(), [char('m1', 'neide', 540, 1800, 0.9, 'temple', 'worried'), pos(tapioca('#4a9be8'), 130, 1580, 'm2'), pos(tapioca('#e8483a'), 730, 1580, 'm3'),
        CN.figurantes('m4', 1790, 7, 56, 12, list(CORES2), x0=-20, x1=1100)], cam='push', amount=0.12, origin='50% 75%', amb='street', dust=8)
C.life('m1', t0, t1)
C.tween('#m4', {'y': 30}, {'y': 0, 'duration': 0.2, 'repeat': max(1, int((t1 - t0) / 0.2)), 'yoyo': True}, t0)
cen(tilt('MESMO TAMANHO!', 92, '#fff'), at('do mesmo'), t1, 250, rot=-4, sound='click')
cen(pillv('DIFERENÇA', '0 CM', 130), at('tamanho'), t1, 440, sound='tick')
cen(tilt('SENÃO DÁ BRIGA', 84), at('senão'), t1, 690 - 60, rot=4, sound='horn')

# Seleção: passe e pulo de 2,5 m, 7 a 0
t0, t1 = t1, at('e o brasil')
C.scene(t0, t1, bg_estadio('night', CORES2), [dez('s1', 'leo_a', 270, 1900, 1.0, 'run', 'happy', 10), dez('s2', 'cris_a', 800, 1900, 1.0, 'up', 'laugh', 7), pos(ball(120), 400, 1750, 'sb')], cam='push', amount=0.06, amb='stadium', beams=fachos(), dust=8)
C.life('s1', t0, t1); C.life('s2', t0, t1)
pl = at('o outro pula')
C.tween('#sb', {'x': 0, 'y': 0, 'rotation': 0}, {'x': 340, 'y': -860, 'rotation': 800, 'duration': 0.65, 'ease': 'power2.out'}, at('passe') - 0.1)
C.tween('#s2', {'y': 0}, {'y': -330, 'duration': 0.45, 'yoyo': True, 'repeat': 1, 'repeatDelay': 0.3, 'ease': 'power2.out'}, pl); C.sfx(pl, 'swish', 0.9)
cen(pillv('AOS 20 ANOS', 'SELEÇÃO', 110), t0 + 0.1, at('um dá'), 240, sound='applause')
cen(tilt('PASSE!', 120), at('passe'), pl, 260, rot=-6, sound='kick')
cen(pillv('ALTURA DO PULO', '2,5 METROS', 100), at('dois metros'), t1, 220, sound='ting')

t0, t1 = t1, at('na grande final')
C.scene(t0, t1, bg_estadio('night', CORES2), [dez('v1', 'leo_a', 300, 1920, 1.06, 'up', 'laugh', 10), dez('v2', 'cris_a', 780, 1920, 1.06, 'cheer', 'laugh', 7), confete('vcf', t0, t1, 24, CORES2)], cam='push', amount=0.08, amb='stadium', beams=fachos())
C.life('v1', t0, t1, bob=18); C.life('v2', t0, t1, bob=14)
contador(['1 A 0', '3 A 0', '5 A 0', '7 A 0'], t0 + 0.1, t1, at('sete a zero'), 'BRASIL', 250, 160)

# pênalti
t0, t1 = t1, at('chutam')
C.scene(t0, t1, bg_estadio('night', CORES2), [pos(golsvg(1.2), 108, 1060), char('p0', 'gol', 540, 1600, 0.62, 'shrug', 'worried'), dez('p1', 'leo_a', 200, 1930, 0.9, 'run', 'worried', 10), dez('p2', 'cris_a', 880, 1930, 0.9, 'run', 'angry', 7), pos(ball(110), 485, 1780)],
        cam='push', amount=0.14, origin='50% 80%', amb='stadium', beams=fachos(), dust=10)
C.life('p0', t0, t1); C.life('p1', t0, t1, bob=16); C.life('p2', t0, t1, bob=16)
for i, a, x in (('#p1', at('os dois correm'), 140), ('#p2', at('os dois correm'), -140)):
    C.tween(i, {'x': 0}, {'x': x, 'duration': round(t1 - a, 3), 'ease': 'power1.in'}, a)
cen(tilt('PÊNALTI!', 130, '#ff6a5a'), at('pênalti'), at('os dois correm'), 280, rot=-5, sound='whistle')
cen(pillv('RELÓGIO', '90:00', 130), at('último minuto'), t1, 470, sound='tick')
cen(tilt('OS DOIS?!', 120), at('os dois correm'), t1, 270, rot=5, sound='boing')

# chute duplo — corte seco
t0, t1 = t1, at('e você')
C.silence(t0, 0.5)
C.scene(t0, t1, bg_estadio('night', CORES2), [pos(golsvg(1.3), 72, 980), char('g0', 'gol', 540, 1640, 0.8, 'up', 'sleepy'), dez('g1', 'leo_a', 180, 1940, 0.82, 'cheer', 'laugh', 10), dez('g2', 'cris_a', 900, 1940, 0.82, 'up', 'laugh', 7), pos(ball(150), 465, 1500, 'gb')],
        cam='drama', rot=-3, amount=0.07, trans='cut', amb='stadium', beams=fachos(), shake=(t0 + 0.05,))
C.life('g1', t0, t1); C.life('g2', t0, t1)
C.tween('#gb', {'x': 0, 'y': 260, 'scale': 1.4}, {'x': 190, 'y': -380, 'scale': 0.75, 'duration': 0.35, 'ease': 'power2.out'}, t0)
C.tween('#g0', {'rotation': 0, 'y': 0}, {'rotation': 82, 'y': 120, 'transformOrigin': '50% 90%', 'duration': 0.45, 'ease': 'bounce.out'}, at('o goleiro'))
C.flash(t0); C.sfx(t0, 'kick', 1.0); C.sfx(at('o goleiro') + 0.3, 'thud', 0.8)
cen(tilt('CHUTE DUPLO!', 110), t0 + 0.05, at('o goleiro'), 320, rot=-5, sound='stamp')
cen(tilt('DESMAIOU!', 130, '#fff'), at('desmaia'), t1, 320, rot=5, sound='glitch')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffe36a', '#4a9be8'), [char('q1', 'tecnico', 540, 2040, 1.4, 'point', 'happy')], cam='push', amount=0.08, amb='stadium')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('TÉCNICO', 'A camisa 10 é de quem?', '#2fa86a', 60), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
C.add(card(ball(110), 'MESSI', 'LADO AZUL'), at('daria'), t2, x=80, y=520, rot=-7, sound='pop')
C.add(card(trophy(100), 'CRIS', 'LADO VERMELHO'), at('pra quem'), t2, x=720, y=520, rot=7, sound='ting')
gancho(t2, TOTAL, first=False)

# ---------- efeitos ligados a cada acontecimento
legenda(SUBS, KEYS)
for quando, nome_, vol in (
    ('e se', 'whistle', .7), ('messi', 'applause', .5), ('cristiano', 'ting', .5), ('morassem', 'bell', .5), ('mesma rua', 'dog', .6),
    ('em recife', 'bird', .7), ('os meninos', 'swish', .5), ('bola de meia', 'kick', .8), ('o baixinho', 'kick', .7), ('o grandão', 'kick', .9), ('cabeceia', 'cheer', .5), ('e ninguém', 'bell', .5), ('jantar', 'chicken', .6),
    ('a rua', 'swish', .6), ('dividida', 'drumroll', .5), ('metade das', 'stamp', .7), ('azul', 'crowd', .6), ('outra metade', 'stamp', .7), ('vermelha', 'crowd', .6),
    ('que vende', 'cash', .6), ('tapioca', 'coin', .7), ('cria', 'typing', .5), ('precisa', 'click', .7), ('o bairro', 'crowd', .7), ('reclama', 'wrong', .5),
    ('aos vinte', 'whistle', .7), ('chegam', 'applause', .7), ('à seleção', 'drumroll', .4), ('o outro', 'riser', .4), ('metro', 'camera', .7), ('e o brasil', 'horn', .5), ('ganha', 'applause', .9), ('zero', 'cheer', .7),
    ('na grande', 'whistle', .9), ('sai um', 'drumroll', .7), ('minuto', 'cough', .4), ('correm', 'swish', .8), ('mesmo tempo', 'drumroll', .6), ('juntos', 'applause', 1.0), ('o goleiro', 'swish', .5), ('antes do gol', 'cheer', 1.0),
    ('e você', 'swish', .6), ('técnico', 'whistle', .6), ('daria', 'click', .6), ('quem', 'cheer', .8)):
    C.sfx(max(0.0, at('dois metros' if quando == 'metro' else quando) - 0.04), nome_, vol)

MUSIC = [(0, at('em recife'), 'sport'), (at('em recife'), at('aos vinte'), 'day'), (at('aos vinte'), at('na grande final'), 'sport'), (at('na grande final'), at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]
F.main(C, MUSIC)
