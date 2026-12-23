"""Short #126: E se o maior youtuber do mundo fosse brasileiro? (2D flat, engine/py/flat2d.py). Personagens fictícios."""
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
F.CAST['tico'] = dict(skin='#b97d55', hair='curly', hc='#2a1a14', shirt='#2fc4c9', pants='#3a5a9a', shoe='#f2a12e', estampa='listras', cor2='#fff6e0', sardas=True, sobr='grossa', rosto='oval', larg=0.94, alt=0.98)
F.CAST['dita'] = dict(skin='#8d5a3b', hair='bun', hc='#eceaf2', shirt='#8f4fc0', pants='#5a3a7a', shoe='#2fbf71', roupa='vestido', estampa='flores', cor2='#ffd23f', glasses=True, oculos='#2a7a5a', lenco='#e8483a', brinco='argola', rugas=True, cilios=True, rosto='redondo', larg=1.12, alt=0.9)
F.CAST['rapaz'] = dict(skin='#f2c49b', hair='short', hc='#b98a3a', shirt='#e8483a', pants='#4a4a62', shoe='#f4f0e8', roupa='manga', bone='#3a6a4a', rosto='fino', larg=0.92, alt=1.0)
F.CAST['gringo'] = dict(skin='#f7d0c0', hair='short', hc='#e8c060', shirt='#ffd23f', pants='#c9b48a', shoe='#8a5a3c', roupa='manga', estampa='flores', cor2='#e8483a', glasses=True, oculos='#3a6a9a', rosto='quadrado', larg=1.04, alt=1.08)
F.CAST['feirante'] = dict(skin='#a86e48', hair='bob', hc='#1d1a26', shirt='#2fbf71', pants='#3a3a5a', shoe='#e8483a', roupa='vestido', estampa='flores', cor2='#fff6e0', brinco='ouro', cilios=True, batom='#c8304a', rosto='cheio', larg=1.08, alt=0.94)

def tico(cid, x, y, s, pose='wave', face='laugh'):
    """Tico Pitomba: chapéu de palha com pregadores e uma pitomba, macacão jeans remendado, lápis no bolso, lenço vermelho"""
    ch = char(cid, 'tico', x, y, s, pose, face)
    corpo = path('M-64,-360 H64 L90,-190 Q0,-168 -90,-190Z', '#3a6ab8', sw=8) + path('M-58,-360 L-48,-440 M58,-360 L48,-440', col='#3a6ab8', sw=18)
    corpo += ci(-50, -356, 11, '#ffd23f', 4) + ci(50, -356, 11, '#ffd23f', 4)
    corpo += path('M-30,-318 h60 v52 q-30,14 -60,0Z', '#5a8ad8', sw=6) + path('M-14,-318 v-34', col='#ffd23f', sw=12) + path('M8,-318 v-40', col='#e8483a', sw=12)
    corpo += path('M30,-250 h40 v38 h-40Z', '#ef6fa2', sw=5) + path('M-72,-244 h34 v34 h-34Z', '#2fbf71', sw=5)
    corpo += path('M-50,-440 Q0,-388 50,-440 L20,-432 L0,-398 L-20,-432Z', '#e8483a', sw=6)
    cab = path('M-190,-688 Q0,-752 190,-688 Q0,-640 -190,-688Z', '#e8c060', sw=9) + path('M-108,-700 Q-104,-808 0,-812 Q104,-808 108,-700 Q0,-728 -108,-700Z', '#f2d478', sw=9)
    cab += path('M-108,-718 Q0,-748 108,-718', col='#e8483a', sw=18)
    cab += ''.join(path(f'M{x},-700 v44', col=c, sw=15) + path(f'M{x},-690 v12', sw=5) for x, c in ((-150, '#4a9be8'), (146, '#ef4f9a')))
    cab += path('M58,-750 q26,-52 60,-58', col='#3f9e5a', sw=9) + ci(64, -750, 17, '#e8a848', 5) + ci(92, -744, 15, '#e8a848', 5) + path('M112,-808 q30,-6 34,18 q-28,8 -34,-18Z', '#3f9e5a', sw=4)
    return _na_cabeca(_no_corpo(ch, cid, corpo), cab)
def dita(cid, x, y, s, pose='point', face='laugh'):
    """Vó Dita, a diretora: lenço vermelho, óculos verdes, avental de retalhos, apito e boina de diretora nenhuma"""
    ch = char(cid, 'dita', x, y, s, pose, face)
    corpo = path('M-62,-340 H62 L104,-130 Q0,-108 -104,-130Z', '#fff6e0', sw=8)
    corpo += ''.join(rect(px, py, 44, 44, c, 4, 4) for px, py, c in ((-66, -290, '#ef4f9a'), (-20, -290, '#ffd23f'), (26, -290, '#4a9be8'), (-44, -244, '#2fbf71'), (4, -244, '#e8483a'), (-66, -198, '#ffd23f'), (26, -198, '#ef4f9a')))
    corpo += path('M-56,-430 Q0,-330 56,-430', col='#ffd23f', sw=7) + rect(-20, -392, 40, 26, '#c9c9d6', 10, 5)
    return _no_corpo(ch, cid, corpo)
def rapaz(cid, x, y, s, pose='point', face='happy'):
    """o rapaz do zoológico (genérico, sem retratar ninguém): boné verde e mochila"""
    ch = char(cid, 'rapaz', x, y, s, pose, face)
    return _no_corpo(ch, cid, path('M-62,-430 L-56,-230 M62,-430 L56,-230', col='#4a7a5a', sw=22) + path('M-58,-320 H58', col='#4a7a5a', sw=12))
