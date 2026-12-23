"""Short #127: E se o maior astro do pop do mundo tivesse nascido no Brasil? (2D flat, engine/py/flat2d.py). Personagens fictícios."""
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
import motion; M = motion.enable(C)   # motion graphics: transições, entradas e acentos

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

import cenario as CN
# ---------- desenho básico
def confete(sid, t0, t1, n=26, cols=('#ffd23f', '#2fbf71', '#4a9be8', '#ffffff')):
    """papel picado caindo (dentro da câmera)"""
    out = ''
    for k in range(n):
        x = (k * 173 + 40) % 1060; y = (k * 311) % 1700 - 200
        out += f'<div id="{sid}cf{k}" style="position:absolute;left:{x}px;top:{y}px;width:18px;height:28px;background:{cols[k % len(cols)]};border:3px solid {OL}"></div>'
        C.tween(f'#{sid}cf{k}', {'y': -300, 'rotation': k * 40}, {'y': 500, 'x': (k % 5 - 2) * 40, 'rotation': k * 40 + 360, 'duration': round(t1 - t0 + 0.4, 3), 'ease': 'none'}, max(0, t0 - 0.2))
    return out
def pulsa(t0, t1, sel, s=1.06):
    C.tween(sel, {'scale': 1}, {'scale': s, 'duration': 0.45, 'repeat': max(1, int((t1 - t0) / 0.45)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def bal(sel, t0, t1, dy=-20, d=0.3):
    C.tween(sel, {'y': 0}, {'y': dy, 'duration': d, 'repeat': max(1, int((t1 - t0) / d)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def gira(sel, t0, t1, a=10, d=0.3, origin='50% 100%'):
    C.tween(sel, {'rotation': -a}, {'rotation': a, 'duration': d, 'transformOrigin': origin, 'repeat': max(1, int((t1 - t0) / d)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def surge(sel, t, d=0.3):
    C.tween(sel, {'scale': 0, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': d, 'ease': 'back.out(2.2)'}, t)
def txt(x, y, s, t, col=OL, anchor='middle'):
    return f'<text x="{x}" y="{y}" font-family="Pop" font-size="{s}" text-anchor="{anchor}" fill="{col}">{t}</text>'
def rect(x, y, w, h, fill, r=0, sw=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def _no_corpo(ch, cid, extra):  # desenha sobre o tronco, atrás da cabeça
    return ch.replace(f'<g id="{cid}-h"', extra + f'<g id="{cid}-h"', 1)
def _na_cabeca(ch, extra):  # desenha dentro do grupo da cabeça (acompanha o balanço)
    return ch.replace('</g></g></g></svg>', extra + '</g></g></g></svg>', 1)
def path(d, fill='none', col=OL, sw=7): return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def el(cx, cy, rx, ry, fill, sw=6): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def ci(cx, cy, r, fill, sw=6): return el(cx, cy, r, r, fill, sw)
def S_(vb_w, vb_h, s, body):
    return f'<svg viewBox="0 0 {vb_w} {vb_h}" width="{vb_w*s:.0f}" height="{vb_h*s:.0f}" style="display:block;overflow:visible">{body}</svg>'
def quadro(id_, s): return f'<div id="{id_}" style="position:absolute;left:0;top:0">{s}</div>'
def voa(sel, frm, to, t, d, ease='power1.inOut'): C.tween(sel, frm, dict(to, duration=d, ease=ease), t)
nome_pill = lambda label, v, a, b, y=280, s=110, snd='ting': cen(pillv(label, v, s), a, b, y, sound=snd)

# ---------- elenco local (todos fictícios e inventados para este vídeo)
F.CAST['lelo'] = dict(skin='#a9704a', hair='topete', hc='#4a2414', shirt='#fff6e0', pants='#e86a2a', shoe='#7a3fb0', sardas=True, boca='janelinha', sobr='fina', rosto='redondo', larg=0.96, alt=0.98)
F.CAST['cotinha'] = dict(skin='#8a5434', hair='short', hc='#2a1a18', shirt='#2f8f8a', pants='#2f8f8a', shoe='#e8483a', roupa='vestido', estampa='flores', cor2='#ffb347', cilios=True, batom='#b8304a', brinco='ouro', rosto='cheio', larg=1.14, alt=0.93)
F.CAST['passista'] = dict(skin='#c9885c', hair='bob', hc='#1d1a26', shirt='#ffd23f', pants='#4a9be8', shoe='#e8483a', roupa='manga', estampa='listras', cor2='#2fbf71', cilios=True, rosto='oval', larg=0.9, alt=1.0)

def lelo(cid, x, y, s, pose='up', face='laugh'):
    """Lelo Carambola: cata-vento na cabeça, colete de fuxicos, gravata de barbante com carambola, galochas roxas"""
    ch = char(cid, 'lelo', x, y, s, pose, face)
    corpo = path('M-72,-430 L-22,-430 L-12,-220 L-84,-200Z M72,-430 L22,-430 L12,-220 L84,-200Z', '#2f4a9a', sw=7)
    for i, (px, py) in enumerate(((-50, -396), (50, -396), (-48, -340), (48, -340), (-50, -282), (50, -282), (-52, -228), (52, -228))):
        c = ('#ef4f9a', '#ffd23f', '#2fbf71', '#e8483a', '#4ad0e0')[i % 5]
        corpo += ci(px, py, 21, c, 5) + ci(px, py, 7, '#fff6e0', 3)
    corpo += path('M-24,-432 L0,-384 L24,-432', col='#8a5a3c', sw=7) + path('M0,-390 l9,20 22,3 -16,15 4,23 -19,-11 -19,11 4,-23 -16,-15 22,-3Z', '#ffe36a', sw=5)
    corpo += ''.join(path(f'M{q*24},-74 h{q*52} l{q*4},62 h{-q*62}Z', '#7a3fb0', sw=6) + path(f'M{q*26},-70 h{q*48}', col='#c9a0f0', sw=10) for q in (-1, 1))
    cab = path('M-146,-640 Q0,-700 146,-640', col='#2fbf71', sw=22) + path('M0,-668 V-792', sw=16) + path('M0,-668 V-792', col='#c9c9d6', sw=8)
    cata = ''.join(path(f'M0,-800 L{a},{b} L{c},{d}Z', col, sw=6) for a, b, c, d, col in ((0, -892, 62, -852, '#ef4f9a'), (92, -800, 52, -738, '#4ad0e0'), (0, -708, -62, -748, '#ffd23f'), (-92, -800, -52, -862, '#2fbf71')))
    cab += f'<g id="{cid}-cv">' + cata + '</g>' + ci(0, -800, 14, '#fff6e0', 5)
    return _na_cabeca(_no_corpo(ch, cid, corpo), cab)
def cata(cid, t0, t1):
    C.tween(f'#{cid}-cv', {'rotation': 0}, {'rotation': 360 * max(1, int(t1 - t0)), 'svgOrigin': '0 -800', 'duration': round(t1 - t0, 3), 'ease': 'none'}, t0)
def cotinha(cid, x, y, s, pose='cheer', face='laugh'):
    """Dona Cotinha, mãe costureira: bobes no cabelo, fita métrica no pescoço e almofada de alfinetes"""
    ch = char(cid, 'cotinha', x, y, s, pose, face)
    corpo = path('M-50,-436 Q-64,-330 -46,-190 M50,-436 Q66,-340 50,-230', col='#ffe36a', sw=18) + ''.join(path(f'M-60,{py} h18', sw=4) for py in range(-390, -200, 34))
    corpo += ci(48, -250, 30, '#e8483a', 6) + ''.join(path(f'M{48+dx},-272 l{dx//2},-30', sw=5) + ci(48 + dx + dx // 2, -304, 7, '#fff', 3) for dx in (-16, 0, 16))
    bobes = ''.join(rect(px - 30, py - 20, 60, 40, c, 18, 6) + path(f'M{px-14},{py-18} v36 M{px+8},{py-18} v36', col='#fff6e0', sw=6)
                    for px, py, c in ((-104, -690, '#ef6fa2'), (-44, -728, '#8fd8f5'), (30, -732, '#ef6fa2'), (96, -698, '#8fd8f5')))
    return _na_cabeca(_no_corpo(ch, cid, corpo), bobes)
def passista(cid, x, y, s, pose='wave', face='laugh'):
    return char(cid, 'passista', x, y, s, pose, face)

F.CAST['passista2'] = dict(skin='#6a3e28', hair='curly', hc='#1d1a26', shirt='#ef4f9a', pants='#2fbf71', shoe='#ffd23f', roupa='manga', estampa='flores', cor2='#fff6e0', rosto='redondo', larg=1.02, alt=0.96)
def passista2(cid, x, y, s, pose='wave', face='happy'):
    return char(cid, 'passista2', x, y, s, pose, face)

# ---------- bichos e objetos
def banca(s=1.0, c='#e8483a', frutas='#ffd23f'):
    b = path('M30,90 V330 M330,90 V330', sw=22) + path('M6,96 L40,20 H320 L354,96Z', c, sw=9) + ''.join(path(f'M{x},96 q29,44 58,0', ('#fff6e0', c)[k % 2], sw=7) for k, x in enumerate(range(6, 340, 58)))
    b += rect(14, 232, 332, 110, '#c98a4a', 8, 9) + path('M14,286 H346', col='#8a5a3c', sw=8) + ''.join(ci(46 + i * 38 + (j % 2) * 19, 214 - j * 30, 22, frutas, 6) for j in range(2) for i in range(8 - j))
    return S_(360, 350, s, b)
def faisca(s=1.0, c='#ffd23f'):
    return S_(100, 100, s, path('M50,2 L60,36 L94,20 L70,50 L98,70 L62,66 L56,98 L42,66 L8,82 L30,52 L2,30 L40,36Z', c, sw=6))
def concha(s=1.0):
    """o microfone: concha de feijão com fio"""
    b = path('M100,120 Q128,190 104,330', sw=38) + path('M100,120 Q128,190 104,330', col='#c9c9d6', sw=22)
    b += path('M30,66 Q36,156 100,152 Q164,156 170,66Z', '#c9c9d6', sw=9) + el(100, 66, 70, 24, '#5a2a1c', 9)
    b += ''.join(el(px, py, 13, 8, '#8a4a2a', 4) for px, py in ((72, 62), (100, 70), (126, 60), (98, 54))) + path('M104,330 q-10,50 40,60 q60,6 30,50', sw=10)
    return S_(200, 460, s, b)
def cesto(s=1.0):
    return S_(260, 220, s, path('M20,70 H240 L212,204 H48Z', '#c98a4a', sw=9) + path('M32,116 H228 M40,162 H220', col='#8a5a3c', sw=9) + el(96, 62, 62, 30, '#ef4f9a', 7) + el(166, 56, 58, 32, '#4a9be8', 7))
def pinguim(s=1.0):
    b = el(100, 256, 80, 14, '#8ac0d8', 0) + el(100, 140, 74, 108, '#2a2840', 9) + el(100, 164, 50, 76, '#f4f0e8', 0)
    b += path('M32,112 Q-14,96 4,52 Q34,84 52,100Z M168,112 Q214,96 196,52 Q166,84 148,100Z', '#2a2840', sw=8)
    b += ''.join(ci(x, 84, 17, '#fff', 4) + ci(x, 86, 7, '#22213a', 0) for x in (76, 124)) + path('M80,106 h40 l-20,30Z', '#ffb02e', sw=6)
    b += path('M62,240 l-24,18 h50Z M138,240 l24,18 h-50Z', '#ffb02e', sw=6)
    return S_(200, 270, s, b)
def sombrinha(s=1.0):
    """sombrinha de frevo"""
    cols = ('#e8483a', '#ffd23f', '#4a9be8', '#2fbf71')
    b = path('M130,110 V300', sw=18) + path('M130,110 V300', col='#f4f0e8', sw=8)
    for k in range(4):
        x0, x1 = 10 + k * 60, 70 + k * 60
        b += path(f'M130,20 Q{x0},30 {x0},118 Q{x0+30},92 {x1},118Z', cols[k], sw=7)
    return S_(260, 310, s, b + ci(130, 20, 12, '#ef4f9a', 5))
def frasco(s=1.0, gid_='notas'):
    """redoma de museu com o espirro: nuvenzinha com notas"""
    b = rect(30, 330, 300, 60, '#c9a85a', 10, 9) + rect(70, 390, 220, 190, '#f4f0e8', 8, 9) + path('M110,400 V570 M180,400 V570 M250,400 V570', col='#c9c0b0', sw=12)
    b += f'<path d="M50,330 V160 Q50,20 180,20 Q310,20 310,160 V330Z" fill="#d8f4ff" fill-opacity=".45" stroke="{OL}" stroke-width="9"/>'
    b += f'<g id="{gid_}">' + ''.join(ci(x, y, r, '#fff', 6) for x, y, r in ((140, 220, 44), (196, 196, 56), (236, 232, 40), (188, 240, 46)))
    b += ''.join(el(x, y, 16, 12, c, 5) + path(f'M{x+14},{y} v-58 l24,14', sw=8) for x, y, c in ((110, 140, '#ef4f9a'), (220, 116, '#4a9be8'), (150, 292, '#2fbf71'))) + '</g>'
    b += path('M80,160 Q86,72 150,52', col='#fff', sw=14)
    return S_(360, 590, s, b)
def lua(s=1.0, bid='braco'):
    b = ci(150, 150, 130, '#fff3c4', 9) + ''.join(ci(x, y, r, '#f0dc9a', 0) for x, y, r in ((90, 80, 24), (214, 210, 30), (222, 84, 14)))
    b += ''.join(ci(x, 136, 16, '#22213a', 0) + ci(x + 5, 130, 5, '#fff', 0) for x in (108, 188)) + path('M108,184 Q148,232 192,184Z', '#a83a4a', sw=7) + el(82, 176, 20, 11, '#f08a80', 0) + el(218, 176, 20, 11, '#f08a80', 0)
    b += f'<g id="{bid}">' + path('M44,210 Q-30,230 -34,300', sw=26) + rect(-92, 288, 104, 126, '#fff', 8, 7) + path('M-76,320 h70 M-76,348 h70 M-72,384 q18,-24 32,0 t32,-4', col='#4a4a7a', sw=7) + '</g>'
    return S_(300, 300, s, b)
def pastel(s=1.0):
    return S_(160, 110, s, path('M10,92 Q14,8 80,8 Q146,8 150,92Z', '#f2b84a', sw=9) + path('M22,90 l8,-10 10,10 10,-10 10,10 10,-10 10,10 10,-10 10,10 10,-10 10,10 10,-10 8,10', sw=5) + ''.join(ci(x, y, 5, '#d8902a', 0) for x, y in ((60, 40), (98, 34), (86, 62), (44, 62), (116, 58))))
def folhinha(s=1.0):
    return S_(260, 270, s, rect(10, 30, 240, 230, '#fff', 14, 9) + rect(10, 30, 240, 70, '#e8483a', 14, 9) + path('M70,8 V52 M190,8 V52', sw=16) + txt(130, 82, 36, 'HOJE', '#fff') + txt(130, 182, 62, 'FERIADO', '#e8483a') + txt(130, 228, 28, 'MÚSICA NOVA'))
def nota(cor='#ffd23f', s=1.0):
    return S_(80, 110, s, el(28, 88, 22, 17, cor, 7) + path('M48,86 V14 q4,22 26,30', sw=12))

# ---------- cenários (nada de placa ou letreiro entre y=780 e 1000, onde fica a legenda)
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def nuvem(x, y, s=1.0):
    return ''.join(el(x + dx * s, y + dy * s, rx * s, ry * s, '#fff', 0) for dx, dy, rx, ry in ((0, 0, 90, 44), (70, -20, 66, 46), (-70, 10, 58, 34)))
def bg_laje():
    """laje ao entardecer: céu lilás e laranja, morro de casinhas, varal, caixa-d'água, antena, piso de cimento"""
    b = ceu('#6a4ab0', '#ffb37a') + ci(200, 700, 90, '#ffe9a8', 0) + nuvem(830, 330, .8)
    cores = ('#ef6fa2', '#ffd98a', '#2fc4c9', '#9ad86a', '#ff8a5a', '#8fc0ee')
    for j, y0 in enumerate((1010, 1100, 1190)):
        for i in range(8):
            x = i * 150 - 60 - (j % 2) * 70; y = y0 + (i * 37) % 50
            b += rect(x, y, 140, 320, cores[(i + j * 2) % 6], 4, 6) + rect(x + 24, y + 30, 36, 40, '#3a2a5a', 3, 4) + rect(x + 82, y + 30, 36, 40, '#ffe36a', 3, 4)
    b += rect(-10, 1420, 1100, 510, '#b8a8a0') + rect(-10, 1400, 1100, 44, '#d8ccc0', 4, 8) + ''.join(path(f'M-10,{y} H1090', col='#a8968e', sw=6) for y in range(1560, 1920, 110))
    b += path('M880,1440 V1180 M980,1440 V1180', sw=20) + rect(840, 1030, 190, 170, '#4a9be8', 30, 9) + el(935, 1032, 95, 24, '#8fc0ee', 8)
    b += path('M90,1430 V720 M40,760 H140 M50,810 H130 M60,860 H120', sw=10)
    return F.svg(b + CN.tag('ceu'))
def bg_festival():
    """festival genérico ao anoitecer: palco grande, torres de luz, telões sem marca e um mar de gente"""
    b = ceu('#1b1850', '#c85a8a') + ''.join(ci((k * 211 + 40) % 1080, (k * 97 + 60) % 560, 3 + k % 3, '#fff', 0) for k in range(34))
    for x, c in ((160, '#ffe36a'), (420, '#4ad0e0'), (660, '#ef4f9a'), (920, '#9ad86a')):
        b += f'<path d="M{x},1040 L{x-190},420 L{x+40},420Z" fill="{c}" opacity=".25"/>'
    b += rect(120, 1040, 840, 250, '#3a2a6a', 10, 10) + path('M100,1050 Q540,880 980,1050', col=OL, sw=44) + path('M100,1050 Q540,880 980,1050', col='#c9c9d6', sw=24)
    b += ''.join(ci(x, round(1052 - 320 * ((x - 100) / 880) * (1 - (x - 100) / 880)), 24, ('#ffd23f', '#ef4f9a', '#4ad0e0')[k % 3], 6) for k, x in enumerate(range(160, 960, 100)))
    b += ''.join(rect(x, 1090, 180, 160, '#8fd8f5', 8, 8) for x in (160, 740)) + ''.join(path(f'M{x},1290 V640 M{x+60},1290 V640', sw=12) + ''.join(path(f'M{x},{y} l60,-80', sw=8) for y in range(1280, 700, -90)) for x in (20, 1000))
    b += rect(-10, 1280, 1100, 650, '#2a2048', 0, 0)
    peles = ('#f2c49b', '#c98a5e', '#8d5a3b', '#6a3e28'); roupas = ('#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2', '#f4f0e8')
    for j in range(9):
        y = 1310 + j * 72; r = 24 + j * 3
        for i in range(-1, 1100 // (r * 2) + 2):
            x = i * r * 2.1 + (j % 2) * r
            b += el(x, y + r * 1.7, r * 1.15, r * 1.3, roupas[(i * 5 + j) % 6], 5) + ci(x, y, r, peles[(i * 3 + j) % 4], 5) + path(f'M{x-r:.0f},{y} Q{x:.0f},{y-r*2:.0f} {x+r:.0f},{y}Z', '#2a1a14', sw=4)
            if (i + j) % 4 == 0: b += path(f'M{x+r:.0f},{y+r:.0f} l{r*.6:.0f},-{r*2.4:.0f}', col=peles[(i * 3 + j) % 4], sw=14)
    return F.svg(b)
def bg_lavanderia():
    """quintal dos fundos: muro com vizinhos pendurados, varal com roupas, chão de caquinho vermelho, bananeira"""
    b = ceu('#6fc8f0', '#dff6ff') + nuvem(840, 300) + nuvem(250, 520, .7)
    peles = ('#f2c49b', '#c98a5e', '#8d5a3b', '#6a3e28'); cab = ('#2a1a14', '#8a5a30', '#eceaf2', '#1d1a26')
    for k, x in enumerate((90, 260, 420, 700, 860, 1000)):
        y = 1110 + (k % 2) * 24
        b += ci(x, y, 54, peles[k % 4]) + path(f'M{x-56},{y-6} Q{x},{y-104} {x+56},{y-6} Q{x},{y-56} {x-56},{y-6}Z', cab[(k + 1) % 4], sw=6)
        b += ci(x - 18, y, 7, '#22213a', 0) + ci(x + 18, y, 7, '#22213a', 0) + path(f'M{x-20},{y+20} q20,24 40,0Z', '#a83a4a', sw=5) + ci(x - 46, y + 62, 15, peles[k % 4], 5) + ci(x + 46, y + 62, 15, peles[k % 4], 5)
    b += rect(-10, 1170, 1100, 330, '#e8b878', 0, 9) + ''.join(path(f'M-10,{y} H1090', col='#c89858', sw=5) for y in range(1230, 1500, 60)) + ''.join(path(f'M{x + (j%2)*70},{1170+j*60} v60', col='#c89858', sw=5) for j in range(6) for x in range(0, 1100, 140))
    b += path('M-10,600 Q540,720 1090,600', sw=6)
    for x, c, w in ((110, '#ef4f9a', 130), (330, '#ffd23f', 100), (650, '#4a9be8', 140), (890, '#2fbf71', 110)):
        y = round(600 + 240 * (x / 1080) * (1 - x / 1080))
        b += path(f'M{x},{y} h{w} l24,50 -28,14 v110 h-{w-8} v-110 l-28,-14Z', c, sw=7) + ''.join(rect(x + d, y - 14, 14, 34, '#c98a4a', 3, 4) for d in (14, w - 28))
    b += rect(-10, 1500, 1100, 430, '#b84a3a') + ''.join(path(f'M{(k*173)%1080},{1520+(k*89)%390} l30,8 l-14,26Z', ('#e8705a', '#f4d0a0', '#8a2a2a')[k % 3], sw=3) for k in range(70))
    b += path('M1030,1500 V900', sw=50) + path('M1030,1500 V900', col='#8aa84a', sw=34) + ''.join(path(f'M1030,910 q{dx*.4},{dy-90} {dx},{dy}', sw=60) + path(f'M1030,910 q{dx*.4},{dy-90} {dx},{dy}', col='#3fae66', sw=44) for dx, dy in ((-170, 10), (-90, -90), (60, -100)))
    return F.svg(b + CN.tag('rua'))
def bg_gelo():
    """Antártida: céu escuro com aurora, o planeta Terra, icebergs, neve e mar"""
    b = ceu('#101848', '#4a7ab8') + ''.join(ci((k * 197 + 30) % 1080, (k * 131 + 40) % 800, 3 + k % 3, '#fff', 0) for k in range(44))
    b += path('M-10,520 Q260,360 540,500 Q820,640 1090,450', col='#3ee0a0', sw=60) + path('M-10,600 Q260,440 540,580 Q820,720 1090,530', col='#8a6ae0', sw=30)
    b += ci(860, 700, 120, '#4a9be8', 9) + path('M790,640 q50,-30 80,6 q-10,40 -44,34 q-6,40 -30,20 q-30,-20 -6,-60Z M900,720 q50,-10 56,20 q-20,50 -46,44 q-24,-30 -10,-64Z', '#5fae52', sw=5)
    b += path('M-10,1200 L130,940 L250,1110 L380,1000 L520,1220Z', '#c5ecfb', sw=8) + path('M560,1230 L720,1010 L830,1130 L980,930 L1090,1100 V1230Z', '#a8dcf0', sw=8)
    b += rect(-10, 1210, 1100, 220, '#2f6aa8', 0, 8) + ''.join(path(f'M{(k*233)%1040},{1240+(k*47)%150} q20,-14 44,0', col='#8fd0f5', sw=7) for k in range(18))
    b += path('M-10,1420 Q300,1370 560,1430 Q860,1380 1090,1420 V1930 H-10Z', '#eef8ff', sw=9) + ''.join(el((k * 263) % 1080, 1500 + (k * 97) % 380, 34, 10, '#c5e4f4', 0) for k in range(26))
    return F.svg(b)
def bg_ladeira():
    """ladeira de carnaval: sobrados coloridos com sacadas, bandeirolas, paralelepípedo em declive"""
    b = ceu('#5ac0f0', '#ffe9b0') + nuvem(180, 280, .8) + ci(960, 640, 66, '#ffe36a', 5)
    for k, (x, top, c) in enumerate(((-40, 900, '#e8705a'), (230, 1000, '#ffd23f'), (500, 1080, '#4ab8a8'), (770, 1160, '#ef6fa2'))):
        b += rect(x, top, 280, 1500 - top + k * 40, c, 0, 8) + path(f'M{x-16},{top} L{x+40},{top-70} H{x+240} L{x+296},{top}Z', '#c8603a', sw=8)
        b += ''.join(rect(x + 40 + i * 130, top + 70, 80, 150, '#3a4a7a', 40, 7) + path(f'M{x+30+i*130},{top+230} h100 M{x+36+i*130},{top+190} v40 M{x+64+i*130},{top+190} v40 M{x+96+i*130},{top+190} v40', sw=8) for i in range(2))
    b += CN.bandeirinhas(600) + CN.bandeirinhas(690, sag=40)
    b += path('M-10,1400 L1090,1580 V1930 H-10Z', '#a8968e', sw=9) + ''.join(el(x + (j % 2) * 48, 1450 + j * 66 + int(x * .16), 38, 20, '#8a7a76', 4) for j in range(7) for x in range(0, 1100, 96))
    return F.svg(b + CN.tag('rua'))
def bg_museu():
    """salão de museu: parede vinho, colunas, quadros, cordão de veludo e piso xadrez"""
    b = f'<rect width="{W}" height="{H}" fill="#7a2a4a"/>' + ''.join(path(f'M{x},0 V1450', col='#8a3458', sw=44) for x in range(60, W, 150))
    b += rect(-10, -10, 1100, 130, '#4a1a30', 0, 0)
    for x in (-20, 950):
        b += rect(x, 120, 150, 1350, '#f4f0e8', 0, 9) + path(f'M{x+40},180 V1420 M{x+75},180 V1420 M{x+110},180 V1420', col='#d8d0c0', sw=12) + rect(x - 16, 110, 182, 60, '#d8d0c0', 6, 8)
    for x, c in ((180, '#4a9be8'), (720, '#2fbf71')):
        b += rect(x, 560, 180, 200, '#c9a85a', 8, 9) + rect(x + 22, 582, 136, 156, c, 4, 6) + el(x + 70, 690, 22, 16, '#22213a', 0) + path(f'M{x+90},690 v-80 l30,18', sw=10)
    b += rect(-10, 1450, 1100, 480, '#f4f0e8') + ''.join(path(f'M{x},{y} h120 v80 h-120Z', '#2a2840', sw=0) for j, y in enumerate(range(1450, 1920, 80)) for x in range((j % 2) * 120, 1100, 240))
    return F.svg(b + CN.tag('interior'))
def bg_feriado():
    """rua em festa no começo da noite: céu roxo, casas acesas, gambiarra, asfalto pintado"""
    b = ceu('#241a60', '#e87a8a') + ''.join(ci((k * 157 + 70) % 1080, (k * 89 + 50) % 700, 3 + k % 3, '#fff', 0) for k in range(30))
    for x, h, c in ((-40, 420, '#2fa0a8'), (240, 330, '#ffb347'), (560, 380, '#8a6ac0'), (840, 450, '#e8705a')):
        b += rect(x, 1430 - h, 270, h, c, 6, 8) + path(f'M{x-16},{1430-h} L{x+135},{1430-h-110} L{x+286},{1430-h}Z', '#8a3a3a') + ''.join(rect(x + 40 + i * 110, 1470 - h, 74, 86, '#ffe36a', 6, 6) for i in range(2)) + rect(x + 96, 1270, 80, 160, '#5a3424', 30, 7)
    b += CN.bandeirinhas(1030, n=18) + rect(-10, 1430, 1100, 500, '#4a4666') + ''.join(path(f'M{(k*181)%1040},{1470+(k*113)%420} l22,14', col=('#ffd23f', '#ef4f9a', '#3ee08a', '#4ad0e0')[k % 4], sw=14) for k in range(60))
    return F.svg(b + CN.tag('rua'))
def bg_orla():
    """orla de noite: lua crescente, mar com reflexos, farol, coqueiros, palquinho e calçadão de ondas"""
    b = ceu('#0e1a4a', '#3a5aa0') + path('M880,560 q90,40 30,140 q120,-10 100,-100 q-30,-70 -130,-40Z', '#fff3c4', sw=0) + ''.join(ci((k * k * 89 + k * 131 + 30) % 1080, (k * k * 47 + k * 211 + 40) % 1000, 3 + k % 3, '#fff', 0) for k in range(55))
    b += rect(-10, 1120, 1100, 300, '#1f3a78', 0, 8) + ''.join(path(f'M{(k*233)%1040},{1150+(k*47)%240} q20,-12 44,0', col=('#8fc0ee', '#ffe36a')[k % 3 == 0], sw=7) for k in range(26))
    b += path('M70,1130 L100,860 H160 L190,1130Z', '#f4f0e8', sw=8) + path('M92,940 H168 M86,1030 H174', col='#e8483a', sw=30) + rect(96, 810, 68, 54, '#ffe36a', 8, 8) + path('M90,812 L130,770 L170,812Z', '#e8483a', sw=8) + f'<path d="M96,836 L-20,760 V900Z" fill="#ffe36a" opacity=".35"/>'
    b += path('M990,1430 Q950,1190 1010,1010', sw=44) + path('M990,1430 Q950,1190 1010,1010', col='#a8784a', sw=28) + ''.join(path(f'M1010,1010 q{dx*.5},{dy-80} {dx},{dy}', sw=44) + path(f'M1010,1010 q{dx*.5},{dy-80} {dx},{dy}', col='#2f8e56', sw=28) for dx, dy in ((-160, 50), (-90, -50), (60, -70), (90, 60)))
    b += rect(-10, 1420, 1100, 510, '#e8e0d0') + ''.join(path(f'M-10,{y} ' + ' '.join(f'q65,{(-1)**i*52} 130,0' for i in range(9)), col='#3a3a5a', sw=24) for y in range(1500, 1920, 110))
    b += path('M-10,380 Q540,520 1090,380', sw=5) + ''.join(ci(x, round(385 + 280 * (x / 1080) * (1 - x / 1080)), 17, '#ffe36a', 4) for x in range(60, 1080, 120))
    return F.svg(b)

SUBS = {'mil novecentos e oitenta e cinco': '1985', 'um milhão': '1 milhão'}
KEYS = ['ASTRO', 'POP', 'BRASIL', 'LELO', 'CARAMBOLA', 'CONCHA', 'CATA-VENTO', 'ROCK', 'RIO', '1985', 'MILHÃO', 'TANQUE', 'COTINHA', 'MURO', 'GALINHA', 'PIPOCA', 'PINGUINS', 'FREVO', 'UNESCO', 'PATRIMÔNIO', 'ESPIRRO', 'AFINADO', 'FERIADO', 'PASTEL', 'LUA', 'AUTÓGRAFO', 'CANTAR']

def notas(p, t0, t1, pts):
    """notas musicais subindo"""
    out = []
    for k, (x, y, c) in enumerate(pts):
        out.append(quadro(f'{p}n{k}', pos(nota(c, 1.0), x, y)))
        C.tween(f'#{p}n{k}', {'y': 40, 'rotation': -14}, {'y': -90, 'rotation': 16, 'duration': 0.9, 'repeat': max(1, int((t1 - t0) / 0.9)), 'yoyo': True, 'ease': 'sine.inOut'}, t0 + k * 0.12)
    return out

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    nts = notas(p, t0, t1, ((70, 1150, '#ffd23f'), (900, 1080, '#4ad0e0'), (930, 1500, '#ef4f9a'), (80, 1600, '#2fbf71')))
    C.scene(t0, t1, F.bg_sunburst('#8a5ae0', '#3a2a90'), [confete(p, t0, t1, 22), *nts, lelo(p + 't', 480, 1960, 1.08, 'phone', 'laugh'), quadro(p + 'co', pos(concha(0.9), 560, 1390)), quadro(p + 'ga', pos(S_(160, 120, 1.9, CN.galinha(70, 90, 1.3)), 720, 1650))], cam='push', amount=0.07, whoosh=not first, amb='room')
    C.life(p + 't', t0, t1, bob=16); cata(p + 't', t0, t1); gira(f'#{p}co svg', t0, t1, 8, 0.3, '50% 80%'); bal(f'#{p}ga svg', t0, t1, -36, 0.2)
    cen(tilt('E SE O MAIOR', 120, '#fff'), t0 if first else t0 + 0.05, t1, 210, rot=-4, sound='pop' if first else None, anim='pop' if first else 'none')
    cen(tilt('ASTRO DO POP', 120, '#fff'), t0 if first else t0 + 0.05, t1, 350, rot=2, sound=None, anim='pop' if first else 'none')
    cen(tilt('NASCESSE NO BRASIL?', 100), at('tivesse') if first else t0 + 0.1, t1, 500, rot=3, sound='stamp' if first else None, anim='pop' if first else 'none')

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('brasil'))

# 2 ACONTECIMENTOS — a laje do Lelo
t0, t1 = t1, at('na vida')
C.scene(t0, t1, bg_laje(), [*notas('b', t0, t1, ((820, 1350, '#ffd23f'), (130, 1280, '#4ad0e0'))), lelo('t2', 500, 1960, 1.05, 'phone', 'laugh'), quadro('co2', pos(concha(1.0), 570, 1370)), quadro('ce2', pos(cesto(1.0), 40, 1650))], cam='push', amount=0.09, amb='street', dust=10)
C.life('t2', t0, t1); cata('t2', t0, t1); C.mouth('t2', [w for w in WORDS if at('canta') <= w[1] < at('e usa')])
surge('#co2 svg', at('concha')); gira('#co2 svg', at('concha') + 0.3, t1, 7, 0.3, '50% 80%')
C.sfx(t0 + 0.2, 'bird', 0.6); C.sfx(at('canta'), 'sparkle', 0.7); C.sfx(at('concha'), 'ting', 0.9); C.sfx(at('cata-vento'), 'swish', 0.9)
nome_pill('APRESENTANDO', 'LELO CARAMBOLA', t0 + 0.05, at('que canta'), 290, 104, 'bell')
cen(tilt('MICROFONE DE FEIJÃO!', 100, '#fff'), at('que canta'), at('e usa'), 330, rot=-3, sound='boing')
cen(tilt('CATA-VENTO NA CUCA!', 100), at('e usa'), t1, 330, rot=4, sound='chime')

# vida real: Rock in Rio 1985
t0, t1 = t1, at('aqui')
C.scene(t0, t1, bg_festival(), [confete('rr', at('reuniu'), t1, 22)], cam='pull', amount=0.12, amb='street', dust=16)
C.sfx(t0 + 0.2, 'crowd', 0.8); C.sfx(at('reuniu'), 'cheer', 0.9); C.sfx(at('pessoas'), 'applause', 0.8)
nome_pill('VIDA REAL', 'ROCK IN RIO', t0 + 0.05, at('em mil'), 290, 130, 'bell')
nome_pill('PRIMEIRA EDIÇÃO', '1985', at('em mil'), at('reuniu'), 290, 160, 'stamp')
nome_pill('PÚBLICO', '+1 MILHÃO!', at('reuniu'), t1, 290, 140, 'cheer')

# show no tanque
t0, t1 = t1, at('a coreografia')
tanque = S_(380, 300, 1.15, path('M20,60 H360 L330,200 H50Z', '#d8d8e4', sw=10) + el(190, 60, 170, 26, '#8fd8f5', 9) + path('M80,200 V290 M300,200 V290', sw=26) + path('M80,200 V290 M300,200 V290', col='#c9c9d6', sw=12) + ''.join(path(f'M{x},96 L{x+8},176', col='#b8b8c8', sw=10) for x in range(70, 320, 44)))
bolhas = ''.join(pos(S_(60, 60, 1.0, ci(30, 30, 24, '#e8fbff', 5) + path('M18,22 q6,-10 16,-8', col='#fff', sw=5)), x, y, f'bo{k}') for k, (x, y) in enumerate(((120, 1500), (200, 1400), (520, 1440), (90, 1330), (470, 1350))))
C.scene(t0, t1, bg_lavanderia(), [lelo('t4', 330, 1680, 0.82, 'phone', 'laugh'), quadro('co4', pos(concha(0.72), 385, 1245)), pos(tanque, 110, 1590), bolhas, cotinha('dc', 820, 1975, 0.95, 'cheer', 'laugh')], cam='push', amount=0.07, amb='street', dust=10)
C.life('t4', t0, t1, bob=18); C.life('dc', t0, t1); cata('t4', t0, t1); gira('#co4 svg', t0, t1, 8, 0.3, '50% 80%')
for k in range(5): voa(f'#bo{k}', {'y': 60, 'opacity': 0}, {'y': -150, 'opacity': 1}, t0 + k * 0.3, 1.8, 'none')
C.sfx(t0 + 0.3, 'sparkle', 0.5); C.sfx(at('dona'), 'pop', 0.6); C.sfx(at('bairro'), 'crowd', 0.8); C.sfx(at('muro'), 'cheer', 0.9)
nome_pill('PRIMEIRO SHOW', 'NO TANQUE!', t0 + 0.05, at('da mãe'), 290, 130, 'bell')
nome_pill('A MÃE', 'DONA COTINHA', at('da mãe'), at('e o bairro'), 290, 110, 'chime')
cen(tilt('CAMAROTE NO MURO!', 108, '#fff'), at('e o bairro'), t1, 330, rot=-4, sound='applause')

# a coreografia: fuga da galinha
t0, t1 = t1, at('e o planeta')
C.scene(t0, t1, bg_lavanderia(), [quadro('t5w', lelo('t5', 660, 1960, 0.95, 'run', 'surprise')), quadro('pip', pos(S_(160, 120, 2.6, CN.galinha(70, 90, 1.3)), 30, 1620))], cam='panR', amb='street', dust=12)
C.life('t5', t0, t1, bob=30); cata('t5', t0, t1); gira('#t5w', t0, t1, 7, 0.22, '660px 1900px'); voa('#pip', {'x': -260}, {'x': 120}, t0, t1 - t0, 'none'); bal('#pip svg', t0, t1, -50, 0.17)
C.sfx(t0 + 0.2, 'chicken', 0.9); C.sfx(at('foge'), 'swish', 0.8); C.sfx(at('galinha'), 'boing', 0.8); C.sfx(at('pipoca'), 'chicken', 0.9)
nome_pill('NASCE', 'O PASSINHO', t0 + 0.05, at('quando'), 290, 130, 'bell')
cen(tilt('FOGE, LELO!', 150, '#fff'), at('quando'), at('da galinha'), 320, rot=-5, sound='whistle')
nome_pill('A COREÓGRAFA', 'GALINHA PIPOCA', at('da galinha'), t1, 290, 100, 'ting')

# o planeta copia
t0, t1 = t1, at('na vida', 2)
pgs = [quadro(f'pg{k}', pos(pinguim(s), x, y)) for k, (x, y, s) in enumerate(((60, 1380, 0.8), (870, 1370, 0.8), (260, 1450, 1.0), (640, 1440, 1.0), (30, 1620, 1.25), (770, 1610, 1.25), (400, 1600, 1.4)))]
C.scene(t0, t1, bg_gelo(), pgs, cam='push', amount=0.08, amb='street', dust=26, dust_col='#ffffff')
for k in range(7): gira(f'#pg{k} svg', t0 + (k % 2) * 0.11, t1, 16 if k % 2 else -16, 0.22); bal(f'#pg{k}', t0, t1, -34, 0.22)
C.sfx(t0 + 0.2, 'sparkle', 0.6); C.sfx(at('copia'), 'camera', 0.7); C.sfx(at('pinguins') - 0.1, 'boing', 0.9)
cen(tilt('O PLANETA COPIA!', 112, '#fff'), t0 + 0.05, at('até'), 320, rot=-4, sound='chime')
nome_pill('ATÉ NA ANTÁRTIDA', 'PINGUINS!', at('até'), t1, 290, 140, 'cheer')

# vida real: frevo
t0, t1 = t1, at('já o')
C.scene(t0, t1, bg_ladeira(), [passista('pa1', 300, 1900, 0.95, 'wave', 'laugh'), quadro('so1', pos(sombrinha(1.2), 324, 1000)), passista2('pa2', 740, 1980, 0.95, 'wave', 'happy'), quadro('so2', pos(sombrinha(0.95), 796, 1125)), confete('fv', t0, t1, 18, ('#ffd23f', '#ef4f9a', '#4ad0e0', '#2fbf71'))], cam='push', amount=0.08, amb='street', dust=10)
C.life('pa1', t0, t1, bob=26); C.life('pa2', t0, t1, bob=18); gira('#so1 svg', t0, t1, 14, 0.3); gira('#so2 svg', t0, t1, -14, 0.26)
C.sfx(t0 + 0.2, 'whistle', 0.8); C.sfx(at('frevo'), 'drumroll', 0.7); C.sfx(at('unesco'), 'stamp', 0.9); C.sfx(at('humanidade'), 'applause', 0.9)
nome_pill('VIDA REAL', 'O FREVO', t0 + 0.05, at('é reconhecido'), 290, 150, 'bell')
nome_pill('RECONHECIDO PELA', 'UNESCO', at('é reconhecido'), at('como'), 290, 150, 'stamp')
cen(tilt('PATRIMÔNIO MUNDIAL!', 100, '#fff'), at('como'), t1, 330, rot=-4, sound='cheer')

# o espirro no museu
t0, t1 = t1, at('quando ele', 2)
cordao = S_(1080, 200, 1.0, ''.join(rect(x - 14, 40, 28, 150, '#ffd23f', 8, 7) + ci(x, 34, 24, '#ffd23f', 7) for x in (120, 960)) + path('M120,52 Q540,170 960,52', sw=34) + path('M120,52 Q540,170 960,52', col='#d8323a', sw=20))
C.scene(t0, t1, bg_museu(), [quadro('fr', pos(frasco(1.0, 'notas6'), 540, 1100)), lelo('t6', 290, 1960, 0.9, 'hug', 'laugh'), pos(cordao, 0, 1740), quadro('f1', pos(faisca(1.0), 500, 1090)), quadro('f2', pos(faisca(0.8, '#fff'), 900, 1300))], cam='push', amount=0.09, amb='room', dust=14)
C.life('t6', t0, t1); cata('t6', t0, t1); C.tween('#notas6', {'y': 90, 'opacity': 0}, {'y': 0, 'opacity': 1, 'duration': 0.45, 'ease': 'back.out(2.2)'}, at('afinado'))
for i_ in ('f1', 'f2'): surge(f'#{i_} svg', at('patrimônio', 2)); pulsa(at('patrimônio', 2) + 0.3, t1, f'#{i_} svg', 1.4)
C.sfx(at('espirro'), 'cough', 0.9); C.sfx(at('afinado'), 'chime', 0.9); C.sfx(at('vira'), 'drumroll', 0.6); C.sfx(at('patrimônio', 2), 'sparkle', 0.9)
nome_pill('PEÇA DE MUSEU', 'O ESPIRRO', t0 + 0.05, at('sai tão'), 290, 130, 'bell')
cen(tilt('ATCHIM EM DÓ MAIOR!', 100, '#fff'), at('sai tão'), at('que vira'), 330, rot=-4, sound='boing')
cen(tilt('VIROU PATRIMÔNIO!', 108), at('que vira'), t1, 330, rot=4, sound='applause')

# música nova: feriado, pastel e Lua
t0, t1 = t1, at('e você')
pst = [quadro(f'ps{k}', pos(pastel(0.9), x, y)) for k, (x, y) in enumerate(((130, 1400), (270, 1410), (200, 1340)))]
C.scene(t0, t1, bg_feriado(), [quadro('lu', pos(lua(0.95, 'braco7'), 700, 1040)), quadro('fo', pos(folhinha(0.95), 90, 1040)), pos(banca(1.05, '#ffd23f', '#f2b84a'), 20, 1420), *pst, lelo('t7', 610, 1990, 0.8, 'up', 'laugh'), confete('fe', t0, t1, 22)], cam='push', amount=0.07, amb='street', dust=10)
C.life('t7', t0, t1, bob=20); cata('t7', t0, t1); surge('#fo svg', at('feriado'), 0.4)
for k in range(3): surge(f'#ps{k} svg', at('pastel') + k * 0.12); bal(f'#ps{k}', at('pastel') + 0.4, t1, -30, 0.3)
voa('#lu', {'x': 420, 'y': -120}, {'x': 0, 'y': 0}, at('e a lua') - 0.3, 0.7, 'power2.out'); gira('#braco7', t0, t1, 7, 0.3, '44px 210px')
C.sfx(t0 + 0.2, 'notif', 0.8); C.sfx(at('feriado'), 'stamp', 0.9); C.sfx(at('pastel'), 'cash', 0.8); C.sfx(at('lua'), 'sparkle', 0.8); C.sfx(at('autógrafo'), 'typing', 0.7)
cen(tilt('MÚSICA NOVA!', 130, '#fff'), t0 + 0.05, at('o brasil'), 320, rot=-4, sound='pop')
nome_pill('DECRETO DO BRASIL', 'FERIADO!', at('o brasil'), at('o pastel'), 290, 150, 'bell')
nome_pill('PASTEL', 'DE GRAÇA!', at('o pastel'), at('e a lua'), 290, 140, 'coin')
cen(tilt('A LUA É FÃ!', 140), at('e a lua'), t1, 320, rot=4, sound='cheer')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, bg_orla(), [confete('q', t0, t2, 16), *notas('q', t0, t2, ((90, 1200, '#ffd23f'), (900, 1220, '#ef4f9a'))), lelo('q1', 470, 2000, 1.1, 'phone', 'happy'), quadro('coq', pos(concha(1.05), 545, 1380)), quadro('gq', pos(S_(160, 120, 1.8, CN.galinha(70, 90, 1.3)), 760, 1680))], cam='push', amount=0.08, amb='street', dust=14)
C.life('q1', t0, t2); cata('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); bal('#gq svg', t0, t2, -30, 0.2); gira('#coq svg', t0, t2, 8, 0.3, '50% 80%')
C.add(bubble('LELO CARAMBOLA', 'Canta comigo?', '#7a3fb0', 60), t0 + 0.15, t2, x=110, y=220, anim='up', sound='notif')
C.add(card(concha(0.3), 'DUETO', 'na concha'), at('que música') - 0.1, t2, x=60, y=480, rot=-7, sound='coin')
C.add(card(nota('#ffd23f', 1.2), 'SUA VEZ', 'qual música?'), at('cantar'), t2, x=750, y=480, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('na vida'), 'comedy'), (at('na vida'), at('aqui'), 'mystery'), (at('aqui'), at('na vida', 2), 'comedy'), (at('na vida', 2), at('já o'), 'mystery'), (at('já o'), at('e você'), 'comedy'), (at('e você'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('mundo', 'swish', .6), ('outra realidade', 'sparkle', .5), ('cabeça', 'pop', .5), ('primeiro rock', 'riser', .4),
    ('tanque', 'thud', .5), ('inteiro', 'tick', .6), ('planeta', 'riser', .4), ('humanidade', 'chime', .6),
    ('lelo sai', 'pop', .5), ('graça', 'coin', .7), ('cantar', 'sparkle', .6), ('carambola', 'cheer', .6))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)
def enxuga_sfx(gap=0.45):
    """fica ~1 efeito por segundo ou mais. Prioridade: transições, sons das piadas, rótulos, enfeites"""
    if M:
        M.apply()
        # riscos do whip só no topo: os de baixo passavam sobre a legenda e os rostos
        fora = re.compile(r'<div id="(mfxw\w+?_(?:[3-9]))"[^>]*></div>')
        ids = [i for e in C.els for i in fora.findall(e)]
        C.els[:] = [fora.sub('', e) for e in C.els]
        C.tl[:] = [l for l in C.tl if not any(f'"#{i}"' in l for i in ids)]
    def prio(n):
        if n.startswith('fx_') and n not in ('fx_ring', 'fx_sparkle'): return 0
        if n in ('wrong', 'slam', 'cheer', 'cough', 'dog', 'horn', 'stamp', 'buzz', 'coin'): return 1
        if n in ('boing', 'notif', 'ting', 'bell', 'applause', 'cash', 'chime', 'whistle', 'glitch', 'typing', 'sparkle', 'bird', 'crowd'): return 2
        return 3
    fica = []
    for t, n, v in sorted(C.sfx_list, key=lambda x: (prio(x[1]), x[0])):
        if not any(abs(t - u) < (0.3 if prio(n) == 0 else gap) for u, _, _ in fica): fica.append((t, n, v))
    C.sfx_list[:] = sorted(fica)

if M:   # acentos nas coisas que aparecem sem rótulo
    M.accent('ring', at('espirro'), 540, 1250, 200)
    M.accent('sparkle', at('autógrafo'), 780, 1180, 200)

enxuga_sfx()
F.main(C, MUSIC)
