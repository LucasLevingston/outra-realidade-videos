"""Short #116: E se Mbappé tivesse escolhido o Barcelona? (2D flat, engine/py/flat2d.py). Caricaturas cartoon, sem escudo nem marca."""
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

SUBS = {'dois mil e dezessete': '2017', 'dezoito': '18', 'trinta mil': '30 MIL', 'dois mil euros': '2.000 EUROS', 'trinta e oito': '38', 'quatro champions': '4 CHAMPIONS', 'cinco': '5'}
KEYS = ['MBAPPÉ', 'BARCELONA', '2017', '18', '30 MIL', 'TARTARUGA', '2.000', '38', '4', 'CHAMPIONS', 'BRAÇOS', 'JUIZ', 'MADRID', '5', 'SEGUNDO', 'MUSEU', 'BARÇA', 'MELHOR', 'MUNDO']
BARCA = ('#a5123f', '#1f4fa0', '#ffd23f', '#ffffff')
CAMISA = dict(shirt='#1f4fa0', cor2='#a5123f', estampa='listras', pants='#22306a', trim='#ffd23f', meia='#1f4fa0')
F.CAST['mb'] = F.jogador('mbappe', 'jovem', **CAMISA)
F.CAST['mb27'] = F.jogador('mbappe', 'adulto', **CAMISA)
F.CAST['montse'] = dict(skin='b', hair='bun', hc='#8a3a2e', shirt='#2fbf71', pants='#4a6a5a', shoe='#3a2a4a', roupa='vestido', estampa='flores', avental='#f4ead6', brinco='argola', cilios=True, rugas=True)
F.CAST['motorista'] = dict(skin='c', hair='short', hc='#1d1a26', shirt='#4a9be8', pants='#2f3a66', shoe='#1d1a26', bone='#22306a', bigode=True, roupa='polo', larg=1.1)
F.CAST['juiz'] = dict(skin='d', hair='bigcurly', hc='#eceaf2', shirt='#1d1a26', pants='#1d1a26', shoe='#1d1a26', glasses=True, roupa='terno', gravata='#f4f0e8', rugas=True, sobr='grossa')
F.CAST['zag'] = dict(skin='d', hair='short', hc='#e0b040', shirt='#f4f0e8', pants='#f4f0e8', shoe='#1d1a26', roupa='uni', barba='rala', larg=1.12)
F.CAST['zag2'] = dict(F.CAST['zag'], skin='b', hc='#1d1a26', barba='cheia')

def craque(cid, x, y, s, pose, face, who='mb', n=10, **k): return num(char(cid, who, x, y, s, pose, face, **k), cid, n, col='#ffd23f', size=88)

def bg_aeroporto():
    g = F.gid('ae')
    b = f'<defs>{F.grad(g, "#6ccbf5", "#dff4ff")}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
    b += f'<path d="M120,520 l300,-40 90,-130 56,0 -36,122 170,-22 46,-60 36,0 -20,74 30,30 -20,14 -190,26 -120,140 -52,4 56,-132 -150,22 -60,56 -30,0 20,-70Z" fill="#f4f0e8" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    b += rect(-10, 800, 1100, 720, '#c9c4d8', 0, 8)
    for x in range(0, W, 180): b += rect(x + 10, 830, 160, 460, '#9fd8f0', 8) + f'<path d="M{x+30},1000 l90,-120 M{x+40},1120 l110,-150" stroke="#fff" stroke-width="10" opacity=".6"/>'
    b += rect(200, 720, 680, 110, '#22213a', 20, 7) + txt(540, 797, 60, 'CHEGADAS ✈', '#ffd23f')
    b += rect(-10, 1300, 1100, 220, '#8d88a8') + rect(0, 1520, W, 400, '#d8d4e4')
    b += ''.join(f'<path d="M{x},1520 L{(x-540)*1.6+540:.0f},1920" stroke="{OL}" stroke-width="3" opacity=".25"/>' for x in range(0, W + 1, 135))
    for x in (60, 1020): b += f'<path d="M{x},1560 v-200" stroke="{OL}" stroke-width="16"/>' + f'<circle cx="{x}" cy="1350" r="20" fill="#ffd23f" stroke="{OL}" stroke-width="6"/>'
    b += CN.bandeirinhas(660, cores=BARCA[:3], sag=30, n=18)
    return F.svg(b + CN.tag('cidade'))
