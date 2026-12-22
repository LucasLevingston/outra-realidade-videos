"""Short #108: E se Messi tivesse nascido no Brasil? (2D flat, engine/py/flat2d.py). Personagens cartoon genéricos, sem escudo nem marca."""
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

SUBS = {'mil novecentos e oitenta e sete': '1987', 'dois mil e catorze': '2014', 'seis': '6', 'onze': '11', 'treze': '13', 'dezoito': '18', 'vinte e dois': '22',
        'número dez': 'Nº 10', 'camisa dez': 'CAMISA 10', 'por sete': 'POR 7'}
KEYS = ['MESSI', 'BRASIL', '1987', 'UBERABA', '6', '11', '13', '18', '22', 'GOLS', 'GUARDANAPO', 'CAMISA 10', 'SELEÇÃO', 'PARA', 'Nº 10', 'ESTÁTUA', 'PEQUENA', '2014', 'MARACANÃ',
        'POR 7', 'GOL', 'TÍTULO', 'COPAS', 'QUIETO', 'BAIXINHO', 'CALDO']
VA = ('#ffd23f', '#2fbf71', '#4a9be8', '#ffffff')

# ---------- elenco: caricaturas do Messi por idade (engine/py/elenco.py), sem escudo nem marca
import cenario as CN
F.CAST['menino'] = F.jogador('messi', 'crianca', shirt='#4a9be8', pants='#f4f0e8', descalco=True)      # descalço
F.CAST['jovem'] = F.jogador('messi', 'jovem', shirt='#2fbf71', pants='#3c3c5a', larg=0.86, alt=0.93, shoe='#1d1a26')
F.CAST['craque18'] = F.jogador('messi', 'jovem', shirt='#ffd23f', pants='#3a6fd0', trim='#1f7a45', meia='#f4f0e8', shoe='#ffffff')
F.CAST['craque'] = F.jogador('messi', 'adulto', shirt='#ffd23f', pants='#3a6fd0', trim='#1f7a45', meia='#f4f0e8')
F.CAST['estatua'] = F.jogador('messi', 'adulto', shirt='#b9b1a2', pants='#aaa294', pedra=True, tattoo=())
F.CAST['mamae'] = dict(skin='d', hair='bob', hc='#6a3d20', shirt='#ef6fa2', pants='#6a3a5a', shoe='#3a2a4a', cilios=True, roupa='vestido', estampa='flores', brinco='ouro', batom='#c8506a')
F.CAST['papai'] = dict(skin='b', hair='short', hc='#3a2616', shirt='#3a8dde', pants='#3c3c5a', shoe='#1d1a26', bigode=True, roupa='polo', sobr='grossa')
F.CAST['cida'] = dict(F.CAST['vo'], avental='#fff6e0')
F.CAST['vizinho'] = dict(F.CAST['p2'], rosto='crianca', larg=0.86)
F.CAST['vizinha'] = dict(F.CAST['p3'], rosto='crianca', larg=0.84)
F.CAST['dirigente'] = dict(skin='c', hair='calvo', hc='#9a96a8', shirt='#2a2a3a', pants='#2a2a3a', shoe='#1d1a26', glasses=True, roupa='terno', gravata='#2fbf71', bigode=True, rugas=True, larg=1.14)
F.CAST['tor1'] = dict(skin='c', hair='curly', hc='#1d1a26', shirt='#2fbf71', pants='#3c3c5a', shoe='#f4f0e8', estampa='listras', cor2='#ffd23f', sardas=True)
F.CAST['tor2'] = dict(skin='a', hair='bob', hc='#5a3018', shirt='#ffd23f', pants='#3a6fd0', shoe='#1d1a26', cilios=True, brinco='argola', trim='#2fbf71')
F.CAST['adv'] = dict(skin='b', hair='short', hc='#3a2616', shirt='#f4f0e8', pants='#2a2a3a', shoe='#1d1a26', roupa='uni', barba='rala', sobr='grossa')

def craque(cid, x, y, s, pose, face, who='craque', **k): return num(char(cid, who, x, y, s, pose, face, **k), cid, 10)

