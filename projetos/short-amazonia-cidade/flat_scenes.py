"""Short #122: E se a Amazônia fosse transformada na maior cidade sustentável do mundo? (2D flat, engine/py/flat2d.py). Personagens cartoon fictícios."""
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

def bandeira_br(w=260):
    return (f'<svg viewBox="0 0 200 140" width="{w}" height="{w*.7:.0f}" style="display:block">{rect(4,4,192,132,"#2fa050",8,7)}<path d="M100,18 L182,70 L100,122 L18,70Z" fill="#ffd23f" stroke="{OL}" stroke-width="5"/><circle cx="100" cy="70" r="30" fill="#1f4fa0" stroke="{OL}" stroke-width="5"/><path d="M72,62 q30,-6 57,18" stroke="#fff" stroke-width="6" fill="none"/></svg>')
def pao(s=1.0): return f'<svg viewBox="0 0 160 90" width="{160*s:.0f}" height="{90*s:.0f}" style="display:block"><path d="M8,55 Q20,8 80,8 Q140,8 152,55 Q150,82 120,82 H40 Q10,82 8,55Z" fill="#e8a848" stroke="{OL}" stroke-width="7"/><path d="M55,18 q25,20 50,0" fill="none" stroke="#fff0c0" stroke-width="9"/></svg>'

# ---------- elenco local
F.CAST['jurema'] = dict(skin='#a8683f', hair='liso_longo', hc='#14101a', hs='#6a5a6a', shirt='#2fbf71', pants='#6a4632', shoe='#3a2616', roupa='polo', faixa='#e8483a', brinco='argola', cilios=True, batom='#b0364a', rosto='cheio', sobr='fina', rugas=True)
F.CAST['raimundao'] = dict(skin='#8d5a3b', hair='calvo', hc='#d8d4de', shirt='#4a9be8', pants='#f4f0e8', shoe='#6a4632', estampa='flores', cor2='#ffd23f', bigode=True, barba='rala', sobr='grossa', rosto='cheio', larg=1.22, roupa='manga', bone='#e8483a')
F.CAST['tiao'] = dict(skin='#e0a878', hair='curly', hc='#8a3a2e', shirt='#ffb347', pants='#2a4a8a', shoe='#f4f0e8', sardas=True, glasses=True, oculos='#1f4fa0', rosto='fino', larg=0.92, roupa='camiseta', sobr='fina')

# ---------- objetos e bichos locais
def S_(vb_w, vb_h, s, body):
    return f'<svg viewBox="0 0 {vb_w} {vb_h}" width="{vb_w*s:.0f}" height="{vb_h*s:.0f}" style="display:block;overflow:visible">{body}</svg>'
def el(cx, cy, rx, ry, fill, sw=6, extra=''): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" {extra}/>'
def ci(cx, cy, r, fill, sw=6): return el(cx, cy, r, r, fill, sw)
def path(d, fill='none', col=OL, sw=7): return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def copa(x, y, s, c):
    return ''.join(ci(x + dx * s, y + dy * s, r * s, c) for dx, dy, r in ((-70, 10, 62), (72, 14, 60), (0, -34, 80), (-30, 30, 56), (38, 32, 54)))
def arvore_f(x, y, s, c='#2f8f52'):
    return path(f'M{x},{y} v{-190*s:.0f}', col=OL, sw=int(38*s)) + path(f'M{x},{y} v{-190*s:.0f}', col='#8a5a3c', sw=int(24*s)) + copa(x, y - 230 * s, s, c)
