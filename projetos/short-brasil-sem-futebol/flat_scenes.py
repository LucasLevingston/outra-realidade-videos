"""Short #111: E se o Brasil não fosse conhecido como o país do futebol? (2D flat, engine/py/flat2d.py). Na história, o esporte nacional é a peteca; protagonista Jussara, de Belém do Pará."""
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

SUBS = {'sete': '7', 'duzentos': '200', 'quinze': '15', 'cem milhões': '100 MILHÕES', 'vinte': '20', 'três': '3', 'décima': '10ª', 'dois': '2'}
KEYS = ['BRASIL', 'FUTEBOL', 'PETECA', 'BELÉM', 'MATERNIDADE', 'JUSSARA', '7', '200', '15', 'SELEÇÃO', 'FECHA', '100 MILHÕES', 'TELEVISÃO', '20', 'DOURADA', 'BICICLETA', 'BOLA', 'ENFEITE', 'AVÓ',
        'FINAL', 'MUNDIAL', '3', '10ª', 'TAÇA', 'ARQUIBANCADA', 'RUA', 'REDE']
VA = ('#ffd23f', '#2fbf71', '#4a9be8', '#ffffff')

# ---------- elenco
# elenco desenhado em engine/py/elenco.py: Jussara (7 anos na rua de casa; depois adolescente/adulta) e vizinhança
import cenario as CN
F.CAST['jussara'] = dict(skin='a', hair='trancas', hc='#1d1a26', hs='#5a3a4a', shirt='#ef6fa2', pants='#3a6fd0', shoe='#ffffff', cilios=True, sardas=True, brinco='ouro', larg=0.9, roupa='camiseta', estampa='flores', cor2='#fff4a8')
F.CAST['jussara_mini'] = dict(F.CAST['jussara'], rosto='crianca', nariz='botao', larg=0.82, alt=0.95)
F.CAST['jussara_br'] = dict(F.CAST['jussara'], shirt='#ffd23f', roupa='uni', estampa=None, trim='#2fbf71', meia='#f4f0e8', faixa='#2fbf71', shoe='#4a9be8')   # mesma menina, camisa da seleção
F.CAST['enfermeira'] = dict(skin='c', hair='bun', hc='#1d1a26', shirt='#ffffff', pants='#c6eefc', shoe='#ffffff', cilios=True, roupa='polo', brinco='perola', lenco='#c6eefc', batom='#b8506a')
F.CAST['garoto'] = dict(skin='b', hair='curly', hc='#3a2616', shirt='#ffb347', pants='#3c3c5a', shoe='#1d1a26', rosto='crianca', nariz='botao', sardas=True, larg=0.86, estampa='listras', cor2='#f4f0e8')
F.CAST['rival'] = dict(skin='d', hair='mohawk', hc='#e0b040', shirt='#e8483a', pants='#2a2a3a', shoe='#1d1a26', roupa='uni', barba='rala', sobr='grossa', larg=1.12)
def JU(cid, x, y, s, pose, face, br=False, **k):
    c = char(cid, 'jussara_br' if br else ('jussara_mini' if cid in ('s4', 's5', 's6') else 'jussara'), x, y, s, pose, face, **k)
    return num(c, cid, 7) if br else c

def peteca(size=150, id_=''):
    pen = ''.join(f'<path d="M50,92 Q{50 + dx * .5 - 13},50 {50 + dx},{6 + abs(dx) * .35} Q{50 + dx * .5 + 15},52 50,92Z" fill="{c}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>' for dx, c in ((-36, '#4a9be8'), (36, '#e8483a'), (-13, '#2fbf71'), (14, '#ffd23f')))
    return (f'<svg {f"""id="{id_}" """ if id_ else ""}viewBox="0 0 100 140" width="{size}" height="{size * 1.4:.0f}" style="display:block;overflow:visible">{pen}<path d="M16,96 H84 Q86,130 50,133 Q14,130 16,96Z" fill="#f4c542" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="12" y="84" width="76" height="17" rx="8" fill="#8a4a2a" stroke="{OL}" stroke-width="6"/><path d="M66,102 H81 Q82,124 56,130 Q68,118 66,102Z" fill="#14101c" opacity=".18"/></svg>')
def sobe(id_, t0, t1, h=300, d=0.42):
    """peteca subindo e descendo (tapa a tapa)"""
    C.tween('#' + id_, {'y': 0, 'rotation': -10}, {'y': -h, 'rotation': 14, 'duration': d, 'repeat': max(1, int((t1 - t0) / d)), 'yoyo': True, 'ease': 'power2.out'}, t0)
def tapas(t0, t1, d=0.84, vol=0.3):
    t = t0
    while t < t1 - 0.1: C.sfx(t, 'pop', vol); t += d

