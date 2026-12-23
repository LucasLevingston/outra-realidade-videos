"""Short #124: E se pudéssemos voltar ao Brasil dos anos 1980? (2D flat, engine/py/flat2d.py). Personagens fictícios."""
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
import motion; M = motion.enable(C)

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
F.CAST['marlene'] = dict(skin='#c98a5e', hair='bigcurly', hc='#6b3424', shirt='#ef4f9a', pants='#2fc4c9', shoe='#ffd23f', roupa='manga', cilios=True, batom='#d8285a', brinco='argola', rosto='oval', larg=0.98, alt=0.97)
F.CAST['genival'] = dict(skin='#e0a878', hair='calvo', hc='#4a3a30', shirt='#f4f0e8', pants='#6a4a32', shoe='#3a2a20', roupa='manga', glasses=True, oculos='#5a3a22', bigode=True, sobr='grossa', rosto='cheio', larg=1.18, alt=0.95, rugas=True)
F.CAST['tiquinho'] = dict(skin='#8d5a3b', hair='curly', hc='#1d1a26', shirt='#ffd23f', pants='#3a5a9a', shoe='#e8483a', estampa='listras', cor2='#2fbf71', rosto='crianca', larg=0.82, alt=0.86, sardas=True)
F.CAST['neide'] = dict(skin='#8d5a3b', hair='bob', hc='#1d1a26', shirt='#8f4fc0', pants='#5a3488', shoe='#e8483a', roupa='vestido', estampa='flores', cor2='#2fc4c9', cilios=True, brinco='perola', rosto='cheio', larg=1.12, alt=0.93)

def _no_corpo(ch, cid, extra):  # desenha sobre o tronco, atrás da cabeça
    return ch.replace(f'<g id="{cid}-h"', extra + f'<g id="{cid}-h"', 1)
def _na_cabeca(ch, extra):  # desenha dentro do grupo da cabeça (acompanha o balanço)
    return ch.replace('</g></g></g></svg>', extra + '</g></g></g></svg>', 1)
def path(d, fill='none', col=OL, sw=7): return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def el(cx, cy, rx, ry, fill, sw=6): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def ci(cx, cy, r, fill, sw=6): return el(cx, cy, r, r, fill, sw)
def S_(vb_w, vb_h, s, body):
    return f'<svg viewBox="0 0 {vb_w} {vb_h}" width="{vb_w*s:.0f}" height="{vb_h*s:.0f}" style="display:block;overflow:visible">{body}</svg>'

def marlene(cid, x, y, s, pose='hang', face='neutral'):
    """Marlene: permanente gigante, faixa turquesa na testa, blazer rosa com ombreiras, broche e cinto largo"""
    ch = char(cid, 'marlene', x, y, s, pose, face)
    corpo = ''.join(path(f'M{q*52},-444 Q{q*170},-462 {q*164},-372 Q{q*120},-392 {q*84},-376Z', '#ef4f9a', sw=8) for q in (-1, 1))
    corpo += path('M-34,-436 L0,-340 L34,-436Z', '#fff6e0', sw=6) + path('M-38,-438 L-6,-326 L-62,-372Z M38,-438 L6,-326 L62,-372Z', '#c93480', sw=6)
    corpo += f'<rect x="-92" y="-262" width="184" height="34" rx="8" fill="#22213a" stroke="{OL}" stroke-width="6"/><rect x="-24" y="-268" width="48" height="46" rx="8" fill="#ffd23f" stroke="{OL}" stroke-width="6"/>' + ci(66, -370, 14, '#2fc4c9', 5)
    cab = path('M-150,-650 Q0,-712 150,-650 L146,-618 Q0,-678 -146,-618Z', '#2fc4c9', sw=7) + path('M104,-668 l54,-40 6,46Z M104,-668 l62,18 -30,30Z', '#2fc4c9', sw=6) + ci(108, -662, 17, '#ffd23f', 5)
    return _na_cabeca(_no_corpo(ch, cid, corpo), cab)
def genival(cid, x, y, s, pose='point', face='happy', maquina=True):
    """Seu Genival, o remarcador: avental verde, canetas no bolso, lápis na orelha e maquininha de etiquetar"""
    ch = char(cid, 'genival', x, y, s, pose, face)
    corpo = path('M-64,-392 H64 L104,-150 Q0,-128 -104,-150Z', '#2f8f5a', sw=8) + path('M-64,-392 L-40,-440 M64,-392 L40,-440', col='#2f8f5a', sw=18)
    corpo += path('M-48,-268 H48 V-204 Q0,-192 -48,-204Z', '#3fae72', sw=6) + ''.join(path(f'M{x_},-266 v-44', col=c, sw=12) for x_, c in ((-22, '#e8483a'), (2, '#4a9be8'), (26, '#ffd23f')))
    cab = path('M118,-624 l66,-44', col='#ffd23f', sw=16) + path('M184,-668 l18,-12', col=OL, sw=14)
    ch = _na_cabeca(_no_corpo(ch, cid, corpo), cab)
    if maquina:
        gun = (f'<g transform="translate(228,-528) rotate(-12)">' + path('M-18,10 L-4,78 h36 L40,14Z', '#22213a') + path('M-52,-40 H74 Q100,-26 86,16 H-52Z', '#ffb02e', sw=8)
               + ci(-12, -54, 27, '#fff6e0') + ci(-12, -54, 9, '#e8483a', 4) + f'<rect x="74" y="-6" width="34" height="28" rx="4" fill="#fff" stroke="{OL}" stroke-width="5"/></g>')
        ch = _no_corpo(ch, cid, gun)
    return ch