def bg_campinho(varal=False):
    g = F.gid('cp')
    b = (f'<defs>{F.grad(g, "#8ad4f6", "#e2f5fb")}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="180" cy="300" r="90" fill="#ffe36a"/>'
         f'<path d="M-40,1060 Q260,850 560,980 T1130,900 L1130,1300 L-40,1300Z" fill="#8cc98a" stroke="{OL}" stroke-width="5"/>'
         + ''.join(f'<rect x="{x}" y="{y}" width="120" height="110" fill="{c}" stroke="{OL}" stroke-width="5"/><path d="M{x - 12},{y + 4} L{x + 60},{y - 52} L{x + 132},{y + 4}Z" fill="#c9704a" stroke="{OL}" stroke-width="5"/>'
                   for x, y, c in ((40, 1010, '#ffd36a'), (190, 1040, '#ff9a86'), (900, 1000, '#8fd0c0')))
         + f'<rect x="0" y="1140" width="{W}" height="800" fill="#d08f56"/><rect x="0" y="1132" width="{W}" height="16" fill="#8cc98a" stroke="{OL}" stroke-width="4"/>'
         + ''.join(f'<ellipse cx="{(k * 217) % 1080}" cy="{1210 + (k * 97) % 680}" rx="{30 + k % 4 * 14}" ry="9" fill="#b87844" opacity=".7"/>' for k in range(22)))
    if varal:
        cl = ['#ffffff', '#ef6fa2', '#4a9be8', '#ffd23f', '#ffffff']
        b += (f'<rect x="60" y="960" width="22" height="560" fill="#8a5a3c" stroke="{OL}" stroke-width="5"/><rect x="1000" y="960" width="22" height="560" fill="#8a5a3c" stroke="{OL}" stroke-width="5"/>'
              f'<path d="M70,1000 Q540,1050 1010,1000" fill="none" stroke="{OL}" stroke-width="6"/>'
              + ''.join(f'<path d="M{x},1022 h120 v{170 + k % 2 * 60} q-60,18 -120,0Z" fill="{cl[k]}" stroke="{OL}" stroke-width="6"/><rect x="{x + 14}" y="1008" width="10" height="28" fill="#c98f5e" stroke="{OL}" stroke-width="3"/>' for k, x in enumerate((110, 250, 700, 850)))) 
    else:
        b += (f'<path d="M330,1330 V1030 H750 V1330" fill="none" stroke="{OL}" stroke-width="30" stroke-linejoin="round"/><path d="M330,1330 V1030 H750 V1330" fill="none" stroke="#a26b45" stroke-width="17" stroke-linejoin="round"/>')
    rng = F.np.random.default_rng(8)
    extra = CN.poste_fios(1046, 760, 1150) + CN.arvore(345, 1150, .95) + CN.arvore(790, 1140, .7, '#e8483a')
    extra += ''.join(CN.pessoa(x, y, 24, rng, c) for x, y, c in ((110, 1150, '#4a9be8'), (168, 1160, '#e8483a'), (900, 1150, '#2fbf71'), (965, 1162, '#ffd23f')))
    extra += ''.join(f'<path d="M{x},1190 v-96 M{x - 8},1140 h16" stroke="#8a5a3c" stroke-width="11"/>' for x in range(20, 1090, 64))
    extra += f'<path d="M0,1124 H{W}" stroke="#8a5a3c" stroke-width="8"/>'
    extra += CN.galinha(120, 1540, .9) + CN.galinha(975, 1500, .75) + CN.cachorro(860, 1440, .75)
    extra += ''.join(f'<ellipse cx="{x}" cy="{y}" rx="54" ry="30" fill="#3a3a4a" stroke="{OL}" stroke-width="6"/><ellipse cx="{x}" cy="{y - 8}" rx="28" ry="12" fill="#d08f56" stroke="{OL}" stroke-width="4"/>' for x, y in ((70, 1400), (1010, 1360)))
    extra += ''.join(f'<path d="M{x},{y} l5,-18 5,16 6,-12" fill="none" stroke="#6a8a3a" stroke-width="5" stroke-linecap="round"/>' for x, y in ((230, 1280), (640, 1250), (905, 1700), (60, 1760), (420, 1330), (760, 1350)))
    return F.svg(b + extra + CN.tag('campo'))