def bg_maternidade():
    b = f'<rect width="{W}" height="{H}" fill="#d9f0f2"/><rect y="1100" width="{W}" height="280" fill="#b8e0e2"/><rect y="1380" width="{W}" height="540" fill="#e9e2d4"/><rect y="1370" width="{W}" height="22" fill="#fff" stroke="{OL}" stroke-width="4"/>'
    b += ''.join(f'<path d="M0,{y} H{W}" stroke="{OL}" stroke-width="4" opacity=".15"/>' for y in (1500, 1640, 1800))
    b += f'<rect x="230" y="960" width="620" height="100" rx="18" fill="#ef6fa2" stroke="{OL}" stroke-width="7"/><text x="540" y="1032" font-family="Pop" font-size="62" text-anchor="middle" fill="#fff">MATERNIDADE</text>'
    return F.svg(b) + maternidade_extra()
def maternidade_extra():
    b = CN.bandeirinhas(300, cores=('#ef6fa2', '#4a9be8', '#ffd23f'), sag=50, n=16)
    b += ''.join(f'<path d="M{x},{y + 72} q-16,60 8,130" fill="none" stroke="{OL}" stroke-width="4"/><ellipse cx="{x}" cy="{y}" rx="54" ry="70" fill="{c}" stroke="{OL}" stroke-width="6"/><ellipse cx="{x - 18}" cy="{y - 24}" rx="10" ry="20" fill="#fff" opacity=".6"/>' for x, y, c in ((90, 620, '#ef6fa2'), (180, 700, '#ffd23f'), (990, 640, '#4a9be8'), (900, 720, '#2fbf71')))
    b += f'<rect x="380" y="500" width="320" height="300" rx="12" fill="#a8dcf0" stroke="{OL}" stroke-width="9"/><path d="M540,500 v300 M380,650 h320" stroke="{OL}" stroke-width="7"/>' + CN.arvore(470, 800, .55)
    b += CN.vaso(120, 1100, 1.8, '#ef6fa2') + CN.vaso(960, 1100, 1.8, '#ffd23f')
    return F.svg(b + CN.tag('interior'))
def bercinho(x, y, c, id_):
    return pos(f'<svg viewBox="0 0 260 260" width="260" height="260" style="overflow:visible"><rect x="24" y="180" width="16" height="70" fill="{OL}"/><rect x="220" y="180" width="16" height="70" fill="{OL}"/>'
               f'<circle cx="130" cy="82" r="56" fill="{c}" stroke="{OL}" stroke-width="7"/><path d="M104,80 h16 M140,80 h16" stroke="{OL}" stroke-width="7" stroke-linecap="round"/><path d="M116,102 q14,12 28,0" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/><path d="M126,26 q16,-22 22,4" fill="none" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
               f'<path d="M60,190 Q60,128 130,128 Q200,128 200,190Z" fill="#fff" stroke="{OL}" stroke-width="7"/><rect x="10" y="150" width="240" height="70" rx="16" fill="#8fd0c0" fill-opacity=".9" stroke="{OL}" stroke-width="7"/></svg>'
               + pos(peteca(76, id_), 186, 26), x, y)
def bg_rua_belem():
    """rua de casas coloridas com mangueiras (Belém), sem igreja"""
    v = bg_vila('day', igreja=False)
    m = ''.join(f'<rect x="{x - 22}" y="1050" width="44" height="450" fill="#7a5138" stroke="{OL}" stroke-width="6"/>' + ''.join(f'<circle cx="{x + dx}" cy="{1010 + dy}" r="{r}" fill="#3f8f55" stroke="{OL}" stroke-width="6"/>' for dx, dy, r in ((-80, 30, 84), (80, 30, 84), (0, -30, 100)))
                + f'<circle cx="{x}" cy="1030" r="92" fill="#3f8f55"/>' + ''.join(f'<ellipse cx="{x + dx}" cy="{1040 + dy}" rx="15" ry="20" fill="#ffb347" stroke="{OL}" stroke-width="4"/>' for dx, dy in ((-90, 40), (-30, -20), (50, 30), (100, 0))) for x in (90, 1000))
    rng = F.np.random.default_rng(41)
    m += ''.join(CN.pessoa(x, y, 26, rng, c) for x, y, c in ((330, 1424, '#ffd23f'), (392, 1436, '#2fbf71'), (760, 1426, '#4a9be8')))
    m += f'<path d="M820,1450 h150 l-14,62 h-122Z" fill="#6a3a8a" stroke="{OL}" stroke-width="6"/><rect x="826" y="1400" width="138" height="52" rx="8" fill="#fff6e0" stroke="{OL}" stroke-width="5"/><text x="895" y="1438" font-family="Pop" font-size="34" text-anchor="middle" fill="#6a3a8a">AÇAÍ</text><circle cx="848" cy="1520" r="18" fill="{OL}"/><circle cx="944" cy="1520" r="18" fill="{OL}"/>'
    return v + F.svg(m + CN.tag('campo')).replace(CN.tag('campo'), CN.tag('ceu'))
