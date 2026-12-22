"""Short #109: E se CR7 e Messi tivessem jogado juntos durante toda a carreira? (2D flat, engine/py/flat2d.py). Jogadores cartoon genéricos, clube inventado, sem escudo nem marca."""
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

SUBS = {'dois mil e três': '2003', 'catorze': '14', 'trezentos': '300', 'sete e dez': '7 E 10', 'seis': '6', 'noventa mil': '90 MIL', 'cinquenta': '50', 'quinta': '5ª', 'décima': '10ª'}
KEYS = ['CRISTIANO', 'RONALDO', 'MESSI', 'JUNTOS', '2003', 'FLORENÇA', 'BELICHE', '14', 'GOLS', 'GOLEIRO', '300', '7 E 10', 'PONTE', '10ª', '5ª', 'EMPATAM', 'TROFÉU', '6', '90 MIL', '50', 'TAÇA',
        'PRÉDIO', 'ADVERSÁRIO', 'CAMPO', 'MELHOR']
CO = ('#12a5a0', '#ffd23f', '#ffffff', '#ff8a5c')

# ---------- elenco: dois jogadores cartoon genéricos (só o número identifica), camisa turquesa de clube inventado
# caricaturas de CR7 e Messi (engine/py/elenco.py): jovens na chegada (2003), adultos depois; clube inventado, sem escudo
import cenario as CN
_uni = dict(shirt='#12a5a0', pants='#f4f0e8', trim='#ffd23f', meia='#12a5a0')
F.CAST['sete'] = F.jogador('cr7', 'adulto', shoe='#ff8a5c', **_uni)
F.CAST['dez10'] = F.jogador('messi', 'adulto', shoe='#ffd23f', **_uni)
F.CAST['sete_jovem'] = F.jogador('cr7', 'jovem', shoe='#ff8a5c', **_uni)
F.CAST['dez10_jovem'] = F.jogador('messi', 'jovem', shoe='#ffd23f', **_uni)
F.CAST['goleiro'] = dict(skin='c', hair='curly', hc='#1d1a26', shirt='#ff8a5c', pants='#2a2a3a', shoe='#1d1a26', roupa='manga', barba='cavanhaque', sobr='grossa', larg=1.14, trim='#2a2a3a', estampa='faixa', cor2='#2a2a3a')
F.CAST['prefeito'] = dict(skin='b', hair='calvo', hc='#9a96a8', shirt='#2a2a3a', pants='#2a2a3a', shoe='#1d1a26', glasses=True, roupa='terno', bigode=True, rugas=True, larg=1.18, gravata='#12a5a0')
def _idade(cid): return '_jovem' if cid[:2] in ('s2', 's3', 's4', 's5') else ''
def J7(cid, x, y, s, pose, face, **k): return num(char(cid, 'sete' + _idade(cid), x, y, s * 1.01, pose, face, **k), cid, 7, '#ffffff', 110)
def J10(cid, x, y, s, pose, face, **k): return num(char(cid, 'dez10' + _idade(cid), x, y, s * 0.98, pose, face, **k), cid, 10, '#ffffff', 92)