def bg_pastelaria():
    b = (f'<rect width="{W}" height="{H}" fill="#fff1d0"/>' + ''.join(f'<rect x="{x}" y="{y}" width="90" height="90" fill="{"#ffe0a0" if (x + y) // 90 % 2 else "#fff6e0"}" stroke="#e8cc90" stroke-width="3"/>' for x in range(0, W, 90) for y in range(900, 1440, 90))
         + f'<rect x="130" y="95" width="820" height="124" rx="24" fill="#e8483a" stroke="{OL}" stroke-width="8"/><text x="540" y="186" font-family="Pop" font-size="80" text-anchor="middle" fill="#ffd23f">PASTELARIA</text>'
         f'<rect x="60" y="960" width="230" height="300" rx="12" fill="#3a3a5a" stroke="{OL}" stroke-width="7"/>'
         + ''.join(f'<text x="80" y="{1020 + k * 58}" font-family="Pop" font-size="30" fill="#f4f0e8">{t}</text>' for k, t in enumerate(('PASTEL', 'QUEIJO 3,00', 'CARNE 3,50', 'CALDO 2,00')))
         + f'<rect x="800" y="1010" width="210" height="270" rx="20" fill="#2fbf71" stroke="{OL}" stroke-width="7"/><circle cx="905" cy="1100" r="52" fill="#e9e2d4" stroke="{OL}" stroke-width="7"/><path d="M880,1000 L860,880 M905,1000 L910,860 M930,1000 L960,890" stroke="{OL}" stroke-width="26" stroke-linecap="round"/><path d="M880,1000 L860,880 M905,1000 L910,860 M930,1000 L960,890" stroke="#b6d96a" stroke-width="15" stroke-linecap="round"/><text x="905" y="1230" font-family="Pop" font-size="34" text-anchor="middle" fill="#fff">CALDO</text>')
    rng = F.np.random.default_rng(4)
    b += ''.join(f'<rect x="{x}" y="640" width="330" height="16" rx="6" fill="#a26b45" stroke="{OL}" stroke-width="5"/>' for x in (20, 730))
    b += ''.join(f'<rect x="{x}" y="570" width="52" height="70" rx="12" fill="{c}" stroke="{OL}" stroke-width="5"/><rect x="{x + 8}" y="554" width="36" height="18" fill="#c9c9d6" stroke="{OL}" stroke-width="4"/>' for x, c in ((40, '#ffd23f'), (105, '#e8483a'), (170, '#2fbf71'), (255, '#ffb347'), (750, '#ef6fa2'), (825, '#ffd23f'), (900, '#8f6cc9'), (975, '#e8483a')))
    b += ''.join(f'<path d="M{x},0 V330" stroke="{OL}" stroke-width="6"/><path d="M{x - 58},390 Q{x},290 {x + 58},390Z" fill="#2fbf71" stroke="{OL}" stroke-width="6"/><circle cx="{x}" cy="396" r="17" fill="#fff3a0" stroke="{OL}" stroke-width="4"/>' for x in (75, 1005))
    b += ''.join(CN.pessoa(x, 1330, 40, rng, c, bracos=False) for x, c in ((390, '#4a9be8'), (545, '#8f6cc9'), (690, '#ffb347')))
    b += f'<rect x="300" y="1390" width="480" height="30" rx="8" fill="#a26b45" stroke="{OL}" stroke-width="6"/>'
    b += f'<rect x="330" y="1280" width="96" height="112" rx="14" fill="#fff" fill-opacity=".35" stroke="{OL}" stroke-width="5"/>' if False else ''
    b += ''.join(f'<path d="M{x},1388 q6,-40 46,-36 q38,4 34,36Z" fill="#e8a848" stroke="{OL}" stroke-width="5"/>' for x in (318, 420, 640, 700))
    b += CN.bandeirinhas(250, sag=30, n=16)
    return F.svg(b + CN.tag('vapor'))
def balcao():
    """balcão na frente dos personagens (sem desfoque: é onde fica o contrato)"""
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="-60" y="1660" width="1200" height="60" rx="14" fill="#f4f0e8" stroke="{OL}" stroke-width="8"/><rect x="-60" y="1716" width="1200" height="300" fill="#e8483a" stroke="{OL}" stroke-width="8"/>'
            + ''.join(f'<rect x="{x}" y="1720" width="60" height="300" fill="#ffd23f" opacity=".55"/>' for x in range(20, 1080, 160))
            + f'<ellipse cx="190" cy="1652" rx="110" ry="24" fill="#fff" stroke="{OL}" stroke-width="6"/>' + ''.join(f'<path d="M{x},1640 q10,-56 70,-50 q56,6 50,56Z" fill="#e8a848" stroke="{OL}" stroke-width="6"/>' for x in (100, 170))
            + f'<path d="M850,1540 h90 l-12,120 h-66Z" fill="#c6dc6a" stroke="{OL}" stroke-width="7"/><path d="M905,1540 l24,-60" stroke="#e8483a" stroke-width="10"/></svg>')
def guardanapo():
    ln = ''.join(f'<rect x="60" y="{y}" width="{w}" height="12" rx="6" fill="#6b6890"/>' for y, w in ((150, 380), (188, 330), (226, 400), (264, 260)))
    return (f'<svg viewBox="0 0 520 480" width="560" height="517" style="display:block"><path d="M14,20 L500,10 L510,462 L24,470Z" fill="#fffdf6" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M14,20 L500,10 L510,462 L24,470Z" fill="none" stroke="#d8d0bc" stroke-width="4" stroke-dasharray="4 14" transform="translate(13 12) scale(.95)"/>'
            f'<text x="262" y="112" font-family="Pop" font-size="68" text-anchor="middle" fill="{OL}">CONTRATO</text>{ln}'
            f'<path d="M70,380 q30,-60 50,0 t50,-10 t60,6 t50,-14" fill="none" stroke="#3a6fd0" stroke-width="9" stroke-linecap="round"/><rect x="60" y="402" width="250" height="6" fill="{OL}"/></svg>')