def gringo(cid, x, y, s, pose='temple', face='surprise'):
    """o gringo: queimado de sol, chapéu de pescador, câmera no pescoço e livrinho de português"""
    ch = char(cid, 'gringo', x, y, s, pose, face)
    corpo = path('M-60,-436 L-20,-300 M60,-436 L20,-300', sw=12) + rect(-54, -320, 108, 76, '#3a3a5a', 14, 7) + ci(0, -282, 26, '#8fd8f5', 7)
    cab = path('M-150,-674 Q0,-720 150,-674 L112,-690 Q104,-790 0,-792 Q-104,-790 -112,-690Z', '#8fbf7a', sw=9) + path('M-112,-706 Q0,-734 112,-706', col='#5a8a4a', sw=14)
    cab += ''.join(el(q * 82, -546, 30, 16, '#f08a80', 0) for q in (-1, 1))
    return _na_cabeca(_no_corpo(ch, cid, corpo), cab)
def feirante(cid, x, y, s, pose='temple', face='laugh'):
    """a feirante fofoqueira: avental listrado e flor no cabelo"""
    ch = char(cid, 'feirante', x, y, s, pose, face)
    corpo = path('M-66,-300 H66 L84,-150 H-84Z', '#fff6e0', sw=7) + ''.join(path(f'M{x},-294 L{x*1.2:.0f},-156', col='#e8483a', sw=12) for x in (-40, 0, 40))
    flor = ''.join(ci(120 + dx, -690 + dy, 20, '#ef4f9a', 5) for dx, dy in ((0, -24), (23, -7), (14, 20), (-14, 20), (-23, -7))) + ci(120, -690, 16, '#ffd23f', 4)
    return _na_cabeca(_no_corpo(ch, cid, corpo), flor)

# ---------- bichos e objetos
def caixote(s=1.0):
    return S_(300, 180, s, rect(6, 6, 288, 168, '#c98a4a', 8, 9) + path('M6,62 H294 M6,118 H294', col='#8a5a3c', sw=8) + path('M40,6 V174 M260,6 V174 M40,174 L260,6', col='#8a5a3c', sw=12))
def faisca(s=1.0, c='#ffd23f'):
    return S_(100, 100, s, path('M50,2 L60,36 L94,20 L70,50 L98,70 L62,66 L56,98 L42,66 L8,82 L30,52 L2,30 L40,36Z', c, sw=6))
def cabra(s=1.0, qid='queixo', papel=True):
    """Jurema, a cabra: branca malhada, chifres, coleira com sininho, mastigando o roteiro"""
    b = el(200, 392, 170, 18, '#8a6a4a', 0)
    b += ''.join(path(f'M{x},300 V376', sw=40) + path(f'M{x},300 V376', col='#f4f0e8', sw=26) + rect(x - 20, 368, 40, 22, '#4a3a3a', 6, 6) for x in (168, 228, 300, 350))
    b += el(262, 262, 128, 84, '#f4f0e8', 9) + el(296, 236, 50, 34, '#b8704a', 0) + el(226, 292, 28, 20, '#b8704a', 0) + path('M384,240 q36,-40 14,-58 q-30,10 -36,46Z', '#f4f0e8', sw=8)
    b += path('M112,152 L150,268 L214,250 L182,150Z', '#f4f0e8', sw=9)
    b += path('M94,62 Q56,-4 112,-6 Q92,14 122,56Z M164,56 Q190,-8 140,-8 Q164,14 138,54Z', '#c9a86a', sw=8)
    b += path('M70,82 Q-4,76 6,136 Q50,138 84,108Z M182,82 Q256,76 246,136 Q200,138 168,108Z', '#b8704a', sw=8)
    b += path('M62,100 Q66,46 126,46 Q186,46 190,100 L170,196 Q126,226 82,196Z', '#f4f0e8', sw=9) + el(100, 108, 17, 22, '#ffd23f', 5) + el(152, 108, 17, 22, '#ffd23f', 5) + rect(88, 104, 24, 9, '#22213a', 3, 0) + rect(140, 104, 24, 9, '#22213a', 3, 0)
    b += el(126, 172, 44, 30, '#f0b8b0', 6) + ci(111, 166, 5, '#22213a', 0) + ci(141, 166, 5, '#22213a', 0)
    b += f'<g id="{qid}">' + path('M104,192 q22,16 44,0', '#7a3a3a', sw=6) + path('M112,204 q14,46 28,0Z', '#d8d0c0', sw=6)
    if papel: b += path('M128,190 l92,-6 12,66 -34,-8 -20,16 -16,-18 -28,12Z', '#fff', sw=6) + ''.join(path(f'M{x},{y} h52', col='#8a8a9a', sw=6) for x, y in ((150, 206), (154, 224)))
    b += '</g>' + path('M98,232 Q152,262 200,226', col='#e8483a', sw=18) + ci(152, 262, 20, '#ffd23f', 6) + path('M152,262 v14', sw=6)
    return S_(420, 410, s, b)
def lata_celular(s=1.0, tela='#7fe0c0', luz='recl'):
    """o tripé do Tico: lata de goiabada genérica (sem marca), celular preso com pregadores e elástico, num banquinho"""
    b = path('M70,330 L48,452 M230,330 L252,452 M150,330 V452', sw=26) + path('M70,330 L48,452 M230,330 L252,452 M150,330 V452', col='#a26b45', sw=14) + rect(36, 312, 228, 30, '#c98a4a', 8, 8)
    b += path('M54,222 V300 Q150,336 246,300 V222Z', '#d8323a', sw=9) + el(150, 222, 96, 24, '#e8b0a0', 9) + el(150, 262, 46, 26, '#ffd23f', 5) + ''.join(ci(x, 262, 9, '#c8304a', 3) for x in (134, 166))
    b += rect(88, 20, 124, 208, '#22213a', 22, 9) + rect(102, 36, 96, 170, tela, 10, 5) + path('M130,100 v44 l38,-22Z', '#fff', sw=6) + f'<circle id="{luz}" cx="184" cy="54" r="10" fill="#e8483a"/>'
    b += path('M84,150 h132', col='#ffd23f', sw=10) + rect(70, 186, 30, 56, '#e8a848', 6, 5) + rect(200, 186, 30, 56, '#4a9be8', 6, 5)
    return S_(300, 460, s, b)