def bg_florenca(ponte=False, tinta=False):
    """cidade antiga genérica: cúpula de tijolo, casas ocre, ciprestes; com rio e ponte de casinhas"""
    g = F.gid('fl')
    b = (f'<defs>{F.grad(g, "#f7b48a", "#ffe9c4")}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="210" cy="330" r="90" fill="#fff2c0"/>'
         f'<path d="M-40,1100 Q240,900 560,1020 T1130,950 L1130,1500 L-40,1500Z" fill="#9db27a" stroke="{OL}" stroke-width="5"/>'
         f'<rect x="700" y="930" width="250" height="300" fill="#f1dcb8" stroke="{OL}" stroke-width="6"/><path d="M700,934 Q706,730 825,716 Q944,730 950,934Z" fill="#d0683f" stroke="{OL}" stroke-width="7"/>'
         f'<path d="M825,716 V934 M760,752 Q742,840 744,934 M890,752 Q908,840 906,934" fill="none" stroke="#fff1d8" stroke-width="7"/><rect x="805" y="660" width="40" height="60" fill="#f1dcb8" stroke="{OL}" stroke-width="6"/><path d="M798,664 L825,622 L852,664Z" fill="#d0683f" stroke="{OL}" stroke-width="5"/>')
    b += ''.join(f'<rect x="{x}" y="{t}" width="{w}" height="{1500 - t}" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x - 12},{t + 6} L{x + 24},{t - 44} H{x + w - 24} L{x + w + 12},{t + 6}Z" fill="#c9704a" stroke="{OL}" stroke-width="6"/>'
                 + ''.join(f'<rect x="{x + 28 + i * 62}" y="{t + 40 + j * 100}" width="36" height="56" rx="16" fill="#7a5a48" stroke="{OL}" stroke-width="4"/>' for i in range(int((w - 40) / 62)) for j in range(3))
                 for x, w, t, c in ((-20, 210, 1050, '#f2c06a'), (185, 190, 1100, '#eba36e'), (370, 200, 1060, '#f6d79a'), (565, 170, 1120, '#e99a7a'), (900, 220, 1080, '#f2c06a')))
    b += ''.join(f'<path d="M{x},1200 Q{x - 30},1060 {x},930 Q{x + 30},1060 {x},1200Z" fill="#4a7a52" stroke="{OL}" stroke-width="5"/>' for x in (560, 1010))
    if not ponte:
        b += f'<rect x="0" y="1500" width="{W}" height="420" fill="#d9b78a"/><rect x="0" y="1492" width="{W}" height="22" fill="#f4e4c4" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{x},1514 L{x + (x - 540) * .7},1920" stroke="{OL}" stroke-width="4" opacity=".2"/>' for x in range(-100, 1200, 110)) + ''.join(f'<path d="M0,{y} H{W}" stroke="{OL}" stroke-width="4" opacity=".2"/>' for y in (1580, 1670, 1780))
        return F.svg(b) + florenca_vida()
    b += f'<rect x="0" y="1400" width="{W}" height="520" fill="#5aa8b8"/>' + ''.join(f'<path d="M{(k * 233) % 1000},{1600 + (k * 61) % 300} q40,-14 80,0" fill="none" stroke="#c8ecf0" stroke-width="7" stroke-linecap="round"/>' for k in range(16))
    b += (f'<path d="M-40,1270 H1120 V1660 H1000 Q995,1475 890,1475 Q785,1475 780,1660 H650 Q645,1475 540,1475 Q435,1475 430,1660 H300 Q295,1475 190,1475 Q85,1475 80,1660 H-40Z" fill="#e6c594" stroke="{OL}" stroke-width="8"/>'
          + ''.join(f'<rect x="{x}" y="{1160 - k % 2 * 24}" width="112" height="{116 + k % 2 * 24}" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x - 8},{1164 - k % 2 * 24} l64,-46 l64,46Z" fill="#c9704a" stroke="{OL}" stroke-width="6"/><rect x="{x + 36}" y="{1196 - k % 2 * 24}" width="40" height="46" fill="#7a5a48" stroke="{OL}" stroke-width="5"/>'
                    for k, (x, c) in enumerate(zip((10, 126, 242, 720, 836, 952), ('#f2c06a', '#eba36e', '#f6d79a', '#e99a7a', '#f2c06a', '#eba36e'))))
          + f'<rect x="-40" y="1262" width="1160" height="26" fill="#f4e4c4" stroke="{OL}" stroke-width="6"/>')
    rng = F.np.random.default_rng(23)
    b += ''.join(CN.pessoa(x, 1222, 24, rng, c) for x, c in ((390, '#e8483a'), (450, '#4a9be8'), (640, '#ffd23f')))
    b += ''.join(f'<path d="M{x},{y} q50,44 130,0 l-18,44 q-46,20 -94,0Z" fill="#8a5a3c" stroke="{OL}" stroke-width="6"/><path d="M{x + 64},{y + 12} v-70 l48,58Z" fill="#fff6e0" stroke="{OL}" stroke-width="5"/>' for x, y in ((90, 1760), (820, 1720)))
    return F.svg(b + CN.tag('ceu'))
def florenca_vida():
    rng = F.np.random.default_rng(21)
    b = CN.luminaria(100, 1210) + CN.luminaria(905, 1210) + CN.vaso(40, 1500, 1.5, '#e8483a') + CN.vaso(1045, 1500, 1.5, '#ef6fa2') + CN.bicicleta(905, 1545, .8, '#4a9be8')
    b += ''.join(CN.pessoa(x, y, 26, rng, c) for x, y, c in ((70, 1416, '#4a9be8'), (132, 1430, '#ef6fa2'), (520, 1420, '#2fbf71'), (985, 1420, '#ffb347')))
    b += CN.bandeirinhas(1052, sag=40, n=18)
    b += ''.join(f'<ellipse cx="{x}" cy="{y}" rx="20" ry="13" fill="#9aa3b8" stroke="{OL}" stroke-width="4"/><circle cx="{x + 17}" cy="{y - 13}" r="9" fill="#9aa3b8" stroke="{OL}" stroke-width="4"/><path d="M{x + 25},{y - 13} l10,4 -10,3Z" fill="#ffb02e"/>' for x, y in ((150, 1660), (230, 1730), (880, 1680), (560, 1590)))
    return F.svg(b + CN.tag('rua'))
def pintado(n, x, id_):
    """número pintado no pilar da ponte (dentro da câmera)"""
    return (f'<svg id="{id_}" viewBox="0 0 260 240" width="260" height="240" style="position:absolute;left:{x - 130}px;top:1262px;overflow:visible"><text x="130" y="176" font-family="Pop" font-size="196" text-anchor="middle" fill="#12a5a0" stroke="#fff" stroke-width="16" paint-order="stroke">{n}</text>'
            f'<path d="M106,184 v30 M150,184 v18" stroke="#12a5a0" stroke-width="11" stroke-linecap="round"/></svg>')