MANCHA = f'<svg viewBox="0 0 200 200" width="210" height="210"><path d="M100,20 Q160,10 176,70 Q200,130 140,166 Q90,196 44,156 Q4,110 34,60 Q56,24 100,20Z" fill="#a8bf3a" opacity=".72"/><circle cx="184" cy="34" r="12" fill="#a8bf3a" opacity=".72"/><circle cx="14" cy="176" r="9" fill="#a8bf3a" opacity=".72"/></svg>'
PAO = (f'<svg viewBox="0 0 220 130" width="230" height="136"><path d="M50,14 V116" stroke="{OL}" stroke-width="50" stroke-linecap="round"/><path d="M50,14 V116" stroke="#e0a050" stroke-width="36" stroke-linecap="round"/>'
       f'<ellipse cx="145" cy="65" rx="46" ry="42" fill="none" stroke="{OL}" stroke-width="46"/><ellipse cx="145" cy="65" rx="46" ry="42" fill="none" stroke="#e0a050" stroke-width="32"/>'
       f'<path d="M42,34 l16,8 M42,62 l16,8 M42,90 l16,8 M112,34 l14,14 M168,30 l8,16 M170,94 l10,-14" stroke="{OL}" stroke-width="5" stroke-linecap="round"/></svg>')
def escola_svg():
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="150" y="1080" width="780" height="450" fill="#ffd98a" stroke="{OL}" stroke-width="8"/><path d="M110,1085 L540,960 L970,1085Z" fill="#c9704a" stroke="{OL}" stroke-width="8"/>'
            + ''.join(f'<rect x="{x}" y="1200" width="120" height="120" rx="8" fill="#c6eefc" stroke="{OL}" stroke-width="7"/><path d="M{x + 60},1200 v120 M{x},1260 h120" stroke="{OL}" stroke-width="5"/>' for x in (200, 760))
            + f'<rect x="440" y="1230" width="200" height="300" fill="#7a5138" stroke="{OL}" stroke-width="8"/><path d="M540,1230 v300" stroke="{OL}" stroke-width="6"/><rect x="410" y="1100" width="260" height="76" rx="12" fill="#3a6fd0" stroke="{OL}" stroke-width="6"/><text x="540" y="1156" font-family="Pop" font-size="50" text-anchor="middle" fill="#fff">ESCOLA</text></svg>')
def bg_praca():
    v = bg_vila('day', igreja=False)
    ped = (f'<rect x="330" y="1130" width="420" height="330" fill="#d8d0c0" stroke="{OL}" stroke-width="8"/><rect x="290" y="1090" width="500" height="54" rx="8" fill="#e9e2d4" stroke="{OL}" stroke-width="8"/><rect x="270" y="1450" width="540" height="60" rx="8" fill="#e9e2d4" stroke="{OL}" stroke-width="8"/>'
           f'<rect x="670" y="1148" width="76" height="300" fill="#14101c" opacity=".12"/><rect x="400" y="1200" width="280" height="120" rx="10" fill="#c9a03a" stroke="{OL}" stroke-width="6"/><text x="540" y="1282" font-family="Pop" font-size="64" text-anchor="middle" fill="{OL}">O 10</text>')
    rng = F.np.random.default_rng(6)
    ped += ''.join(CN.arvore(x, 1530, .9, '#e8483a') for x in (75, 1010))
    ped += ''.join(CN.pessoa(x, y, 27, rng, c) for x, y, c in ((185, 1430, '#4a9be8'), (250, 1452, '#ffd23f'), (838, 1446, '#e8483a'), (905, 1428, '#2fbf71')))
    ped += ''.join(CN.vaso(x, 1512, 1.2, c) for x, c in ((320, '#ef6fa2'), (400, '#ffd23f'), (680, '#e8483a'), (760, '#ef6fa2')))
    ped += ''.join(f'<ellipse cx="{x}" cy="{y}" rx="20" ry="13" fill="#9aa3b8" stroke="{OL}" stroke-width="4"/><circle cx="{x + 17}" cy="{y - 13}" r="9" fill="#9aa3b8" stroke="{OL}" stroke-width="4"/><path d="M{x + 25},{y - 13} l10,4 -10,3Z" fill="#ffb02e"/>' for x, y in ((150, 1640), (232, 1700), (860, 1660), (935, 1610), (560, 1500)))
    return v + f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{ped}</svg>'
REGUA = (f'<svg viewBox="0 0 90 820" width="90" height="820"><path d="M45,12 V808 M12,12 H78 M12,808 H78" stroke="{OL}" stroke-width="20" stroke-linecap="round"/><path d="M45,12 V808 M12,12 H78 M12,808 H78" stroke="#ffd23f" stroke-width="10" stroke-linecap="round"/>'
         + ''.join(f'<path d="M45,{y} h20" stroke="#ffd23f" stroke-width="8"/>' for y in range(60, 800, 46)) + '</svg>')