def rede_pesca():
    xs = range(120, 961, 60)
    net = ''.join(f'<path d="M{x},1330 l60,60 M{x + 60},1330 l-60,60 M{x},1390 l60,60 M{x + 60},1390 l-60,60 M{x},1450 l60,60 M{x + 60},1450 l-60,60" stroke="#f4f0e8" stroke-width="6"/>' for x in xs if x < 960)
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="96" y="1050" width="30" height="560" rx="8" fill="#8a7f9a" stroke="{OL}" stroke-width="6"/><rect x="954" y="1050" width="30" height="560" rx="8" fill="#8a7f9a" stroke="{OL}" stroke-width="6"/>'
            f'{net}<path d="M112,1326 Q540,1346 968,1326 M112,1512 Q540,1530 968,1512" fill="none" stroke="{OL}" stroke-width="9"/>' + ''.join(f'<circle cx="{x}" cy="1332" r="13" fill="#e8483a" stroke="{OL}" stroke-width="4"/>' for x in range(170, 960, 124)) + '</svg>')
def lojas():
    out = ''
    for x, c, n in ((40, '#ff9a86', 'AÇAÍ'), (380, '#8fd0c0', 'SAPATOS'), (720, '#ffd36a', 'MERCADO')):
        out += (f'<rect x="{x}" y="1030" width="320" height="490" fill="{c}" stroke="{OL}" stroke-width="7"/><rect x="{x + 20}" y="1050" width="280" height="76" rx="10" fill="#22213a" stroke="{OL}" stroke-width="6"/><text x="{x + 160}" y="1106" font-family="Pop" font-size="48" text-anchor="middle" fill="#ffd23f">{n}</text>'
                f'<rect x="{x + 36}" y="1160" width="248" height="360" fill="#9aa3b8" stroke="{OL}" stroke-width="7"/>' + ''.join(f'<path d="M{x + 40},{y} h240" stroke="{OL}" stroke-width="5" opacity=".55"/>' for y in range(1186, 1510, 28)))
    return f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{out}</svg>'
def tv(w=760):
    return (f'<svg viewBox="0 0 760 500" width="{w}" height="{w * 500 / 760:.0f}" style="display:block;overflow:visible"><rect x="10" y="10" width="740" height="440" rx="26" fill="#22213a" stroke="{OL}" stroke-width="9"/><rect x="38" y="38" width="684" height="384" rx="12" fill="#7fd0f5"/>'
            f'<path d="M38,300 H722 V410 Q722,422 710,422 H50 Q38,422 38,410Z" fill="#e8a868"/><path d="M380,190 V422" stroke="#fff" stroke-width="8"/><path d="M366,200 h28 v150 h-28Z" fill="#fff" opacity=".8"/>'
            + ''.join(f'<circle cx="{x}" cy="230" r="34" fill="{sk}" stroke="{OL}" stroke-width="6"/><path d="M{x - 34},226 q34,-56 68,0" fill="#1d1a26" stroke="{OL}" stroke-width="5"/><rect x="{x - 32}" y="264" width="64" height="76" rx="18" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x - 14},340 v46 M{x + 14},340 v46" stroke="{OL}" stroke-width="14" stroke-linecap="round"/><path d="M{x + s * 30},284 l{s * 44},-52" stroke="{OL}" stroke-width="14" stroke-linecap="round"/>'
                      for x, sk, c, s in ((180, '#c98a5e', '#ffd23f', 1), (580, '#f2c49b', '#e8483a', -1)))
            + f'<rect x="60" y="58" width="190" height="52" rx="10" fill="#e8483a"/><text x="155" y="97" font-family="Pop" font-size="36" text-anchor="middle" fill="#fff">AO VIVO</text><rect x="270" y="58" width="220" height="52" rx="10" fill="#22213a"/><text x="380" y="97" font-family="Pop" font-size="36" text-anchor="middle" fill="#ffd23f">BRA 9 × 9</text>'
            + f'<rect x="300" y="450" width="160" height="26" fill="{OL}"/><rect x="220" y="472" width="320" height="22" rx="8" fill="{OL}"/></svg>')