def cais(): return f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="-60" y="1800" width="1200" height="200" fill="#d9b78a" stroke="{OL}" stroke-width="8"/><rect x="-60" y="1794" width="1200" height="26" fill="#f4e4c4" stroke="{OL}" stroke-width="6"/></svg>'
def bg_palco():
    g = F.gid('pc')
    return F.svg(f'<defs>{F.grad(g, "#2a2860", "#4a3f8a")}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>' + ''.join(f'<circle cx="{(k * 197) % 1080}" cy="{(k * 331) % 1300}" r="{3 + k % 3}" fill="#ffe9a0" opacity=".7"/>' for k in range(40))
        + ''.join(f'<path d="M{x},0 Q{x + 40},500 {x - 10},1500 L{x + 130},1500 Q{x + 160},500 {x + 130},0Z" fill="#b8323a" stroke="{OL}" stroke-width="6"/>' for x in (-90, 975))
        + f'<rect x="0" y="0" width="{W}" height="70" fill="#8f2430" stroke="{OL}" stroke-width="6"/>' + ''.join(f'<path d="M{x},70 Q{x + 45},125 {x + 90},70" fill="#8f2430" stroke="{OL}" stroke-width="5"/>' for x in range(0, W, 90))
        + f'<rect x="-10" y="1500" width="1100" height="420" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/>' + ''.join(f'<path d="M{x},1500 L{x + (x - 540) * .6},1920" stroke="{OL}" stroke-width="4" opacity=".3"/>' for x in range(0, 1100, 120))
        + f'<rect x="400" y="1660" width="280" height="110" rx="10" fill="#f4f0e8" stroke="{OL}" stroke-width="7"/>' + CN.tag('flashes'))
def plateia(): return CN.figurantes('plat' + F.gid('p'), 1790, 10, 44, 27, ('#2a2a3a', '#4a4478', '#b8323a', '#f4f0e8'), False)
def sede():
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="140" y="1060" width="800" height="470" fill="#dff0ee" stroke="{OL}" stroke-width="8"/><rect x="110" y="990" width="860" height="90" rx="10" fill="#12a5a0" stroke="{OL}" stroke-width="8"/><text x="540" y="1056" font-family="Pop" font-size="62" text-anchor="middle" fill="#fff">O CLUBE</text>'
            + ''.join(f'<rect x="{x}" y="1150" width="110" height="150" rx="50" fill="#c6eefc" stroke="{OL}" stroke-width="7"/>' for x in (190, 780)) + f'<path d="M430,1530 V1260 Q540,1140 650,1260 V1530Z" fill="#7a5138" stroke="{OL}" stroke-width="8"/><path d="M540,1200 V1530" stroke="{OL}" stroke-width="6"/></svg>')
def barra(n, w=760):
    return (f'<div style="width:{w}px;height:104px;border:7px solid {OL};border-radius:56px;background:#fff;overflow:hidden;position:relative"><div class="fill" style="position:absolute;left:0;top:0;width:100%;height:100%;background:#12a5a0;transform-origin:0 50%"></div>'
            f'<div style="position:absolute;left:34px;top:18px;font-size:46px;color:{OL}">CAMISA {n}</div></div>')
def quarto_extra():
    b = ''
    for x, n, c in ((70, 7, '#12a5a0'), (850, 10, '#ffd23f')):
        b += f'<rect x="{x}" y="260" width="160" height="210" rx="8" fill="{c}" stroke="{OL}" stroke-width="7"/><text x="{x + 80}" y="400" font-family="Pop" font-size="96" text-anchor="middle" fill="#fff" stroke="{OL}" stroke-width="7" paint-order="stroke">{n}</text>'
    b += f'<rect x="360" y="420" width="360" height="330" rx="14" fill="#f7b48a" stroke="{OL}" stroke-width="9"/><path d="M400,750 v-90 h60 v-40 q50,-80 110,0 v40 h90 v90Z" fill="#d0683f" stroke="{OL}" stroke-width="6"/><path d="M540,420 v330 M360,570 h360" stroke="{OL}" stroke-width="6"/>'
    b += f'<rect x="300" y="800" width="480" height="18" rx="7" fill="#a26b45" stroke="{OL}" stroke-width="5"/>' + CN.vaso(340, 800, 1.0) + f'<circle cx="540" cy="766" r="34" fill="#fff" stroke="{OL}" stroke-width="6"/><path d="M540,752 l13,10 -5,16 h-16 l-5,-16Z" fill="{OL}"/>'
    b += ''.join(f'<path d="M{x},1770 h56 q6,26 44,30 q16,4 14,22 h-114Z" fill="{c}" stroke="{OL}" stroke-width="6"/>' for x, c in ((90, '#ff8a5c'), (220, '#ff8a5c'), (760, '#ffd23f'), (890, '#ffd23f')))
    return F.svg(b + CN.tag('interior'))