def elefante(s=1.0, tid='tromba', oid='orelha'):
    b = el(300, 448, 250, 26, '#6a7a4a', 0)
    b += ''.join(rect(x, 300, 80, 146, '#9a9ab8', 24, 9) + ''.join(path(f'M{x+14+k*22},440 q10,-18 20,0', '#f4f0e8', sw=4) for k in range(3)) for x in (170, 290, 410))
    b += el(340, 250, 190, 140, '#aaaac6', 10) + path('M522,230 q44,30 30,110', sw=14)
    b += el(190, 180, 130, 126, '#aaaac6', 10) + f'<g id="{oid}">' + path('M240,90 Q390,40 380,200 Q360,310 250,250Z', '#9a9ab8', sw=10) + path('M262,122 Q346,100 344,194 Q334,256 268,226Z', '#e8a8b8', sw=0) + '</g>'
    b += f'<g id="{tid}">' + path('M118,204 Q70,300 96,370 Q120,420 60,404', col=OL, sw=78) + path('M118,204 Q70,300 96,370 Q120,420 60,404', col='#aaaac6', sw=60) + ''.join(path(f'M{x},{y} h44', col='#8a8aa8', sw=6) for x, y in ((66, 282), (64, 318), (74, 350))) + '</g>'
    b += path('M156,244 q10,58 -38,70 q20,-28 14,-66Z', '#fff6e0', sw=7) + ci(146, 156, 17, '#fff', 6) + ci(142, 158, 9, '#22213a', 0) + path('M116,128 q26,-20 54,-4', sw=9) + path('M150,62 q10,-24 24,-4 q14,-22 22,2', sw=7)
    return S_(580, 480, s, b)
def filmadora(s=1.0):
    return S_(220, 160, s, rect(20, 40, 140, 100, '#c9c9d6', 16, 9) + path('M160,66 L212,44 V136 L160,114Z', '#9aa0b8', sw=9) + ci(70, 90, 30, '#22213a', 7) + ci(70, 90, 12, '#8fd8f5', 4) + rect(116, 56, 26, 16, '#e8483a', 4, 4) + rect(50, 16, 70, 26, '#9aa0b8', 6, 7))
def colher(s=1.0):
    return S_(100, 260, s, path('M50,100 V244', sw=34) + path('M50,100 V244', col='#c98a4a', sw=20) + el(50, 60, 42, 54, '#c98a4a', 8) + el(50, 58, 22, 32, '#a8682a', 0))
def claquete(s=1.0, tid='tampa'):
    b = rect(14, 84, 232, 150, '#22213a', 12, 9) + txt(130, 150, 40, 'CENA 1', '#fff') + txt(130, 204, 34, 'CUSCUZ', '#ffd23f')
    b += f'<g id="{tid}">' + rect(14, 40, 232, 42, '#f4f0e8', 6, 8) + ''.join(path(f'M{x},44 l26,34', col='#22213a', sw=18) for x in (38, 92, 146, 200)) + '</g>'
    return S_(260, 250, s, b)
def cuscuzeira(s=1.0, vid='vapc'):
    b = f'<g id="{vid}">' + ''.join(path(f'M{x},66 q-24,-26 0,-50 q24,-22 0,-44', col='#fff', sw=13) for x in (84, 130, 176)) + '</g>'
    b += el(130, 86, 78, 20, '#c9c9d6', 8) + ci(130, 62, 14, '#22213a', 6) + path('M52,88 H208 L190,180 H70Z', '#aab0c4', sw=9) + path('M62,180 H198 L214,270 Q130,294 46,270Z', '#c9c9d6', sw=9)
    b += path('M50,200 q-40,0 -30,36 M210,200 q40,0 30,36', sw=16) + path('M84,104 l8,60', col='#fff', sw=10)
    return S_(260, 290, s, b)
def placa(s=1.0, t='100 MIL'):
    """placa prateada genérica: moldura, estrela e número (sem logotipo de plataforma)"""
    b = rect(8, 8, 244, 304, '#c9cfe0', 18, 9) + rect(34, 34, 192, 252, '#eef0f8', 8, 6)
    b += path('M130,62 l22,48 52,5 -39,35 11,51 -46,-27 -46,27 11,-51 -39,-35 52,-5Z', '#aab4cc', sw=7) + txt(130, 244, 42, t) + txt(130, 274, 22, 'INSCRITOS', '#5a628a') + path('M52,52 l52,0 -52,60Z', '#ffffff', sw=0)
    return S_(260, 320, s, b)
def aviao(s=1.0):
    b = path('M40,120 Q60,62 180,68 L350,76 Q430,100 424,134 Q380,176 200,170 Q60,170 40,120Z', '#f4f0e8', sw=9) + path('M330,80 L392,6 L424,10 L404,104Z', '#e8483a', sw=8)
    b += path('M180,140 L268,230 L308,228 L272,140Z', '#4a9be8', sw=8) + ''.join(ci(x, 106, 13, '#8fd8f5', 5) for x in (210, 252, 294, 336))
    b += rect(56, 90, 66, 42, '#22213a', 18, 6) + rect(132, 90, 56, 42, '#22213a', 18, 6) + path('M120,104 h14 M186,104 L212,94', sw=9) + path('M68,100 h20', col='#fff', sw=7) + path('M76,144 q26,20 52,2', sw=7)
    return S_(440, 240, s, b)
def banca(s=1.0, c='#e8483a', frutas='#ffd23f'):
    b = path('M30,90 V330 M330,90 V330', sw=22) + path('M6,96 L40,20 H320 L354,96Z', c, sw=9) + ''.join(path(f'M{x},96 q29,44 58,0', ('#fff6e0', c)[k % 2], sw=7) for k, x in enumerate(range(6, 340, 58)))
    b += rect(14, 232, 332, 110, '#c98a4a', 8, 9) + path('M14,286 H346', col='#8a5a3c', sw=8) + ''.join(ci(46 + i * 38 + (j % 2) * 19, 214 - j * 30, 22, frutas, 6) for j in range(2) for i in range(8 - j))
    return S_(360, 350, s, b)