def mala():
    return (f'<svg viewBox="0 0 160 190" width="220" height="260" style="display:block"><path d="M55,45 v-30 h50 v30" fill="none" stroke="{OL}" stroke-width="10"/>{rect(15,40,130,130,"#e8483a",18)}<path d="M50,50 v110 M110,50 v110" stroke="#fff" stroke-width="9" opacity=".7"/>'
            f'<circle cx="45" cy="178" r="11" fill="{OL}"/><circle cx="115" cy="178" r="11" fill="{OL}"/></svg>')
def tartaruga(s=1.0):
    fl = ''.join(f'<circle cx="{x}" cy="{y}" r="19" fill="{c}" stroke="{OL}" stroke-width="5"/><circle cx="{x}" cy="{y}" r="6" fill="#ffd23f"/>' for x, y, c in
                 ((70, 62, '#e8483a'), (102, 50, '#ef6fa2'), (134, 62, '#e8483a'), (60, 92, '#ef6fa2'), (96, 84, '#ffb347'), (132, 92, '#ef6fa2'), (80, 112, '#e8483a'), (118, 112, '#ffb347')))
    pes = ''.join(f'<ellipse cx="{x}" cy="132" rx="20" ry="13" fill="#3fae66" stroke="{OL}" stroke-width="5"/>' for x in (58, 138))
    return (f'<svg viewBox="0 0 220 160" width="{220*s:.0f}" height="{160*s:.0f}" style="display:block;overflow:visible">{pes}<path d="M38,120 Q38,28 100,28 Q162,28 162,120Z" fill="#2f8f52" stroke="{OL}" stroke-width="6"/>{fl}'
            f'<ellipse cx="183" cy="102" rx="30" ry="24" fill="#5fcf7a" stroke="{OL}" stroke-width="6"/><circle cx="192" cy="96" r="5" fill="{OL}"/><path d="M178,110 q14,10 28,0" fill="none" stroke="{OL}" stroke-width="4"/></svg>')
def bg_praca():
    base = bg_barna('day', loja=False)
    b = rect(90, 1330, 900, 190, '#8a5a3c', 10) + rect(60, 1100, 960, 80, '#2fbf71', 14)
    b += ''.join(f'<path d="M{x},1180 h80 v36 q-40,36 -80,0Z" fill="{"#fff6e0" if i%2 else "#2fbf71"}" stroke="{OL}" stroke-width="5"/>' for i, x in enumerate(range(60, 1000, 80)))
    b += txt(540, 1158, 54, 'FLORS MONTSE', '#fff')
    b += f'<path d="M100,1180 V1520 M980,1180 V1520" stroke="{OL}" stroke-width="16"/>'
    for x in range(140, 960, 90):
        b += rect(x, 1300, 60, 60, '#c9704a', 8, 5) + ''.join(f'<circle cx="{x+dx}" cy="{1285+dy}" r="17" fill="{c}" stroke="{OL}" stroke-width="4"/>' for dx, dy, c in ((10, 0, '#e8483a'), (32, -18, '#ffd23f'), (52, 2, '#ef6fa2')))
    return base + F.svg(b)
def radar():
    return (f'<svg viewBox="0 0 360 260" width="360" height="260" style="display:block">{rect(10,10,340,190,"#14101c",24,10)}{txt(180,55,30,"RADAR","#9a96c8")}<path d="M180,200 v55" stroke="{OL}" stroke-width="20"/></svg>')
def bg_tribunal():
    b = f'<rect width="{W}" height="{H}" fill="#8a5a3c"/>' + ''.join(f'<path d="M{x},0 V1500" stroke="{OL}" stroke-width="5" opacity=".3"/>' for x in range(0, W, 135))
    for x in (90, 990): b += rect(x - 55, 300, 110, 1220, '#e9e2d4', 8) + rect(x - 80, 270, 160, 50, '#e9e2d4', 8)
    b += f'<circle cx="540" cy="520" r="130" fill="#c9a03a" stroke="{OL}" stroke-width="9"/><path d="M540,440 v160 M470,480 h140 M470,480 l-40,70 h80Z M610,480 l-40,70 h80Z M500,600 h80" fill="none" stroke="{OL}" stroke-width="9"/>'
    b += txt(540, 730, 46, 'TRIBUNAL', '#ffd23f') + rect(0, 1520, W, 400, '#6a3a2a')
    rng_x = (150, 280, 800, 930)
    import numpy as np
    rng = np.random.default_rng(5)
    b += ''.join(CN.pessoa(x, 980 + (k % 2) * 40, 46, rng, CN.CORES[k]) for k, x in enumerate(rng_x))
    b += rect(40, 1150, 340, 60, '#a26b45', 8) + rect(700, 1150, 340, 60, '#a26b45', 8)
    return F.svg(b + CN.tag('interior'))