def bg_beliche():
    b = F.bg_room('bedroom', 'dawn')
    cama = lambda y, c: (f'<rect x="60" y="{y}" width="960" height="74" rx="22" fill="#fff" stroke="{OL}" stroke-width="7"/><rect x="330" y="{y - 14}" width="690" height="88" rx="26" fill="{c}" stroke="{OL}" stroke-width="7"/><rect x="90" y="{y - 46}" width="210" height="76" rx="30" fill="#fff" stroke="{OL}" stroke-width="6"/><rect x="40" y="{y + 70}" width="1000" height="34" rx="8" fill="#a26b45" stroke="{OL}" stroke-width="7"/>')
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="{W}" height="1400" fill="#dff0ee"/>' + ''.join(f'<rect x="{x}" y="0" width="46" height="1400" fill="#cfe6e3"/>' for x in range(0, W, 108))
            + f'<rect y="1400" width="{W}" height="520" fill="#c98f5e"/><rect y="1392" width="{W}" height="20" fill="#fff" stroke="{OL}" stroke-width="4"/>' + ''.join(f'<path d="M0,{y} H{W}" stroke="{OL}" stroke-width="4" opacity=".22"/>' for y in (1500, 1620, 1760))
            + f'<rect x="30" y="960" width="44" height="640" rx="10" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/><rect x="1006" y="960" width="44" height="640" rx="10" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/>' + cama(1060, '#12a5a0') + cama(1430, '#ff8a5c') + '</svg>')
def bg_treino():
    s = bg_estadio('day', ['#dfe8ea', '#cfdadd'])
    s = re.sub(r'<rect x="0" y="700" width="1080" height="420".*?(?=<rect x="0" y="1120")', '', s, flags=re.S)
    cip = ''.join(f'<path d="M{x},1130 Q{x - 46},960 {x},{t} Q{x + 46},960 {x},1130Z" fill="#4a7a52" stroke="{OL}" stroke-width="5"/>' for x, t in ((60, 800), (150, 860), (930, 850), (1020, 790)))
    mor = f'<path d="M-40,1130 Q240,900 560,1030 T1130,930 L1130,1130Z" fill="#a9c98a" stroke="{OL}" stroke-width="5"/>'
    s = s.replace(CN.tag('estadio'), '').replace('<rect x="0" y="1120" width="1080" height="800"', mor + cip + '<rect x="0" y="1120" width="1080" height="800"', 1)
    rng = F.np.random.default_rng(29)
    extra = f'<path d="M0,1100 H{W}" stroke="#8a8a9a" stroke-width="8"/>' + ''.join(f'<path d="M{x},1100 v30" stroke="#8a8a9a" stroke-width="7"/>' for x in range(20, W, 70))
    extra += ''.join(CN.pessoa(x, 1052, 24, rng, c) for x, c in ((250, '#12a5a0'), (315, '#f4f0e8'), (760, '#12a5a0'), (830, '#2a2a3a')))
    extra += ''.join(f'<path d="M{x - 24},{y} L{x},{y - 58} L{x + 24},{y}Z" fill="#ff8a3a" stroke="{OL}" stroke-width="5"/><path d="M{x - 12},{y - 28} h24" stroke="#fff" stroke-width="8"/>' for x, y in ((100, 1380), (180, 1520), (960, 1420), (880, 1600)))
    extra += f'<rect x="900" y="1230" width="150" height="20" rx="8" fill="#a26b45" stroke="{OL}" stroke-width="5"/><path d="M915,1250 v36 M1035,1250 v36" stroke="{OL}" stroke-width="10"/><rect x="935" y="1188" width="28" height="42" rx="8" fill="#7fd6ff" stroke="{OL}" stroke-width="4"/><circle cx="1010" cy="1210" r="20" fill="#fff" stroke="{OL}" stroke-width="4"/>'
    return s + F.svg(extra + CN.tag('campo'))
def gol_rede(y=1010, h=640, x=110, w=860):
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" opacity=".18"/>' + ''.join(f'<path d="M{xx},{y} V{y + h}" stroke="#fff" stroke-width="5" opacity=".8"/>' for xx in range(x + 40, x + w, 54))
            + ''.join(f'<path d="M{x},{yy} H{x + w}" stroke="#fff" stroke-width="5" opacity=".8"/>' for yy in range(y + 40, y + h, 54)) + f'<path d="M{x},{y + h} V{y} H{x + w} V{y + h}" fill="none" stroke="{OL}" stroke-width="36" stroke-linejoin="round"/><path d="M{x},{y + h} V{y} H{x + w} V{y + h}" fill="none" stroke="#fff" stroke-width="22" stroke-linejoin="round"/></svg>')
def bola_ouro(size=300):
    return (f'<svg viewBox="0 0 200 250" width="{size}" height="{size * 1.25:.0f}" style="display:block;overflow:visible"><path d="M62,150 L138,150 L158,212 H42Z" fill="#6a4632" stroke="{OL}" stroke-width="7"/><rect x="32" y="208" width="136" height="32" rx="8" fill="#4a3022" stroke="{OL}" stroke-width="7"/>'
            f'<circle cx="100" cy="86" r="76" fill="#ffd23f" stroke="{OL}" stroke-width="8"/><polygon points="100,56 128,77 117,110 83,110 72,77" fill="#e0a020" stroke="{OL}" stroke-width="5"/><path d="M100,56 V12 M128,77 L170,62 M117,110 L142,146 M83,110 L58,146 M72,77 L30,62" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M48,48 Q62,26 84,24" fill="none" stroke="#fff6c8" stroke-width="10" stroke-linecap="round"/><path d="M150,34 Q184,84 146,140 Q164,86 150,34Z" fill="#14101c" opacity=".16"/></svg>')