def predio(x, y, w, h, c):
    """prédio verde: janelas, painel solar e telhado com mato"""
    b = rect(x, y - h, w, h, c, 14)
    for j in range(int((h - 30) // 56)):
        for i in range(int((w - 20) // 44)):
            b += rect(x + 16 + i * 44, y - h + 30 + j * 56, 26, 32, '#fff6c8', 4, 4)
    b += path(f'M{x+8},{y-h-6} L{x+w-20},{y-h-44} l16,30 L{x+22},{y-h+2}Z', '#2a4a8a', sw=6) + ci(x + 14, y - h - 4, 20, '#3fae66', 5) + ci(x + w - 6, y - h - 2, 24, '#2f8f52', 5)
    return b
def cidade_mini(s=1.0):
    b = el(300, 300, 280, 280, '#4a9be8', 10) + path('M40,370 Q180,290 300,350 T560,320 Q520,560 300,578 Q90,560 40,370Z', '#2f8f52', sw=8)
    b += predio(130, 370, 100, 200, '#ffd98a') + predio(255, 350, 110, 260, '#8fd0c0') + predio(390, 372, 96, 180, '#f59ac0')
    b += arvore_f(90, 410, .55) + arvore_f(510, 400, .6, '#3fae66') + arvore_f(240, 450, .45, '#3fae66') + arvore_f(400, 455, .5)
    b += path('M70,455 Q200,420 300,470 T540,450', col='#7fd0f5', sw=26)
    return S_(600, 600, s, b)
def regia(s=1.0, olhos=True):
    b = el(300, 130, 295, 100, '#1f7a45', 10) + el(300, 112, 280, 86, '#3fae66', 7)
    b += ''.join(path(f'M300,112 L{300+x},{112+y}', col='#2f8f52', sw=8) for x, y in ((-250, 0), (-180, -58), (0, -80), (180, -58), (250, 0), (170, 60), (0, 80), (-170, 60)))
    if olhos:  # farol e número da linha
        b += ci(130, 190, 20, '#fff3c4') + ci(470, 190, 20, '#fff3c4') + rect(232, 178, 136, 46, '#fff6e0', 12, 6) + txt(300, 213, 32, 'LINHA 7', '#1f4fa0')
    return S_(600, 240, s, b)
def flor(s=1.0):
    return S_(160, 130, s, ''.join(path(f'M80,110 Q{x-30},{y+20} {x},{y} Q{x+34},{y+22} 80,110Z', c, sw=6) for x, y, c in ((24, 54, '#f6a8c0'), (136, 54, '#f6a8c0'), (48, 22, '#fbd0e0'), (112, 22, '#fbd0e0'), (80, 8, '#ef6fa2'))) + ci(80, 90, 18, '#ffd23f'))
def caroco(s=1.0):
    return S_(100, 100, s, ci(50, 50, 40, '#4a2060', 8) + path('M22,38 q10,-18 30,-18', col='#b48ad0', sw=8) + ci(62, 60, 9, '#c9a877', 4))
def boto(s=1.0):
    b = path('M20,150 Q90,30 250,70 Q340,90 380,40 Q390,100 350,130 Q300,190 180,170 Q90,160 20,150Z', '#f59ac0', sw=9)
    b += path('M190,70 q30,-50 60,-10', '#e8749c', sw=8) + path('M20,150 q40,14 90,2', col=OL, sw=6) + ci(120, 112, 12, OL, 0) + ci(124, 108, 4, '#fff', 0) + el(150, 136, 18, 10, '#ffd0de', 0)
    return S_(400, 200, s, b)
def canoa_f(s=1.0, c='#a26b45', faixa='#ffd23f'):
    return S_(420, 130, s, path('M8,30 Q210,70 412,30 Q370,118 210,122 Q50,118 8,30Z', c, sw=9) + path('M46,62 Q210,96 374,62', col=faixa, sw=13))
def macaco(s=1.0):
    b = path('M110,330 Q20,360 30,270 Q38,220 80,250', col=OL, sw=30) + path('M110,330 Q20,360 30,270 Q38,220 80,250', col='#8a5a3c', sw=16)
    b += path('M170,190 Q200,60 215,0', col=OL, sw=44) + path('M170,190 Q200,60 215,0', col='#8a5a3c', sw=28)
    b += el(160, 265, 78, 92, '#8a5a3c', 9) + el(162, 280, 46, 58, '#e8c098', 5)
    for x in (115, 205): b += path(f'M{x},335 q{(x-160)*.5},34 {(x-160)*.8},52', col=OL, sw=40) + path(f'M{x},335 q{(x-160)*.5},34 {(x-160)*.8},52', col='#8a5a3c', sw=24)
    b += ci(70, 140, 30, '#8a5a3c') + ci(70, 140, 15, '#e8a0a8', 0) + ci(230, 140, 30, '#8a5a3c') + ci(230, 140, 15, '#e8a0a8', 0)
    b += ci(150, 135, 82, '#8a5a3c', 9) + path('M150,108 Q105,75 95,135 Q80,205 150,205 Q220,205 205,135 Q195,75 150,108Z', '#f2d0a8', sw=6)
    b += ci(124, 138, 13, OL, 0) + ci(176, 138, 13, OL, 0) + ci(128, 133, 4, '#fff', 0) + ci(180, 133, 4, '#fff', 0) + path('M122,170 Q150,200 182,170Z', '#7a2a3a', sw=6) + path('M110,116 l28,-8 M162,108 l28,8', sw=8)
    b += path('M70,66 Q150,10 228,68 Q150,50 70,66Z', '#e8483a', sw=8) + rect(200, 58, 74, 18, '#e8483a', 8, 6)
    b += path('M96,250 Q60,290 40,300', col=OL, sw=40) + path('M96,250 Q60,290 40,300', col='#8a5a3c', sw=24)
    b += rect(-90, 285, 190, 70, '#f4f0e8', 8, 8) + txt(5, 334, 40, 'PIZZA', '#e8483a')
    return S_(320, 400, s, b)
def preguica(s=1.0):
    fur, cl = '#a89070', '#eaddc4'
    b = path('M10,60 Q260,20 530,66', col=OL, sw=52) + path('M10,60 Q260,20 530,66', col='#8a5a3c', sw=36) + copa(20, 40, .7, '#2f8f52') + copa(510, 40, .7, '#3fae66')
    for d in ('M200,270 Q120,190 130,60', 'M330,270 Q420,190 405,60'): b += path(d, col=OL, sw=62) + path(d, col=fur, sw=44)
    for x in (130, 405): b += ''.join(path(f'M{x+k},52 q4,-30 20,-22', col='#fff6e0', sw=10) for k in (-24, -2, 20))
    b += el(266, 360, 108, 132, fur, 9) + el(266, 385, 68, 84, '#c4ae8c', 0)
    b += ci(266, 228, 100, fur, 9) + el(266, 238, 76, 66, cl, 6)
    b += path('M192,214 Q225,200 250,224 Q230,262 190,246Z', '#6a5040', sw=0) + path('M340,214 Q307,200 282,224 Q302,262 342,246Z', '#6a5040', sw=0)
    b += ''.join(ci(x, 232, 27, '#ffffff', 7) + ci(x, 236, 9, OL, 0) + path(f'M{x-25},224 h50', sw=9) for x in (229, 303)) + path('M256,232 h20 M202,226 l-30,-8 M330,226 l30,-8', sw=6)
    b += el(266, 262, 17, 11, OL, 0) + path('M236,280 Q266,306 298,280', col='#b0364a', sw=11)
    b += ''.join(path(f'M{x},{y} l{dx},-18', sw=7) for x, y, dx in ((206, 218, -10), (326, 218, 10)))
    b += ''.join(ci(x, y, 14, '#ef6fa2', 4) for x, y in ((322, 148), (344, 162), (340, 138), (318, 172), (356, 146))) + ci(336, 155, 10, '#ffd23f', 3)
    b += rect(196, 350, 142, 64, '#ffd23f', 12, 7) + txt(267, 379, 24, 'CHEFE DO', OL) + txt(267, 404, 24, 'TRÂNSITO', OL)
    return S_(540, 500, s, b)
def semaforo(s=1.0):
    return S_(160, 520, s, path('M80,300 V516', sw=26) + rect(20, 10, 120, 300, '#3a3a5a', 40, 9) + ci(80, 68, 40, '#ff3a30') + ci(80, 160, 40, '#5a4a2a') + ci(80, 252, 40, '#24503a') + ci(66, 54, 10, '#ffb0a8', 0))
def folhinha(dia, s=1.0, c='#e8483a'):
    return S_(220, 220, s, rect(10, 30, 200, 180, '#fff6e0', 18, 8) + rect(10, 30, 200, 58, c, 18, 8) + path('M58,14 v36 M162,14 v36', sw=12) + txt(110, 172, 64, dia, OL))
def mala(s=1.0):
    return S_(200, 190, s, path('M65,50 v-30 h70 v30', sw=14) + rect(10, 45, 180, 135, '#c8603a', 20, 8) + path('M50,48 v130 M150,48 v130', col='#ffd23f', sw=14) + ci(100, 110, 24, '#4a9be8', 5))
def pingos(sid, t0, t1, n=34):
    out = ''
    for k in range(n):
        x = (k * 167 + 30) % 1080; y = (k * 293) % 1500
        out += f'<div id="{sid}{k}" style="position:absolute;left:{x}px;top:{y}px;width:9px;height:44px;border-radius:9px;background:#e8f8ff;border:3px solid #3a7ab0"></div>'
        C.tween(f'#{sid}{k}', {'y': -500}, {'y': 500, 'duration': 0.55 + (k % 4) * .05, 'repeat': max(1, int((t1 - t0) / 0.6) + 1), 'ease': 'none'}, max(0, t0 - 0.2))
    return out
def espuma(s=1.0):
    return S_(300, 160, s, ''.join(ci(x, y, r, '#ffffff', 5) + ci(x - r * .3, y - r * .3, r * .18, '#bfe8ff', 0) for x, y, r in ((50, 90, 36), (110, 60, 46), (180, 84, 52), (250, 70, 34), (140, 120, 32), (230, 128, 24))))

# ---------- cenários locais (nada de placa entre y=780 e 1000, onde fica a legenda)
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def nuvem(x, y, s=1.0, c='#fff'):
    return f'<g transform="translate({x},{y}) scale({s})" fill="{c}"><ellipse rx="90" ry="44"/><ellipse cx="70" cy="-20" rx="66" ry="46"/><ellipse cx="-70" cy="8" rx="60" ry="34"/></g>'
def mata(y, c, s=1.0, dx=0):
    return ''.join(ci(x + dx, y + (x % 3) * 14, 100 * s, c, 5) for x in range(-40, 1160, 130))
def agua(y, c, h=None):
    h = h or (H - y)
    return rect(-10, y, 1100, h, c) + ''.join(path(f'M{x},{y+dy} q30,-18 60,0 t60,0', col='#ffffff', sw=9) for x, dy in ((60, 70), (520, 190), (850, 60), (200, 380), (700, 470), (80, 610), (900, 560)) if dy < h - 30)
def bg_bairro():
    """rua larga de madeira dentro da floresta, casas com painel solar"""
    b = ceu('#6ccbf5', '#e8f8d0') + f'<circle cx="900" cy="300" r="82" fill="#fff0b0"/>' + nuvem(230, 420) + nuvem(700, 640, .7)
    b += mata(1010, '#1f7a45', 1.1) + mata(1090, '#2f9e56', .9, 60)
    b += predio(20, 1290, 200, 250, '#ffd98a') + predio(860, 1300, 200, 290, '#8fd0c0') + arvore_f(290, 1270, .9, '#3fae66') + arvore_f(790, 1260, 1.0)
    b += rect(-10, 1270, 1100, 660, '#5ab06a') + path('M380,1270 H700 L1060,1920 H20Z', '#c98f5e')
    b += ''.join(path(f'M{380-(y-1270)*.55:.0f},{y} H{700+(y-1270)*.55:.0f}', col='#8a5a3c', sw=7) for y in range(1330, 1900, 80))
    return F.svg(b + CN.tag('rua'))
def bg_rio():
    b = ceu('#8fd8f8', '#fff0c8') + nuvem(200, 360) + nuvem(820, 560, .8) + mata(1020, '#1f7a45') + mata(1110, '#2f9e56', .9, 70)
    b += agua(1160, '#3a9ad0')
    b += ''.join(el(x, y, 100, 30, '#3fae66') for x, y in ((90, 1300), (980, 1420), (130, 1800)))
    return F.svg(b + CN.tag('ceu'))
def bg_encontro():
    """Manaus ao fundo e as duas pistas de rio: escura (Negro) e barrenta (Solimões)"""
    b = ceu('#f58a6a', '#ffe0a6') + nuvem(240, 330, .8) + nuvem(850, 600, .7) + mata(1070, '#1f7a45', .8)
    b += predio(70, 1150, 150, 150, '#8fd0c0') + predio(830, 1150, 160, 190, '#ffd98a')
    b += rect(390, 1050, 300, 100, '#f6a8a0', 8) + path('M450,1050 Q540,940 630,1050Z', '#ffd23f') + path('M540,985 v-30', sw=10) + ''.join(rect(x, 1085, 34, 65, '#fff6e0', 16, 5) for x in (420, 486, 560, 626))
    b += path('M-10,1150 H540 L540,1930 H-10Z', '#3a241a') + path('M540,1150 H1090 V1930 H540Z', '#d0a060')
    b += path('M540,1160 V1920', col='#fff6e0', sw=16).replace('stroke-linecap', 'stroke-dasharray="70 56" stroke-linecap')
    b += ''.join(path(f'M{x},{y} q30,-18 60,0 t60,0', col=c, sw=9) for x, y, c in ((60, 1260, '#8a6a5a'), (300, 1440, '#8a6a5a'), (90, 1760, '#8a6a5a'), (640, 1300, '#fff0c8'), (900, 1560, '#fff0c8'), (660, 1820, '#fff0c8')))
    return F.svg(b + CN.tag('ceu'))
def bg_cipo():
    b = ceu('#8fe0c0', '#fff4c0') + mata(1150, '#2f9e56') + mata(1250, '#1f7a45', .9, 70) + rect(-10, 1300, 1100, 630, '#5ab06a')
    b += ''.join(path(f'M{x},-20 q{d},{h//2} 0,{h}', col='#2f6a3a', sw=14) + ''.join(el(x + d * .4, y, 22, 11, '#3fae66', 4) for y in range(90, h, 120)) for x, d, h in ((60, 60, 760), (1020, -50, 700), (230, -40, 250), (860, 40, 230)))
    b += arvore_f(90, 1420, 1.2) + arvore_f(1000, 1400, 1.1, '#3fae66')
    b += ''.join(ci(x, y, 16, c, 4) for x, y, c in ((200, 1760, '#ef6fa2'), (900, 1720, '#ffd23f'), (640, 1850, '#e8483a'), (120, 1620, '#fff6e0')))
    return F.svg(b + CN.tag('rua'))
def bg_chuva():
    b = ceu('#4a5a8a', '#b8d0e0') + nuvem(160, 250, 1.6, '#6a6a90') + nuvem(560, 200, 1.9, '#5a5a80') + nuvem(950, 290, 1.5, '#6a6a90')
    b += mata(1100, '#1f6a45') + predio(30, 1330, 230, 300, '#f59ac0') + predio(810, 1340, 240, 250, '#ffd98a')
    b += rect(-10, 1330, 1100, 600, '#b98a6a') + ''.join(el(x, y, rx, 26, '#8fc8e8') for x, y, rx in ((200, 1780, 150), (830, 1700, 130), (560, 1880, 180)))
    b += path('M240,1180 Q540,1240 840,1180', sw=6) + ''.join(rect(x, y, 70, 90, c, 10, 6) for x, y, c in ((300, 1192, '#e8483a'), (430, 1208, '#f4f0e8'), (580, 1208, '#4a9be8'), (710, 1192, '#2fbf71')))
    return F.svg(b + CN.tag('rua'))
def bg_transito():
    b = ceu('#6ccbf5', '#fdeecb') + nuvem(220, 640, .7) + mata(1040, '#2f9e56') + mata(1120, '#1f7a45', .9, 70) + agua(1190, '#3a9ad0')
    return F.svg(b + CN.tag('ceu'))

SUBS = {'sessenta por cento': '60%', 'seis quilômetros': '6 KM'}
KEYS = ['AMAZÔNIA', 'CIDADE', '60%', 'BAIRRO', 'JUREMA', 'VITÓRIA-RÉGIA', 'RAIMUNDÃO', 'AÇAÍ', 'MANAUS', 'NEGRO', 'SOLIMÕES', '6 KM', 'MACACO', 'PIZZA', 'CHUVA', 'MARLENE', 'VERMELHO', 'SEXTA', 'ASFALTO']
nome_pill = lambda label, v, a, b, y=280, s=110, snd='ting': cen(pillv(label, v, s), a, b, y, sound=snd)

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffd23f', '#1f8a4c'), [pos(cidade_mini(1.05), 225, 640, p + 'm'), confete(p, t0, t1, 18, ('#2fbf71', '#ffd23f', '#ef6fa2', '#ffffff')), char(p + 'n', 'jurema', 540, 2020, 1.12, 'shrug', 'surprise'), pos(macaco(0.6), 850, 1430, p + 'k'), pos(boto(0.8), 10, 1640, p + 'b')], cam='push', amount=0.07, whoosh=not first, amb='street')
    C.life(p + 'n', t0, t1); bal(f'#{p}k', t0, t1, -26, 0.35); bal(f'#{p}b', t0, t1, -34, 0.45)
    if first: C.tween('#' + p + 'm', {'scale': 0.5, 'rotation': -12}, {'scale': 1.08, 'rotation': 0, 'duration': 0.8, 'ease': 'back.out(1.8)'}, at('transformada'))
    else: C.tween('#' + p + 'm', {'scale': 1}, {'scale': 1.08, 'duration': max(0.3, t1 - t0), 'ease': 'sine.out'}, t0)
    cen(tilt('E SE A AMAZÔNIA', 100, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None)
    cen(tilt('VIRASSE CIDADE VERDE?', 90), at('na maior') if first else t0 + 0.1, t1, 440, rot=4, sound='stamp' if first else None)

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('na maior'))

# 2 ACONTECIMENTOS — a Amazônia Legal no mapa
t0, t1 = t1, at('e a prefeita')
BR = [(30,3),(38,8),(45,6),(50,1),(56,10),(62,17),(72,18),(85,24),(97,30),(93,40),(86,48),(84,62),(78,68),(70,72),(64,78),(62,86),(52,98),(48,94),(42,88),(50,78),(45,72),(44,62),(38,60),(36,50),(26,48),(20,40),(10,40),(2,33),(6,24),(16,20),(18,10),(26,12)]
def mapa_am(w=760):
    pts = ' '.join(f'{x},{y}' for x, y in BR)
    am = '0,0 70,0 70,30 74,40 64,44 62,56 46,56 36,50 0,52'
    predios = ''.join(f'<rect x="{x}" y="{y}" width="5" height="8" fill="{c}" stroke="{OL}" stroke-width=".8"/><path d="M{x-.6},{y} l6.2,-2" stroke="#2a4a8a" stroke-width="1.6"/>' for x, y, c in ((16, 24, '#ffd98a'), (30, 14, '#f59ac0'), (44, 26, '#8fd0c0'), (58, 24, '#ffd98a'), (28, 38, '#8fd0c0'), (48, 42, '#f59ac0')))
    return (f'<svg viewBox="-4 -4 108 108" width="{w}" height="{w}" style="display:block;overflow:visible"><clipPath id="brc"><polygon points="{pts}"/></clipPath><polygon points="{pts}" fill="#f2e2b8"/>'
            f'<g clip-path="url(#brc)"><polygon points="{am}" fill="#2f9e56" stroke="{OL}" stroke-width="1.4"/>{predios}</g><polygon points="{pts}" fill="none" stroke="{OL}" stroke-width="2" stroke-linejoin="round"/></svg>')
C.scene(t0, t1, F.bg_navy(), [pos(mapa_am(), 170, 960, 'ma'), pos(boto(0.6), 60, 1700, 'bt2'), pos(macaco(0.55), 870, 1600, 'mk2')], cam='push', amount=0.06, amb='room', dust=16)
surge('#ma', t0 + 0.05, 0.45); bal('#bt2', t0, t1, -30, 0.4); bal('#mk2', t0, t1, -20, 0.5)
nome_pill('VIDA REAL: AMAZÔNIA LEGAL', 'QUASE 60% DO BRASIL', at('a amazônia', 2), at('vira'), 290, 90, 'chime')
cen(tilt('UM BAIRRO SÓ!', 112), at('vira'), t1, 330, rot=-4, sound='boing')

# prefeita atravessando a rua
t0, t1 = t1, at('o ônibus')
C.scene(t0, t1, bg_bairro(), [CN.figurantes('v1', 1430, 5, 36, 23, ['#e8483a', '#4a9be8', '#ffd23f']), f'<div id="pj" style="position:absolute;left:0;top:0">{char("j1", "jurema", 330, 1900, 1.0, "wave", "worried")}{pos(mala(1.1), 440, 1690)}</div>', pos(folhinha('1', 1.0), 800, 1630, 'fh')], cam='push', amount=0.08, amb='street', dust=10)
C.life('j1', t0, t1, bob=14); C.tween('#pj', {'x': -120}, {'x': 170, 'duration': t1 - t0, 'ease': 'none'}, t0); surge('#fh', at('três semanas') - 0.1); gira('#fh', at('três semanas') + 0.3, t1, 7, 0.3, '50% 50%')
nome_pill('A PREFEITA', 'JUREMA', t0 + 0.05, at('leva'), 280, 130, 'bell')
contador(['1ª SEMANA', '2ª SEMANA', '3ª SEMANA'], at('leva'), t1, at('três semanas') + 0.3, 'ATRAVESSANDO A RUA', 290, 104, 'tick')

# ônibus vitória-régia
t0, t1 = t1, at('em manaus')
onibus = (f'<div id="bus" style="position:absolute;left:0;top:0">{pos(regia(1.55), 70, 1490)}{char("r1", "raimundao", 390, 1700, 0.88, "point", "laugh")}'
          f'{char("t1", "tiao", 720, 1690, 0.7, "wave", "happy")}{pos(flor(1.1), 800, 1560)}{pos(flor(0.8), 60, 1620)}</div>')
C.scene(t0, t1, bg_rio(), [onibus, pos(boto(0.6), 420, 1790, 'bt3'), pos(caroco(1.2), 780, 1230, 'cr1'), pos(caroco(0.9), 900, 1330, 'cr2')], cam='panR', amb='waves', dust=10)
C.life('r1', t0, t1); C.life('t1', t0, t1, bob=12)
C.tween('#bus', {'x': -900}, {'x': 0, 'duration': 0.7, 'ease': 'power3.out'}, t0); bal('#bus', t0 + 0.7, t1, -20, 0.4)
C.tween('#bt3', {'x': -260, 'y': 90, 'rotation': -25}, {'x': 260, 'y': -40, 'rotation': 25, 'duration': 0.8, 'repeat': 1, 'yoyo': True, 'ease': 'sine.inOut'}, at('gigante'))
for k, i_ in enumerate(('cr1', 'cr2')): surge('#' + i_, at('caroço') + 0.18 * k - 0.05); gira('#' + i_, at('caroço') + 0.4, t1, 25, 0.22, '50% 50%'); C.sfx(at('caroço') + 0.18 * k, 'coin', 0.7)
C.sfx(t0 + 0.1, 'horn', 0.6)
nome_pill('O ÔNIBUS', 'VITÓRIA-RÉGIA', t0 + 0.05, at('seu raimundão'), 280, 110, 'bell')
nome_pill('O COBRADOR', 'SEU RAIMUNDÃO', at('seu raimundão'), at('a passagem'), 280, 100, 'ting')
cen(tilt('PASSAGEM:', 100, '#fff'), at('a passagem'), t1, 270, rot=-4, sound='stamp')
cen(tilt('CAROÇO DE AÇAÍ', 100), at('caroço'), t1, 440, rot=4, sound=None)

# Manaus: Encontro das Águas vira avenida
t0, t1 = t1, at('macaco')
C.scene(t0, t1, bg_encontro(), [f'<div id="e1" style="position:absolute;left:0;top:0">{char("j2", "jurema", 280, 1600, 0.6, "up", "laugh")}{pos(canoa_f(1.05), 60, 1520)}</div>',
                               f'<div id="e2" style="position:absolute;left:0;top:0">{char("t2", "tiao", 800, 1800, 0.62, "wave", "happy")}{pos(canoa_f(1.05, "#e8483a", "#fff6e0"), 580, 1720)}</div>',
                               pos(boto(0.55), 430, 1800, 'bt4')], cam='push', amount=0.07, amb='waves', dust=8)
C.life('j2', t0, t1); C.life('t2', t0, t1)
C.tween('#e1', {'y': -260}, {'y': 140, 'duration': t1 - t0, 'ease': 'none'}, t0); C.tween('#e2', {'y': 140}, {'y': -260, 'duration': t1 - t0, 'ease': 'none'}, t0)
bal('#bt4', t0, t1, -40, 0.4)
nome_pill('BEM-VINDO A', 'MANAUS', t0 + 0.05, at('o negro'), 280, 130, 'bell')
nome_pill('OS RIOS', 'NEGRO E SOLIMÕES', at('o negro'), at('que de verdade'), 280, 96, 'ting')
nome_pill('VIDA REAL: LADO A LADO', 'UNS 6 KM', at('que de verdade'), at('viram'), 280, 130, 'chime')
cen(tilt('AVENIDA DE ÁGUA!', 92, '#fff'), at('viram'), at('pista café'), 320, rot=-4, sound='whistle')
cen(tilt('PISTA CAFÉ', 104), at('pista café'), t1, 270, rot=-5, sound='pop')
cen(tilt('E CAFÉ COM LEITE', 90, '#fff'), at('pista café', 2), t1, 440, rot=4, sound='sparkle')
C.sfx(at('sem se misturar'), 'wrong', 0.5)

# entrega de pizza pelo cipó
t0, t1 = t1, at('e a chuva')
C.scene(t0, t1, bg_cipo(), [f'<div id="mz" style="position:absolute;left:0;top:0">{pos(macaco(1.2), 560, 1060)}</div>', char('t3', 'tiao', 260, 1900, 1.0, 'up', 'surprise')], cam='push', amount=0.08, amb='street', dust=12)
C.life('t3', t0, t1)
C.tween('#mz', {'x': 700, 'y': -380, 'rotation': 25}, {'x': 0, 'y': 0, 'rotation': 0, 'duration': 0.8, 'ease': 'back.out(1.4)'}, t0); gira('#mz', t0 + 0.85, t1, 6, 0.35, '50% 20%')
C.sfx(t0 + 0.1, 'swish', 0.8); C.sfx(at('pizza'), 'bell', 0.7)
nome_pill('DELIVERY', 'MACACO', t0 + 0.05, at('pelo cipó'), 280, 130, 'boing')
cen(tilt('PIZZA PELO CIPÓ!', 96), at('pelo cipó'), t1, 320, rot=-4, sound='notif')

# chuva lava a roupa
t0, t1 = t1, at('já o trânsito')
C.scene(t0, t1, bg_chuva(), [char('t4', 'tiao', 300, 1860, 1.05, 'cheer', 'laugh'), char('j3', 'jurema', 790, 1880, 0.95, 'shrug', 'surprise'), pos(espuma(1.1), 135, 1420, 'es1'), pos(espuma(0.9), 660, 1470, 'es2'), pingos('pg', t0, t1)], cam='push', amount=0.08, amb='rain')
C.life('t4', t0, t1, bob=20); C.life('j3', t0, t1)
for k, i_ in enumerate(('es1', 'es2')): surge('#' + i_, at('lava') + 0.15 * k); bal('#' + i_, at('lava') + 0.5, t1, -18, 0.25)
C.sfx(t0 + 0.1, 'thunder', 0.7); C.sfx(at('lava'), 'sparkle', 0.6)
nome_pill('LAVANDERIA PÚBLICA', 'CHUVA', t0 + 0.05, at('ainda no corpo'), 280, 140, 'ting')
cen(tilt('AINDA NO CORPO!', 100), at('ainda no corpo'), t1, 320, rot=5, sound='cheer')

# preguiça chefe do trânsito
t0, t1 = t1, at('e você')
fila = (f'{char("r2", "raimundao", 180, 1820, 0.6, "hip", "angry")}{pos(canoa_f(0.9), 0, 1750)}'
        f'{char("j4", "jurema", 850, 1830, 0.6, "hang", "sleepy")}{pos(canoa_f(0.95, "#4a9be8"), 650, 1760)}')
C.scene(t0, t1, bg_transito(), [pos(preguica(1.15), 270, 1010, 'prg'), pos(semaforo(0.8), 915, 1180, 'sm'), fila, pos(folhinha('SEX', 1.05, '#2fbf71'), 430, 1650, 'fx')], cam='push', amount=0.09, amb='street', dust=10)
C.life('r2', t0, t1); C.life('j4', t0, t1)
gira('#prg', t0, t1, 2.5, 1.2, '50% 10%'); surge('#fx', at('sexta') - 0.1); pulsa(at('vermelho'), t1, '#sm', 1.12)
nome_pill('CHEFE DO TRÂNSITO', 'PREGUIÇA MARLENE', t0 + 0.05, at('que na vida'), 280, 96, 'bell')
nome_pill('VIDA REAL: SÓ DESCE', '1 VEZ POR SEMANA', at('que na vida'), at('então'), 280, 96, 'chime')
cen(tilt('SINAL VERMELHO...', 92, '#fff'), at('então'), at('até sexta'), 300, rot=-4, sound='buzz')
cen(tilt('ATÉ SEXTA!', 130), at('até sexta'), t1, 320, rot=5, sound='wrong')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffd23f', '#1f4fa0'), [confete('q', t0, t2, 16), char('q1', 'jurema', 540, 2040, 1.36, 'point', 'happy'), pos(macaco(0.6), 850, 1450, 'qk')], cam='push', amount=0.08, amb='street')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); bal('#qk', t0, t2, -24, 0.35)
C.add(bubble('PREFEITA JUREMA', 'Cidade na floresta ou asfalto?', '#1f7a45', 56), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
C.add(card(cidade_mini(0.25), 'FLORESTA', 'cidade verde'), at('nessa cidade'), t2, x=60, y=540, rot=-7, sound='boing')
C.add(card(S_(150, 150, 1, rect(5, 5, 140, 140, '#8a8a9a', 18, 8) + path('M75,18 v30 M75,62 v30 M75,106 v28', col='#ffd23f', sw=12)), 'ASFALTO', 'de sempre'), at('o asfalto'), t2, x=750, y=540, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('o ônibus'), 'day'), (at('o ônibus'), at('em manaus'), 'comedy'), (at('em manaus'), at('macaco'), 'epic'), (at('macaco'), TOTAL, 'comedy')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (   # enxuto: só o que não repete um som de rótulo/transição vizinho
    ('e se', 'bell', .7), ('cidade sustentável', 'drumroll', .4), ('do mundo', 'bird', .5), ('realidade', 'sparkle', .5),
    ('brasil', 'applause', .4), ('atravessar', 'kick', .5), ('rua', 'cough', .5), ('gigante', 'swish', .7), ('açaí', 'coin', .6),
    ('solimões', 'bird', .4), ('quilômetros', 'tick', .7), ('misturar', 'boing', .5), ('leite', 'chime', .5),
    ('macaco', 'whistle', .6), ('mundo ainda', 'boing', .6), ('preguiça', 'dog', .3), ('árvore', 'bird', .5),
    ('semana então', 'tick', .7), ('e você', 'swish', .6), ('asfalto', 'cheer', .7))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)

def enxuga_sfx(gap=0.5):
    """depois do motion: fica ~1 efeito por segundo. Prioridade: transições, sons das piadas, rótulos, enfeites"""
    if M: M.apply()
    def prio(n):
        if n.startswith('fx_') and n not in ('fx_ring', 'fx_sparkle'): return 0
        if n in ('wrong', 'slam', 'cheer', 'cough', 'chicken', 'horn', 'stamp', 'buzz'): return 1
        if n in ('boing', 'notif', 'ting', 'bell', 'applause', 'coin', 'chime', 'whistle', 'dog', 'drumroll', 'sparkle'): return 2
        return 3   # tick, swish, click, glitch, bird, kick, riser, whoosh, acentos
    fica = []
    for t, n, v in sorted(C.sfx_list, key=lambda x: (prio(x[1]), x[0])):
        if not any(abs(t - u) < (0.3 if prio(n) == 0 else gap) for u, _, _ in fica): fica.append((t, n, v))
    C.sfx_list[:] = sorted(fica)

# acentos nas coisas que aparecem sem rótulo (antes do enxuga, que aplica o motion)
M.accent('ring', at('vira') + 0.3, 550, 1320, 330)          # mapa: um bairro só
for x, y in ((830, 1280), (950, 1380)): M.accent('sparkle', at('caroço') + 0.05, x, y, 60)   # caroços de açaí
M.accent('ring', at('pizza'), 560, 1470, 130)               # caixa da pizza
for x, y in ((300, 1510), (800, 1550)): M.accent('sparkle', at('lava') + 0.1, x, y, 110)    # espuma
M.accent('ring', at('vermelho'), 980, 1300, 110)            # semáforo
M.accent('sparkle', at('sexta'), 545, 1765, 130)            # folhinha

enxuga_sfx()
F.main(C, MUSIC)