def figurinha(w=440):
    """figurinha dourada (desenho da própria personagem)"""
    j = JU('fig', 0, 0, 1, 'cheer', 'laugh', br=True)
    inner = re.search(r'<svg[^>]*>(.*)</svg>', j, re.S).group(1)
    g = F.gid('fd')
    return (f'<svg viewBox="0 0 440 560" width="{w}" height="{w * 560 / 440:.0f}" style="display:block;overflow:visible"><defs><linearGradient id="{g}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff2a8"/><stop offset=".45" stop-color="#ffd23f"/><stop offset="1" stop-color="#d99a1a"/></linearGradient><clipPath id="{g}c"><rect x="40" y="40" width="360" height="400" rx="14"/></clipPath></defs>'
            f'<rect x="8" y="8" width="424" height="544" rx="30" fill="url(#{g})" stroke="{OL}" stroke-width="9"/><rect x="40" y="40" width="360" height="400" rx="14" fill="#2fbf71" stroke="{OL}" stroke-width="7"/><g clip-path="url(#{g}c)"><g transform="translate(220,560) scale(.68)">{inner}</g></g>'
            f'<rect x="40" y="452" width="360" height="76" rx="12" fill="#22213a" stroke="{OL}" stroke-width="6"/><text x="220" y="508" font-family="Pop" font-size="50" text-anchor="middle" fill="#ffd23f">JUSSARA · 7</text><path d="M60,130 L160,30 L200,30 L60,172Z" fill="#fff" opacity=".45"/></svg>')
def bike(w=460):
    r = lambda x: f'<circle cx="{x}" cy="220" r="84" fill="none" stroke="{OL}" stroke-width="20"/><circle cx="{x}" cy="220" r="84" fill="none" stroke="#c9c9d6" stroke-width="6"/>' + ''.join(f'<path d="M{x},220 L{x + dx},{220 + dy}" stroke="{OL}" stroke-width="3"/>' for dx, dy in ((78, 0), (-78, 0), (0, 78), (0, -78), (55, 55), (-55, -55), (55, -55), (-55, 55)))
    fr = 'M110,220 L190,96 L330,96 L230,220Z M190,96 L230,220 M330,96 L372,220 M330,96 L320,50 H372 M190,96 L180,64 M150,64 H212'
    return (f'<svg viewBox="0 0 480 320" width="{w}" height="{w * 320 / 480:.0f}" style="display:block;overflow:visible">{r(110)}{r(372)}<path d="{fr}" fill="none" stroke="{OL}" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/><path d="{fr}" fill="none" stroke="#e8483a" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></svg>')
def escola_fundo():
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="130" y="1060" width="820" height="470" fill="#ffd98a" stroke="{OL}" stroke-width="8"/><rect x="100" y="1000" width="880" height="80" rx="10" fill="#3a6fd0" stroke="{OL}" stroke-width="8"/><text x="540" y="1060" font-family="Pop" font-size="58" text-anchor="middle" fill="#fff">ESCOLA</text>'
            + ''.join(f'<rect x="{x}" y="1150" width="130" height="130" rx="8" fill="#c6eefc" stroke="{OL}" stroke-width="7"/><path d="M{x + 65},1150 v130" stroke="{OL}" stroke-width="5"/>' for x in (180, 770)) + f'<rect x="430" y="1190" width="220" height="340" fill="#7a5138" stroke="{OL}" stroke-width="8"/><path d="M540,1190 v340" stroke="{OL}" stroke-width="6"/></svg>')
def estante():
    b = f'<rect x="90" y="960" width="900" height="40" rx="8" fill="#a26b45" stroke="{OL}" stroke-width="7"/><rect x="90" y="1290" width="900" height="40" rx="8" fill="#a26b45" stroke="{OL}" stroke-width="7"/><rect x="70" y="940" width="34" height="620" rx="8" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/><rect x="976" y="940" width="34" height="620" rx="8" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/>'
    b += f'<path d="M760,1290 q-50,-130 10,-160 v-34 h80 v34 q60,30 10,160Z" fill="#8fd0c0" stroke="{OL}" stroke-width="7"/><path d="M800,1096 q-40,-60 -70,-50 M810,1096 q0,-70 10,-80 M822,1096 q40,-60 66,-46" fill="none" stroke="#3f8f55" stroke-width="11" stroke-linecap="round"/>'
    b += ''.join(f'<circle cx="{x}" cy="{y}" r="20" fill="{c}" stroke="{OL}" stroke-width="5"/>' for x, y, c in ((728, 1044, '#ef6fa2'), (820, 1014, '#ffd23f'), (890, 1050, '#e8483a')))
    b += ''.join(f'<rect x="{x}" y="{1290 - h}" width="42" height="{h}" rx="5" fill="{c}" stroke="{OL}" stroke-width="6"/>' for x, h, c in ((130, 190, '#e8483a'), (176, 220, '#4a9be8'), (222, 170, '#ffb347')))
    b += f'<ellipse cx="450" cy="1284" rx="140" ry="22" fill="#fff" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{x},1290 q18,34 36,0" fill="#fff" stroke="{OL}" stroke-width="4"/>' for x in range(316, 580, 36))
    return f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{b}</svg>'