# ---------- cenários (nada de placa ou letreiro entre y=780 e 1000, onde fica a legenda)
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def nuvem(x, y, s=1.0):
    return ''.join(el(x + dx * s, y + dy * s, rx * s, ry * s, '#fff', 0) for dx, dy, rx, ry in ((0, 0, 90, 44), (70, -20, 66, 46), (-70, 10, 58, 34)))
def mandacaru(x, y, h):
    d = f'M{x},{y} V{y-h} M{x},{y-h*.45:.0f} h-52 v-{h*.28:.0f} M{x},{y-h*.62:.0f} h52 v-{h*.22:.0f}'
    return path(d, sw=42) + path(d, col='#3f9e5a', sw=28) + ci(x, y - h - 18, 13, '#ef4f9a', 5)
def bg_quintal():
    """quintal da avó de tarde: serra, casa de reboco azul com porta e janela, mangueira, mandacaru, cerca, chão batido"""
    b = ceu('#6fc8f0', '#ffe0a8') + ci(930, 250, 70, '#ffe36a', 0) + nuvem(250, 300) + nuvem(720, 520, .7)
    b += path('M-10,1130 Q200,900 430,1080 Q700,860 1090,1090 V1500 H-10Z', '#8a7ab8', sw=7)
    b += rect(-20, 1040, 420, 460, '#4aa8d8', 0, 9) + path('M-50,1050 L190,880 L430,1050Z', '#c8603a', sw=9) + ''.join(path(f'M{x},1046 L190,884', col='#a84a2a', sw=6) for x in range(-10, 420, 54))
    b += rect(60, 1160, 130, 340, '#2fa06a', 8, 9) + ci(164, 1340, 10, '#ffd23f', 4) + rect(240, 1150, 116, 130, '#ffe9a8', 6, 9) + path('M298,1150 V1280 M240,1215 H356', sw=8)
    b += path('M900,1500 V960', sw=62) + path('M900,1500 V960', col='#8a5a3c', sw=46) + ''.join(ci(x, y, r, '#2f9e5a', 8) for x, y, r in ((820, 920, 120), (990, 900, 130), (900, 780, 140))) + ''.join(el(x, y, 20, 27, '#ffb347', 5) for x, y in ((810, 960), (900, 870), (1000, 930), (940, 760)))
    b += rect(-10, 1500, 1100, 430, '#d89a5a') + ''.join(el((k * 263) % 1080, 1530 + (k * 97) % 360, 22, 9, '#b87a44', 0) for k in range(34))
    b += ''.join(rect(x, 1380, 24, 130, '#a26b45', 4, 6) for x in range(420, 800, 70)) + path('M400,1412 H800 M400,1462 H800', col='#8a5a3c', sw=14) + mandacaru(770, 1500, 270)
    return F.svg(b + CN.tag('rua'))
def bg_zoo():
    """zoológico: céu claro, palmeiras, morro de pedras, cerca de troncos, grama e caminho"""
    b = ceu('#8fd8f5', '#dff6ff') + nuvem(830, 330) + nuvem(200, 560, .8)
    b += path('M-10,1250 Q260,1050 540,1190 Q820,1030 1090,1200 V1600 H-10Z', '#7ac86a', sw=7)
    for x, h in ((80, 620), (1010, 540)):
        b += path(f'M{x},1500 q-30,-{h//2} 10,-{h}', sw=50) + path(f'M{x},1500 q-30,-{h//2} 10,-{h}', col='#a8784a', sw=34)
        b += ''.join(path(f'M{x+10},{1500-h} q{dx*.5},{dy-70} {dx},{dy}', col=OL, sw=44) + path(f'M{x+10},{1500-h} q{dx*.5},{dy-70} {dx},{dy}', col='#3fae66', sw=28) for dx, dy in ((-150, 40), (-90, -40), (100, -40), (160, 50)))
    b += path('M560,1430 Q590,1230 700,1260 Q740,1140 860,1210 Q990,1220 1000,1430Z', '#b8a8a0', sw=8)
    b += rect(-10, 1430, 1100, 500, '#5fae52') + path('M300,1930 Q420,1640 700,1430 H860 Q720,1700 760,1930Z', '#e8c88a', sw=6)
    b += path('M-10,1470 H1090 M-10,1540 H1090', col='#8a5a3c', sw=18) + ''.join(rect(x, 1430, 32, 150, '#a8743c', 10, 7) for x in range(20, 1100, 150))
    return F.svg(b + CN.tag('ceu'))
def bg_curral():
    """curral de manhã: celeiro vermelho, cata-vento, cerca, feno, chão de terra"""
    b = ceu('#ffb37a', '#fff0b8') + ci(180, 330, 84, '#fff6c8', 0) + nuvem(760, 270)
    b += path('M-10,1210 Q300,1050 600,1180 Q850,1090 1090,1170 V1500 H-10Z', '#9ac85a', sw=7)
    b += path('M660,1420 V1060 L850,930 L1040,1060 V1420Z', '#c8483a', sw=10) + path('M640,1072 L850,926 L1060,1072', col='#fff6e0', sw=22) + rect(770, 1220, 160, 200, '#8a2a2a', 4, 9) + path('M770,1220 L930,1420 M930,1220 L770,1420', col='#fff6e0', sw=12) + ci(850, 1100, 44, '#ffe9a8', 8)
    b += path('M150,1400 L190,700 L230,1400 M165,1180 H215 M172,1010 H208', sw=12) + ''.join(path(f'M190,690 l{dx},{dy}', col=OL, sw=34) + path(f'M190,690 l{dx},{dy}', col='#c9c9d6', sw=20) for dx, dy in ((0, -120), (114, -37), (70, 97), (-70, 97), (-114, -37))) + ci(190, 690, 26, '#e8483a')
    b += rect(-10, 1420, 1100, 510, '#c98a52') + ''.join(path(f'M{(k*197)%1080},{1460+(k*131)%400} l26,-12 M{(k*197)%1080},{1460+(k*131)%400} l24,8', col='#ffd85a', sw=6) for k in range(50))
    b += path('M-10,1330 H660 M-10,1400 H660', col='#8a5a3c', sw=18) + ''.join(rect(x, 1280, 30, 180, '#a26b45', 8, 7) for x in range(10, 650, 128))
    for x, y in ((-30, 1470), (900, 1500)):
        b += rect(x, y, 210, 140, '#f2c84a', 30, 9) + path(f'M{x+50},{y} v140 M{x+150},{y} v140', col='#c8483a', sw=10)
    return F.svg(b)