def gancho(t0, t1, first=True):
    cid = 's1' if first else 's99'; sid = 'g1' if first else 'g9'
    C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#2fbf71'), [confete(sid, t0, t1, 22, VA), craque(cid, 540, 1930, 1.15, 'up', 'laugh')], cam='push', amount=0.07, whoosh=not first, amb='stadium')
    C.life(cid, t0, t1)
    C.add(ball(190), t0, t1, x=150, y=240, rot=-10, anim='none' if first else 'pop', sound=None)
    C.add(trophy(190), t0, t1, x=740, y=200, rot=8, anim='none' if first else 'pop', sound=None)
    cen(tilt('BRASILEIRO?', 118), at('nascido no brasil') if first else t0 + 0.05, t1, 560, rot=-6, sound='pop' if first else None)

# 1 GANCHO
t_mil = at('em mil novecentos')
gancho(0, t_mil)
C.sfx(0.0, 'riser', 0.5); C.flash(at('brasil')); C.sfx(at('brasil') + 0.1, 'cheer', 0.6); C.sfx(at('messi'), 'sparkle', 0.5)

# 1987 (sépia): o pai corre pela rua
t0, t1 = t_mil, at('nasce em uberaba')
C.scene(t0, t1, bg_vila('sepia', igreja=False), [char('s2z', 'papai', 540, 1880, 1.05, 'run', 'surprise')], cam='panL', amb='street', dust=10)
C.life('s2z', t0, t1, bob=22); C.tween('#s2z', {'x': -230}, {'x': 200, 'duration': round(t1 - t0, 3), 'ease': 'none'}, t0)
cen(pillv('ANO', '1987', 150), at('mil novecentos'), t1, 210, sound='tick')
cen(tilt('CORRE, PAPAI!', 88, '#fff'), at('oitenta'), t1, 500, rot=-5, sound='boing')

# nascimento em Uberaba
t0, t1 = at('nasce em uberaba'), at('o menino mais')
C.scene(t0, t1, bg_vila('sepia'), [char('s2m', 'mamae', 330, 1880, 0.92, 'hug', 'happy'), char('s2p', 'papai', 760, 1880, 0.95, 'up', 'laugh'),
        pos(f'<svg viewBox="0 0 160 110" width="190" height="130"><path d="M20,60 Q20,14 80,14 Q150,14 146,60 Q140,100 80,100 Q24,100 20,60Z" fill="#fff" stroke="{OL}" stroke-width="7"/><circle cx="52" cy="54" r="30" fill="#f2c49b" stroke="{OL}" stroke-width="6"/><path d="M40,54 h8 M58,54 h8 M46,68 q6,5 12,0" stroke="{OL}" stroke-width="4" fill="none" stroke-linecap="round"/></svg>', 238, 1500)],
        cam='panR', amb='street', dust=10)
C.life('s2m', t0, t1); C.life('s2p', t0, t1)
cen(tilt('UBERABA · MG', 104, '#fff'), at('uberaba'), t1, 240, rot=-4, sound='pop')
cen(tilt('NASCEU!', 110), at('interior'), t1, 450, rot=4, sound='sparkle', vol=0.6)

# o mais baixinho e mais quieto da rua
t0, t1 = at('o menino mais'), at('aos seis')
C.scene(t0, t1, bg_vila('sepia', igreja=False), [char('s3a', 'vizinho', 210, 1840, 0.92, 'hip', 'happy'), char('s3b', 'vizinha', 880, 1840, 0.95, 'hang', 'happy'), char('s3', 'menino', 540, 1880, 0.66, 'hang', 'neutral'),
        pos(ball(86), 640, 1790, 's3ball')], cam='push', amount=0.12, origin='50% 80%', amb='street', dust=8)
for c in ('s3a', 's3b', 's3'): C.life(c, t0, t1)
quica('s3ball', t0, t1, 60, 0.4)
cen(pillv('O MENINO', 'MAIS BAIXINHO', 88), at('baixinho'), t1, 260, sound='boing')
cen(tilt('E MAIS QUIETO', 80, '#fff'), at('quieto'), t1, 520, rot=-4, sound='pop')
C.add('<div class="ring" style="width:330px;height:480px"></div>', at('baixinho') + 0.35, t1, x=363, y=1390, sound='ting', vol=0.5)

# 2 ACONTECIMENTOS — 6 anos, descalço no campinho
t0, t1 = at('aos seis'), at('dribla onze')
C.scene(t0, t1, bg_campinho(), [char('s4', 'menino', 500, 1800, 1.0, 'run', 'happy'), pos(ball(120), 690, 1690, 's4ball')], cam='panL', amb='street', dust=8, dust_col='#ffe0b0')
C.life('s4', t0, t1, bob=18); quica('s4ball', t0, t1, 150, 0.3)
cen(pillv('IDADE', '6 ANOS', 110), t0 + 0.1, t1, 190, sound='pop')
cen(tilt('DESCALÇO', 92), at('descalço'), t1, 470, rot=-6, sound='boing')
C.add('<div class="ring" style="width:260px;height:110px"></div>', at('campinho'), t1, x=370, y=1750, sound='ting', vol=0.5)

