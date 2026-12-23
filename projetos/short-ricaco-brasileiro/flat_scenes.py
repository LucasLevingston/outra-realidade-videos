"""Short #128: E se o homem mais rico do mundo fosse brasileiro? (2D flat, engine/py/flat2d.py). Personagens fictícios."""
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
F.CAST['juvenal'] = dict(skin='#e0a878', hair='calvo', hc='#eceaf2', shirt='#f2a81e', pants='#6a3a9a', shoe='#ef6fa2', bigode=True, glasses=True, roupa='manga', sobr='grossa', rosto='cheio', larg=1.14, alt=0.94, rugas=True)
F.CAST['zuleide'] = dict(skin='#8a5434', hair='short', hc='#2a1a18', shirt='#4a9be8', pants='#4a9be8', shoe='#3a2a4a', roupa='vestido', estampa='flores', lenco='#e8483a', cilios=True, batom='#a8304a', brinco='argola', rosto='oval', larg=1.0, alt=0.98)
F.CAST['colhedora'] = dict(skin='#6a3e28', hair='bob', hc='#1d1a26', shirt='#e8483a', pants='#2f4a9a', shoe='#8a5a3c', roupa='manga', estampa='listras', cor2='#ffd23f', cilios=True, rosto='redondo')
F.CAST['recenseadora'] = dict(skin='#f2c49b', hair='bun', hc='#b85a2a', shirt='#f4f0e8', pants='#2f3a66', shoe='#1d1a26', roupa='polo', glasses=True, sardas=True, cilios=True, rosto='fino', larg=0.9)
F.CAST['feirante'] = dict(skin='#c9885c', hair='curly', hc='#1d1a26', shirt='#2fbf71', pants='#3c3c5a', shoe='#1d1a26', barba='rala', roupa='polo', rosto='quadrado', larg=1.08)

def porco(cid):
    """chapéu de porquinho-cofrinho, com moeda entrando na fenda (coordenadas da cabeça)"""
    b = path('M-60,-738 v30 M-22,-730 v28 M34,-730 v28 M70,-738 v30', sw=24) + path('M-60,-738 v30 M-22,-730 v28 M34,-730 v28 M70,-738 v30', col='#f08ab0', sw=12)
    b += el(0, -790, 110, 66, '#f59ac0', 9) + path('M-108,-800 q-30,-6 -22,-30 q14,-10 18,8', sw=8)
    b += path('M20,-848 l18,-40 26,36Z', '#f59ac0', sw=7) + ci(96, -792, 46, '#f59ac0', 8) + el(128, -782, 22, 27, '#ef6fa2', 6) + ci(122, -786, 5, OL, 0) + ci(136, -786, 5, OL, 0) + ci(92, -810, 8, OL, 0)
    b += path('M-46,-850 H10', sw=14)
    return b + f'<g id="{cid}-md">' + ci(-18, -884, 28, '#ffd23f', 7) + path('M-18,-898 v28', col='#c8901a', sw=7) + '</g>'
def juvenal(cid, x, y, s, pose='up', face='laugh', avental=False):
    """Juvenal Cascalho: porquinho na cabeça, suspensórios, gravata de bolinhas, broche de tampa e pantufas de pompom"""
    ch = char(cid, 'juvenal', x, y, s, pose, face)
    corpo = path('M-74,-428 L-52,-208 M74,-428 L52,-208', sw=30) + path('M-74,-428 L-52,-208 M74,-428 L52,-208', col='#2fbf71', sw=18)
    if avental:
        corpo += path('M-62,-360 H62 L82,-130 H-82Z', '#fff6e0', sw=7) + path('M-36,-250 h72 v50 h-72Z', '#e8483a', sw=6)
    corpo += path('M0,-418 L-58,-448 V-386Z M0,-418 L58,-448 V-386Z', '#e8483a', sw=7) + ci(0, -418, 15, '#e8483a', 6) + ''.join(ci(px, py, 6, '#fff', 0) for px, py in ((-42, -426), (-30, -404), (42, -426), (30, -404)))
    corpo += ci(48, -316, 26, '#4ad0e0', 6) + ci(48, -316, 12, '#fff6e0', 4)
    corpo += ''.join(ci(q * 62 + dx, -34 + dy, 22, '#fff6e0', 5) for q in (-1, 1) for dx, dy in ((-10, 0), (12, -4), (2, 10)))
    return _na_cabeca(_no_corpo(ch, cid, corpo), porco(cid))
def moeda_pula(cid, t0, t1):
    C.tween(f'#{cid}-md', {'y': -30}, {'y': 34, 'duration': 0.5, 'repeat': max(1, int((t1 - t0) / 0.5)), 'yoyo': True, 'ease': 'power1.in'}, t0)
def zuleide(cid, x, y, s, pose='point', face='angry'):
    """Dona Zuleide, a vizinha: lenço vermelho, avental e caderneta de fiado"""
    ch = char(cid, 'zuleide', x, y, s, pose, face)
    corpo = path('M-54,-330 H54 L76,-140 H-76Z', '#ffd23f', sw=7) + path('M-44,-240 h88', col=OL, sw=5) + rect(-38, -224, 76, 50, '#fff6e0', 8, 5)
    corpo += rect(-140, -300, 74, 96, '#2fbf71', 8, 7) + path('M-124,-276 h42 M-124,-256 h42 M-124,-236 h28', col='#fff', sw=6)
    return _no_corpo(ch, cid, corpo)