def quadra(light='night'):
    """arena de peteca: torcida, piso de madeira claro, linhas e rede no meio"""
    s = bg_estadio(light, VA, 9)
    s = s[:s.index('<rect x="0" y="1120" width="1080" height="800"')] + CN.tag('estadio')
    return (s + f'<rect x="0" y="1120" width="{W}" height="800" fill="#e8a868"/>' + ''.join(f'<path d="M{540 + (x - 540) * .7:.0f},1120 L{540 + (x - 540) * 1.5:.0f},1920" stroke="{OL}" stroke-width="4" opacity=".18"/>' for x in range(-200, 1300, 100))
            + f'<rect x="0" y="1112" width="{W}" height="18" fill="#2fbf71" stroke="{OL}" stroke-width="5"/><path d="M130,1260 H950 L1060,1880 H20Z" fill="none" stroke="#fff" stroke-width="12"/></svg>')
def rede_quadra():
    return (f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><g opacity=".95">' + ''.join(f'<path d="M{x},1180 V1330" stroke="#fff" stroke-width="5"/>' for x in range(60, 1040, 44)) + ''.join(f'<path d="M50,{y} H1030" stroke="#fff" stroke-width="5"/>' for y in range(1210, 1330, 40))
            + f'</g><rect x="40" y="1164" width="1000" height="28" fill="#fff" stroke="{OL}" stroke-width="6"/><rect x="26" y="1130" width="26" height="420" rx="8" fill="#4a9be8" stroke="{OL}" stroke-width="6"/><rect x="1028" y="1130" width="26" height="420" rx="8" fill="#4a9be8" stroke="{OL}" stroke-width="6"/></svg>')
REGUA = (f'<svg viewBox="0 0 90 520" width="90" height="520"><path d="M45,12 V508 M12,12 H78 M12,508 H78" stroke="{OL}" stroke-width="20" stroke-linecap="round"/><path d="M45,12 V508 M12,12 H78 M12,508 H78" stroke="#ffd23f" stroke-width="10" stroke-linecap="round"/>' + ''.join(f'<path d="M45,{y} h20" stroke="#ffd23f" stroke-width="8"/>' for y in range(60, 500, 46)) + '</svg>')

def gancho(t0, t1, first=True):
    cid = 's1' if first else 's99'; sid = 'g1' if first else 'g9'
    C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#4a9be8'), [confete(sid, t0, t1, 20, VA), JU(cid, 540, 1930, 1.15, 'up', 'surprise' if first else 'happy', br=True)], cam='push', amount=0.07, whoosh=not first, amb='stadium')
    C.life(cid, t0, t1)
    C.add(ball(230), t0, t1, x=170, y=230, rot=-8, anim='none' if first else 'pop', sound=None)
    C.add(F.ICONS['x'].replace('width="90" height="90"', 'width="150" height="150"'), at('não fosse') if first else t0 + 0.05, t1, x=320, y=370, anim='stamp', rot=0, sound='wrong' if first else None)
    if not first: C.add(peteca(190), t0, t1, x=690, y=200, rot=12, sound=None)
    else: C.add(f'<div style="font-size:230px;line-height:1;color:#fff;-webkit-text-stroke:22px #14101c;paint-order:stroke fill">?</div>', at('conhecido'), t1, x=700, y=230, rot=10, sound='boing')
    cen(tilt('SEM FUTEBOL?', 112), at('país do futebol') if first else t0 + 0.05, t1, 590, rot=-5, sound='pop' if first else None)

# 1 GANCHO
t_nr = at('nesta realidade')
gancho(0, t_nr)
C.sfx(0.0, 'riser', 0.5); C.flash(at('futebol')); C.sfx(at('brasil'), 'sparkle', 0.5); C.sfx(at('futebol'), 'thud', 0.5)

# o esporte nacional é a peteca
t0, t1 = t_nr, at('e em belém')
C.scene(t0, t1, F.bg_sunburst('#a6f0c0', '#2fbf71'), [JU('s2', 540, 1900, 1.08, 'cheer', 'laugh', br=True)], cam='push', amount=0.09, amb='stadium', dust=8)
C.life('s2', t0, t1, bob=14); C.sfx(at('é a peteca'), 'cheer', 0.7)
cen(pillv('ESPORTE NACIONAL', 'PETECA', 130), at('esporte nacional'), t1, 180, sound='ting')
cen(peteca(260), at('peteca'), t1, 420, rot=10, anim='stamp', sound='thud', vol=0.5)