# dribla onze
t0, t1 = at('dribla onze'), at('a vizinha')
C.scene(t0, t1, bg_campinho(), [char('s5a', 'vizinho', 150, 1720, 0.72, 'shrug', 'surprise'), char('s5b', 'vizinha', 930, 1720, 0.72, 'shrug', 'worried'), char('s5', 'menino', 540, 1890, 1.0, 'run', 'laugh'), pos(ball(120), 730, 1780, 's5ball')],
        cam='push', amount=0.1, amb='street', dust=8, dust_col='#ffe0b0')
C.life('s5', t0, t1, bob=20); C.life('s5a', t0, t1); C.life('s5b', t0, t1); quica('s5ball', t0, t1, 90, 0.22)
C.tween('#s5', {'x': -100}, {'x': 90, 'duration': round((t1 - t0) / 2, 3), 'repeat': 1, 'yoyo': True, 'ease': 'sine.inOut'}, t0)
contador([str(k) for k in range(1, 12)], t0 + 0.1, t1, end('meninos'), 'DRIBLES', 230, 170)
cen(tilt('SEGUIDOS!', 88), at('seguidos'), t1, 560, rot=-5, sound='boing')

# dona Cida conta os gols
t0, t1 = at('a vizinha'), at('aos treze')
C.scene(t0, t1, bg_campinho(varal=True), [char('s6', 'cida', 540, 1900, 1.08, 'point', 'surprise')], cam='drama', rot=1.5, amount=0.05, amb='street', dust=6)
C.life('s6', t0, t1)
cen(tilt('DONA CIDA', 84, '#fff'), at('dona cida'), t1, 150, rot=-4, sound='pop')
C.add(card('x', 'ROUPA', 'NO CESTO'), at('estender'), t1, x=110, y=330, rot=-6, sound='buzz', vol=0.4)
contador(['45', '46', '47'], at('contar'), t1, end('gols'), 'GOLS HOJE', 640, 100)
C.add(f'<div class="card">{ball(110)}<div>+1 GOL</div><div class="s" style="color:#2fa86a">DE NOVO</div></div>', at('pra contar'), t1, x=700, y=330, rot=6, sound='sparkle')

# 13 anos: clube corre pra assinar
t0, t1 = at('aos treze'), at('o contrato')
C.scene(t0, t1, bg_pastelaria(), [char('s7', 'jovem', 330, 1880, 0.86, 'hang', 'neutral'), char('s7b', 'dirigente', 760, 1900, 1.0, 'point', 'happy', flip=True), balcao()], cam='push', amount=0.08, amb='room', dust=6)
C.life('s7', t0, t1); C.life('s7b', t0, t1, bob=14)
cen(pillv('IDADE', '13 ANOS', 110), t0 + 0.1, t1, 262, sound='pop')
cen(tilt('CLUBE CORRENDO!', 80), at('corre'), t1, 490, rot=-5, sound='whoosh')
cen(tilt('ASSINA AQUI', 72, '#fff'), at('assinar'), t1, 650, rot=3, sound='typing', vol=0.6)

# guardanapo
t0, t1 = at('o contrato'), at('aos dezoito')
C.scene(t0, t1, bg_pastelaria(), [char('s8', 'jovem', 540, 1900, 1.0, 'up', 'happy'), balcao()], cam='push', amount=0.12, origin='50% 25%', amb='room')
C.life('s8', t0, t1)
cen(guardanapo(), at('contrato'), t1, 262, rot=-3, anim='up', sound='typing')
C.sfx(at('guardanapo'), 'ting', 0.7)
C.add(MANCHA, at('mancha'), t1, x=590, y=500, rot=12, anim='stamp', sound='thud', vol=0.5)
C.add(tilt('CALDO DE CANA', 60), at('caldo'), t1, x=70, y=712, rot=-5, sound='pop')
C.sfx(at('e tudo'), 'boing', 0.6)

# 18 anos: camisa dez da Seleção
t0, t1 = at('aos dezoito'), at('e em dia')
C.scene(t0, t1, bg_estadio('day', VA), [craque('s9', 540, 1900, 1.12, 'hip', 'happy', who='craque18')], cam='push', amount=0.1, amb='stadium')
C.life('s9', t0, t1); C.sfx(t0 + 0.1, 'cheer', 0.7)
cen(pillv('IDADE', '18 ANOS', 110), t0 + 0.1, t1, 190, sound='pop')
cen(tilt('CAMISA 10', 120), at('camisa'), t1, 440, rot=-5, sound='ting')
cen(tilt('DA SELEÇÃO', 80, '#fff'), at('da seleção'), t1, 640, rot=-5, sound='pop')