def mesa_juiz(): return F.svg(rect(230, 1600, 620, 340, '#a26b45', 14, 8) + rect(200, 1560, 680, 60, '#c98f5e', 14, 8) + rect(450, 1660, 180, 70, '#ffd23f', 8) + txt(540, 1712, 40, 'JUIZ'))
def bg_museu():
    b = f'<rect width="{W}" height="{H}" fill="#22306a"/>' + ''.join(f'<path d="M{x},0 V1450" stroke="#a5123f" stroke-width="56" opacity=".55"/>' for x in range(70, W, 190))
    b += rect(140, 270, 800, 110, '#ffd23f', 18, 8) + txt(540, 348, 58, 'ALA MBAPPÉ')
    for k, (x, y) in enumerate(((60, 800), (780, 800), (60, 1150), (780, 1150))):
        b += rect(x, y, 240, 280, '#bfe8ff', 12) + rect(x - 10, y + 280, 260, 40, '#c9a03a', 8) + f'<path d="M{x+30},{y+120} l80,-90" stroke="#fff" stroke-width="10" opacity=".7"/>'
    b += rect(0, 1520, W, 400, '#d8d0c0') + ''.join(f'<path d="M{x},1520 L{(x-540)*1.7+540:.0f},1920" stroke="{OL}" stroke-width="3" opacity=".3"/>' for x in range(0, W + 1, 135))
    b += f'<path d="M0,1600 Q270,1680 540,1600 T1080,1600" fill="none" stroke="#a5123f" stroke-width="22"/>' + ''.join(f'<path d="M{x},1590 v120" stroke="#c9a03a" stroke-width="18"/><circle cx="{x}" cy="1585" r="18" fill="#ffd23f" stroke="{OL}" stroke-width="5"/>' for x in (20, 540, 1060))
    return F.svg(b + CN.tag('interior'))
def chuteira(s=1.0): return (f'<svg viewBox="0 0 160 90" width="{160*s:.0f}" height="{90*s:.0f}" style="display:block"><path d="M10,20 H70 L95,42 Q150,46 150,70 H10Z" fill="#ff5fa8" stroke="{OL}" stroke-width="7"/><path d="M14,76 h132" stroke="{OL}" stroke-width="10" stroke-dasharray="14 14"/></svg>')

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffd23f', '#1f4fa0'), [confete(p + 'cf', t0, t1, 22, BARCA), craque(p + 'n', 540, 1940, 1.18, 'hug', 'laugh'), pos(ball(170), 850, 1100, p + 'b'), pos(tartaruga(1.1), 20, 1150, p + 't')], cam='push', amount=0.07, whoosh=not first, amb='stadium')
    C.life(p + 'n', t0, t1); quica(p + 'b', t0, t1, 120, 0.4); gira('#' + p + 't', t0, t1, 8, 0.35)
    cen(tilt('E SE MBAPPÉ', 118, '#fff'), t0 if first else t0 + 0.05, t1, 300, rot=-4, sound='pop' if first else None)
    cen(tilt('FOSSE DO BARÇA?', 104), at('escolhido') if first else t0 + 0.1, t1, 500, rot=4, sound='sparkle' if first else None)

# 1 GANCHO
t1 = at('em dois mil')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('barcelona'))