def tiquinho(cid, x, y, s, pose='hang', face='happy'):
    """Tiquinho: fones de espuma laranja e toca-fitas preso no short"""
    ch = char(cid, 'tiquinho', x, y, s, pose, face)
    walk = path('M-60,-420 Q-20,-300 66,-270', col=OL, sw=7) + f'<rect x="42" y="-272" width="76" height="104" rx="12" fill="#4a9be8" stroke="{OL}" stroke-width="7"/><rect x="54" y="-254" width="52" height="36" rx="6" fill="#fff6e0" stroke="{OL}" stroke-width="5"/>' + ci(68, -236, 8, OL, 0) + ci(92, -236, 8, OL, 0) + path('M58,-198 h44', col='#ffd23f', sw=10)
    fone = path('M-170,-590 Q-176,-790 0,-792 Q176,-790 170,-590', col=OL, sw=26) + path('M-170,-590 Q-176,-790 0,-792 Q176,-790 170,-590', col='#c9c9d6', sw=12) + el(-168, -572, 34, 52, '#ff8a2a', 8) + el(168, -572, 34, 52, '#ff8a2a', 8)
    return _na_cabeca(_no_corpo(ch, cid, walk), fone)
def neide(cid, x, y, s, pose='hip', face='angry'):
    """Dona Neide: bobes no cabelo e bolsa de feira, na fila do orelhão"""
    ch = char(cid, 'neide', x, y, s, pose, face)
    bobes = ''.join(f'<rect x="{x_}" y="{y_}" width="62" height="36" rx="16" fill="{c}" stroke="{OL}" stroke-width="6"/>' + path(f'M{x_+20},{y_} v36 M{x_+42},{y_} v36', col='#fff', sw=5)
                    for x_, y_, c in ((-126, -722, '#ef6fa2'), (-62, -756, '#4a9be8'), (6, -758, '#ef6fa2'), (72, -724, '#4a9be8')))
    bolsa = path('M110,-250 q30,-60 60,0', sw=10) + path('M84,-250 H200 L184,-120 H100Z', '#e8b870', sw=8) + path('M92,-214 H194 M98,-168 H188', col='#c9853f', sw=8) + path('M112,-252 l-16,-42 M140,-252 v-52', col='#3f9e5a', sw=16)
    return _na_cabeca(_no_corpo(ch, cid, bolsa), bobes)

# ---------- objetos
def txt(x, y, s, t, col=OL, anchor='middle'):
    return f'<text x="{x}" y="{y}" font-family="Pop" font-size="{s}" text-anchor="{anchor}" fill="{col}">{t}</text>'