# o país para: escola fechada
t0, t1 = at('e em dia'), at('e padaria')
C.scene(t0, t1, bg_vila('day', igreja=False) + escola_svg() + bunting(985, VA), [char('s10a', 'tor1', 290, 1910, 0.92, 'up', 'laugh'), char('s10b', 'tor2', 790, 1910, 0.92, 'cheer', 'laugh')], cam='panR', amb='street')
C.life('s10a', t0, t1, bob=22); C.life('s10b', t0, t1, bob=18); C.sfx(t0 + 0.2, 'crowd', 0.6)
cen(tilt('DIA DE JOGO', 92, '#fff'), at('dia de jogo'), t1, 170, rot=-4, sound='pop')
cen(pillv('O PAÍS INTEIRO', 'PAROU', 120), at('para', 2), t1, 340, sound='thud')
cen('<div class="stamp" style="font-size:92px">FECHADA</div>', at('fechada'), t1, 620, anim='stamp', rot=-7, sound='thud', vol=0.6)

# padaria: pão nº 10
t0, t1 = at('e padaria'), at('aos vinte')
C.scene(t0, t1, F.bg_city('day', 5) + pos(F.bakery_svg(1.0), 0, 1000), [char('s11', 'beto', 540, 1910, 0.98, 'up', 'laugh')], cam='push', amount=0.08, amb='street')
C.life('s11', t0, t1, bob=16)
cen(f'<div style="background:#fff;border:8px solid {OL};border-radius:36px;padding:34px 60px;box-shadow:0 10px 0 rgba(20,16,28,.3)">{PAO.replace("230", "430").replace("136", "254")}</div>', at('pão'), t1, 210, rot=-4, sound='pop')
cen(pillv('SAINDO DO FORNO', 'PÃO Nº 10', 92), at('número dez'), t1, 610, sound='ting')
C.sfx(at('formato'), 'coin', 0.5)

# 22 anos: estátua de 18 metros
t0, t1 = at('aos vinte'), at('mesmo assim')
C.scene(t0, t1, bg_praca(), [num(char('s12', 'estatua', 540, 1100, 1.0, 'up', 'happy'), 's12', 10, '#6f685c')], cam='pull', amount=0.16, origin='50% 60%', amb='street', shake=(at('estátua'),))
cen(tilt('22 ANOS', 90, '#fff'), t0 + 0.1, t1, 110, rot=-4, sound='pop')
C.add(REGUA, at('dezoito', 2), t1, x=110, y=300, anim='up', sound='tick')
C.add(pillv('ALTURA', '18 METROS', 76), at('metros'), t1, x=300, y=1580, rot=-4, sound='ting')

# todo mundo acha pequena
t0, t1 = at('mesmo assim'), at('e na final')
C.scene(t0, t1, bg_praca(), [num(char('s13e', 'estatua', 540, 1100, 1.0, 'up', 'happy'), 's13e', 10, '#6f685c'), char('s13a', 'cida', 270, 1900, 0.8, 'shrug', 'worried'), char('s13b', 'p2', 810, 1900, 0.8, 'hip', 'worried')], cam='push', amount=0.08, amb='street')
C.life('s13a', t0, t1); C.life('s13b', t0, t1); C.sfx(at('todo mundo'), 'crowd', 0.5)
C.add(tilt('HMMM…', 70, '#fff'), at('reclama'), t1, x=110, y=1100, rot=-7, sound='pop')
cen(tilt('FICOU PEQUENA!', 96), at('ficou pequena'), t1, 170, rot=-5, sound='boing')

# FATO MAIS FORTE — final de 2014, Maracanã lotado
t0, t1 = at('e na final'), at('ele pega')
t_fin = t0
C.scene(t0, t1, bg_estadio('night', VA), [craque('s14', 540, 1900, 1.0, 'hip', 'neutral'), pos(ball(120), 700, 1720)], cam='pull', amount=0.14, amb='stadium', trans='cut', beams=fachos(), dust=10)
C.life('s14', t0, t1); C.sfx(t0 + 0.1, 'crowd', 0.8)
cen(pillv('FINAL', '2014', 140), at('final'), t1, 190, sound='ting')
cen(tilt('MARACANÃ LOTADO', 84, '#fff'), at('maracanã'), t1, 500, rot=-4, sound='cheer')

# passa por sete
t0, t1 = at('ele pega'), at('e no último')
C.scene(t0, t1, bg_estadio('night', VA, 5), [char('s15a', 'adv', 150, 1700, 0.74, 'shrug', 'surprise'), char('s15b', 'adv', 930, 1700, 0.74, 'shrug', 'worried'), craque('s15', 540, 1900, 1.05, 'run', 'happy'), pos(ball(120), 740, 1790, 's15ball')],
        cam='push', amount=0.12, amb='stadium', beams=fachos())