def bg_fogao():
    """cozinha de roça: parede de barro caiada, janelinha, réstia de alho, fogão a lenha com fogo, piso de tijolo"""
    b = f'<rect width="{W}" height="{H}" fill="#f2c890"/>' + ''.join(path(f'M{(k*233)%1040},{480+(k*149)%760} q20,-14 44,0', col='#dca870', sw=8) for k in range(40))
    b += rect(-10, -10, 1100, 470, '#8a4a34', 0, 0) + ''.join(path(f'M-10,{y} H1090', col='#6a3424', sw=10) for y in range(40, 460, 74)) + rect(-10, 450, 1100, 30, '#a8683c', 4, 7)
    b += rect(70, 540, 270, 260, '#8fd8f5', 8, 12) + path('M205,540 V800', sw=10) + path('M80,740 q60,-70 130,-20 q60,-50 120,0 V792 H80Z', '#5fae52', sw=6) + path('M50,530 L-6,520 V810 L50,800Z M360,530 L416,520 V810 L360,800Z', '#2fa06a', sw=9)
    b += path('M960,480 V760', col='#c9a85a', sw=14) + ''.join(el(960 + (-1) ** k * 26, 540 + k * 44, 30, 26, '#fff6e0', 6) for k in range(6))
    b += rect(-10, 1540, 1100, 390, '#b8603a') + ''.join(rect(x - (j % 2) * 80, 1550 + j * 72, 150, 62, '#c87048', 6, 5) for j in range(5) for x in range(0, 1200, 160))
    b += rect(580, 1300, 520, 330, '#d8d0c0', 16, 10) + rect(560, 1270, 560, 50, '#6a5a5a', 10, 9) + path('M650,1580 V1450 Q720,1370 790,1450 V1580Z', '#3a2420', sw=9) + path('M668,1576 q-4,-80 34,-96 q0,40 22,28 q-6,-46 30,-64 q-6,50 24,60 q14,36 -6,72Z', '#ff8a2a', sw=6) + rect(900, 1400, 150, 160, '#8a5a3c', 8, 7) + ''.join(ci(940 + (k % 2) * 60, 1440 + k // 2 * 66, 28, '#c98a4a', 6) for k in range(4))
    return F.svg(b + CN.tag('interior'))
def bg_estante():
    """sala de gravação sem marca: parede azul-petróleo com pisca-pisca, holofotes, prateleira no alto, tapete"""
    b = f'<rect width="{W}" height="{H}" fill="#1f5a70"/>' + ''.join(path(f'M{x},0 V1480', col='#26687e', sw=30) for x in range(50, W, 150))
    b += path('M-10,480 Q270,590 540,490 Q810,590 1090,480', sw=6) + ''.join(ci(x, 500 + (40 if (x // 90) % 3 else 8), 16, ('#ffd23f', '#ef4f9a', '#3ee08a', '#4a9be8')[(x // 90) % 4], 5) for x in range(45, 1080, 90))
    for x in (100, 980):
        b += path(f'M{x},1500 V1140', sw=18) + path(f'M{x-70},1500 L{x},1420 L{x+70},1500', sw=14) + ci(x, 1100, 86, '#ffe9a8', 10) + ci(x, 1100, 46, '#fff6c8', 0)
    b += rect(-10, 1500, 1100, 430, '#a8683c') + ''.join(path(f'M-10,{y} H1090', col='#8a5230', sw=6) for y in range(1580, 1920, 80)) + el(540, 1780, 430, 100, '#c8483a') + el(540, 1780, 300, 62, '#ffd23f')
    return F.svg(b + CN.tag('interior'))
def bg_telhados():
    """vilarejo visto do alto: céu, serra, casario colorido e o telhado grande do Tico"""
    b = ceu('#4aa8ee', '#c5ecfb') + ci(880, 620, 86, '#ffe36a', 6) + nuvem(180, 620, .8) + nuvem(640, 1010)
    b += path('M-10,1230 Q260,1040 520,1180 Q820,1020 1090,1170 V1500 H-10Z', '#8a9ac8', sw=7)
    for k, (x, y, c) in enumerate(((-20, 1190, '#ef6fa2'), (190, 1230, '#ffd98a'), (690, 1210, '#2fc4c9'), (900, 1180, '#9ad86a'))):
        b += rect(x, y, 190, 250, c, 4, 7) + path(f'M{x-18},{y} L{x+95},{y-100} L{x+208},{y}Z', '#c8603a', sw=8) + rect(x + 30, y + 40, 50, 60, '#3a3a6a', 4, 5) + rect(x + 112, y + 40, 50, 60, '#3a3a6a', 4, 5)
    b += rect(60, 1640, 960, 300, '#4aa8d8', 0, 10) + path('M-20,1660 L540,1230 L1100,1660Z', '#c8603a', sw=12) + ''.join(path(f'M{x},1656 L540,1240', col='#a84a2a', sw=6) for x in range(40, 1080, 100))
    return F.svg(b + CN.tag('ceu'))
def bg_feira():
    """feira livre de manhã: céu, sobrados, bandeirolas, barracas ao fundo, calçamento de pedra"""
    b = ceu('#7fd0f5', '#fff2c8') + nuvem(880, 300, .8)
    for x, h, c in ((-30, 620, '#ffb347'), (240, 520, '#8fc0ee'), (520, 650, '#ef8a8a'), (800, 560, '#9ad8a8')):
        b += rect(x, 1400 - h, 290, h, c, 0, 8) + rect(x - 8, 1400 - h - 30, 306, 36, '#c8603a', 6, 7) + ''.join(rect(x + 40 + i * 130, 1400 - h + 60, 80, 110, '#3a4a7a', 40, 7) for i in range(2)) + rect(x + 100, 1200, 90, 200, '#8a5a3c', 40, 7)
    b += CN.bandeirinhas(560)
    b += rect(-10, 1400, 1100, 530, '#b8a8a0') + ''.join(el(x + (y // 70 % 2) * 45, y, 38, 22, '#a8968e', 4) for y in range(1440, 1900, 70) for x in range(0, 1100, 96))
    return F.svg(b + CN.tag('rua'))
def bg_praca():
    """praça de noite: lua, estrelas, coreto, gambiarra, casinhas e um telhado cheio de placas brilhando"""
    b = ceu('#141048', '#5a3a80') + ci(900, 640, 70, '#fff3c4', 0) + ''.join(ci((k * k * 89 + k * 131 + 30) % 1080, (k * k * 47 + k * 211 + 40) % 1150, 3 + k % 3, '#fff', 0) for k in range(55))
    for x, h, c in ((-30, 250, '#2f6a8a'), (830, 290, '#8a4a7a')):
        b += rect(x, 1420 - h, 280, h, c, 6, 7) + path(f'M{x-16},{1420-h} L{x+140},{1420-h-130} L{x+296},{1420-h}Z', '#8a3a3a') + rect(x + 50, 1450 - h, 70, 80, '#ffd54a', 6, 6) + rect(x + 160, 1450 - h, 70, 80, '#ffd54a', 6, 6)
    b += ''.join(rect(880 + i * 46, 1040 + (i % 2) * 14, 36, 46, '#c9cfe0', 4, 4) for i in range(3))
    b += path('M300,1130 Q540,960 780,1130Z', '#2fa06a', sw=9) + ''.join(rect(x, 1126, 22, 300, '#fff6e0', 4, 6) for x in (330, 450, 610, 728)) + rect(280, 1400, 520, 50, '#c96a4a', 8, 8)
    b += rect(-10, 1440, 1100, 490, '#6a5a7a') + ''.join(path(f'M-10,{y} H1090', col='#57486a', sw=6) for y in range(1530, 1920, 90))
    b += path('M-10,380 Q540,520 1090,380', sw=5) + ''.join(ci(x, round(385 + 280 * (x / 1080) * (1 - x / 1080)), 17, '#ffe36a', 4) for x in range(60, 1080, 120))
    return F.svg(b)

SUBS = {'dois mil e cinco': '2005'}
KEYS = ['MAIOR', 'YOUTUBER', 'BRASILEIRO', 'TICO', 'PITOMBA', 'LATA', 'GOIABADA', 'YOUTUBE', '2005', 'ZOOLÓGICO', 'ELEFANTES', 'JUREMA', 'MILHÕES', 'DITA', 'AÇÃO', 'CUSCUZ', 'MIL', 'PLACA', 'PLACAS', 'TELHADO', 'GRINGO', 'FOFOCA', 'OXENTE', 'GRAVAR']

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ff6a5a', '#b02a5a'), [confete(p, t0, t1, 20, ('#ffd23f', '#2fc4c9', '#ffffff', '#3ee08a')),
        quadro(p + 'lt', pos(lata_celular(0.9, '#7fe0c0', p + 'rec'), 60, 1380)), quadro(p + 'pl', pos(placa(0.62), 870, 1030)), quadro(p + 'fs', pos(faisca(1.2), 90, 1090)),
        tico(p + 't', 480, 1990, 1.1, 'up', 'laugh'), pos(cabra(0.95, p + 'qx'), 690, 1530)], cam='push', amount=0.07, whoosh=not first, amb='room')
    C.life(p + 't', t0, t1, bob=16); gira('#' + p + 'qx', t0, t1, 7, 0.17, '126px 190px'); bal(f'#{p}pl', t0, t1, -30, 0.4); pulsa(t0, t1, f'#{p}fs svg', 1.3); pulsa(t0, t1, f'#{p}rec', 1.8)
    if first: C.tween('#' + p + 'pl', {'scale': 0, 'rotation': -20, 'transformOrigin': '950px 1130px'}, {'scale': 1, 'rotation': 8, 'duration': 0.6, 'ease': 'back.out(2)'}, 0.2)
    cen(tilt('E SE O MAIOR YOUTUBER', 92, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None, anim='pop' if first else 'none')
    cen(tilt('FOSSE BRASILEIRO?', 112), at('fosse') if first else t0 + 0.1, t1, 430, rot=4, sound='stamp' if first else None, anim='pop' if first else 'none')

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('brasileiro'))

# 2 ACONTECIMENTOS — quintal
t0, t1 = t1, at('na vida')
C.scene(t0, t1, bg_quintal(), [quadro('lt2', pos(lata_celular(1.0, '#7fe0c0', 'rec2'), 660, 1420)), tico('t2', 370, 1975, 1.05, 'wave', 'laugh'), quadro('gl', pos(S_(160, 120, 1.0, CN.galinha(70, 80, 1.2)), 130, 1760))], cam='push', amount=0.08, amb='street', dust=10)
C.life('t2', t0, t1); pulsa(t0, t1, '#rec2', 1.8)
surge('#lt2 svg', at('celular')); voa('#gl', {'x': -200}, {'x': 80}, t0, t1 - t0, 'none'); bal('#gl svg', t0, t1, -14, 0.16)
C.sfx(t0 + 0.15, 'bird', 0.6); C.sfx(t0 + 0.7, 'chicken', 0.6); C.sfx(at('grava'), 'camera', 0.8); C.sfx(at('celular'), 'pop', 0.7); C.sfx(at('lata'), 'ting', 0.9)
nome_pill('APRESENTANDO', 'TICO PITOMBA', t0 + 0.05, at('que grava'), 280, 116, 'bell')
cen(tilt('NO QUINTAL DA VÓ', 108, '#fff'), at('que grava'), at('com o celular'), 320, rot=-3, sound='swish')
cen(tilt('TRIPÉ DE GOIABADA!', 104), at('com o celular'), t1, 320, rot=4, sound='boing')

# vida real: zoológico, 2005
t0, t1 = t1, at('já o primeiro')
C.scene(t0, t1, bg_zoo(), [quadro('ef', pos(elefante(1.0), 520, 1130)), rapaz('r3', 290, 1975, 0.98, 'point', 'happy'), pos(filmadora(0.9), 30, 1710)], cam='push', amount=0.07, amb='street', dust=8)
C.life('r3', t0, t1); C.mouth('r3', [w for w in WORDS if at('mostrava') <= w[1] < t1])
gira('#tromba', t0, t1, 9, 0.6, '118px 204px'); gira('#orelha', t0, t1, 7, 0.4, '240px 170px')
C.sfx(t0 + 0.2, 'camera', 0.7); C.sfx(at('zoológico'), 'bird', 0.6); C.sfx(at('elefantes') - 0.15, 'horn', 0.9)
nome_pill('VIDA REAL', '2005', t0 + 0.05, at('mostrava'), 280, 150, 'bell')
cen(tilt('1º VÍDEO DO YOUTUBE', 92, '#fff'), at('mostrava'), at('falando'), 320, rot=-3, sound='notif')
cen(tilt('NO ZOOLÓGICO!', 130), at('falando'), t1, 320, rot=4, sound='chime')

# a cabra Jurema
t0, t1 = t1, at('vó dita')
C.scene(t0, t1, bg_curral(), [quadro('lt4', pos(lata_celular(0.95, '#7fe0c0', 'rec4'), 40, 1450)), quadro('cb', pos(cabra(1.45, 'qx4'), 420, 1280)), tico('t4', 240, 1900, 0.72, 'shrug', 'surprise'),
    quadro('pp1', pos(S_(60, 70, 1.0, rect(4, 4, 52, 62, '#fff', 4, 5)), 560, 1600))], cam='push', amount=0.08, amb='street', dust=10)
C.life('t4', t0, t1); gira('#qx4', t0, t1, 9, 0.17, '126px 190px'); pulsa(t0, t1, '#rec4', 1.8)
voa('#pp1', {'y': 0, 'rotation': 0, 'opacity': 1}, {'y': 260, 'x': -60, 'rotation': 260, 'opacity': 1}, at('roteiro') - 0.4, 1.2, 'power1.in')
C.sfx(t0 + 0.15, 'click', 0.7); C.sfx(at('cabra'), 'boing', 0.8); C.sfx(at('mastigando'), 'glitch', 0.6); C.sfx(at('roteiro'), 'swish', 0.7); C.sfx(at('assistem'), 'crowd', 0.8)
nome_pill('A ESTRELA', 'CABRA JUREMA', t0 + 0.05, at('mastigando'), 280, 116, 'bell')
cen(tilt('NHAC! NHAC!', 140, '#fff'), at('mastigando'), at('e cem'), 320, rot=-5, sound='slam')
nome_pill('PESSOAS ASSISTINDO', '100 MILHÕES!', at('e cem'), t1, 290, 120, 'cheer')

# Vó Dita
t0, t1 = t1, at('na vida', 2)
C.scene(t0, t1, bg_fogao(), [quadro('cz', pos(cuscuzeira(1.05), 700, 1000)), dita('d5', 300, 1975, 1.05, 'point', 'laugh'), quadro('co', pos(colher(1.0), 445, 1280)), quadro('cq', pos(claquete(1.1), 450, 1610))], cam='push', amount=0.07, amb='room', dust=10)
C.life('d5', t0, t1); C.mouth('d5', [w for w in WORDS if at('grita') <= w[1] < at('batendo')])
gira('#co svg', at('batendo'), at('e só'), 28, 0.14, '50% 90%'); gira('#tampa', at('grita') - 0.2, at('batendo'), 9, 0.2, '14px 82px'); gira('#vapc', t0, t1, 5, 0.3)
C.tween('#cz', {'scale': 1, 'transformOrigin': '840px 1280px'}, {'scale': 1.15, 'duration': 0.3, 'repeat': 1, 'yoyo': True}, at('pronto'))
C.sfx(at('ação'), 'slam', 0.9); C.sfx(at('colher'), 'tick', 0.9); C.sfx(at('colher') + 0.3, 'tick', 0.9); C.sfx(at('pau'), 'tick', 0.9); C.sfx(at('cuscuz'), 'whistle', 0.6); C.sfx(at('pronto'), 'bell', 0.9)
nome_pill('A DIRETORA', 'VÓ DITA', t0 + 0.05, at('grita'), 280, 140, 'chime')
cen(tilt('AÇÃO!', 190), at('grita'), at('e só'), 290, rot=-6, sound='pop')
cen(tilt('CUSCUZ PRONTO: CORTA!', 96, '#fff'), at('e só'), t1, 320, rot=4, sound='applause')

# vida real: placa
t0, t1 = t1, at('aqui')
C.scene(t0, t1, bg_estante(), [quadro('p6', pos(placa(1.5), 345, 1080)), quadro('s1', pos(faisca(1.1), 240, 1120)), quadro('s2', pos(faisca(0.85, '#fff'), 760, 1420)), pos(caixote(1.1), 375, 1560)], cam='push', amount=0.09, amb='room', dust=12)
surge('#p6 svg', at('cem'), 0.45)
for i_ in ('s1', 's2'): surge(f'#{i_} svg', at('placa')); pulsa(at('placa') + 0.3, t1, f'#{i_} svg', 1.35)
C.sfx(at('cem'), 'drumroll', 0.6); C.sfx(at('placa'), 'sparkle', 0.9); C.sfx(at('prateada'), 'ting', 0.9)
nome_pill('VIDA REAL', '100 MIL', t0 + 0.05, at('já podem'), 280, 150, 'bell')
cen(tilt('PLACA PRATEADA!', 116, '#fff'), at('já podem'), t1, 320, rot=-4, sound='applause')

# telhado de placas
t0, t1 = t1, at('gringo')
pls = []
for r, (n, y) in enumerate(((1, 1290), (3, 1375), (4, 1470), (6, 1560))):
    for k in range(n):
        pls.append(quadro(f'tl{r}{k}', pos(placa(0.4), round(540 - n * 65 + k * 130 + 13), y)))
C.scene(t0, t1, bg_telhados(), pls + [quadro('av', pos(aviao(1.0), 330, 540)), tico('t7', 150, 1990, 0.62, 'up', 'laugh'), quadro('b1', pos(faisca(0.9, '#fff'), 420, 1270)), quadro('b2', pos(faisca(1.1), 800, 1400))], cam='push', amount=0.07, dust=8, amb='street')
C.life('t7', t0, t1, bob=24)
for k, e in enumerate(re.findall(r'id="(tl\d\d)"', ''.join(pls))):
    surge(f'#{e} svg', at('ganha') + k * 0.09, 0.25)
    if k % 3 == 0: C.sfx(at('ganha') + k * 0.09, 'pop', 0.6)
voa('#av', {'x': 760, 'rotation': -4}, {'x': -620, 'rotation': -4}, at('e avião') - 0.55, t1 - at('e avião') + 0.55, 'none')
for i_ in ('b1', 'b2'): surge(f'#{i_} svg', at('telhado')); pulsa(at('telhado') + 0.3, t1, f'#{i_} svg', 1.5)
C.sfx(at('telhado'), 'sparkle', 0.8); C.sfx(at('avião') - 0.2, 'swish', 0.9); C.sfx(at('óculos'), 'camera', 0.7); C.sfx(at('escuros'), 'boing', 0.8)
nome_pill('AQUI O TICO TEM', 'PLACA DEMAIS', t0 + 0.05, at('que cobre'), 280, 120, 'cash')
cen(tilt('TELHADO DE PRATA!', 108, '#fff'), at('que cobre'), at('e avião'), 320, rot=-4, sound='chime')
cen(tilt('ÓCULOS PRO AVIÃO!', 108), at('e avião'), t1, 320, rot=4, sound='cheer')

# gringo e oxente
t0, t1 = t1, at('e você')
C.scene(t0, t1, bg_feira(), [pos(banca(1.05), 30, 1250), pos(banca(0.95, '#4a9be8', '#e8483a'), 700, 1280), feirante('f8', 290, 1975, 0.92, 'temple', 'laugh'), gringo('g8', 790, 1980, 0.95, 'temple', 'surprise'),
    quadro('ox', pos(S_(330, 250, 1.0, rect(8, 8, 314, 200, '#2f6b4f', 14, 12) + txt(165, 92, 62, 'OXENTE', '#fff') + txt(165, 164, 36, 'AULA 1', '#ffd23f') + path('M90,208 L70,248 M240,208 L260,248', sw=16)), 375, 1100))], cam='push', amount=0.07, amb='street', dust=10)
C.life('f8', t0, t1); C.life('g8', t0, t1, bob=12); C.mouth('f8', [w for w in WORDS if at('fofoca') - 0.4 <= w[1] < at('oxente')])
surge('#ox svg', at('oxente'), 0.4)
C.sfx(t0 + 0.2, 'crowd', 0.7); C.sfx(at('português'), 'typing', 0.6); C.sfx(at('fofoca'), 'notif', 0.8); C.sfx(at('oxente'), 'stamp', 0.9); C.sfx(at('escola'), 'bell', 0.9)
nome_pill('O GRINGO ESTUDA', 'PORTUGUÊS', t0 + 0.05, at('só pra'), 280, 120, 'chime')
cen(tilt('PELA FOFOCA DA FEIRA!', 96, '#fff'), at('só pra'), at('e oxente'), 320, rot=-4, sound='whistle')
cen(tilt('MATÉRIA DE ESCOLA!', 104), at('e oxente'), t1, 320, rot=4, sound='cheer')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, bg_praca(), [confete('q', t0, t2, 16), tico('q1', 430, 2050, 1.2, 'point', 'happy'), pos(cabra(0.8, 'qxq'), 690, 1540)], cam='push', amount=0.08, amb='street', dust=14)
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); gira('#qxq', t0, t2, 8, 0.17, '126px 190px')
C.add(bubble('TICO PITOMBA', 'Grava um comigo?', '#c93480', 60), t0 + 0.15, t2, x=110, y=220, anim='up', sound='notif')
C.add(card(cabra(0.34, 'qxc'), 'CABRA', 'entrevistar'), at('que vídeo') - 0.1, t2, x=60, y=480, rot=-7, sound='coin')
C.add(card(cuscuzeira(0.5, 'vapq'), 'CUSCUZ', 'ensinar'), at('gravar'), t2, x=750, y=480, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('na vida'), 'comedy'), (at('na vida'), at('já o primeiro'), 'mystery'), (at('já o primeiro'), at('na vida', 2), 'comedy'), (at('na vida', 2), at('aqui'), 'mystery'), (at('aqui'), at('e você'), 'comedy'), (at('e você'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('mundo', 'swish', .6), ('outra realidade', 'sparkle', .5), ('quintal', 'thud', .5), ('goiabada', 'chime', .6),
    ('youtube', 'click', .6), ('rapaz', 'pop', .5), ('jurema', 'bird', .5), ('milhões', 'riser', .4),
    ('diretora', 'swish', .6), ('corta', 'click', .8), ('inscritos', 'riser', .4), ('inteiro', 'tick', .6), ('gringo', 'pop', .6), ('gravar', 'sparkle', .6), ('pitomba', 'cheer', .6))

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
    M.accent('sparkle', at('placa'), 540, 1320, 200)
    M.accent('ring', at('oxente'), 540, 1210, 180)

enxuga_sfx()
F.main(C, MUSIC)