# aeroporto
t0, t1 = t1, at('dona montse')
C.scene(t0, t1, bg_aeroporto(), [CN.figurantes('b1', 1420, 11, 40, 3, list(BARCA)), craque('b2', 540, 1900, 1.02, 'wave', 'laugh'), pos(mala(), 130, 1630, 'bm'), CN.figurantes('b3', 1800, 4, 70, 9, list(BARCA), x0=-60, x1=330), CN.figurantes('b4', 1810, 4, 70, 13, list(BARCA), x0=760, x1=1140), confete('bcf', t0, t1, 20, BARCA)], cam='push', amount=0.09, amb='stadium', dust=8)
C.life('b2', t0, t1); bal('#b1', t0, t1, -26, 0.28); bal('#b3', t0, t1, -34, 0.33); bal('#b4', t0, t1, -30, 0.3)
mover('#bm', -420, 0, at('ele desembarca'), 0.7, 'power3.out')
cen(pillv('ANO', '2017', 140), t0 + 0.1, at('com dezoito'), 250, sound='tick')
cen(pillv('IDADE', '18 ANOS', 130), at('com dezoito'), at('e trinta mil'), 250, sound='ting')
contador(['5 MIL', '12 MIL', '21 MIL', '30 MIL'], at('e trinta mil'), t1, at('pessoas') + 0.2, 'NO AEROPORTO', 250, 140)
cen(tilt('QUE SORRISO!', 100), at('aquele sorriso') - 0.3, t1, 520, rot=-5, sound='sparkle')
for a in (at('ele desembarca') + 0.4, at('lotam'), at('lotam') + 0.3, at('sorriso')): C.flash(a); C.sfx(a, 'camera', 0.6)

# floricultura da Dona Montse
t0, t1 = t1, at('e fatura')
C.scene(t0, t1, bg_praca(), [char('c1', 'montse', 330, 1960, 1.0, 'wave', 'laugh'), pos(tartaruga(2.0), 600, 1520, 'ct'), CN.figurantes('c2', 1840, 3, 56, 17, x0=640, x1=1100, bracos=False)], cam='panR', amb='street', dust=8)
C.life('c1', t0, t1); surge('#ct', at('buquês'), 0.45); gira('#ct', at('tartaruga'), t1, 7, 0.3); bal('#c2', t0, t1, -16, 0.4)
cen(pillv('FLORISTA', 'DONA MONTSE', 100), at('dona montse') + 0.05, at('em formato'), 260, sound='bell')
cen(tilt('BUQUÊ TARTARUGA!', 86), at('em formato'), t1, 330, rot=-5, sound='boing')