C.life('s15', t0, t1, bob=20); C.life('s15a', t0, t1); C.life('s15b', t0, t1); quica('s15ball', t0, t1, 70, 0.2)
C.tween('#s15', {'x': -100}, {'x': 90, 'duration': round((t1 - t0) / 2, 3), 'repeat': 1, 'yoyo': True, 'ease': 'sine.inOut'}, t0)
cen(tilt('DO MEIO DO CAMPO', 78, '#fff'), at('meio do campo'), at('passa'), 220, rot=-4, sound='whoosh')
contador([str(k) for k in range(1, 8)], at('passa'), t1, end('sete', 2), 'DRIBLES', 230, 170)

# último minuto: silêncio e gol
t0, tg = at('e no último'), at('faz o gol')
t1 = at('e você')
C.scene(t0, tg, bg_estadio('night', VA, 5), [craque('s16', 540, 2330, 1.75, 'hang', 'neutral')], cam='drama', rot=3, amount=0.09, trans='cut', beams=fachos(), dust=12)
C.life('s16', t0, tg, bob=4)
cen(f'<div style="background:#22213a;color:#ffd23f;border:8px solid #f4f0e8;border-radius:36px;font-size:190px;line-height:1.2;padding:0 60px">90\'</div>', at('último'), tg, 260, sound='tick')
C.silence(tg, 0.6); C.sfx(tg - 1.3, 'riser', 0.5)
C.scene(tg, t1, bg_estadio('night', VA, 5), [confete('gol', tg, t1, 34, VA), craque('s17', 540, 1910, 1.15, 'up', 'laugh')], cam='push', amount=0.1, trans='cut', shake=(tg + 0.05,), amb='stadium', beams=fachos())
C.life('s17', tg, t1, bob=26); C.flash(tg); C.sfx(tg + 0.1, 'cheer', 1.0); C.sfx(at('título'), 'chime', 0.7)
cen(tilt('GOOOL!', 210), tg, t1, 230, rot=-6, sound='sparkle')
cen(pillv('É DO BRASIL', 'CAMPEÃO', 110), at('título'), t1, 560, sound='ting')

# 3 PERGUNTA FINAL
t0, t1 = at('e você'), END + 0.08
C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#2fbf71'), [craque('s18', 540, 2330, 1.75, 'point', 'happy')], cam='push', amount=0.06)
C.life('s18', t0, t1); C.sfx(t0 + 0.05, 'notif', 0.8)
cen(tilt('E VOCÊ?', 130), at('você'), t1, 130, rot=-6, sound='sparkle')
for k in range(5): C.add(trophy(130), at('acha') + 0.16 * k, t1, x=130 + 170 * k, y=640, rot=-6 + 3 * k, sound='pop', vol=0.4)
C.add(bubble('COMENTA AÍ', 'O BRASIL TERIA QUANTAS COPAS?', '#2fa86a', 62), at('quantas'), t1, x=110, y=360, anim='up', sound='pop')
gancho(t1, TOTAL, first=False)

legenda(SUBS, KEYS)
# ---------- efeitos ligados a cada acontecimento
for quando, nome, vol in (
    ('e se', 'whistle', .7), ('messi', 'applause', .7), ('brasil', 'drumroll', .5),
    ('em mil novecentos', 'bell', .6), ('uberaba', 'bird', .7), ('nasce em uberaba', 'baby', .8), ('interior', 'bell', .5),
    ('o menino mais', 'swish', .5), ('da rua', 'dog', .6),
    ('aos seis', 'whistle', .5), ('joga', 'kick', .9), ('campinho', 'chicken', .6), ('dribla onze', 'swish', .8), ('onze', 'kick', .8), ('meninos', 'swish', .7), ('seguidos', 'applause', .7),
    ('a vizinha', 'chicken', .5), ('estender', 'swish', .6), ('contar', 'kick', .8), ('gols', 'cheer', .7),
    ('aos treze', 'slam', .5), ('corre', 'horn', .6), ('assinar', 'camera', .8), ('o contrato', 'camera', .7), ('pastelaria', 'stamp', .8),
    ('aos dezoito', 'whistle', .7), ('camisa', 'applause', .8), ('em dia', 'drumroll', .6), ('fechada', 'slam', .8), ('e padaria', 'bell', .5), ('formato', 'cash', .5),
    ('aos vinte', 'bell', .7), ('metros', 'camera', .8), ('mesmo assim', 'bird', .7), ('pequena', 'wrong', .5),
    ('e na final', 'whistle', .9), ('maracanã', 'applause', 1.0), ('lotado', 'drumroll', .7), ('pega', 'kick', .9), ('passa', 'swish', .8), ('sete', 'kick', .8),
    ('faz o gol', 'kick', 1.0), ('título', 'applause', 1.0), ('e você', 'swish', .6), ('amarelo', 'camera', .7), ('copas', 'cheer', .8)):
    C.sfx(max(0.0, at(quando) - 0.04), nome, vol)

MUSIC = [(0, t_mil, 'sport'), (t_mil, at('aos dezoito'), 'day'), (at('aos dezoito'), t_fin, 'sport'), (t_fin, at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]
F.main(C, MUSIC)