def rect(x, y, w, h, fill, r=0, sw=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def tv(s=1.0):
    """televisão de tubo com caixa de madeira, antena de V com palha de aço e listras coloridas na tela"""
    b = path('M230,80 L90,-60 M230,80 L370,-70', sw=12) + el(90, -62, 30, 24, '#a8a8b4') + el(370, -72, 14, 14, '#e8483a') + rect(10, 80, 440, 300, '#a8683c', 34, 10) + rect(40, 108, 290, 244, '#22213a', 40, 8)
    b += ''.join(rect(56 + k * 37, 124, 37, 212, c, 0, 0).replace(f'stroke="{OL}" stroke-width="0"', '') for k, c in enumerate(('#f4f0e8', '#ffd23f', '#2fc4c9', '#2fbf71', '#ef4f9a', '#e8483a', '#4a6ae8')))
    b += rect(346, 112, 82, 236, '#d8c49a', 12, 6) + ci(387, 152, 24, '#8a8a9a') + ci(387, 214, 24, '#8a8a9a') + path('M387,136 v18 M401,224 l-14,-10', sw=6) + ''.join(path(f'M362,{y} h50', sw=7) for y in (264, 290, 316))
    return S_(460, 400, s, b + path('M70,380 l-18,52 M390,380 l18,52', sw=18))
def fita(s=1.0, roda='', caneta=False):
    b = rect(10, 10, 360, 230, '#22213a', 22, 9) + rect(34, 32, 312, 126, '#fff6e0', 10, 6) + path('M34,62 H346', col='#e8483a', sw=16) + txt(190, 70, 24, 'LADO A', '#fff') + path('M56,96 q40,-14 80,0 t80,0', col='#4a6ae8', sw=6)
    b += rect(96, 106, 188, 44, '#c9c9d6', 22, 5)
    for x in (126, 254):
        b += f'<g id="{roda}{x}">' + ci(x, 128, 19, '#fff') + path(f'M{x-19},128 h38 M{x},109 v38 M{x-13},115 l26,26 M{x+13},115 l-26,26', sw=4) + '</g>'
    b += path('M80,240 L104,180 H276 L300,240', '#3a3858') + ci(138, 214, 10, '#c9c9d6', 4) + ci(242, 214, 10, '#c9c9d6', 4)
    if caneta: b += path('M126,128 L-40,-70', col=OL, sw=34) + path('M126,128 L-40,-70', col='#4a9be8', sw=20) + path('M-40,-70 l-22,-26', col=OL, sw=30)
    return S_(380, 250, s, b)
def radio(s=1.0):
    b = path('M90,70 Q90,14 150,14 H330 Q390,14 390,70', sw=20) + path('M390,70 L450,-60', sw=8) + rect(10, 60, 460, 220, '#8a8aa0', 26, 9) + rect(150, 84, 180, 58, '#fff6e0', 8) + path('M168,114 H312 M250,94 v40', col='#e8483a', sw=5)
    for x in (80, 400): b += ci(x, 200, 66, '#22213a') + ci(x, 200, 42, '#4a4870', 4) + ci(x, 200, 16, '#c9c9d6', 4)
    b += rect(164, 158, 152, 82, '#22213a', 10) + ci(204, 198, 17, '#fff', 4) + ci(276, 198, 17, '#fff', 4) + ''.join(rect(164 + k * 39, 250, 33, 22, c, 4, 4) for k, c in enumerate(('#e8483a', '#f4f0e8', '#f4f0e8', '#f4f0e8')))
    return S_(480, 290, s, b)
def arroz(s=1.0):
    return S_(180, 230, s, path('M20,30 H160 L170,214 Q90,230 10,214Z', '#fff6e0', sw=8) + path('M20,30 L34,6 H146 L160,30', '#e9e2d4', sw=7) + rect(22, 74, 136, 66, '#4a9be8', 8) + txt(90, 120, 38, 'ARROZ', '#fff') + ''.join(el(x, y, 9, 5, '#fff', 3) for x, y in ((56, 172), (92, 188), (124, 168), (80, 162))))
def etiqueta(v, s=1.0, c='#ffd23f'):
    return S_(230, 110, s, path('M40,8 H222 V102 H40 L8,55Z', c, sw=8) + ci(44, 55, 9, '#fff', 4) + txt(136, 76, 56, v))
def orelhao(s=1.0):
    b = rect(186, 300, 34, 330, '#9aa0b8', 8, 8) + path('M20,310 Q4,20 204,10 Q404,20 386,310 Q300,344 204,338 Q108,344 20,310Z', '#ff8a2a', sw=11)
    b += path('M66,300 Q60,80 204,70 Q348,80 342,300 Q272,322 204,318 Q136,322 66,300Z', '#8a3a1a', sw=8) + path('M52,200 Q62,56 170,34', col='#ffd0a0', sw=18)
    b += rect(144, 130, 120, 160, '#3a6ad8', 16, 8) + rect(166, 146, 76, 30, '#cfe8ff', 6, 5) + ''.join(ci(182 + (k % 3) * 22, 200 + (k // 3) * 22, 7, '#fff', 3) for k in range(12)) + rect(176, 116, 56, 16, '#c9c9d6', 6, 4)
    b += path('M148,214 q-60,10 -46,70 q12,44 46,4', sw=8) + el(204, 640, 90, 16, '#8a8a9a')
    return S_(410, 660, s, b)
def ficha(s=1.0):
    return S_(100, 100, s, ci(50, 50, 44, '#d8b060', 7) + ci(50, 50, 30, '#e8c878', 4) + path('M36,22 L36,78 M64,22 L64,78', col='#8a6a2a', sw=8))
def carro(s=1.0, c='#d8c23a'):
    """carro quadrado genérico, sem marca"""
    b = path('M20,200 V130 L120,116 L180,34 H420 L490,116 L590,128 V200Z', c, sw=10) + path('M196,54 H292 V114 H150Z M314,54 H408 L458,114 H314Z', '#bfe8ff', sw=8) + rect(10, 172, 590, 30, '#9aa0b8', 12, 7) + rect(560, 134, 28, 24, '#fff3c4', 4, 5) + rect(24, 134, 24, 30, '#e8483a', 4, 5) + path('M300,126 V170 M326,136 h34', sw=7)
    b += ''.join(ci(x, 208, 46, '#2a2840', 9) + ci(x, 208, 20, '#c9c9d6', 5) for x in (130, 470))
    return S_(610, 260, s, b)
def papagaio(s=1.0):
    """papagaio Bartolomeu no poleiro"""
    b = path('M110,250 V420 M40,252 H190', col='#8a5a3c', sw=18) + el(110, 428, 70, 16, '#8a5a3c') + path('M84,200 L40,330 L96,300 L100,226Z', '#2f8f4a') + path('M96,222 L80,340 L124,252Z', '#e8483a', sw=6)
    b += el(116, 166, 66, 90, '#3fbf5a', 9) + path('M84,130 Q48,200 100,240 Q138,190 118,134Z', '#2f8f4a') + path('M74,188 q22,20 42,8', col='#4a9be8', sw=10) + ci(128, 72, 62, '#3fbf5a', 9) + path('M92,40 Q128,4 170,38 Q132,34 92,40Z', '#ffd23f', sw=6)
    b += ci(146, 66, 22, '#fff', 5) + ci(150, 68, 9, OL, 0) + path('M168,72 Q226,80 196,136 Q188,106 160,108Z', '#c9c9d6', sw=8) + path('M90,250 v14 M132,250 v14', col='#e89020', sw=16)
    return S_(240, 450, s, b)
def cometa(s=1.0):
    b = ''.join(path(f'M400,100 Q{220},{y} 0,{y2}', col=c, sw=w).replace(f'stroke="{c}"', f'stroke="{c}" opacity="{o}"') for y, y2, c, w, o in ((60, 150, '#bfe8ff', 46, .45), (110, 230, '#fff3c4', 34, .55), (90, 190, '#ffffff', 14, .9)))
    b += ci(400, 100, 44, '#fff3c4', 8) + ci(388, 88, 14, '#fff', 0)
    return S_(460, 260, s, b)
def estrela(s=1.0, c='#fff'):
    return S_(100, 100, s, path('M50,4 L60,40 L96,50 L60,60 L50,96 L40,60 L4,50 L40,40Z', c, sw=5))

import cenario as CN
# ---------- cenários (nada de placa ou letreiro entre y=780 e 1000, onde fica a legenda)
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def nuvem(x, y, s=1.0, c='#fff'):
    return f'<g transform="translate({x},{y}) scale({s})" fill="{c}"><ellipse rx="90" ry="44"/><ellipse cx="70" cy="-20" rx="66" ry="46"/><ellipse cx="-70" cy="8" rx="60" ry="34"/></g>'
def casa(x, y, w, h, c, porta='#8a5a3c'):
    b = rect(x, y - h, w, h, c, 6) + rect(x - 8, y - h - 34, w + 16, 40, '#fff6e0', 6) + rect(x + 22, y - h * .7, 62, 70, '#7fd0f5', 8, 6) + path(f'M{x+53},{y-h*.7} v70 M{x+22},{y-h*.7+35} h62', sw=5)
    return b + rect(x + w - 80, y - 112, 56, 112, porta, 8, 6) + ci(x + w - 36, y - 54, 5, '#ffd23f', 3)
def bg_quarto():
    """quarto 1986: papel de parede geométrico, pôsteres abstratos, cortina, tapete xadrez"""
    b = f'<rect width="{W}" height="{H}" fill="#f2c7a0"/>'
    for j in range(12):
        for i in range(8):
            x = i * 150 + (j % 2) * 75; y = j * 118 + 40
            b += path(f'M{x},{y} l34,-52 34,52Z', ('#2fc4c9', '#ef4f9a', '#8f6cc9')[(i + j) % 3], col='none', sw=0) + path(f'M{x-50},{y+40} q18,-18 36,0 t36,0', col='#d88a5a', sw=7)
    b += rect(60, 330, 250, 330, '#22213a', 8, 9) + ci(185, 450, 80, '#ff8a2a') + ''.join(path(f'M88,{y} H282', col=c, sw=18) for y, c in ((560, '#ef4f9a'), (595, '#ffd23f'), (630, '#2fc4c9')))
    b += rect(740, 380, 280, 300, '#7fd0f5', 6, 10) + path('M880,380 V680 M740,530 H1020', sw=8) + path('M720,360 Q760,520 718,720 H800 Q776,520 830,360Z M1040,360 Q1000,520 1042,720 H962 Q986,520 930,360Z', '#e8483a', sw=8)
    b += rect(-10, 1420, 1100, 510, '#c98f5e') + ''.join(path(f'M-10,{y} H1090', col='#a26b45', sw=6) for y in range(1500, 1920, 90))
    b += rect(20, 1330, 300, 200, '#8a5a3c', 14, 9) + rect(44, 1360, 252, 60, '#a26b45', 8) + ci(170, 1390, 10, '#ffd23f', 4) + rect(690, 1420, 420, 190, '#8f6cc9', 40, 9) + rect(890, 1370, 180, 90, '#fff6e0', 34, 8) + el(540, 1810, 420, 80, '#ef4f9a') + el(540, 1810, 300, 50, '#2fc4c9')
    return F.svg(b + CN.tag('interior'))
def lustre():
    """lustre pendente (fica na frente do permanente e balança quando leva a raspada)"""
    return S_(160, 1090, 1.0, path('M80,0 V990', sw=8) + path('M10,1068 Q18,978 80,978 Q142,978 150,1068Z', '#2fbf71', sw=9) + ci(80, 1074, 20, '#fff3c4'))
def bg_mercado():
    """mercadinho de bairro: azulejo, prateleiras com latas e pacotes sem marca, balança e piso xadrez"""
    b = f'<rect width="{W}" height="{H}" fill="#dff0e4"/>' + ''.join(path(f'M{x},0 V1040', col='#b8d8c4', sw=5) for x in range(0, W, 120)) + ''.join(path(f'M0,{y} H{W}', col='#b8d8c4', sw=5) for y in range(0, 1040, 120))
    b += ''.join(path(f'M{x},0 V330', sw=6) + path(f'M{x-80},400 Q{x},290 {x+80},400Z', '#ffd23f') for x in (190, 890))
    cs = ('#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2', '#ffb347')
    for r, y in enumerate((1180, 1370, 1560)):
        for k in range(13):
            c = cs[(k + 2 * r) % 6]; x = 10 + k * 84
            if (k + r) % 3 == 0: b += rect(x, y - 92, 62, 92, c, 16, 5) + el(x + 31, y - 92, 31, 9, '#c9c9d6', 4) + rect(x, y - 62, 62, 28, '#fff6e0', 0, 4)
            else: b += rect(x, y - 130 + (k * 29) % 40, 70, 130 - (k * 29) % 40, c, 8, 5) + ci(x + 35, y - 46, 17, '#fff', 4)
        b += rect(-10, y, 1100, 28, '#a26b45', 4, 6)
    b += rect(-10, 1600, 1100, 330, '#f4f0e8') + ''.join(rect(i * 135, 1600 + j * 80, 135, 80, '#2f8f5a', 0, 0) for i in range(8) for j in range(4) if (i + j) % 2)
    return F.svg(b + CN.tag('interior'))
def bg_inflacao():
    g = ''.join(path(f'M90,{y} H1010', col='#4a4d8a', sw=5) for y in range(1120, 1800, 130)) + path('M100,1040 V1780 H1020', col='#f4f0e8', sw=12)
    return F.bg_navy() + F.svg(g)
def bg_orelhao():
    """rua no fim de tarde: casas coloridas, postes, calçada de pedra e asfalto"""
    b = ceu('#7a4fa0', '#ffc58a') + f'<circle cx="880" cy="620" r="100" fill="#ffe36a" stroke="{OL}" stroke-width="5"/>' + nuvem(250, 420, .9, '#ffd8c0') + nuvem(720, 300, .7, '#ffd8c0')
    b += CN.poste_fios(60, 1040, 1420) + casa(10, 1400, 250, 250, '#2fc4c9') + casa(280, 1400, 230, 200, '#ffd98a', '#1f4fa0') + casa(560, 1400, 250, 270, '#ef6fa2', '#2f6a3a') + casa(840, 1400, 240, 220, '#8fd0a0')
    b += rect(-10, 1390, 1100, 280, '#d8c4a8') + ''.join(el(x + (j % 2) * 55, 1430 + j * 60, 46, 17, '#c9a882', 4) for j in range(4) for x in range(-10, 1120, 112)) + rect(-10, 1660, 1100, 270, '#4a4a5e') + ''.join(rect(x, 1800, 130, 24, '#ffd23f', 8, 4) for x in range(30, 1100, 250))
    return F.svg(b + CN.tag('rua'))
def bg_sala():
    """sala com lambri de madeira, quadro, cristaleira, samambaia e sofá marrom"""
    b = f'<rect width="{W}" height="{H}" fill="#e8c98a"/>' + rect(-10, 1040, 1100, 420, '#a8683c') + ''.join(path(f'M{x},1040 V1460', col='#7a4628', sw=7) for x in range(30, 1080, 90))
    b += rect(70, 360, 320, 260, '#8a5a3c', 8, 10) + rect(96, 386, 268, 208, '#7fd0f5', 0, 5) + path('M96,594 L190,470 L250,540 L300,490 L364,594Z', '#2fbf71') + ci(320, 430, 26, '#ffd23f', 4)
    b += ci(850, 460, 100, '#ff8a2a', 10) + ci(850, 460, 70, '#fff6e0') + path('M850,460 V410 M850,460 l36,22', sw=10)
    b += path('M560,0 V420', sw=6) + path('M520,430 h80 l-16,70 h-48Z', '#c96a3a') + ''.join(path(f'M560,436 q{dx},{-70} {dx*1.7:.0f},{90+abs(dx)//3}', col='#3f9e5a', sw=18) for dx in (-90, -55, -25, 25, 55, 90))
    b += rect(-10, 1460, 1100, 470, '#8a4a3a') + ''.join(path(f'M{x},1460 l{(x-540)*.45:.0f},470', col='#6a342a', sw=6) for x in range(0, W + 1, 135))
    b += rect(40, 1240, 620, 190, '#8a5a3c', 60, 10) + rect(20, 1390, 660, 190, '#a26b45', 40, 10) + ''.join(el(x, 1340, 55, 55, c) for x, c in ((140, '#ffd23f'), (540, '#2fc4c9')))
    return F.svg(b + CN.tag('interior'))
def bg_laje():
    """laje de noite: estrelas, telhados, caixa-d'água, antenas e varal"""
    b = ceu('#14123a', '#4a3a80') + ''.join(ci((k * k * 97 + k * 137 + 50) % 1080, (k * k * 53 + k * 251 + 60) % 1000, 3 + k % 3, '#fff', 0) for k in range(60)) + ci(140, 640, 62, '#fff3c4') + ci(166, 624, 54, '#221d50', 0)
    b += ''.join(rect(x, y, 190, 1400 - y, c, 6) + ''.join(rect(x + 26 + i * 80, y + 40, 40, 50, '#ffd54a', 4, 4) for i in range(2)) for x, y, c in ((-20, 1180, '#35306b'), (180, 1240, '#2c2a5e'), (720, 1210, '#3b3473'), (910, 1150, '#312d66')))
    b += rect(820, 1040, 180, 130, '#4a9be8', 20, 8) + rect(806, 1014, 208, 36, '#3a7ac0', 10, 7) + path('M840,1170 v180 M980,1170 v180', sw=14)
    b += ''.join(path(f'M{x},1360 V{y} M{x-60},{y+20} H{x+60} M{x-44},{y+56} H{x+44} M{x-28},{y+92} H{x+28}', col='#c9c9d6', sw=8) for x, y in ((90, 1030), (420, 1110)))
    b += path('M-10,1250 Q300,1330 620,1250', col='#f4f0e8', sw=5) + ''.join(rect(x, y, 76, 100, c, 6, 6) for x, y, c in ((200, 1288, '#ef4f9a'), (300, 1296, '#ffd23f'), (490, 1284, '#2fc4c9')))
    b += rect(-10, 1360, 1100, 570, '#8a8098') + rect(-10, 1340, 1100, 44, '#b8b0c4', 6) + ''.join(path(f'M-10,{y} H1090', col='#726884', sw=6) for y in (1520, 1680, 1840))
    return F.svg(b)

SUBS = {'anos oitenta': 'anos 80', 'mil novecentos e oitenta e seis': '1986', 'mil e setecentos por cento': '1.700%', 'mil novecentos e oitenta e nove': '1989'}
KEYS = ['ANOS 80', 'MARLENE', '1986', 'PERMANENTE', 'LUSTRE', 'PREÇO', 'ARROZ', 'INFLAÇÃO', '1.700%', '1989', 'ORELHÃO', 'FICHA', 'CARRO', 'TIQUINHO', 'FITA', 'CANETA', 'BARTOLOMEU', 'LAJE', 'COMETA', 'HALLEY', 'PISCOU', 'PRIMEIRO']
nome_pill = lambda label, v, a, b, y=280, s=110, snd='ting': cen(pillv(label, v, s), a, b, y, sound=snd)
def voa(sel, frm, to, t, d, ease='power1.inOut'):
    C.tween(sel, frm, dict(to, duration=d, ease=ease), t)
def quadro(id_, s): return f'<div id="{id_}" style="position:absolute;left:0;top:0">{s}</div>'

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ff6ab0', '#1f7f9a'), [confete(p, t0, t1, 20, ('#2fc4c9', '#ffd23f', '#ef4f9a', '#ffffff')), quadro(p + 'tv', pos(tv(1.25), 250, 1100)),
        pos(fita(0.62), 40, 1060, p + 'f', 'rotate:-14deg'), pos(radio(0.55), 770, 1080, p + 'r', 'rotate:10deg'),
        marlene(p + 'm', 330, 1980, 1.12, 'shrug', 'surprise'), tiquinho(p + 't', 800, 1900, 0.82, 'up', 'laugh')], cam='push', amount=0.07, whoosh=not first, amb='room')
    C.life(p + 'm', t0, t1); C.life(p + 't', t0, t1, bob=18); bal(f'#{p}f', t0, t1, -26, 0.4); bal(f'#{p}r', t0, t1, -20, 0.3)
    if first: C.tween('#' + p + 'tv', {'scale': 0.4, 'rotation': -10, 'transformOrigin': '540px 1350px'}, {'scale': 1, 'rotation': 0, 'duration': 0.8, 'ease': 'back.out(1.8)'}, 0.1)
    cen(tilt('E SE A GENTE VOLTASSE', 92, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None, anim='pop' if first else 'none')
    cen(tilt('PROS ANOS 80?', 118), at('brasil') if first else t0 + 0.1, t1, 430, rot=4, sound='stamp' if first else None, anim='pop' if first else 'none')

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('anos oitenta'))

# 2 ACONTECIMENTOS — o quarto e o permanente no lustre
t0, t1 = t1, at('no mercado')
C.scene(t0, t1, bg_quarto(), [pos(radio(0.62), 30, 1210, 'rd'), marlene('m2', 540, 1975, 1.2, 'temple', 'surprise'), pos(lustre(), 610, -10, 'lu'), pos(estrela(0.9, '#ffd23f'), 370, 1000, 'e1'), pos(estrela(0.7, '#ffd23f'), 760, 960, 'e2')], cam='push', amount=0.07, amb='room', dust=10)
C.life('m2', t0, t1, bob=22)
for i_ in ('e1', 'e2'): surge('#' + i_, at('raspa'))
gira('#rd', t0, t1, 3, 0.25); gira('#lu', at('raspa'), t1, 4, 0.3, '50% 0%'); C.sfx(at('raspa'), 'boing', 0.8); C.sfx(t0 + 0.1, 'bell', 0.6)
nome_pill('ELA ACORDA', 'MARLENE', t0 + 0.05, at('em mil'), 280, 130, 'chime')
cen(tilt('1986!', 170), at('em mil'), at('com um'), 290, rot=-4, sound='glitch')
cen(tilt('PERMANENTE GIGANTE!', 96, '#fff'), at('com um'), t1, 320, rot=4, sound='cheer')

# mercado: o remarcador
t0, t1 = t1, at('e na vida')
C.scene(t0, t1, bg_mercado(), [genival('g3', 735, 1960, 1.0, 'point', 'happy'), marlene('m3', 270, 1960, 1.0, 'phone2', 'worried'), pos(arroz(1.0), 180, 1500, 'ar'),
    quadro('p1', pos(etiqueta('10', 0.9), 180, 1690)), quadro('p2', pos(etiqueta('18', 0.95, '#ffb347'), 175, 1688)), quadro('p3', pos(etiqueta('35', 1.0, '#ff8a7a'), 170, 1684))], cam='push', amount=0.07, amb='street', dust=8)
C.life('m3', t0, t1); C.life('g3', t0, t1, bob=16)
for i_, q in (('p2', at('troca')), ('p3', at('o pacote'))):
    surge('#' + i_ + ' svg', q); C.sfx(q, 'stamp', 0.8); C.sfx(q + 0.18, 'cash', 0.5)
nome_pill('SEU GENIVAL', 'REMARCADOR', t0 + 0.05, at('troca'), 280, 120, 'bell')
cen(tilt('TEC! SUBIU!', 130), at('troca'), at('com o pacote'), 320, rot=-5, sound='click')
cen(tilt('AINDA NA MÃO!', 112, '#fff'), at('com o pacote'), t1, 320, rot=5, sound='wrong')

# vida real: inflação
t0, t1 = t1, at('ligar')
def barras():
    out = ''
    for k, (h, c) in enumerate(((60, '#2fbf71'), (110, '#a8d84a'), (190, '#ffd23f'), (300, '#ffb347'), (450, '#ff8a2a'), (650, '#e8483a'))):
        out += f'<div id="bar{k}" style="position:absolute;left:{140 + k * 145}px;top:{1776 - h}px;width:100px;height:{h}px;background:{c};border:7px solid {OL};border-radius:14px 14px 0 0;box-sizing:border-box"></div>'
    return out
C.scene(t0, t1, bg_inflacao(), [barras(), pos(etiqueta('$$$', 1.0), 170, 1150, 'v1', 'rotate:-10deg'), pos(etiqueta('$$$', 0.8, '#ef6fa2'), 430, 1060, 'v2', 'rotate:8deg')], cam='push', amount=0.05, amb='room', dust=16)
for k in range(6):
    C.tween(f'#bar{k}', {'scaleY': 0, 'transformOrigin': '50% 100%'}, {'scaleY': 1, 'duration': 0.4, 'ease': 'back.out(1.5)'}, t0 + 0.15 + k * 0.28); C.sfx(t0 + 0.15 + k * 0.28, 'tick', 0.7)
bal('#v1', t0, t1, -40, 0.45); bal('#v2', t0, t1, -60, 0.55)
nome_pill('VIDA REAL', 'INFLAÇÃO', t0 + 0.05, at('passou'), 280, 130, 'buzz')
cen(pillv('INFLAÇÃO EM 1989', 'MAIS DE 1.700%', 108), at('passou'), t1, 290, sound='slam'); cen(tilt('EM UM SÓ ANO!', 100, '#fff'), at('só em'), t1, 540, rot=-3, sound='drumroll')

# orelhão
t0, t1 = t1, at('tiquinho')
C.scene(t0, t1, bg_orelhao(), [quadro('cr', pos(carro(0.9), 0, 1660)), pos(orelhao(1.25), 30, 1010), marlene('m4', 420, 1900, 0.92, 'phone', 'happy'), neide('n4', 730, 1890, 0.9), genival('g4', 975, 1880, 0.72, 'hang', 'worried', False),
    quadro('fc', pos(ficha(0.9), 240, 1100))], cam='push', amount=0.06, amb='street', dust=10)
C.life('m4', t0, t1); C.life('n4', t0, t1, bob=16); C.life('g4', t0, t1)
voa('#fc', {'y': -900, 'rotation': 0, 'transformOrigin': '285px 1145px'}, {'y': 40, 'rotation': 720}, at('com ficha') - 0.1, 0.7, 'power2.in'); C.sfx(at('com ficha') + 0.55, 'coin', 0.9)
voa('#cr', {'x': -700}, {'x': 1200}, at('porque'), max(1.0, t1 - at('porque')), 'none'); C.sfx(at('porque'), 'horn', 0.6); C.sfx(t0 + 0.15, 'typing', 0.6)
nome_pill('PRA LIGAR PRA CASA', 'ORELHÃO', t0 + 0.05, at('com ficha'), 280, 130, 'bell')
cen(tilt('SÓ COM FICHA!', 118), at('com ficha'), at('porque'), 320, rot=-4, sound='coin')
nome_pill('VIDA REAL: TELEFONE FIXO', 'LINHA > CARRO', at('porque'), t1, 290, 116, 'ting')

# fita e caneta
t0, t1 = t1, at('de noite')
C.scene(t0, t1, bg_sala(), [pos(tv(0.62), 40, 1010), tiquinho('t5', 420, 1900, 1.0, 'phone2', 'happy'), pos(fita(0.95, 'rd', True), 250, 1480, 'ft'), pos(papagaio(1.15), 720, 1260, 'pp')], cam='push', amount=0.08, amb='room', dust=8)
C.life('t5', t0, t1, bob=14)
for x in (126, 254):
    C.tween(f'#rd{x}', {'rotation': 0}, {'rotation': 1440, 'svgOrigin': f'{x} 128', 'duration': max(0.6, t1 - at('rebobina')), 'ease': 'none'}, at('rebobina'))
gira('#ft', at('rebobina'), at('e o papagaio'), 5, 0.12, '50% 50%'); gira('#pp', at('aprende'), t1, 8, 0.18, '50% 100%')
for q in (at('rebobina'), at('fita'), at('caneta')): C.sfx(q, 'swish', 0.6)
C.sfx(at('aprende'), 'bird', 0.9); C.sfx(at('barulho'), 'glitch', 0.7)
nome_pill('O MENINO', 'TIQUINHO', t0 + 0.05, at('a fita'), 280, 130, 'pop')
cen(tilt('REBOBINANDO...', 110), at('a fita'), at('e o papagaio'), 320, rot=-4, sound='click')
nome_pill('PAPAGAIO', 'BARTOLOMEU', at('e o papagaio'), at('aprende'), 280, 120, 'boing')
cen(tilt('VRRR! VRRR!', 140, '#fff'), at('aprende'), t1, 320, rot=5, sound='chicken')

# cometa na laje
t0, t1 = t1, at('e você')
def vizinhos():
    import numpy as np
    r = np.random.default_rng(5)
    return F.svg(''.join(CN.pessoa(x, y, 42, r, c, bracos=(k % 2 == 0)) for k, (x, y, c) in enumerate(((90, 1420, '#2fbf71'), (400, 1400, '#ffd23f'), (640, 1415, '#4a9be8'), (990, 1430, '#e8483a')))))
C.scene(t0, t1, bg_laje(), [quadro('cm', pos(cometa(0.95), 420, 1020)), vizinhos(), marlene('m6', 300, 1970, 1.0, 'point', 'happy'), genival('g6', 800, 1950, 0.9, 'shrug', 'worried', False), tiquinho('t6', 560, 1920, 0.66, 'up', 'surprise'),
    quadro('pk', pos(estrela(1.6), 718, 1030))], cam='push', amount=0.07, amb='street', dust=14, dust_col='#bfe8ff')
C.life('m6', t0, t1); C.life('g6', t0, t1); C.life('t6', t0, t1, bob=16)
voa('#cm', {'x': -520, 'y': 70}, {'x': 0, 'y': 0}, t0, max(1.0, at('que passou') - t0), 'power1.out')
C.tween('#pk', {'opacity': 0}, {'opacity': 0, 'duration': 0.01}, t0)
C.tween('#pk', {'opacity': 0, 'scale': 0.4, 'transformOrigin': '798px 1110px'}, {'opacity': 1, 'scale': 1.3, 'duration': 0.18, 'repeat': 5, 'yoyo': True}, at('piscou'))
C.sfx(t0 + 0.2, 'whistle', 0.7); C.sfx(at('laje'), 'crowd', 0.5); C.sfx(at('piscou'), 'sparkle', 0.9); C.sfx(at('frustrou') + 0.3, 'dog', 0.5)
nome_pill('DE NOITE', 'TODO MUNDO NA LAJE', t0 + 0.05, at('o cometa'), 280, 90, 'chime')
nome_pill('VIDA REAL: 1986', 'COMETA HALLEY', at('o cometa'), at('e frustrou'), 280, 104, 'bell')
cen(tilt('SÓ ISSO?', 150, '#fff'), at('e frustrou'), at('menos'), 310, rot=-5, sound='wrong')
cen(tilt('ELE PISCOU!', 130), at('menos'), t1, 320, rot=5, sound='applause')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ff6ab0', '#4a2f8a'), [confete('q', t0, t2, 16), marlene('q1', 540, 2040, 1.3, 'point', 'happy'), pos(papagaio(0.8), 830, 1500, 'qp')], cam='push', amount=0.08, amb='room')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); bal('#qp', t0, t2, -24, 0.35)
C.add(bubble('MARLENE', 'Ia fazer o quê primeiro?', '#c93480', 60), t0 + 0.15, t2, x=110, y=220, anim='up', sound='notif')
C.add(card(ficha(1.45), 'ORELHÃO', 'ligar'), at('fazer') - 0.2, t2, x=60, y=500, rot=-7, sound='coin')
C.add(card(fita(0.55), 'FITA', 'gravar'), at('primeiro', 2) if N_TXT.count('primeiro') > 1 else at('primeiro'), t2, x=750, y=500, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('e na vida'), 'comedy'), (at('e na vida'), at('ligar'), 'mystery'), (at('ligar'), at('de noite'), 'comedy'), (at('de noite'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('pudéssemos', 'swish', .6), ('brasil', 'bell', .6), ('outra realidade', 'sparkle', .5), ('marlene', 'pop', .6), ('permanente', 'drumroll', .4), ('lustre', 'ting', .7),
    ('mercado', 'cash', .6), ('arroz', 'thud', .5), ('mão dela', 'cough', .5), ('inflação', 'riser', .5), ('oitenta e nove', 'slam', .6),
    ('orelhão', 'bell', .6), ('telefone', 'notif', .6), ('mais que carro', 'horn', .5), ('tiquinho', 'click', .6), ('caneta', 'tick', .7), ('bartolomeu', 'bird', .7),
    ('laje', 'crowd', .5), ('passou mesmo', 'whoosh', .6), ('muita gente', 'buzz', .4), ('jura', 'chime', .5), ('e você', 'swish', .6), ('nos anos', 'cheer', .6))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)
def enxuga_sfx(gap=0.5):
    """fica ~1 efeito por segundo. Prioridade: transições, sons das piadas, rótulos, enfeites"""
    if M: M.apply()
    def prio(n):
        if n.startswith('fx_') and n not in ('fx_ring', 'fx_sparkle'): return 0
        if n in ('wrong', 'slam', 'cheer', 'cough', 'chicken', 'horn', 'stamp', 'buzz', 'coin'): return 1
        if n in ('boing', 'notif', 'ting', 'bell', 'applause', 'cash', 'chime', 'whistle', 'dog', 'drumroll', 'sparkle', 'bird', 'crowd'): return 2
        return 3
    fica = []
    for t, n, v in sorted(C.sfx_list, key=lambda x: (prio(x[1]), x[0])):
        if not any(abs(t - u) < (0.3 if prio(n) == 0 else gap) for u, _, _ in fica): fica.append((t, n, v))
    C.sfx_list[:] = sorted(fica)

if M:   # acentos nas coisas que aparecem sem rótulo
    M.transition(at('e você'), 'whip')   # a íris aqui deixava retângulos pretos em volta do círculo
    M.accent('ring', at('raspa'), 540, 1080, 180)
    M.accent('sparkle', at('troca'), 290, 1740, 130)
    M.accent('ring', at('com ficha') + 0.55, 285, 1185, 110)
    M.accent('sparkle', at('piscou'), 798, 1110, 150)

enxuga_sfx()
F.main(C, MUSIC)