def casa(n, c):
    return (f'<svg viewBox="0 0 440 470" width="440" height="470" style="display:block;overflow:visible"><rect x="40" y="180" width="360" height="280" fill="{c}" stroke="{OL}" stroke-width="8"/><path d="M10,190 L220,30 L430,190Z" fill="#c9704a" stroke="{OL}" stroke-width="8"/>'
            f'<rect x="250" y="290" width="100" height="170" rx="8" fill="#7a5138" stroke="{OL}" stroke-width="7"/><circle cx="332" cy="380" r="8" fill="#ffd23f"/><rect x="80" y="290" width="120" height="100" rx="8" fill="#c6eefc" stroke="{OL}" stroke-width="7"/><path d="M140,290 v100 M80,340 h120" stroke="{OL}" stroke-width="5"/>'
            f'<circle cx="220" cy="128" r="46" fill="#fff" stroke="{OL}" stroke-width="7"/><text x="220" y="148" font-family="Pop" font-size="56" text-anchor="middle" fill="#12a5a0">{n}</text></svg>')
def predios():
    est = ''.join(trophy(78).replace('<svg ', f'<svg x="{x}" y="{y}" ', 1) for y in (1130, 1270, 1410) for x in (70, 170, 270, 370))
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="30" y="1060" width="460" height="480" fill="#dff0ee" stroke="{OL}" stroke-width="8"/><rect x="20" y="1000" width="480" height="70" rx="8" fill="#12a5a0" stroke="{OL}" stroke-width="8"/><text x="260" y="1053" font-family="Pop" font-size="46" text-anchor="middle" fill="#fff">O CLUBE</text>'
            + ''.join(f'<rect x="44" y="{y}" width="432" height="14" fill="#a26b45" stroke="{OL}" stroke-width="4"/>' for y in (1226, 1366, 1506)) + est
            + f'<rect x="590" y="1040" width="450" height="500" fill="#e99a7a" stroke="{OL}" stroke-width="8"/><rect x="575" y="1000" width="480" height="50" rx="8" fill="#c9704a" stroke="{OL}" stroke-width="8"/>'
            + ''.join(f'<rect x="{x}" y="{y}" width="80" height="96" rx="8" fill="#c6eefc" stroke="{OL}" stroke-width="6"/>' for x in (630, 775, 920) for y in (1090, 1240)) + f'<rect x="760" y="1390" width="110" height="150" rx="8" fill="#7a5138" stroke="{OL}" stroke-width="7"/></svg>')

def gancho(t0, t1, first=True):
    a, b, sid = ('s1a', 's1b', 'g1') if first else ('s99a', 's99b', 'g9')
    C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#12a5a0'), [confete(sid, t0, t1, 22, CO), J7(a, 305, 1900, 1.0, 'cheer', 'laugh'), J10(b, 785, 1900, 1.0, 'cheer', 'laugh')], cam='push', amount=0.05, whoosh=not first, amb='stadium')
    C.life(a, t0, t1); C.life(b, t0, t1, bob=10)
    cen(ball(200), t0, t1, 150, anim='none' if first else 'pop', sound=None)
    cen(tilt('NO MESMO TIME?', 100), at('jogado juntos') if first else t0 + 0.05, t1, 560, rot=-5, sound='pop' if first else None)

# 1 GANCHO
t_ch = at('em dois mil'); t_g2 = at('durante')
gancho(0, t_g2)
C.sfx(0.0, 'riser', 0.5); C.sfx(at('messi'), 'sparkle', 0.6); C.flash(at('juntos')); C.sfx(at('juntos') + 0.1, 'cheer', 0.6)
C.add(pillv('CAMISA', '7', 110), at('cristiano'), t_g2, x=90, y=250, rot=-6, sound='pop')
C.add(pillv('CAMISA', '10', 110), at('messi'), t_g2, x=790, y=250, rot=6, sound='pop')

# a carreira inteira, lado a lado
t0, t1 = t_g2, t_ch
C.scene(t0, t1, F.bg_navy('#12464e'), [F.svg(CN.bandeirinhas(110, sag=50, n=18)), CN.figurantes('torc', 1500, 11, 40, 45, CO), J7('s1c', 300, 1890, 0.95, 'cheer', 'happy'), J10('s1d', 785, 1890, 0.95, 'up', 'happy')], cam='push', amount=0.09, amb='stadium', dust=10)
C.life('s1c', t0, t1); C.life('s1d', t0, t1)
cen(tilt('A CARREIRA INTEIRA', 82), at('toda a carreira'), t1, 190, rot=-4, sound='ting')
for n, y in ((7, 400), (10, 560)):
    cen(barra(n), t0 + 0.1, t1, y, sound='pop')
    C.tween(f'#o{C.n} .fill', {'scaleX': 0.04}, {'scaleX': 1, 'duration': round(t1 - t0 - 0.35, 3), 'ease': 'none'}, t0 + 0.15)