def colhedora(cid, x, y, s, pose='hug', face='happy'):
    ch = char(cid, 'colhedora', x, y, s, pose, face)
    peneira = el(0, -300, 150, 46, '#c98a4a', 8) + ''.join(ci(px, py, 17, '#e8483a', 5) for px, py in ((-90, -312), (-52, -322), (-14, -314), (24, -324), (62, -312), (96, -304), (-30, -296), (36, -298)))
    chapeu = el(0, -708, 215, 46, '#f2c862', 8) + path('M-100,-716 Q-90,-832 0,-832 Q90,-832 100,-716Z', '#f2c862', sw=8) + path('M-98,-736 Q0,-714 98,-736', col='#e8483a', sw=20)
    return _na_cabeca(ch.replace('</svg>', peneira + '</svg>', 1), chapeu)
def recenseadora(cid, x, y, s, pose='phone', face='happy'):
    ch = char(cid, 'recenseadora', x, y, s, pose, face)
    corpo = path('M-86,-420 L-34,-436 L-26,-210 L-92,-206Z M86,-420 L34,-436 L26,-210 L92,-206Z', '#4a6ad8', sw=7)
    tablet = rect(6, -500, 130, 160, '#2a2840', 16, 7) + rect(20, -486, 102, 130, '#e8fbff', 6, 4) + path('M36,-456 h70 M36,-426 h70 M36,-396 h44', col='#4a6ad8', sw=9)
    return _no_corpo(ch, cid, corpo).replace('</svg>', tablet + '</svg>', 1)

# ---------- bichos e objetos
def banca(s=1.0, c='#e8483a', frutas='#ffd23f'):
    b = path('M30,90 V330 M330,90 V330', sw=22) + path('M6,96 L40,20 H320 L354,96Z', c, sw=9) + ''.join(path(f'M{x},96 q29,44 58,0', ('#fff6e0', c)[k % 2], sw=7) for k, x in enumerate(range(6, 340, 58)))
    b += rect(14, 232, 332, 110, '#c98a4a', 8, 9) + path('M14,286 H346', col='#8a5a3c', sw=8) + ''.join(ci(46 + i * 38 + (j % 2) * 19, 214 - j * 30, 22, frutas, 6) for j in range(2) for i in range(8 - j))
    return S_(360, 350, s, b)
def faisca(s=1.0, c='#ffd23f'):
    return S_(100, 100, s, path('M50,2 L60,36 L94,20 L70,50 L98,70 L62,66 L56,98 L42,66 L8,82 L30,52 L2,30 L40,36Z', c, sw=6))
def moeda(s=1.0):
    return S_(100, 100, s, ci(50, 50, 44, '#ffd23f', 8) + ci(50, 50, 28, '#ffe98a', 5) + path('M50,36 v28', col='#c8901a', sw=9))
def pote(s=1.0, c='#8fd8f5'):
    return S_(240, 200, s, path('M24,30 H216 L196,182 Q120,200 44,182Z', c, sw=9) + el(120, 30, 96, 22, '#e8fbff', 9) + path('M52,70 L62,160', col='#fff', sw=12)
              + ci(92, 110, 9, OL, 0) + ci(152, 110, 9, OL, 0) + path('M96,136 q26,26 52,0', sw=7))
def tampa(s=1.0, c='#e8483a'):
    return S_(240, 80, s, el(120, 50, 108, 24, c, 9) + path('M40,46 Q44,16 120,16 Q196,16 200,46Z', c, sw=8) + rect(92, 2, 56, 22, c, 10, 7) + path('M62,34 q20,-10 46,-10', col='#fff', sw=8))
def xicara(s=1.0):
    """a xícara gigante, vista de frente, sem a água da frente (a capivara fica dentro)"""
    return S_(620, 200, s, el(310, 90, 270, 76, '#f4f0e8', 10) + el(310, 92, 236, 56, '#6a3a22', 8) + path('M140,80 q60,-22 130,-22', col='#a8704a', sw=12))
def xicara_frente(s=1.0):
    b = path('M548,120 q130,0 92,100 q-24,56 -130,50', sw=56) + path('M548,120 q130,0 92,100 q-24,56 -130,50', col='#f4f0e8', sw=36)
    b += path('M40,90 Q310,230 580,90 Q560,360 420,410 H200 Q60,360 40,90Z', '#f4f0e8', sw=10) + ''.join(ci(x, y, 24, c, 6) for x, y, c in ((150, 240, '#e8483a'), (240, 300, '#ffd23f'), (340, 312, '#2fbf71'), (440, 282, '#4a9be8'), (500, 220, '#ef6fa2')))
    b += el(310, 432, 300, 40, '#4a9be8', 10) + el(310, 420, 190, 20, '#8fc0ee', 6)
    return S_(660, 480, s, b)