# Belém: maternidade
t0, t1 = at('e em belém'), at('aos sete')
C.scene(t0, t1, bg_maternidade(), [char('s3', 'enfermeira', 540, 1850, 0.86, 'up', 'laugh'), bercinho(40, 1590, '#c98a5e', 'pb1'), bercinho(410, 1650, '#f2c49b', 'pb2'), bercinho(780, 1590, '#8d5a3b', 'pb3')], cam='panR', amb='room', beams=F.beams_svg(780, 0, 2, '#fff6c8', -18, 0.25), dust=8)
C.life('s3', t0, t1)
for k in (1, 2, 3): C.tween(f'#pb{k}', {'rotation': -12}, {'rotation': 14, 'duration': 0.35 + 0.05 * k, 'repeat': int((t1 - t0) / 0.35), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
cen(tilt('BELÉM DO PARÁ', 92, '#fff'), at('belém'), t1, 170, rot=-4, sound='pop')
cen(pillv('KIT DO BEBÊ', '1 PETECA', 110), at('bebê'), t1, 360, sound='sparkle')
cen(tilt('PRIMEIRO TREINO', 76), at('com uma na mão'), t1, 620, rot=4, sound='boing')
C.sfx(at('maternidade'), 'chime', 0.5)

# 2 ACONTECIMENTOS — 7 anos, treino na rua
t0, t1 = at('aos sete'), at('com uma rede')
C.scene(t0, t1, bg_rua_belem(), [JU('s4', 540, 1880, 0.9, 'point', 'happy'), pos(peteca(110, 's4p'), 690, 1330)], cam='panL', amb='street', dust=6)
C.life('s4', t0, t1, bob=14); sobe('s4p', t0, t1, 180); tapas(t0 + 0.2, t1)
cen(pillv('IDADE', '7 ANOS', 110), t0 + 0.1, t1, 190, sound='pop')
cen(tilt('JUSSARA', 110), at('jussara'), t1, 440, rot=-5, sound='ting')
cen(tilt('NA RUA DE CASA', 76, '#fff'), at('rua de casa'), t1, 640, rot=3, sound='pop')

t0, t1 = at('com uma rede'), at('e dá duzentos')
C.scene(t0, t1, bg_rua_belem() + rede_pesca(), [JU('s5', 330, 1890, 0.78, 'hip', 'happy'), char('s5b', 'garoto', 760, 1890, 0.78, 'shrug', 'happy')], cam='push', amount=0.1, origin='50% 70%', amb='street')
C.life('s5', t0, t1); C.life('s5b', t0, t1)
cen(tilt('REDE DE PESCA', 96), at('rede'), t1, 230, rot=-4, sound='pop')
cen(pillv('AMARRADA EM', '2 POSTES', 110), at('amarrada'), t1, 460, sound='boing')
C.sfx(at('postes'), 'tick', 0.6)

# duzentos tapas seguidos
t0, t1 = at('e dá duzentos'), at('aos quinze')
C.scene(t0, t1, bg_rua_belem(), [JU('s6', 540, 1890, 1.05, 'up', 'laugh'), pos(peteca(120, 's6p'), 660, 1120)], cam='push', amount=0.09, amb='street', dust=6)
C.life('s6', t0, t1, bob=16); sobe('s6p', t0, t1, 160, 0.22); tapas(t0 + 0.15, end('seguidos'), 0.3, 0.35)
contador(['50', '100', '150', '200'], at('dá duzentos'), t1, end('tapas'), 'TAPAS SEGUIDOS', 210, 180)
cen(tilt('SEM CAIR!', 100), at('sem a peteca'), t1, 560, rot=-5, sound='sparkle')

# 15 anos: seleção
t0, t1 = at('aos quinze'), at('e em dia')
C.scene(t0, t1, quadra('day'), [rede_quadra(), JU('s7', 540, 1890, 1.05, 'cheer', 'happy', br=True)], cam='push', amount=0.1, amb='stadium')
C.life('s7', t0, t1); C.sfx(t0 + 0.2, 'crowd', 0.6)
cen(pillv('IDADE', '15 ANOS', 110), t0 + 0.1, t1, 190, sound='pop')
cen(tilt('SELEÇÃO!', 130), at('seleção'), t1, 460, rot=-5, sound='cheer')

# comércio fecha ao meio-dia
t0, t1 = at('e em dia'), at('com cem')
C.scene(t0, t1, bg_vila('day', igreja=False) + lojas(), [char('s8a', 'beto', 300, 1900, 0.82, 'run', 'laugh'), char('s8b', 'p3', 780, 1900, 0.82, 'up', 'laugh')], cam='panR', amb='street')
C.life('s8a', t0, t1, bob=20); C.life('s8b', t0, t1, bob=16)
cen(tilt('DIA DE JOGO', 88, '#fff'), at('dia de jogo'), t1, 150, rot=-4, sound='pop')
cen(f'<div style="background:#22213a;color:#fff;border:8px solid #f4f0e8;border-radius:36px;font-size:130px;line-height:1.25;padding:0 50px">12:00</div>', at('comércio'), t1, 300, sound='tick')
cen('<div class="stamp" style="font-size:100px">FECHADO</div>', at('fecha'), t1, 560, anim='stamp', rot=-6, sound='slam', vol=0.7)

# cem milhões na frente da TV
t0, t1 = at('com cem'), at('aos vinte')
C.scene(t0, t1, F.bg_room('living', 'day'), [pos(tv(760), 160, 1045), char('s9a', 'vo', 190, 1940, 0.72, 'up', 'laugh'), char('s9b', 'pai', 540, 1950, 0.7, 'up', 'laugh'), char('s9c', 'garoto', 890, 1940, 0.72, 'cheer', 'laugh'), pos(peteca(60, 's9p'), 470, 1145)], cam='push', amount=0.07, origin='50% 60%', amb='room')
for c in ('s9a', 's9b', 's9c'): C.life(c, t0, t1, bob=16)
C.tween('#s9p', {'x': -60, 'y': 30, 'rotation': -20}, {'x': 170, 'y': -10, 'rotation': 20, 'duration': 0.5, 'repeat': int((t1 - t0) / 0.5), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
contador(['25 MILHÕES', '50 MILHÕES', '100 MILHÕES'], at('cem'), t1, end('milhões'), 'ASSISTINDO', 220, 100)
cen(tilt('TODO MUNDO VENDO', 80, '#fff'), at('na frente'), t1, 500, rot=-4, sound='crowd')

# 20 anos: figurinha dourada por bicicleta
t0, t1 = at('aos vinte'), at('é trocada')
C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#ffab2e'), [pos(figurinha(520), 280, 1020, 'figu')], amb='street', cam='push', amount=0.1, dust=12)
pulsa(t0, t1, '#figu', 1.04)
cen(pillv('IDADE', '20 ANOS', 110), t0 + 0.1, t1, 190, sound='pop')
cen(tilt('FIGURINHA', 100, '#fff'), at('figurinha'), t1, 430, rot=-4, sound='sparkle')
cen(tilt('DOURADA', 120), at('dourada'), t1, 590, rot=3, sound='ting')

t0, t1 = at('é trocada'), at('enquanto a bola')
C.scene(t0, t1, bg_vila('day', igreja=False) + escola_fundo(), [char('s11a', 'garoto', 250, 1890, 0.86, 'point', 'happy'), char('s11b', 'p1', 850, 1890, 0.86, 'up', 'laugh'), pos(bike(400), 340, 1640)], cam='panL', amb='street')
C.life('s11a', t0, t1); C.life('s11b', t0, t1, bob=14)
C.add(figurinha(250), t0 + 0.1, t1, x=110, y=260, rot=-6, sound='pop')
C.add(f'<div style="font-size:170px;line-height:1;color:#ffd23f;-webkit-text-stroke:18px #14101c;paint-order:stroke fill">=</div>', at('trocada'), t1, x=430, y=330, sound='tick')
C.add(card(bike(200), 'BICICLETA', 'NOVINHA'), at('bicicleta'), t1, x=640, y=280, rot=5, sound='cash')
cen(tilt('NEGÓCIO FECHADO', 78), at('na porta'), t1, 670, rot=-3, sound='coin')

# a bola de futebol virou enfeite na estante da avó
t0, t1 = at('enquanto a bola'), at('e na final')
C.scene(t0, t1, F.bg_room('kitchen', 'sunset').split('<rect x="0" y="880"')[0] + '</svg>' + estante(), [pos(ball(190), 355, 1086), char('s12', 'vo', 540, 1900, 0.72, 'hip', 'happy')], cam='push', amount=0.12, origin='45% 62%', amb='room', beams=F.beams_svg(780, 0, 2, '#ffd9a0', -18, 0.28), dust=12, dust_col='#ffe9c0')
C.life('s12', t0, t1)
cen(tilt('BOLA DE FUTEBOL', 88, '#fff'), at('bola'), t1, 210, rot=-4, sound='pop')
cen(pillv('SERVE DE', 'ENFEITE', 120), at('enfeite'), t1, 430, sound='boing')
C.add('<div class="ring" style="width:270px;height:270px"></div>', at('serve'), t1, x=310, y=1035, sound='ting', vol=0.5)
C.sfx(at('avó'), 'chime', 0.4)

# FATO MAIS FORTE — final do Mundial
t0, t1 = at('e na final'), at('e dá o tapa')
t_fin = t0; tj = at('salta')
C.scene(t0, t1, quadra('night'), [rede_quadra(), char('s13b', 'rival', 860, 1790, 0.7, 'shrug', 'surprise'), JU('s13', 420, 1890, 0.95, 'up', 'surprise', br=True), pos(peteca(120, 's13p'), 620, 1130)], cam='pull', amount=0.1, amb='stadium', trans='cut', beams=fachos(), dust=10)
C.life('s13b', t0, t1); C.life('s13', t0, tj); C.sfx(t0 + 0.1, 'crowd', 0.8)
C.tween('#s13', {'y': 0}, {'y': -230, 'duration': round(max(0.4, (t1 - tj) * 0.6), 3), 'ease': 'power2.out'}, tj); C.sfx(tj, 'boing', 0.6)
C.tween('#s13p', {'y': 40, 'rotation': -15}, {'y': -130, 'rotation': 15, 'duration': round(t1 - t0, 3), 'ease': 'sine.inOut'}, t0)
cen(pillv('MUNDIAL', 'FINAL', 120), at('final'), t1, 170, sound='ting')
C.add(REGUA, tj, t1, x=60, y=1330, anim='up', sound='tick')
cen(tilt('3 METROS!', 116), at('três'), t1, 440, rot=-5, sound='whoosh')

# o tapa do título
t0, t1 = at('e dá o tapa'), at('e você')
tt = at('tapa')
C.silence(tt, 0.5); C.sfx(tt - 1.2, 'riser', 0.5)
C.scene(t0, t1, quadra('night'), [confete('tit', tt, t1, 34, VA), JU('s14', 540, 1900, 1.1, 'up', 'laugh', br=True)], cam='push', amount=0.1, trans='cut', shake=(tt + 0.05,), amb='stadium', beams=fachos())
C.life('s14', t0, t1, bob=24); C.flash(tt); C.sfx(tt + 0.1, 'cheer', 1.0)
cen(tilt('PÁ!', 210), tt, at('décima'), 260, rot=-8, anim='stamp', sound=None)
cen(trophy(300, '10'), at('décima'), t1, 190, anim='up', sound='sparkle')
cen(pillv('BRASIL', '10ª TAÇA', 120), at('taça'), t1, 610, sound='ting')
C.sfx(at('ao brasil'), 'chime', 0.7)

# 3 PERGUNTA FINAL
t0, t1 = at('e você'), END + 0.08
C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#4a9be8'), [JU('s15', 540, 2330, 1.75, 'point', 'happy', br=True)], amb='street', cam='push', amount=0.06)
C.life('s15', t0, t1); C.sfx(t0 + 0.05, 'notif', 0.8)
C.mouth('s15', [w for w in WORDS if w[1] >= at('ia torcer')])
cen(tilt('E VOCÊ?', 130), at('você'), t1, 130, rot=-6, sound='sparkle')
C.add(peteca(130), at('peteca', 3), at('ia torcer'), x=470, y=400, rot=10, sound='pop')
C.add(bubble('JUSSARA', 'IA TORCER OU JOGAR NA RUA?', '#ef6fa2', 62), at('ia torcer'), t1, x=110, y=360, anim='up', sound='pop')
C.sfx(at('jogar'), 'boing', 0.5)
gancho(t1, TOTAL, first=False)

legenda(SUBS, KEYS)
# ---------- efeitos ligados a cada acontecimento
for quando, nome, vol in (
    ('e se', 'whistle', 0.7), ('conhecido', 'drumroll', 0.5), ('do futebol', 'wrong', 0.5),
    ('nesta realidade', 'swish', 0.6), ('nacional', 'applause', 0.7), ('peteca', 'kick', 0.9),
    ('e em belém', 'bird', 0.7), ('bebê', 'baby', 0.8), ('maternidade', 'bell', 0.5),
    ('na mão', 'kick', 0.7), ('aos sete', 'bird', 0.6), ('treina', 'whistle', 0.5),
    ('rua de casa', 'dog', 0.6), ('rede de pesca', 'swish', 0.7), ('postes', 'thud', 0.5),
    ('duzentos', 'kick', 0.9), ('tapas', 'kick', 0.9), ('cair', 'applause', 0.7),
    ('aos quinze', 'whistle', 0.7), ('seleção', 'applause', 0.9), ('dia de jogo', 'horn', 0.7),
    ('comércio', 'bell', 0.6), ('meio-dia', 'bell', 0.7), ('cem milhões', 'drumroll', 0.6),
    ('televisão', 'click', 0.9), ('aos vinte', 'bell', 0.6), ('figurinha', 'camera', 0.7),
    ('trocada', 'swish', 0.7), ('bicicleta', 'bell', 0.7), ('escola', 'bird', 0.6),
    ('futebol só', 'wrong', 0.5), ('estante', 'thud', 0.5), ('e na final', 'whistle', 0.9),
    ('mundial', 'applause', 0.9), ('salta', 'swish', 0.9), ('três metros', 'drumroll', 0.7),
    ('o tapa que', 'kick', 1.0), ('décima', 'applause', 1.0), ('ao brasil', 'cheer', 0.8),
    ('e você', 'swish', 0.6), ('arquibancada', 'applause', 0.8), ('jogar', 'kick', 0.8)):
    C.sfx(max(0.0, at(quando) - 0.04), nome, vol)

MUSIC = [(0, t_nr, 'sport'), (t_nr, at('aos quinze'), 'comedy'), (at('aos quinze'), at('aos vinte'), 'sport'), (at('aos vinte'), t_fin, 'comedy'), (t_fin, at('e você'), 'epic'), (at('e você'), TOTAL, 'sport')]
F.main(C, MUSIC)