# chegada ao mesmo clube, 2003
t0, t1 = t_ch, at('ao mesmo clube')
C.scene(t0, t1, bg_florenca(), [J7('s2a', 300, 1860, 0.86, 'hang', 'happy'), J10('s2b', 780, 1860, 0.86, 'wave', 'happy'), 
        *[pos(f'<svg viewBox="0 0 120 150" width="120" height="150"><path d="M40,30 V6 H80 V30" fill="none" stroke="{OL}" stroke-width="9"/><rect x="8" y="28" width="104" height="112" rx="16" fill="{c}" stroke="{OL}" stroke-width="7"/><path d="M34,28 V140 M86,28 V140" stroke="{OL}" stroke-width="5"/></svg>', x, 1730) for x, c in ((430, '#ff8a5c'), (560, '#ffd23f'))]],
        cam='panR', amb='street', dust=8)
C.life('s2a', t0, t1); C.life('s2b', t0, t1)
cen(pillv('ANO', '2003', 130), at('dois mil'), t1, 180, sound='tick')
cen(tilt('MESMO DIA', 88, '#fff'), at('mesmo dia'), t1, 420, rot=-4, sound='pop')
t0, t1 = at('ao mesmo clube'), at('e dividem')
C.scene(t0, t1, bg_florenca() + sede(), [J7('s2c', 280, 1890, 0.88, 'up', 'laugh'), J10('s2d', 800, 1890, 0.88, 'up', 'laugh')], cam='push', amount=0.09, amb='street', dust=6)
C.life('s2c', t0, t1, bob=16); C.life('s2d', t0, t1, bob=12)
cen(tilt('MESMO CLUBE', 104), at('mesmo clube'), t1, 260, rot=-4, sound='ting')
cen(tilt('FLORENÇA', 92, '#fff'), at('florença'), t1, 480, rot=3, sound='pop')

# quarto com beliche
t0, t1 = at('e dividem'), at('no primeiro')
C.scene(t0, t1, bg_beliche(), [quarto_extra(), J7('s3a', 300, 1890, 0.92, 'point', 'happy'), J10('s3b', 790, 1890, 0.92, 'shrug', 'surprise')], cam='push', amount=0.07, amb='room', beams=F.beams_svg(780, 0, 2, '#fff6c8', -18, 0.25), dust=8)
C.life('s3a', t0, t1); C.life('s3b', t0, t1)
cen(pillv('QUARTO Nº 17', '1 BELICHE', 110), at('quarto'), t1, 220, sound='pop')
cen(tilt('QUEM FICA EM CIMA?', 76), at('beliche'), t1, 560, rot=-4, sound='boing')

# 2 ACONTECIMENTOS — primeiro treino: um cruza, o outro cabeceia
t0, t1 = at('no primeiro'), at('e a dupla')
C.scene(t0, t1, bg_treino() , [J7('s4a', 800, 1870, 0.95, 'cheer', 'laugh'), J10('s4b', 270, 1870, 0.95, 'run', 'happy'), pos(ball(120), 330, 1700, 's4ball')], cam='panL', amb='street')
C.life('s4a', t0, t1, bob=18); C.life('s4b', t0, t1, bob=12)
tc = at('cruza'); tk = at('cabeceia')
C.tween('#s4ball', {'x': 0, 'y': 0}, {'x': 200, 'y': -560, 'duration': round((tk - tc) / 2, 3), 'ease': 'sine.out'}, tc)
C.tl.append(f'tl.to("#s4ball",{{x:400,y:-690,duration:{(tk - tc) / 2:.3f},ease:"sine.in"}},{(tc + tk) / 2:.3f});tl.to("#s4ball",{{x:-420,y:-520,duration:0.45,ease:"power2.out"}},{tk + 0.02:.3f});')
C.tl.append(f'tl.to("#s4a",{{y:-90,duration:0.25,yoyo:true,repeat:1,ease:"sine.out"}},{tk - 0.22:.3f});')
cen(tilt('1º TREINO', 96, '#fff'), t0 + 0.1, t1, 170, rot=-4, sound='pop')
C.add(tilt('CRUZOU!', 84), tc, t1, x=110, y=380, rot=-6, sound='whoosh')
C.add(tilt('CABECEOU!', 84), tk, t1, x=510, y=560, rot=5, sound='thud', vol=0.6)

# catorze gols antes do almoço
t0, t1 = at('e a dupla'), at('com o goleiro')
C.scene(t0, t1, bg_treino(), [J7('s5a', 300, 1880, 0.98, 'up', 'laugh'), J10('s5b', 785, 1880, 0.98, 'up', 'laugh')], cam='push', amount=0.09, amb='street')
C.life('s5a', t0, t1, bob=24); C.life('s5b', t0, t1, bob=18)
contador([str(k) for k in range(1, 15)], at('faz'), t1, end('gols'), 'GOLS NO TREINO', 210, 180)
cen(tilt('ANTES DO ALMOÇO', 80, '#fff'), at('antes'), t1, 590, rot=-4, sound='pop')
C.sfx(end('gols') + 0.1, 'cheer', 0.5)

# goleiro sentado no fundo da rede
t0, t1 = at('com o goleiro'), at('na quinta')
C.scene(t0, t1, bg_treino(), [gol_rede(), char('s6', 'goleiro', 540, 1850, 1.05, 'hug', 'worried'),
        *[pos(ball(130), x, y) for x, y in ((130, 1560), (820, 1560), (250, 1610), (700, 1610), (190, 1690), (770, 1690), (330, 1700), (620, 1700), (420, 1720), (530, 1720), (475, 1640))]], cam='push', amount=0.1, amb='street')