def capivara(s=1.0):
    """Duquesa: capivara de touca de banho e colar de pérolas"""
    b = el(130, 200, 108, 74, '#a8744a', 9)
    b += path('M62,96 Q60,40 130,40 H178 Q232,48 228,112 Q226,168 160,168 Q68,168 62,96Z', '#b8845a', sw=9)
    b += el(202, 126, 36, 38, '#8a5a3c', 7) + ci(194, 114, 6, OL, 0) + ci(216, 114, 6, OL, 0) + path('M186,146 q18,16 36,0', sw=6)
    b += path('M112,90 q14,-14 28,0', sw=8) + path('M168,88 q12,-12 24,0', sw=8) + el(76, 48, 17, 22, '#8a5a3c', 7)
    b += path('M62,70 Q70,2 140,8 Q196,14 190,52 Q120,44 62,70Z', '#ef6fa2', sw=8) + ''.join(ci(x, y, 7, '#fff', 0) for x, y in ((96, 40), (132, 26), (164, 36)))
    b += ''.join(ci(x, round(178 + 30 * (1 - ((x - 130) / 80) ** 2)), 12, '#fff6e0', 4) for x in range(56, 210, 25))
    return S_(260, 280, s, b)
def vapor(x, y, sid, t0, t1):
    out = quadro(sid, pos(S_(120, 220, 1.0, path('M40,200 q-40,-50 0,-90 q40,-40 0,-90 M84,210 q-30,-40 0,-76 q30,-34 0,-70', col='#fff', sw=16)), x, y))
    C.tween(f'#{sid} svg', {'y': 30, 'opacity': 0.2}, {'y': -40, 'opacity': 0.95, 'duration': 0.8, 'repeat': max(1, int((t1 - t0) / 0.8)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
    return out
def saca(s=1.0):
    return S_(200, 230, s, path('M50,50 Q10,120 22,214 H178 Q190,120 150,50Z', '#d8b878', sw=9) + path('M50,50 L38,18 L76,32 L100,8 L124,32 L162,18 L150,50Z', '#d8b878', sw=8) + path('M52,56 H148', col='#8a5a3c', sw=12)
              + el(100, 140, 34, 46, '#6a3a22', 6) + path('M100,98 q-22,42 0,84', col='#d8b878', sw=8))
def churrasqueira(s=1.0):
    b = rect(30, 120, 320, 240, '#b84a3a', 8, 9) + ''.join(path(f'M30,{y} H350', col='#e8a080', sw=5) for y in range(160, 360, 42)) + rect(64, 150, 252, 92, '#2a2030', 8, 8)
    b += ''.join(path(f'M{x},238 q-16,-36 10,-62 q-2,26 18,34 q10,14 -2,28Z', '#ffb02e', sw=5) for x in range(90, 290, 52))
    for y in (128, 150):
        b += path(f'M0,{y} H380', sw=10) + ''.join(rect(x, y - 20, 44, 34, '#9a4a2a', 10, 6) for x in (70, 130, 190, 250))
    return S_(380, 370, s, b)
def sofa(s=1.0):
    b = rect(40, 20, 620, 250, '#2f8f8a', 60, 10) + rect(0, 150, 120, 230, '#3fa8a2', 50, 10) + rect(580, 150, 120, 230, '#3fa8a2', 50, 10)
    b += rect(100, 230, 250, 110, '#4ab8b0', 30, 9) + rect(350, 230, 250, 110, '#4ab8b0', 30, 9) + rect(90, 320, 520, 70, '#2f8f8a', 20, 9) + path('M110,390 v40 M590,390 v40', sw=28)
    b += ''.join(ci(x, y, 9, '#ffd23f', 4) for x in (190, 350, 510) for y in (90, 150)) + rect(130, 150, 110, 100, '#ffd23f', 30, 8)
    return S_(700, 440, s, b)
def paes(s=1.0):
    b = ''.join(el(x, y, 38, 24, '#e8b05a', 7) + path(f'M{x-18},{y-6} q18,-10 36,0', col='#a8702a', sw=6) for x, y in ((60, 62), (116, 48), (162, 66)))
    return S_(220, 190, s, b + path('M26,70 H196 L176,180 H46Z', '#d8b878', sw=9) + path('M46,110 H176', col='#a8884a', sw=8))

# ---------- cenários (nada de placa ou letreiro entre y=780 e 1000, onde fica a legenda)
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def nuvem(x, y, s=1.0):
    return ''.join(el(x + dx * s, y + dy * s, rx * s, ry * s, '#fff', 0) for dx, dy, rx, ry in ((0, 0, 90, 44), (70, -20, 66, 46), (-70, 10, 58, 34)))
def bg_cozinha():
    """cozinha do Juvenal: azulejo, prateleiras lotadas de potes e tampas, janela e piso xadrez"""
    b = f'<rect width="{W}" height="{H}" fill="#ffe6b8"/>' + ''.join(path(f'M{x},0 V1460', col='#f2d498', sw=5) for x in range(0, W, 120)) + ''.join(path(f'M0,{y} H{W}', col='#f2d498', sw=5) for y in range(60, 1460, 120))
    cores = ('#e8483a', '#4a9be8', '#2fbf71', '#ef6fa2', '#8a6ac0', '#ffb02e')
    for j, y in enumerate((640, 800)):
        for x0 in (-20, 760):
            b += rect(x0, y, 340, 26, '#a26b45', 4, 7)
            b += ''.join(rect(x0 + 16 + i * 108, y - 76, 86, 76, cores[(i + j * 2) % 6], 14, 6) + rect(x0 + 10 + i * 108, y - 96, 98, 26, cores[(i + j + 3) % 6], 10, 6) for i in range(3))
    b += rect(370, 500, 340, 280, '#8fd8f5', 14, 10) + nuvem(540, 620, .7) + path('M540,500 V780 M370,640 H710', sw=9) + path('M360,490 q60,120 0,300 h-50 v-300Z M720,490 q-60,120 0,300 h50 v-300Z', '#e8483a', sw=7)
    b += rect(-10, 1460, 1100, 470, '#f4f0e8') + ''.join(path(f'M{x},{y} h120 v80 h-120Z', '#e8705a', sw=0) for j, y in enumerate(range(1460, 1920, 80)) for x in range((j % 2) * 120, 1100, 240))
    return F.svg(b + CN.tag('interior'))
def bg_cafezal():
    """cafezal: morros com fileiras de pés de café carregados, terreiro e sol"""
    b = ceu('#6fc8f0', '#fff0c8') + ci(900, 600, 90, '#ffe36a', 5) + nuvem(220, 330, .9) + nuvem(720, 420, .6)
    b += path('M-10,1100 Q260,820 560,1040 Q820,880 1090,1020 V1930 H-10Z', '#7ab84a', sw=8)
    for j in range(5):
        y = 1110 + j * 95; r = 30 + j * 8
        for k in range(1100 // (r * 2) + 2):
            x = k * r * 2 + (j % 2) * r
            b += ci(x, y + (k % 3) * 6, r, '#2f8f52', 5) + ''.join(ci(x + dx * r / 40, y + dy * r / 40, r * .14, '#e8483a', 3) for dx, dy in ((-14, -6), (10, 8), (16, -18)))
    b += path('M-10,1580 Q540,1540 1090,1580 V1930 H-10Z', '#c8804a', sw=9) + ''.join(el((k * 173) % 1080, 1620 + (k * 79) % 270, 10, 7, '#6a3a22', 0) for k in range(150))
    return F.svg(b + CN.tag('rua'))
def bg_jardim():
    """jardim da mansão: céu rosado, casarão com colunas, cerca viva, ladrilhos e piscininha"""
    b = ceu('#ff9aa8', '#ffe6b0') + nuvem(880, 330, .8) + nuvem(170, 520, .6)
    b += rect(140, 900, 800, 440, '#fff6e0', 6, 9) + path('M110,900 L540,660 L970,900Z', '#c8603a', sw=9) + ci(540, 800, 44, '#8fd8f5', 8)
    b += ''.join(rect(x, 940, 56, 390, '#f4f0e8', 4, 7) for x in (190, 350, 680, 840)) + ''.join(rect(x, 1010, 90, 130, '#8a6ac0', 45, 7) for x in (250, 740)) + rect(460, 1090, 160, 240, '#8a5a3c', 80, 8)
    b += ''.join(ci(x, 1340, 80, '#3fae66', 7) for x in range(0, 1150, 120)) + ''.join(ci((k * 137) % 1080, 1310 + (k * 29) % 60, 13, ('#ef4f9a', '#ffd23f', '#fff')[k % 3], 4) for k in range(26))
    b += rect(-10, 1390, 1100, 540, '#e8c898', 0, 8) + ''.join(path(f'M-10,{y} H1090', col='#c8a070', sw=6) for y in range(1470, 1920, 100)) + ''.join(path(f'M{x},1390 L{(x-540)*1.8+540:.0f},1920', col='#c8a070', sw=6) for x in range(0, 1100, 180))
    return F.svg(b + CN.tag('rua'))
def bg_multidao():
    """praça lotada: prédios coloridos e um mar de gente até o horizonte"""
    b = ceu('#5ab8f0', '#d8f4ff') + nuvem(200, 420, .8) + nuvem(850, 560, .7)
    for k in range(8):
        x = k * 145 - 40; h = 260 + (k * 97) % 230; c = ('#ef6fa2', '#ffd98a', '#2fc4c9', '#9ad86a', '#ff8a5a', '#8fc0ee')[k % 6]
        b += rect(x, 1200 - h, 135, h, c, 4, 6) + ''.join(rect(x + 20 + i * 60, 1225 - h + j * 70, 36, 42, '#3a4a7a', 4, 4) for i in range(2) for j in range(h // 80))
    rng = __import__('numpy').random.default_rng(8)
    b += rect(-10, 1200, 1100, 730, '#8a7a9a', 0, 8)
    for j in range(8):
        r = 22 + j * 5
        for i in range(1100 // int(r * 2.2) + 2):
            b += CN.pessoa(int(i * r * 2.2 + (j % 2) * r), 1215 + j * 74 + j * j * 3, r, rng, ('#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2', '#f4f0e8')[(i * 5 + j) % 6], bracos=(i + j) % 5 == 0)
    return F.svg(b)
def bg_churrasco():
    """quintal à noitinha com a fila da farofa subindo em curva até a Lua"""
    b = ceu('#1b1850', '#e8808a') + ''.join(ci((k * 211 + 40) % 1080, (k * 97 + 40) % 760, 3 + k % 3, '#fff', 0) for k in range(40))
    b += ci(820, 640, 150, '#fff3c4', 9) + ''.join(ci(x, y, r, '#f0dc9a', 0) for x, y, r in ((760, 590, 28), (880, 690, 36), (870, 570, 16)))
    b += rect(-10, 1200, 1100, 730, '#3f8e5a', 0, 8) + rect(-10, 1150, 1100, 90, '#c8603a', 0, 8) + ''.join(path(f'M{x},1150 v90', col='#8a3a2a', sw=6) for x in range(40, 1080, 90))
    rng = __import__('numpy').random.default_rng(5)
    pts = [(130, 1420), (300, 1350), (470, 1300), (560, 1210), (480, 1130), (370, 1080), (340, 990), (420, 920), (530, 880), (620, 810), (700, 730), (790, 680)]
    fila = []
    for k in range(len(pts) - 1):
        for u in (0, .5):
            (x0, y0), (x1, y1) = pts[k], pts[k + 1]
            fila.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
    for n, (x, y) in reversed(list(enumerate(fila))):
        r = max(9, int(42 - n * 1.5))
        b += CN.pessoa(int(x), int(y), r, rng, ('#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2', '#f4f0e8')[n % 6])
    b += CN.bandeirinhas(540, sag=30)
    return F.svg(b + CN.tag('rua'))
def bg_feira():
    """feira de rua em 1994: toldos listrados, casas antigas, caixotes e calçada"""
    b = ceu('#7fd0f5', '#fff0d0') + nuvem(860, 360, .8) + ci(170, 560, 76, '#ffe36a', 5)
    for k, (x, c) in enumerate(((-40, '#e8a070'), (240, '#9ac8b8'), (520, '#f2d878'), (800, '#d898b8'))):
        top = 900 + (k % 2) * 80
        b += rect(x, top, 280, 1420 - top, c, 0, 8) + path(f'M{x-12},{top} L{x+140},{top-90} L{x+292},{top}Z', '#c8603a', sw=8) + ''.join(rect(x + 36 + i * 130, top + 60, 76, 110, '#3a4a7a', 6, 7) for i in range(2))
    b += ''.join(path(f'M{x},1180 h180 l24,90 h-228Z', ('#e8483a', '#4a9be8')[k % 2], sw=8) + ''.join(path(f'M{x-24+i*57},1270 q28,40 57,0', ('#fff6e0', '#ffd23f')[i % 2], sw=6) for i in range(4)) for k, x in enumerate((60, 450, 840)))
    b += rect(-10, 1420, 1100, 510, '#b8a8a0', 0, 8) + ''.join(el(x + (j % 2) * 48, 1470 + j * 66, 38, 20, '#8a7a76', 4) for j in range(7) for x in range(0, 1100, 96))
    return F.svg(b + CN.tag('rua'))
def bg_sala():
    """sala aconchegante: papel de parede listrado, janela, quadro de pote, abajur, tapete"""
    b = f'<rect width="{W}" height="{H}" fill="#8a4a7a"/>' + ''.join(path(f'M{x},0 V1500', col='#9a5a8a', sw=40) for x in range(40, W, 130))
    b += rect(90, 520, 250, 250, '#ffd98a', 10, 12) + path('M150,620 H280 L264,720 H166Z', '#8fd8f5', sw=7) + el(215, 612, 76, 18, '#e8483a', 7)
    b += rect(700, 480, 300, 300, '#1b2860', 12, 11) + ci(920, 560, 40, '#fff3c4', 5) + path('M850,480 V780 M700,630 H1000', sw=9)
    b += path('M990,1460 V1050', sw=18) + path('M920,1060 L950,950 H1030 L1060,1060Z', '#ffd23f', sw=8)
    b += rect(-10, 1500, 1100, 430, '#c98a4a', 0, 9) + ''.join(path(f'M-10,{y} H1090', col='#a86a3a', sw=6) for y in range(1570, 1920, 80)) + el(540, 1760, 500, 130, '#e8705a', 9) + el(540, 1760, 380, 90, '#ffd98a', 7)
    return F.svg(b + CN.tag('interior'))
def bg_praca():
    """praça de noite com coreto iluminado, lua, morros com janelinhas, gambiarra e calçada de pedrinhas"""
    b = ceu('#0e1a4a', '#6a5ab0') + ''.join(ci((k * k * 89 + k * 131 + 30) % 1080, (k * k * 47 + k * 211 + 40) % 900, 3 + k % 3, '#fff', 0) for k in range(55))
    b += ci(940, 620, 70, '#fff3c4', 6) + path('M-10,1180 Q250,980 540,1140 Q820,960 1090,1120 V1500 H-10Z', '#2a2a6a', sw=8) + ''.join(rect((k * 89) % 1060, 1140 + (k * 53) % 150, 16, 20, '#ffe36a', 3, 0) for k in range(40))
    b += rect(250, 1360, 580, 90, '#f4f0e8', 10, 9) + ''.join(rect(x, 1110, 22, 250, '#f4f0e8', 4, 6) for x in (280, 420, 640, 780)) + path('M230,1120 Q540,880 850,1120Z', '#e8483a', sw=9) + ci(540, 990, 18, '#ffd23f', 6)
    b += rect(-10, 1450, 1100, 480, '#c8c0d8', 0, 8) + ''.join(el(x + (j % 2) * 48, 1500 + j * 64, 36, 18, '#9a90b0', 4) for j in range(7) for x in range(0, 1100, 96))
    b += path('M-10,500 Q540,660 1090,500', sw=5) + ''.join(ci(x, round(505 + 310 * (x / 1080) * (1 - x / 1080)), 17, '#ffe36a', 4) for x in range(60, 1080, 120))
    return F.svg(b)

SUBS = {'mil novecentos e noventa e quatro': '1994', 'duzentos milhões': '200 milhões'}
KEYS = ['RICO', 'BRASILEIRO', 'JUVENAL', 'CASCALHO', 'COFRINHO', 'TAMPA', 'POTE', 'BRASIL', 'CAFÉ', 'XÍCARA', 'CAPIVARA', 'DUQUESA', 'CENSO', '200', 'MILHÕES', 'CHURRASCO', 'FAROFA', 'LUA', 'REAL', '1994', 'MOEDINHA', 'SOFÁ', 'ZULEIDE', 'FIADO', 'PEDIR']

def moedas(p, t0, t1, pts, s=1.0):
    """moedas flutuando"""
    out = []
    for k, (x, y) in enumerate(pts):
        out.append(quadro(f'{p}m{k}', pos(moeda(s), x, y)))
        C.tween(f'#{p}m{k}', {'y': 40, 'rotation': -18, 'transformOrigin': f'{x + 50 * s:.0f}px {y + 50 * s:.0f}px'}, {'y': -70, 'rotation': 18, 'transformOrigin': f'{x + 50 * s:.0f}px {y + 50 * s:.0f}px', 'duration': 0.8, 'repeat': max(1, int((t1 - t0) / 0.8)), 'yoyo': True, 'ease': 'sine.inOut'}, t0 + k * 0.12)
    return out
def porco_galinha(s=1.0): return S_(160, 120, s, CN.galinha(70, 90, 1.3))

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    ms = moedas(p, t0, t1, ((70, 1150), (900, 1100), (930, 1480), (60, 1520), (900, 1300)), 1.1)
    C.scene(t0, t1, F.bg_sunburst('#ffc830', '#e8781e'), [confete(p, t0, t1, 22, ('#2fbf71', '#ffffff', '#4a9be8', '#ffd23f')), *ms, juvenal(p + 't', 460, 1960, 1.05, 'up', 'laugh'), quadro(p + 'ca', pos(capivara(1.25), 700, 1580))], cam='push', amount=0.07, whoosh=not first, amb='room')
    C.life(p + 't', t0, t1, bob=16); moeda_pula(p + 't', t0, t1); bal(f'#{p}ca svg', t0, t1, -30, 0.25)
    cen(tilt('E SE O HOMEM', 120, '#fff'), t0 if first else t0 + 0.05, t1, 210, rot=-4, sound='pop' if first else None, anim='pop' if first else 'none')
    cen(tilt('MAIS RICO DO MUNDO', 110), t0 if first else t0 + 0.05, t1, 350, rot=2, sound=None, anim='pop' if first else 'none')
    cen(tilt('FOSSE BRASILEIRO?', 104), at('fosse') if first else t0 + 0.1, t1, 490, rot=3, sound='stamp' if first else None, anim='pop' if first else 'none')

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.sfx(at('rico'), 'cash', 0.7); C.flash(at('brasileiro'))

# 2 ACONTECIMENTOS — a cozinha e a tampa
t0, t1 = t1, at('na vida')
C.scene(t0, t1, bg_cozinha(), [juvenal('t2', 390, 1960, 1.0, 'wave', 'laugh'), quadro('po2', pos(pote(1.35), 670, 1500)), quadro('tp2', pos(tampa(1.35), 670, 1460)), quadro('fa2', pos(faisca(1.3), 920, 1380))], cam='push', amount=0.08, amb='room', dust=10)
C.life('t2', t0, t1); moeda_pula('t2', t0, t1); C.mouth('t2', [w for w in WORDS if at('que usa') <= w[1] < at('e inventou')])
C.tween('#tp2', {'opacity': 0}, {'opacity': 1, 'duration': 0.08}, at('a tampa'))   # a tampa só aparece quando voa
voa('#tp2 svg', {'x': -40, 'y': -460, 'rotation': -220}, {'x': 0, 'y': 0, 'rotation': 0}, at('a tampa'), max(0.3, at('o pote') - at('a tampa')), 'power2.in')
surge('#fa2 svg', at('o pote') + 0.05)
C.sfx(t0 + 0.2, 'ting', 0.6); C.sfx(at('cofrinho'), 'coin', 0.9); C.sfx(at('a tampa'), 'swish', 0.8); C.sfx(at('o pote') + 0.05, 'slam', 0.6); C.sfx(at('o pote') + 0.35, 'sparkle', 0.7)
nome_pill('APRESENTANDO', 'JUVENAL CASCALHO', t0 + 0.05, at('que usa'), 290, 100, 'bell')
cen(tilt('COFRINHO NA CUCA!', 100, '#fff'), at('que usa'), at('e inventou'), 330, rot=-3, sound='boing')
nome_pill('A INVENÇÃO', 'TAMPA CERTA!', at('e inventou'), t1, 290, 120, 'stamp')

# vida real: café
t0, t1 = t1, at('aqui')
C.scene(t0, t1, bg_cafezal(), [colhedora('co3', 540, 1960, 1.0), pos(saca(1.3), 30, 1620), pos(saca(1.05), 210, 1700), quadro('sc3', pos(saca(1.3), 790, 1630))], cam='panR', amb='street', dust=12)
C.life('co3', t0, t1); surge('#sc3 svg', at('produtor'))
C.sfx(t0 + 0.2, 'bird', 0.8); C.sfx(at('maior'), 'drumroll', 0.6); C.sfx(at('café'), 'ting', 0.9); C.sfx(at('planeta'), 'applause', 0.8)
nome_pill('VIDA REAL', 'O BRASIL', t0 + 0.05, at('é o maior'), 290, 140, 'bell')
nome_pill('CAMPEÃO MUNDIAL', 'DO CAFÉ!', at('é o maior'), t1, 290, 150, 'stamp')

# a xícara gigante com a capivara
t0, t1 = t1, at('na vida', 2)
C.scene(t0, t1, bg_jardim(), [juvenal('t4', 270, 1900, 0.85, 'point', 'laugh'), pos(xicara(1.0), 420, 1450), quadro('cp4', pos(capivara(1.35), 560, 1270)), pos(xicara_frente(1.0), 420, 1450), vapor(470, 1250, 'va4', t0, t1), vapor(880, 1280, 'vb4', t0, t1)], cam='push', amount=0.08, amb='street', dust=10)
C.life('t4', t0, t1); moeda_pula('t4', t0, t1); voa('#cp4', {'y': 190}, {'y': 0}, at('a capivara') - 0.2, 0.5, 'back.out(1.8)'); gira('#cp4 svg', at('duquesa'), t1, 7, 0.35)
C.sfx(t0 + 0.2, 'sparkle', 0.6); C.sfx(at('grande'), 'boing', 0.8); C.sfx(at('a capivara'), 'swish', 0.8); C.sfx(at('nada'), 'pop', 0.8); C.sfx(at('dentro'), 'chime', 0.8)
nome_pill('CAFEZINHO DO', 'JUVENAL', t0 + 0.05, at('numa xícara'), 290, 140, 'bell')
cen(tilt('XÍCARA GG!', 150, '#fff'), at('numa xícara'), at('a capivara'), 320, rot=-5, sound='ting')
nome_pill('A NADADORA', 'DUQUESA', at('a capivara'), t1, 290, 140, 'chime')

# vida real: Censo
t0, t1 = t1, at('já o')
C.scene(t0, t1, bg_multidao(), [recenseadora('re5', 540, 2020, 1.05)], cam='pull', amount=0.12, amb='street', dust=10)
C.life('re5', t0, t1)
C.sfx(t0 + 0.2, 'crowd', 0.8); C.sfx(at('censo'), 'typing', 0.8); C.sfx(at('contou'), 'tick', 0.8); C.sfx(at('duzentos'), 'cheer', 0.9)
nome_pill('VIDA REAL', 'O CENSO', t0 + 0.05, at('contou'), 290, 150, 'bell')
cen(tilt('CONTANDO GENTE...', 100, '#fff'), at('contou'), at('mais de'), 330, rot=-3, sound='tick')
nome_pill('NO BRASIL', '+200 MILHÕES!', at('mais de'), t1, 290, 130, 'stamp')

# o churrasco e a fila da farofa
t0, t1 = t1, at('na vida', 3)
C.scene(t0, t1, bg_churrasco(), [juvenal('t6', 760, 1960, 0.92, 'cheer', 'laugh', avental=True), pos(churrasqueira(1.15), 40, 1490), quadro('fu6', pos(S_(120, 220, 1.3, path('M40,200 q-40,-50 0,-90 q40,-40 0,-90 M84,210 q-30,-40 0,-76 q30,-34 0,-70', col='#e8e4f0', sw=18)), 180, 1340))], cam='push', amount=0.09, amb='street', dust=16)
C.life('t6', t0, t1, bob=18); moeda_pula('t6', t0, t1); bal('#fu6 svg', t0, t1, -60, 0.6)
C.sfx(t0 + 0.2, 'horn', 0.7); C.sfx(at('churrasco'), 'cheer', 0.9); C.sfx(at('farofa'), 'pop', 0.8); C.sfx(at('volta'), 'riser', 0.6); C.sfx(at('lua'), 'sparkle', 0.9)
nome_pill('CONVIDADOS', 'TODO MUNDO!', t0 + 0.05, at('pro churrasco'), 290, 120, 'bell')
cen(tilt('CHURRASCÃO!', 140, '#fff'), at('pro churrasco'), at('e a fila'), 320, rot=-4, sound='applause')
nome_pill('FILA DA FAROFA', 'ATÉ A LUA!', at('e a fila'), t1, 290, 130, 'ting')

# vida real: o real, 1994
t0, t1 = t1, at('mesmo')
C.scene(t0, t1, bg_feira(), [char('fe7', 'feirante', 320, 1960, 1.0, 'wave', 'laugh'), pos(banca(1.25, '#e8483a', '#ffb02e'), 590, 1500), *moedas('mr', at('chamada'), t1, ((620, 1300), (780, 1230), (920, 1320)), 1.2)], cam='push', amount=0.08, amb='street', dust=10)
C.life('fe7', t0, t1)
C.sfx(t0 + 0.2, 'bird', 0.6); C.sfx(at('moeda'), 'coin', 0.9); C.sfx(at('chegou'), 'cash', 0.9); C.sfx(at('mil'), 'stamp', 0.9)
nome_pill('VIDA REAL', 'O REAL', t0 + 0.05, at('chegou'), 290, 160, 'bell')
nome_pill('NASCE A MOEDA', '1994', at('chegou'), t1, 290, 170, 'stamp')

# o sofá e a vizinha
t0, t1 = t1, at('e você')
C.scene(t0, t1, bg_sala(), [pos(sofa(1.0), 30, 1370), quadro('j8w', juvenal('t8', 330, 1960, 0.9, 'knock', 'worried')), *moedas('s8', at('moedinha'), t1, ((520, 1620), (90, 1290)), 0.9), zuleide('zu8', 830, 1980, 0.93), quadro('pa8', pos(paes(1.0), 850, 1720))], cam='push', amount=0.07, amb='room', dust=10)
C.life('t8', t0, t1); C.life('zu8', t0, t1); moeda_pula('t8', t0, t1); gira('#j8w', t0, at('e a vizinha'), 4, 0.25, '330px 1900px'); surge('#pa8 svg', at('o pão'))
C.sfx(t0 + 0.2, 'swish', 0.6); C.sfx(at('moedinha'), 'coin', 0.9); C.sfx(at('dona'), 'wrong', 0.7); C.sfx(at('cobra'), 'bell', 0.6); C.sfx(at('fiado'), 'buzz', 0.6)
cen(tilt('CADÊ A MOEDINHA?', 105, '#fff'), t0 + 0.05, at('e a vizinha'), 320, rot=-4, sound='boing')
nome_pill('A VIZINHA', 'DONA ZULEIDE', at('e a vizinha'), at('cobra'), 290, 110, 'chime')
nome_pill('CADERNETA', 'PAGA O PÃO!', at('cobra'), t1, 290, 130, 'stamp')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, bg_praca(), [confete('q', t0, t2, 16), *moedas('q', t0, t2, ((80, 1250), (900, 1200))), juvenal('q1', 450, 1990, 1.05, 'shrug', 'happy'), quadro('cq', pos(capivara(1.3), 720, 1600))], cam='push', amount=0.08, amb='street', dust=14)
C.life('q1', t0, t2); moeda_pula('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); bal('#cq svg', t0, t2, -26, 0.3)
C.add(bubble('JUVENAL CASCALHO', 'Pode pedir!', '#6a3a9a', 60), t0 + 0.15, t2, x=110, y=220, anim='up', sound='notif')
C.add(card(pote(0.5), 'UM POTE', 'com tampa'), at('pedir') - 0.1, t2, x=60, y=480, rot=-7, sound='coin')
C.add(card(moeda(1.1), 'SUA VEZ', 'o que pede?'), at('juvenal', 4), t2, x=750, y=480, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('na vida'), 'comedy'), (at('na vida'), at('aqui'), 'mystery'), (at('aqui'), at('na vida', 2), 'comedy'), (at('na vida', 2), at('já o'), 'mystery'), (at('já o'), at('na vida', 3), 'comedy'), (at('na vida', 3), at('mesmo'), 'mystery'), (at('mesmo'), at('e você'), 'comedy'), (at('e você'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('mundo', 'swish', .6), ('outra realidade', 'sparkle', .5), ('cabeça', 'pop', .5), ('sempre', 'tick', .5),
    ('cafezinho', 'pop', .5), ('pessoas', 'applause', .6), ('todo mundo', 'whistle', .5), ('noventa', 'coin', .6),
    ('sofá', 'thud', .6), ('o que ia', 'sparkle', .6), ('pedir', 'cheer', .5))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)

def enxuga_sfx(gap=0.6):
    """fica ~1 efeito por segundo. Prioridade: transições, sons das piadas, rótulos, enfeites"""
    if M:
        M.apply()
        # riscos do whip só no topo: os de baixo passavam sobre a legenda e os rostos
        fora = re.compile(r'<div id="(mfxw\w+?_(?:[3-9]))"[^>]*></div>')
        ids = [i for e in C.els for i in fora.findall(e)]
        C.els[:] = [fora.sub('', e) for e in C.els]
        C.tl[:] = [l for l in C.tl if not any(f'"#{i}"' in l for i in ids)]
    def prio(n):
        if n.startswith('fx_') and n not in ('fx_ring', 'fx_sparkle'): return 0 if n in ('fx_whip', 'fx_zoom', 'fx_iris', 'fx_band') else 2
        if n in ('wrong', 'slam', 'cheer', 'horn', 'stamp', 'buzz', 'coin'): return 1
        if n in ('boing', 'notif', 'ting', 'bell', 'applause', 'cash', 'chime', 'typing', 'sparkle', 'bird', 'crowd', 'swish'): return 2
        return 3
    fica = []
    for t, n, v in sorted(C.sfx_list, key=lambda x: (prio(x[1]), x[0])):
        if not any(abs(t - u) < (0.3 if prio(n) == 0 else gap) for u, _, _ in fica): fica.append((t, n, v))
    C.sfx_list[:] = sorted(fica)

if M:   # acentos nas coisas que aparecem sem rótulo (tampa no pote)
    M.accent('sparkle', at('o pote') + 0.05, 830, 1530, 150)

enxuga_sfx()
F.main(C, MUSIC)