# fatura
t0, t1 = t1, at('em campo')
trt = [pos(tartaruga(1.1), 30 + (k % 4) * 260, 1650 - (k // 4) * 180, f'tt{k}') for k in range(8)]
C.scene(t0, t1, bg_praca(), [char('d1', 'montse', 540, 1600, 0.86, 'cheer', 'surprise')] + trt, cam='push', amount=0.09, amb='street', dust=8)
C.life('d1', t0, t1)
for k in range(8):
    a = t0 + 0.14 * k; surge(f'#tt{k}', a, 0.25); C.sfx(a, 'pop', 0.45)
contador(['200', '700', '1.300', '2.000'], t0 + 0.1, t1, at('euros'), 'EUROS NUMA MANHÃ', 250, 160, 'coin')

# radar
t0, t1 = t1, at('e o time')
C.scene(t0, t1, bg_estadio('night', BARCA), [pos(radar(), 360, 690, 'rd'), char('e2', 'zag', 120, 1800, 0.8, 'shrug', 'surprise'), craque('e1', 540, 1940, 1.04, 'run', 'laugh'), pos(ball(110), 720, 1800, 'eb')], cam='push', amount=0.09, amb='stadium', beams=fachos(), dust=10)
C.life('e1', t0, t1, bob=18); C.life('e2', t0, t1)
mover('#e1', -700, 60, t0, 1.1, 'power2.out'); mover('#eb', -700, 120, t0, 1.2, 'power2.out')
gira('#eb', t0, t1, 40, 0.15, '50% 50%'); gira('#e2', at('tão rápido'), t1, 9, 0.2)
C.sfx(t0 + 0.1, 'swish', 0.9)
vals = ['12', '24', '31', '38']
for k, v in enumerate(vals):
    a = at('que o radar') + 0.3 * k
    cen(f'<div class="money" style="font-size:96px;color:{"#ff6a5a" if k == 3 else "#3ee08a"}">{v}</div>', a, a + 0.3 if k < 3 else t1, 770, anim='none', sound='tick', vol=0.7)
cen(pillv('VELOCIDADE', '38 KM/H', 130), at('trinta e oito'), t1, 260, sound='ting')

# quatro Champions
t0, t1 = t1, at('a cada gol')
tr = [pos(trophy(170), 80 + 245 * k, 640, f'tr{k}') for k in range(4)]
C.scene(t0, t1, bg_estadio('night', BARCA), tr + [craque('f1', 540, 1940, 1.02, 'up', 'laugh'), confete('fcf', t0, t1, 26, BARCA)], cam='pull', amount=0.09, amb='stadium', beams=fachos())
C.life('f1', t0, t1, bob=18)
for k in range(4):
    a = at('quatro') + 0.24 * k; surge(f'#tr{k}', a); C.sfx(a, 'ting', 0.6)
cen(pillv('CHAMPIONS SEGUIDAS', '4 SEGUIDAS', 100), at('quatro'), t1, 250, sound='applause')

# braços cruzados: motorista
t0, t1 = t1, at('ao juiz')
C.scene(t0, t1, bg_barna('sunset', loja=False), [char('g0', 'motorista', 200, 1900, 0.92, 'hug', 'happy'), craque('g1', 560, 1960, 1.06, 'hug', 'laugh'), char('g2', 'irmao', 910, 1900, 0.8, 'hug', 'laugh'), CN.figurantes('g3', 1850, 8, 50, 23, list(BARCA))], cam='panL', amb='street', dust=8)
for c_ in ('g0', 'g1', 'g2'): C.life(c_, t0, t1, bob=14)
bal('#g3', t0, t1, -20, 0.3)
cen(tilt('CRUZOU!', 140), at('cruza'), at('e a cidade'), 330, rot=-6, sound='stamp')
cen(tilt('A CIDADE COPIA', 96, '#fff'), at('e a cidade'), t1, 330, rot=4, sound='cheer')
cen(pillv('ATÉ O', 'MOTORISTA', 100), at('do motorista'), t1, 540, sound='horn')

# juiz no tribunal
t0, t1 = t1, at('numa final')
C.scene(t0, t1, bg_tribunal(), [char('h1', 'juiz', 540, 1900, 1.08, 'hug', 'happy'), mesa_juiz()], cam='push', amount=0.14, origin='50% 65%', trans='cut', amb='room', dust=10)
C.life('h1', t0, t1, bob=14)
cen(tilt('ATÉ O JUIZ!', 130), t0 + 0.1, t1, 330, rot=-6, sound='stamp')

# final contra o Madrid: arrancada
t0, t1 = t1, at('marca no último')
C.scene(t0, t1, bg_estadio('night', BARCA), [char('i1', 'zag', 290, 1760, 0.78, 'shrug', 'surprise'), char('i2', 'zag2', 800, 1800, 0.82, 'up', 'worried'), craque('i3', 400, 1950, 1.02, 'run', 'laugh', 'mb27'), pos(ball(110), 640, 1820, 'ib')], cam='panR', amb='stadium', beams=fachos(), dust=10)
C.life('i3', t0, t1, bob=20)
mover('#i3', -620, 160, at('ele arranca'), 1.4); mover('#ib', -620, 160, at('ele arranca'), 1.4)
gira('#ib', t0, t1, 50, 0.14, '50% 50%'); gira('#i1', at('dribla'), t1, 14, 0.22); gira('#i2', at('dribla') + 0.1, t1, 16, 0.24)
cen(pillv('FINAL CONTRA O', 'REAL MADRID', 100), t0 + 0.1, at('ele arranca'), 260, sound='whistle')
cen(tilt('ARRANCOU!', 130), at('ele arranca'), at('dribla'), 320, rot=-7, sound='swish')
for k in range(5):
    a = at('dribla') + 0.26 * k
    cen(pillv('MARCADORES', f'{k + 1}', 150), a, a + 0.26 if k < 4 else t1, 260, anim='none', sound='swish', vol=0.55)

# gol no último segundo — corte seco
t0, t1 = t1, at('e o museu')
C.silence(t0, 0.5)
C.scene(t0, t1, bg_estadio('night', BARCA), [pos(golsvg(1.35), 54, 1000), craque('j1', 560, 1930, 1.02, 'hug', 'laugh', 'mb27'), pos(ball(140), 300, 1150, 'jb'), confete('jcf', t0, t1, 30, BARCA)],
        cam='drama', rot=3, amount=0.07, trans='cut', amb='stadium', beams=fachos(), shake=(t0 + 0.05,))
C.life('j1', t0, t1, bob=16)
C.tween('#jb', {'x': 320, 'y': 600, 'scale': 1.3}, {'x': 0, 'y': 0, 'scale': 0.85, 'duration': 0.35, 'ease': 'power2.out'}, t0)
C.flash(t0); C.sfx(t0, 'kick', 1.0); C.sfx(t0 + 0.3, 'cheer', 0.9)
cen(tilt('GOOOL!', 170), t0 + 0.1, t1, 290, rot=-6, sound='stamp')
cen(pillv('RELÓGIO', '90:00', 110), at('no último'), t1, 540, sound='horn')

# museu
t0, t1 = t1, at('e você')
cam_ = [pos(trophy(110), x, y, f'mt{k}') for k, (x, y) in enumerate(((125, 890), (845, 890)))]
C.scene(t0, t1, bg_museu(), cam_ + [pos(chuteira(1.3), 75, 1270, 'ch1'), pos(ball(150), 830, 1240, 'bm2'), craque('k1', 540, 1900, 1.02, 'point', 'laugh', 'mb27'), CN.figurantes('k2', 1850, 7, 56, 41, list(BARCA))], cam='pull', amount=0.12, origin='50% 60%', amb='room', dust=12)
C.life('k1', t0, t1); bal('#k2', t0, t1, -12, 0.45)
for k, s_ in enumerate(('#mt0', '#mt1', '#ch1', '#bm2')): surge(s_, at('abre') + 0.2 * k); C.sfx(at('abre') + 0.2 * k, 'sparkle', 0.5)
cen(tilt('SÓ DELE!', 130), at('só pra ele'), t1, 520, rot=-6, sound='chime')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffd23f', '#a5123f'), [char('q1', 'montse', 500, 2040, 1.4, 'point', 'happy'), pos(tartaruga(1.3), 760, 1500, 'qt')], cam='push', amount=0.08, amb='street')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); gira('#qt', t0, t2, 8, 0.4)
C.add(bubble('DONA MONTSE', 'Ele já seria o melhor?', '#2fa86a', 58), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
C.add(card(F.ICONS['check'], 'SIM', 'O MELHOR'), at('seria'), t2, x=80, y=520, rot=-7, sound='pop')
C.add(card(F.ICONS['x'], 'NÃO', 'CALMA AÍ'), at('melhor do'), t2, x=720, y=520, rot=7, sound='click')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('em dois mil'), 'sport'), (at('em dois mil'), at('em campo'), 'day'), (at('em campo'), at('numa final'), 'sport'), (at('numa final'), at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('e se', 'whistle', .7), ('mbappé', 'applause', .5), ('escolhido', 'swish', .6), ('em dois', 'bell', .6), ('ele desembarca', 'swish', .8), ('na cidade', 'horn', .5), ('e trinta mil', 'crowd', .9), ('o aeroporto', 'applause', .7), ('sorriso', 'camera', .7),
    ('dona montse', 'bird', .7), ('flores', 'sparkle', .5), ('na praça', 'dog', .5), ('buquês', 'pop', .7), ('o apelido', 'applause', .5), ('e fatura', 'cash', .9), ('manhã', 'bell', .6), ('em campo', 'kick', .8), ('rápido', 'swish', .9), ('o radar', 'camera', .6), ('por hora', 'boing', .6),
    ('e o time', 'drumroll', .6), ('champions', 'cheer', .7), ('a cada gol', 'kick', .9), ('os braços', 'crowd', .7), ('inteira copia', 'applause', .6), ('motorista', 'horn', .6), ('ao juiz', 'slam', .8),
    ('numa final', 'whistle', .8), ('real madrid', 'drumroll', .6), ('próprio campo', 'kick', .7), ('cinco', 'boing', .6), ('marcadores', 'crowd', .6), ('segundo', 'applause', .9), ('e o museu', 'chime', .7), ('uma ala', 'camera', .6),
    ('e você', 'swish', .6), ('acha', 'click', .6), ('no barça', 'whistle', .5), ('melhor', 'applause', .7), ('do mundo', 'cheer', .8))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)
F.main(C, MUSIC)