C.life('s6', t0, t1, bob=3)
cen(tilt('SENTOU NA REDE', 88), at('sentado'), t1, 230, rot=-4, sound='boing')
cen(pillv('SITUAÇÃO DO GOLEIRO', 'CANSADO', 96), at('fundo'), t1, 480, sound='buzz')

# 5ª temporada: 300 gols
t0, t1 = at('na quinta'), at('e a prefeitura')
C.scene(t0, t1, bg_estadio('sunset', CO), [J7('s7a', 300, 1890, 1.0, 'hip', 'happy'), J10('s7b', 785, 1890, 1.0, 'hip', 'happy')], cam='push', amount=0.1, amb='stadium')
C.life('s7a', t0, t1); C.life('s7b', t0, t1); C.sfx(t0 + 0.2, 'crowd', 0.6)
cen(tilt('5ª TEMPORADA', 92, '#fff'), t0 + 0.1, t1, 150, rot=-4, sound='pop')
contador(['100', '200', '300'], at('somam'), t1, end('trezentos'), 'GOLS DA DUPLA', 340, 180)

# a ponte pintada
t0, t1 = at('e a prefeitura'), at('na décima')
C.scene(t0, t1, bg_florenca(ponte=True), [pintado(7, 365, 'n7'), pintado(10, 715, 'n10'), cais(), char('s8', 'prefeito', 540, 1890, 0.62, 'up', 'laugh')], cam='push', amount=0.09, origin='50% 72%', amb='street', dust=6)
C.life('s8', t0, t1)
cen(tilt('A PREFEITURA PINTOU', 74, '#fff'), at('pinta'), t1, 170, rot=-4, sound='pop')
for i, w in (('#n7', 'sete e dez'), ('#n10', 'dez na ponte')):
    C.tween(i, {'opacity': 0, 'scale': 2.2}, {'opacity': 1, 'scale': 1, 'duration': 0.24, 'ease': 'power3.in'}, at(w)); C.sfx(at(w) + 0.2, 'thud', 0.6)
cen(pillv('OS NÚMEROS', '7 E 10', 130), at('números'), t1, 360, sound='pop')
cen(tilt('NA PONTE MAIS ANTIGA', 70), at('ponte'), t1, 660, rot=-3, sound='sparkle')

# 10ª temporada: empate de melhor do mundo
t0, t1 = at('na décima'), at('e o troféu')
C.scene(t0, t1, bg_palco(), [J7('s9a', 270, 1890, 0.96, 'hip', 'surprise'), J10('s9b', 815, 1890, 0.96, 'hip', 'surprise'), pos(bola_ouro(230), 425, 1386, 's9bo'), plateia()], cam='drama', rot=1.5, amount=0.05, amb='room', beams=fachos(), dust=10)
C.life('s9a', t0, t1); C.life('s9b', t0, t1); C.sfx(at('votação') - 0.1, 'riser', 0.35)
cen(pillv('10ª TEMPORADA', 'MELHOR DO MUNDO', 76), t0 + 0.1, t1, 210, sound='pop')
cen('<div class="stamp">EMPATE!</div>', at('empatam'), t1, 440, anim='stamp', rot=-6, sound='thud', vol=0.7)
cen(tilt('50% × 50%', 88, '#fff'), at('votação'), t1, 660, rot=3, sound='ting')

# seis meses em cada casa
t0, t1 = at('e o troféu'), at('e na despedida')
C.scene(t0, t1, bg_vila('day', igreja=False), [pos(casa(7, '#8fd0c0'), 40, 1080), pos(casa(10, '#ffd98a'), 600, 1080), J7('s10a', 200, 1900, 0.62, 'up', 'happy'), J10('s10b', 880, 1900, 0.62, 'up', 'happy'), pos(bola_ouro(190), 330, 1600, 's10bo')], cam='pull', amount=0.07, amb='street')
C.life('s10a', t0, t1); C.life('s10b', t0, t1)
tm = at('casa')
C.tween('#s10bo', {'x': 0}, {'x': 230, 'duration': 0.7, 'ease': 'power2.inOut'}, tm)
C.sfx(tm, 'whoosh', 0.5)
C.add(card(F.ICONS['check'], '6 MESES', 'CASA DO 7'), at('seis meses'), t1, x=150, y=300, rot=-5, sound='tick')
C.add(card(F.ICONS['check'], '6 MESES', 'CASA DO 10'), tm, t1, x=660, y=300, rot=5, sound='tick')
cen(tilt('GUARDA COMPARTILHADA', 66), at('cada um'), t1, 670, rot=-3, sound='boing')

# FATO MAIS FORTE — despedida
t0, t1 = at('e na despedida'), at('eles levantam')
t_des = t0
C.scene(t0, t1, bg_estadio('night', CO), [J7('s11a', 300, 1890, 0.95, 'wave', 'happy'), J10('s11b', 785, 1890, 0.95, 'wave', 'happy')], cam='pull', amount=0.12, amb='stadium', beams=fachos(), dust=12)
C.life('s11a', t0, t1); C.life('s11b', t0, t1); C.sfx(at('de pé'), 'crowd', 0.8)
cen(tilt('A DESPEDIDA', 100, '#fff'), at('despedida'), t1, 170, rot=-4, sound='chime')
cen(pillv('TODO MUNDO DE PÉ', '90 MIL', 130), at('noventa'), t1, 400, sound='ting')
t0, t1 = at('eles levantam'), at('e o clube')
C.silence(t0, 0.5); C.sfx(t0 - 1.2, 'riser', 0.5)
C.scene(t0, t1, bg_estadio('night', CO), [confete('fim', t0, t1, 34, CO), J7('s12a', 300, 1900, 1.0, 'cheer', 'laugh'), J10('s12b', 785, 1900, 1.0, 'up', 'laugh')], cam='push', amount=0.1, trans='cut', shake=(t0 + 0.05,), amb='stadium', beams=fachos())
C.life('s12a', t0, t1, bob=24); C.life('s12b', t0, t1, bob=24); C.flash(t0); C.sfx(t0 + 0.1, 'cheer', 1.0)
cen(trophy(400, ''), t0 + 0.05, t1, 280, anim='up', sound='sparkle')
cen(tilt('TAÇA Nº 50', 110), at('número cinquenta'), t1, 130, rot=-4, sound='ting')

# o prédio vizinho
t0, t1 = at('e o clube'), at('e você')
C.scene(t0, t1, bg_florenca() + predios(), [J7('s13a', 370, 1900, 0.6, 'shrug', 'surprise'), J10('s13b', 660, 1900, 0.6, 'shrug', 'laugh')], cam='panR', amb='street')
C.life('s13a', t0, t1); C.life('s13b', t0, t1)
cen(card('x', 'ESTANTE', 'LOTADA'), t0 + 0.15, at('prédio'), 330, rot=-5, sound='buzz', vol=0.4)
cen('<div class="stamp" style="font-size:100px">COMPRADO</div>', at('prédio'), t1, 340, anim='stamp', rot=-6, sound='cash')
cen(pillv('PRA GUARDAR', '50 TAÇAS', 100), at('guardar'), t1, 580, sound='pop')

# 3 PERGUNTA FINAL
t0, t1 = at('e você'), END + 0.08
C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#12a5a0'), [J7('s14a', 295, 2100, 1.25, 'hang', 'happy'), J10('s14b', 770, 2100, 1.25, 'shrug', 'happy')], amb='stadium', cam='push', amount=0.05)
C.life('s14a', t0, t1); C.life('s14b', t0, t1); C.sfx(t0 + 0.05, 'notif', 0.8)
cen(tilt('E VOCÊ?', 130), at('você'), t1, 130, rot=-6, sound='sparkle')
C.add(bubble('COMENTA AÍ', 'ALGUÉM AINDA ENTRARIA EM CAMPO?', '#12a5a0', 62), at('algum'), t1, x=110, y=360, anim='up', sound='pop')
C.sfx(at('mesmo time'), 'ting', 0.5)
gancho(t1, TOTAL, first=False)

legenda(SUBS, KEYS)
# ---------- efeitos ligados a cada acontecimento
for quando, nome, vol in (
    ('e se', 'whistle', 0.7), ('tivessem', 'drumroll', 0.5), ('toda a carreira', 'applause', 0.7),
    ('em dois mil', 'bell', 0.6), ('os dois chegam', 'horn', 0.5), ('mesmo clube', 'applause', 0.5),
    ('florença', 'bell', 0.6), ('dividem', 'swish', 0.5), ('beliche', 'thud', 0.6),
    ('no primeiro treino', 'whistle', 0.8), ('cruza', 'kick', 0.9), ('cabeceia', 'kick', 0.8),
    ('faz catorze', 'kick', 0.9), ('gols antes', 'cheer', 0.7), ('almoço', 'bell', 0.7),
    ('goleiro', 'swish', 0.6), ('fundo da rede', 'thud', 0.8), ('na quinta', 'whistle', 0.6),
    ('trezentos', 'applause', 0.8), ('prefeitura', 'horn', 0.6), ('pinta', 'swish', 0.7),
    ('ponte', 'bird', 0.7), ('da cidade', 'bell', 0.5), ('na décima', 'drumroll', 0.7),
    ('empatam', 'buzz', 0.4), ('melhor do mundo', 'camera', 0.8), ('e o troféu', 'ting', 0.6),
    ('seis meses', 'tick', 0.7), ('de cada um', 'camera', 0.6), ('e na despedida', 'bell', 0.6),
    ('noventa', 'applause', 0.9), ('levantam', 'drumroll', 0.6), ('a taça', 'camera', 0.9),
    ('cinquenta', 'applause', 1.0), ('compra', 'cash', 0.7), ('prédio', 'stamp', 0.7),
    ('guardar', 'slam', 0.5), ('e você', 'swish', 0.6), ('adversário', 'boing', 0.5),
    ('em campo', 'whistle', 0.7)):
    C.sfx(max(0.0, at(quando) - 0.04), nome, vol)

MUSIC = [(0, t_ch, 'sport'), (t_ch, at('no primeiro'), 'retro'), (at('no primeiro'), t_des, 'sport'), (t_des, at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]
F.main(C, MUSIC)
