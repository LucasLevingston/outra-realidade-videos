"""Short #123: E se todas as cidades brasileiras tivessem infraestrutura de primeiro mundo? (2D flat, engine/py/flat2d.py). Personagens fictícios."""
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
import motion; M = motion.enable(C, gap=1.8)   # motion graphics: transições, entradas e acentos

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
F.CAST['zefinha'] = dict(skin='#b9774c', hair='bun', hc='#eceaf2', shirt='#8f4fc0', pants='#5a3488', shoe='#e8483a', roupa='vestido', estampa='flores', cor2='#ffd23f', glasses=True, oculos='#c8304a', brinco='argola', cilios=True, batom='#c8304a', rugas=True, rosto='cheio', larg=1.08, alt=0.92)
F.CAST['nonato'] = dict(skin='#8d5a3b', hair='short', hc='#8a8694', shirt='#ffd23f', pants='#3a5a8a', shoe='#6a4632', estampa='listras', cor2='#e8483a', bigode=True, barba='rala', sobr='grossa', rosto='fino', larg=0.86, alt=1.06, roupa='manga', rugas=True)
F.CAST['astolfo'] = dict(skin='#e0a878', hair='calvo', hc='#2a1c14', shirt='#2f6b8f', pants='#2a2a3a', shoe='#1d1a26', roupa='terno', gravata='#e8483a', bigode=True, sobr='grossa', rosto='cheio', larg=1.34, alt=0.96)

def _na_cabeca(ch, extra):  # desenha dentro do grupo da cabeça (acompanha o balanço)
    return ch.replace('</g></g></g></svg>', extra + '</g></g></g></svg>', 1)
def nonato(cid, x, y, s, pose='hang', face='neutral'):
    """Seu Nonato: chapéu de couro de aba virada com estrelas costuradas"""
    h = (f'<path d="M-205,-690 Q0,-640 205,-690 Q150,-745 112,-722 Q100,-850 0,-852 Q-100,-850 -112,-722 Q-150,-745 -205,-690Z" fill="#a8642f" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
         f'<path d="M-112,-724 Q0,-694 112,-724" fill="none" stroke="#ffd9a0" stroke-width="9" stroke-dasharray="14 12"/>'
         + ''.join(f'<path d="M{x_},-792 l7,15 16,2 -12,11 3,16 -14,-8 -14,8 3,-16 -12,-11 16,-2Z" fill="#ffd23f" stroke="{OL}" stroke-width="4"/>' for x_ in (-48, 0, 48)))
    return _na_cabeca(char(cid, 'nonato', x, y, s, pose, face), h)
def astolfo(cid, x, y, s, pose='hang', face='neutral'):
    """Prefeito Astolfo: faixa verde e amarela atravessada no terno"""
    ch = char(cid, 'astolfo', x, y, s, pose, face)
    faixa = (f'<path d="M-108,-410 L-60,-428 L128,-236 L104,-196Z" fill="#2fa050" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
             f'<path d="M-86,-412 L116,-212" stroke="#ffd23f" stroke-width="13"/><circle cx="104" cy="-214" r="26" fill="#ffd23f" stroke="{OL}" stroke-width="6"/>')
    return ch.replace(f'<g id="{cid}-h"', faixa + f'<g id="{cid}-h"', 1)

# ---------- objetos e bichos locais
def S_(vb_w, vb_h, s, body):
    return f'<svg viewBox="0 0 {vb_w} {vb_h}" width="{vb_w*s:.0f}" height="{vb_h*s:.0f}" style="display:block;overflow:visible">{body}</svg>'
def el(cx, cy, rx, ry, fill, sw=6): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def ci(cx, cy, r, fill, sw=6): return el(cx, cy, r, r, fill, sw)
def path(d, fill='none', col=OL, sw=7): return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def membro(d, c, sw=26): return path(d, col=OL, sw=sw + 14) + path(d, col=c, sw=sw)
def cabra(s=1.0):
    """cabra Filomena: malhada, laço vermelho, sino e brinco"""
    c = '#f4ead8'
    b = ''.join(membro(f'M{x},250 l{d},92', c) + path(f'M{x+d-12},348 h24', sw=18) for x, d in ((110, -8), (150, 6), (232, -6), (274, 10)))
    b += path('M76,190 q-44,-34 -22,-60', col=OL, sw=26) + path('M76,190 q-44,-34 -22,-60', col=c, sw=12)
    b += el(186, 215, 126, 76, c, 9) + path('M110,180 q40,-30 70,6 q-10,44 -56,26Z', '#a8704a', sw=0) + path('M230,226 q36,-26 56,6 q-14,34 -48,20Z', '#a8704a', sw=0)
    b += membro('M270,190 L314,112', c, 56)
    b += path('M300,52 q-20,-50 -60,-46', col='#8a7a6a', sw=18) + path('M346,50 q8,-52 -26,-62', col='#8a7a6a', sw=18)
    b += el(276, 92, 44, 17, '#e8c0a0') + el(392, 96, 40, 17, '#e8c0a0') + el(336, 100, 62, 66, c, 9) + el(352, 136, 44, 32, '#e8d8c0')
    b += ''.join(ci(x, 84, 17, '#fff') + path(f'M{x-8},84 h16', sw=8) + path(f'M{x-18},62 l8,9 M{x},56 v11', sw=5) for x in (316, 362))
    b += ci(340, 130, 4, OL, 0) + ci(368, 130, 4, OL, 0) + path('M332,152 q20,16 44,-2', sw=6) + path('M344,166 q6,34 -10,44 q-10,-20 -4,-44Z', '#e8d8c0', sw=5)
    b += path('M300,40 l-34,-20 v42Z M300,40 l34,-20 v42Z', '#e8483a', sw=6) + ci(300, 40, 10, '#e8483a', 5)
    b += path('M262,160 q36,30 76,16', col='#e8483a', sw=14) + path('M286,182 h32 l8,30 h-48Z', '#ffd23f', sw=6) + ci(302, 216, 8, '#8a6a2a', 4)
    return S_(440, 360, s, b)
def bike(s=1.0, cor='#2fbf71'):
    b = ''.join(ci(x, 190, 80, 'none', 14) + ''.join(path(f'M{x},190 l{dx},{dy}', sw=4) for dx, dy in ((78, 0), (-78, 0), (0, 78), (0, -78), (55, 55), (-55, -55), (55, -55), (-55, 55))) + ci(x, 190, 12, '#c9c9d6') for x in (100, 340))
    b += path('M100,190 L170,90 H290 L225,190Z M170,90 L225,190 M290,90 L340,190', col=cor, sw=16) + path('M140,70 h60 M290,90 l-8,-44 h40', sw=14)
    b += rect(318, 60, 76, 52, '#c98f5e', 8, 6) + ci(340, 56, 14, '#ef6fa2', 4) + ci(372, 52, 14, '#ffd23f', 4)
    return S_(440, 280, s, b)
def pardal(s=1.0, gravata=False):
    b = path('M54,86 l-44,-22 l10,34Z', '#6a4632', sw=6) + el(92, 84, 52, 42, '#a8744a', 7) + el(100, 96, 30, 24, '#f2e2c8', 0) + path('M62,74 q30,44 64,10', '#8a5a3c', sw=6)
    b += ci(128, 50, 32, '#a8744a', 7) + path('M106,30 q24,-20 46,2', col='#5a3a26', sw=13) + ci(138, 46, 9, '#fff', 4) + ci(140, 48, 4, OL, 0) + path('M124,32 l28,8', sw=6) + path('M156,52 l30,10 -30,12Z', '#ffb02e', sw=5)
    b += path('M78,122 v20 M106,122 v20', col='#e89020', sw=7)
    if gravata: b += path('M126,80 l16,8 -6,38 -12,6 -6,-10Z', '#e8483a', sw=5)
    return S_(190, 150, s, b)
def foguete(s=1.0, c='#e8483a'):
    return S_(90, 260, s, path('M45,150 V250', col='#8a5a3c', sw=10) + path('M22,70 L45,8 L68,70Z', '#ffd23f') + rect(22, 70, 46, 90, c, 8, 7) + path('M22,104 h46 M22,128 h46', col='#fff', sw=9) + path('M30,164 l-8,34 14,-12 9,30 9,-30 14,12 -8,-34Z', '#ffb02e', sw=4))
def estouro(s=1.0, c='#ffd23f'):
    b = ''
    for k, (dx, dy) in enumerate(((0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7))):
        b += path(f'M{100+dx*34:.0f},{100+dy*34:.0f} L{100+dx*90:.0f},{100+dy*90:.0f}', col=c, sw=14) + ci(round(100 + dx * 104), round(100 + dy * 104), 8, '#fff', 3)
    return S_(200, 200, s, b)
def relogio(s=1.0):
    return S_(220, 250, s, path('M110,200 V250', sw=18) + ci(110, 105, 100, '#ffd23f', 10) + ci(110, 105, 76, '#fff6e0') + ''.join(path(f'M{110+x},{105+y} l{-x*.12:.0f},{-y*.12:.0f}', sw=7) for x, y in ((0, -68), (68, 0), (0, 68), (-68, 0))) + path('M110,105 V50 M110,105 l36,20', sw=10) + ci(110, 105, 9, '#e8483a', 4))
def onibus(s=1.0):
    b = rect(10, 20, 680, 250, '#2fbf71', 44, 10) + rect(10, 180, 680, 34, '#ffd23f', 0, 6)
    for k, x in enumerate((40, 150, 260, 370, 480)):
        b += rect(x, 66, 92, 92, '#bfe8ff', 14, 7) + ci(x + 46, 130, 24, ('#c98a5e', '#8d5a3b', '#e0a878', '#f2c49b', '#a86e48')[k], 5) + ci(x + 38, 128, 3, OL, 0) + ci(x + 54, 128, 3, OL, 0) + path(f'M{x+36},140 q10,9 20,0', sw=4)
    b += rect(592, 62, 76, 196, '#bfe8ff', 12, 7) + path('M630,66 V254', sw=6) + rect(190, 28, 320, 32, '#22213a', 8, 4) + txt(350, 53, 26, 'PONTUAL', '#3ee08a')
    b += ''.join(ci(x, 272, 56, '#2a2840', 9) + ci(x, 272, 22, '#c9c9d6') for x in (150, 540)) + ci(682, 236, 13, '#fff3c4', 5)
    return S_(700, 340, s, b)
def privada(s=1.0):
    return S_(260, 330, s, rect(50, 10, 160, 130, '#ffffff', 18, 8) + rect(40, 0, 180, 34, '#e9f3ff', 12, 7) + ci(180, 52, 14, '#c9c9d6', 5) + path('M40,160 Q46,270 100,280 V320 H170 V280 Q224,270 230,160Z', '#ffffff', sw=9) + el(135, 158, 108, 30, '#e9f3ff', 8) + el(135, 158, 74, 16, '#7fd0f5', 5))
def mandacaru(x, y, s=1.0):
    d = f'M{x},{y} v{-270*s:.0f} M{x},{y-100*s:.0f} h{-66*s:.0f} v{-90*s:.0f} M{x},{y-150*s:.0f} h{62*s:.0f} v{-80*s:.0f}'
    return path(d, col=OL, sw=int(54 * s)) + path(d, col='#3f9e5a', sw=int(38 * s)) + ci(x, y - 290 * s, 14 * s, '#ef6fa2', 4)
def casa(x, y, w, h, c, porta='#8a5a3c'):
    """casinha de platibanda com janela e porta"""
    b = rect(x, y - h, w, h, c, 6) + rect(x - 8, y - h - 34, w + 16, 40, '#fff6e0', 6) + path(f'M{x+w*.3},{y-h-34} q{w*.2},-40 {w*.4},0', '#fff6e0', sw=6)
    b += rect(x + 22, y - h * .62, 56, 66, '#7fd0f5', 26, 6) + path(f'M{x+50},{y-h*.62} v66', sw=5) + rect(x + w - 84, y - 108, 58, 108, porta, 24, 6) + ci(x + w - 38, y - 52, 5, '#ffd23f', 3)
    return b
def igreja(x, y, s=1.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += rect(-120, -250, 240, 250, '#fff6e0', 4) + path('M-132,-250 L0,-370 L132,-250Z', '#ffb0a0') + rect(-34, -440, 68, 96, '#fff6e0', 6) + path('M-44,-440 L0,-500 L44,-440Z', '#4a9be8') + path('M0,-500 v-44 M-18,-528 h36', sw=9)
    g += ci(0, -392, 17, '#8a5a3c', 5) + ci(0, -278, 24, '#7fd0f5') + rect(-36, -130, 72, 130, '#4a9be8', 36) + rect(-96, -180, 34, 58, '#7fd0f5', 17, 5) + rect(62, -180, 34, 58, '#7fd0f5', 17, 5)
    return g + '</g>'
def praca_mini(s=1.0):
    b = el(300, 300, 290, 290, '#7fd0f5', 10) + path('M22,370 Q180,330 300,350 T578,370 Q530,570 300,590 Q70,570 22,370Z', '#e8b870', sw=8)
    b += igreja(300, 395, .62) + casa(70, 400, 120, 120, '#f59ac0') + casa(408, 400, 124, 130, '#8fd0c0') + mandacaru(42, 440, .5) + mandacaru(560, 430, .55)
    b += path('M60,480 Q300,430 540,480', col='#4a4a5e', sw=50) + path('M70,478 Q300,430 530,478', col='#ffd23f', sw=7).replace('stroke-linecap', 'stroke-dasharray="30 26" stroke-linecap')
    return S_(600, 600, s, b)
def placa(a, b_, s=1.0, c='#1f4fa0'):
    """placa de entrada da cidade (usar sempre abaixo de y=1000)"""
    return S_(460, 300, s, path('M80,150 V300 M380,150 V300', sw=22) + rect(10, 10, 440, 180, c, 24, 10) + rect(28, 28, 404, 144, 'none', 14, 4).replace(f'stroke="{OL}"', 'stroke="#fff"') + txt(230, 80, 34, a, '#fff') + txt(230, 146, 56, b_, '#ffd23f'))
def calendario(ano, s=1.0):
    return S_(220, 220, s, rect(10, 30, 200, 180, '#fff6e0', 18, 8) + rect(10, 30, 200, 58, '#e8483a', 18, 8) + path('M58,14 v36 M162,14 v36', sw=12) + txt(110, 172, 66, ano, OL))
def papel(s=1.0):
    return S_(200, 240, s, rect(10, 10, 180, 220, '#ffffff', 10, 7) + txt(100, 56, 30, 'PROCESSO', '#e8483a') + ''.join(path(f'M36,{y} h128', col='#8a8a9a', sw=8) for y in (88, 116, 144)) + ci(140, 190, 26, '#e8483a', 5) + path('M40,196 q20,-22 34,0 t36,-6', col='#1f4fa0', sw=5))

# ---------- cenários locais (nada de placa entre y=780 e 1000, onde fica a legenda)
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def nuvem(x, y, s=1.0, c='#fff'):
    return f'<g transform="translate({x},{y}) scale({s})" fill="{c}"><ellipse rx="90" ry="44"/><ellipse cx="70" cy="-20" rx="66" ry="46"/><ellipse cx="-70" cy="8" rx="60" ry="34"/></g>'
def serra(y, c): return path(f'M-20,{y} Q160,{y-150} 330,{y-40} Q520,{y-200} 720,{y-50} Q900,{y-160} 1100,{y-60} V{y+200} H-20Z', c, sw=6)
def pedras(y0, y1, c='#c9955a'):
    """calçamento: fileiras de pedra"""
    return ''.join(el(x + (j % 2) * 55, y, 46, 17, c, 4) for j, y in enumerate(range(y0, y1, 62)) for x in range(-10, 1120, 112))
def asfalto(y):
    return rect(-10, y, 1100, H - y, '#4a4a5e') + ''.join(rect(x, y + 330, 130, 24, '#ffd23f', 8, 4) for x in range(30, 1100, 250)) + rect(-10, y, 1100, 34, '#d8d4de')
def bg_rua():
    """rua principal de Buraco Fundo: casario, igreja, serra e asfalto liso"""
    b = ceu('#5fc0f0', '#ffe9b8') + f'<circle cx="150" cy="300" r="90" fill="#ffd23f" stroke="{OL}" stroke-width="5"/>' + nuvem(720, 390, .8) + nuvem(330, 640, .6)
    b += serra(1090, '#c98a6a') + igreja(540, 1270, .9) + casa(10, 1290, 190, 210, '#f59ac0') + casa(215, 1290, 180, 180, '#ffd98a', '#1f4fa0') + casa(690, 1290, 180, 190, '#8fd0c0') + casa(885, 1290, 190, 220, '#ffb347', '#2f6a3a')
    b += mandacaru(420, 1300, .7) + mandacaru(668, 1300, .6) + asfalto(1290)
    return F.svg(b + CN.bandeirinhas(1045) + CN.tag('rua'))
def bg_banheiro():
    b = f'<rect width="{W}" height="{H}" fill="#bfe8e0"/>' + ''.join(path(f'M{x},0 V1400', col='#8fc8c0', sw=6) for x in range(0, W + 1, 135)) + ''.join(path(f'M0,{y} H{W}', col='#8fc8c0', sw=6) for y in range(0, 1401, 135))
    b += rect(-10, 1400, 1100, 530, '#e8a878') + ''.join(path(f'M{x},1400 l{(x-540)*.5:.0f},520', col='#c8845a', sw=6) for x in range(0, W + 1, 135)) + path('M0,1560 H1080 M0,1760 H1080', col='#c8845a', sw=6)
    b += rect(80, 330, 260, 300, '#dff4ff', 130, 10) + path('M130,420 l70,-50 M140,490 l130,-90', col='#fff', sw=12)
    b += rect(740, 420, 270, 230, '#ffd98a', 14, 8) + rect(772, 450, 206, 170, '#5fc0f0', 6, 6) + mandacaru(876, 616, .45)
    b += rect(60, 700, 300, 26, '#a26b45', 8) + ci(130, 668, 28, '#ef6fa2') + rect(210, 640, 46, 60, '#4a9be8', 8)
    return F.svg(b + CN.tag('interior'))
def bg_solo():
    """corte do chão: rua em cima, dutos organizados embaixo"""
    b = ceu('#5fc0f0', '#ffe9b8') + nuvem(230, 420) + nuvem(830, 640, .7) + serra(1130, '#c98a6a') + casa(30, 1300, 210, 190, '#f59ac0') + casa(840, 1300, 210, 220, '#8fd0c0')
    b += rect(-10, 1300, 1100, 70, '#d8d4de') + rect(-10, 1370, 1100, 560, '#8a5a3c') + ''.join(el(x, 1400 + (x * 7) % 480, 16, 11, '#a8744a', 3) for x in range(30, 1080, 71))
    b += rect(-10, 1600, 1100, 190, '#5a3a26', 0) + ''.join(path(f'M-20,{y} H1100', col=OL, sw=30) + path(f'M-20,{y} H1100', col=c, sw=18) for y, c in ((1650, '#ffd23f'), (1700, '#e8483a'), (1750, '#4a9be8')))
    return F.svg(b + CN.tag('ceu'))
def bg_ponto():
    b = ceu('#f7a07c', '#ffe6b0') + nuvem(820, 380, .8) + serra(1100, '#a86e6a') + casa(20, 1300, 210, 220, '#8fd0c0') + casa(850, 1300, 210, 190, '#ffd98a') + mandacaru(290, 1310, .9) + asfalto(1300)
    b += rect(560, 1050, 300, 36, '#e8483a', 10, 8) + path('M590,1086 V1330 M830,1086 V1330', sw=16) + rect(620, 1220, 180, 30, '#a26b45', 6) + path('M510,1330 V1060', sw=14) + ci(510, 1055, 36, '#1f4fa0', 7)
    return F.svg(b + CN.tag('rua'))
def bg_praca():
    b = ceu('#6ccbf5', '#eafbd0') + nuvem(210, 360) + nuvem(850, 560, .8) + serra(1080, '#8fbf7a') + igreja(230, 1250, .85)
    b += path('M660,1250 V1110 M960,1250 V1110', sw=16) + path('M620,1110 Q810,960 1000,1110Z', '#e8483a', sw=8) + rect(630, 1230, 360, 40, '#fff6e0', 10)
    b += rect(-10, 1260, 1100, 670, '#e8c890') + pedras(1300, 1500)
    b += rect(-10, 1520, 1100, 260, '#e8705a') + path('M0,1650 H1080', col='#fff', sw=12).replace('stroke-linecap', 'stroke-dasharray="70 56" stroke-linecap') + pedras(1820, 1930)
    b += ''.join(CN.arvore(x, 1320, .8) for x in (40, 1040))
    return F.svg(b + CN.tag('rua'))

SUBS = {'oitenta e dois': '82', 'noventa milhões': '90 MILHÕES', 'mil novecentos e noventa': '1990', 'primeiro mundo': '1º MUNDO'}
KEYS = ['CIDADES', '1º MUNDO', 'BURACO', 'FUNDO', 'ZEFINHA', 'DESCARGA', 'FOGUETE', '90 MILHÕES', 'ESGOTO', 'FIOS', 'PARDAIS', 'NONATO', '1990', 'TODOS', 'CICLOVIA', 'HOLANDA', 'BICICLETAS', 'FILOMENA', 'MAGRELA', 'PRIMEIRO']
nome_pill = lambda label, v, a, b, y=280, s=110, snd='ting': cen(pillv(label, v, s), a, b, y, sound=snd)

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffb347', '#1f6fb0'), [pos(praca_mini(1.05), 225, 660, p + 'm'), confete(p, t0, t1, 18, ('#2fbf71', '#ffd23f', '#ef6fa2', '#ffffff')),
        char(p + 'z', 'zefinha', 350, 1980, 1.12, 'shrug', 'surprise'), nonato(p + 'n', 850, 1900, 0.8, 'up', 'surprise'), pos(cabra(0.85), 660, 1600, p + 'c')], cam='push', amount=0.07, whoosh=not first, amb='street')
    C.life(p + 'z', t0, t1); C.life(p + 'n', t0, t1, bob=14); bal(f'#{p}c', t0, t1, -30, 0.3)
    if first: C.tween('#' + p + 'm', {'scale': 0.5, 'rotation': -12}, {'scale': 1.06, 'rotation': 0, 'duration': 0.8, 'ease': 'back.out(1.8)'}, at('cidades'))
    cen(tilt('E SE TODA CIDADE', 104, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None, anim='pop' if first else 'none')
    cen(tilt('FOSSE DE 1º MUNDO?', 96), at('infraestrutura') if first else t0 + 0.1, t1, 440, rot=4, sound='stamp' if first else None, anim='pop' if first else 'none')

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('infraestrutura'))

# 2 ACONTECIMENTOS — Buraco Fundo sem buraco
t0, t1 = t1, at('dona zefinha')
C.scene(t0, t1, bg_rua(), [pos(placa('BEM-VINDO A', 'BURACO FUNDO', 1.0), 70, 1270, 'pl'), astolfo('p1', 800, 1900, 0.98, 'temple', 'worried'), pos(S_(300, 120, 1, path('M20,60 L280,20 M20,20 L280,100', col='#e8483a', sw=30)), 150, 1310, 'xx')], cam='push', amount=0.08, amb='street', dust=10)
C.life('p1', t0, t1); M.stamp('#xx', at('trocar o nome') + 0.45); gira('#pl', at('trocar o nome'), t1, 3, 0.3)
nome_pill('CIDADE DE', 'BURACO FUNDO', t0 + 0.05, at('amanhece'), 280, 110, 'bell')
cen(tilt('ZERO BURACO!', 120), at('amanhece'), at('e o prefeito'), 320, rot=-4, sound='sparkle')
nome_pill('PREFEITO ASTOLFO', 'E AGORA?', at('e o prefeito'), at('trocar o nome'), 280, 120, 'boing')
cen(tilt('NOVO NOME?', 118, '#fff'), at('trocar o nome'), t1, 320, rot=5, sound='stamp')

# Dona Zefinha e a primeira descarga
t0, t1 = t1, at('porque hoje')
C.scene(t0, t1, bg_banheiro(), [pos(privada(1.35), 640, 1340, 'wc'), char('z2', 'zefinha', 340, 1900, 1.12, 'cheer', 'laugh'), pos(foguete(1.0), 90, 1400, 'fg1'), pos(foguete(1.1, '#4a9be8'), 930, 1180, 'fg2')], cam='push', amount=0.08, amb='room', dust=8)
C.life('z2', t0, t1, bob=18); gira('#wc', at('descarga'), at('descarga') + 0.8, 4, 0.1)
for k, i_ in enumerate(('fg1', 'fg2')):
    C.tween('#' + i_, {'y': 0}, {'y': -1500, 'duration': 0.8, 'ease': 'power2.in'}, at('solta') + 0.2 * k); C.sfx(at('solta') + 0.2 * k, 'swish', 0.7)
for k, (x, y, c) in enumerate(((60, 620, '#ffd23f'), (800, 560, '#ef6fa2'), (430, 640, '#4a9be8'))):
    C.add(estouro(1.0, c), at('foguete') + 0.2 * k, t1, x=x, y=y, sound='kick', vol=0.6)
C.sfx(at('descarga') + 0.25, 'glitch', 0.4)
nome_pill('82 ANOS', 'DONA ZEFINHA', t0 + 0.05, at('dá a primeira'), 280, 110, 'bell')
cen(tilt('PRIMEIRA DESCARGA!', 92, '#fff'), at('dá a primeira'), at('solta'), 320, rot=-4, sound='chime')
cen(tilt('FOGOS!', 140), at('solta'), t1, 310, rot=5, sound='cheer')

# vida real: esgoto
t0, t1 = t1, at('os fios')
def gente():
    out = ''
    for k in range(40):
        x = 60 + (k % 8) * 124; y = 60 + (k // 8) * 150
        c = '#e8483a' if k % 5 < 2 else '#c9c9e6'
        out += ci(x, y, 30, c) + path(f'M{x-42},{y+108} Q{x-42},{y+36} {x},{y+36} Q{x+42},{y+36} {x+42},{y+108}Z', c, sw=6)
    return S_(1000, 760, 1.0, out)
C.scene(t0, t1, F.bg_navy(), [pos(gente(), 40, 1040, 'gt')], cam='push', amount=0.05, amb='room', dust=16)
surge('#gt', t0 + 0.05, 0.4)
nome_pill('VIDA REAL: SEM COLETA DE ESGOTO', 'UNS 90 MILHÕES', t0 + 0.05, t1, 300, 104, 'chime')
cen(tilt('DE BRASILEIROS', 100, '#fff'), at('brasileiros'), t1, 520, rot=-3, sound='buzz')

# fios debaixo da terra
t0, t1 = t1, at('o ônibus')
def postes():
    b = CN.poste_fios(150, 760 + 300, 1310) + CN.poste_fios(930, 1060, 1310, fios=False)
    for k in range(7):
        b += path(f'M150,{1085+k*9} q{200+k*40},{90+(k%3)*50} {390},{20} t390,{-10}', sw=5)
    return F.svg(b + el(540, 1150, 70, 46, 'none', 6) + el(560, 1165, 54, 60, 'none', 5))
C.scene(t0, t1, bg_solo(), [f'<div id="ps">{postes()}</div>', pos(pardal(1.2), 190, 1150, 'pd1'), pos(pardal(1.1, True), 420, 1180, 'pd2'), pos(pardal(1.0), 700, 1140, 'pd3'), pos(papel(0.9), 640, 1180, 'pp')], cam='push', amount=0.07, amb='street', dust=8)
C.tween('#ps', {'y': 0, 'opacity': 1}, {'y': 640, 'opacity': 0, 'duration': 0.9, 'ease': 'power2.in'}, at('vão pra')); C.sfx(at('vão pra'), 'swish', 0.8); C.sfx(at('debaixo') + 0.3, 'thud', 0.7)
for k, i_ in enumerate(('pd1', 'pd2', 'pd3')):
    C.tween('#' + i_, {'y': 0}, {'y': 150, 'duration': 0.4, 'ease': 'bounce.out'}, at('debaixo') + 0.12 * k)
M.slide('#pp', at('processam'), 'right'); bal('#pd2', at('processam'), t1, 120, 0.25)
nome_pill('VIDA REAL', 'FIOS NOS POSTES', t0 + 0.05, at('vão pra'), 280, 100, 'ting')
cen(tilt('TUDO ENTERRADO!', 100, '#fff'), at('vão pra'), at('e os pardais'), 320, rot=-4, sound='whistle')
nome_pill('PARDAIS × PREFEITURA', 'PROCESSO!', at('e os pardais'), t1, 290, 124, 'bird')

# ônibus pontual
t0, t1 = t1, at('a praça')
C.scene(t0, t1, bg_ponto(), [pos(relogio(1.0), 70, 1140, 'rl'), f'<div id="bs" style="position:absolute;left:0;top:0">{pos(onibus(1.0), 190, 1280)}</div>', f'<div id="nn" style="position:absolute;left:0;top:0">{nonato("n2", 800, 1900, 0.95, "run", "worried")}</div>', pos(calendario('1990', 1.0), 90, 1650, 'cl')], cam='push', amount=0.07, amb='street', dust=10)
C.life('n2', t0, t1, bob=24)
C.tween('#bs', {'x': -950}, {'x': 0, 'duration': 0.6, 'ease': 'power3.out'}, t0); C.tween('#bs', {'x': 0}, {'x': 1100, 'duration': 0.7, 'ease': 'power2.in'}, at('perde') - 0.1)
C.tween('#nn', {'x': 200}, {'x': -40, 'duration': max(0.5, t1 - t0 - 0.4), 'ease': 'none'}, t0 + 0.2)
gira('#rl', at('pontual'), at('pontual') + 1.2, 6, 0.1, '50% 45%'); M.pop('#cl', at('desde'))
C.sfx(t0 + 0.1, 'horn', 0.6); C.sfx(at('perde') - 0.1, 'swish', 0.9)
nome_pill('O ÔNIBUS', 'PONTUAL', t0 + 0.05, at('seu nonato'), 280, 130, 'bell')
nome_pill('ATRASADO DESDE 1990', 'SEU NONATO', at('seu nonato'), at('perde'), 280, 110, 'ting')
cen(tilt('PERDE TODOS!', 120), at('perde'), t1, 320, rot=5, sound='wrong')

# praça com ciclovia
t0, t1 = t1, at('e você')
C.scene(t0, t1, bg_praca(), [f'<div id="fl" style="position:absolute;left:0;top:0"><div id="em" style="position:absolute;left:0;top:0">{pos(cabra(0.9), 390, 1270)}{pos(bike(1.1), 300, 1480)}</div></div>', char('z3', 'zefinha', 170, 1940, 0.82, 'wave', 'laugh'), astolfo('p2', 940, 1930, 0.72, 'up', 'surprise')], cam='push', amount=0.07, amb='street', dust=12)
C.life('z3', t0, t1); C.life('p2', t0, t1)
C.tween('#fl', {'x': -800}, {'x': 0, 'duration': 0.9, 'ease': 'power2.out'}, t0)
C.tween('#em', {'rotation': 0}, {'rotation': -22, 'transformOrigin': '420px 1740px', 'duration': 0.35, 'ease': 'back.out(2)'}, at('empina')); C.sfx(at('empina'), 'boing', 0.8)
C.sfx(t0 + 0.2, 'bell', 0.6)
nome_pill('NA PRAÇA', 'CICLOVIA', t0 + 0.05, at('igual na'), 280, 130, 'bell')
nome_pill('VIDA REAL: HOLANDA', 'MAIS BIKE QUE GENTE', at('igual na'), at('e a cabra'), 280, 84, 'chime')
nome_pill('A CABRA', 'FILOMENA', at('e a cabra'), at('já empina'), 280, 130, 'boing')
cen(tilt('EMPINANDO!', 130), at('já empina'), t1, 320, rot=-5, sound='applause')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffb347', '#6a3a9a'), [confete('q', t0, t2, 16), char('q1', 'zefinha', 540, 2020, 1.36, 'point', 'happy'), pos(cabra(0.6), 800, 1500, 'qc')], cam='push', amount=0.08, amb='street')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); bal('#qc', t0, t2, -24, 0.35)
C.add(bubble('DONA ZEFINHA', 'Conserta o que primeiro?', '#6a3a9a', 60), t0 + 0.15, t2, x=110, y=220, anim='up', sound='notif')
C.add(card(S_(150, 150, 1, rect(5, 5, 140, 140, '#4a4a5e', 18, 8) + el(75, 86, 48, 26, '#1d1a26')), 'BURACO', 'na rua'), at('consertar'), t2, x=60, y=500, rot=-7, sound='boing')
C.add(card(privada(0.45), 'ESGOTO', 'em casa'), at('primeiro', 2), t2, x=750, y=500, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('porque hoje'), 'comedy'), (at('porque hoje'), at('os fios'), 'mystery'), (at('os fios'), at('a praça'), 'comedy'), (at('a praça'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('e se', 'bell', .7), ('brasileiras', 'drumroll', .4), ('mundo', 'sparkle', .5), ('sertão', 'bird', .5), ('um único', 'chime', .5),
    ('nome da cidade', 'wrong', .5), ('anos dá', 'cough', .5), ('rede e', 'coin', .5), ('vivem', 'tick', .7), ('esgoto os', 'thud', .5),
    ('quase todos', 'tick', .7), ('postes', 'kick', .5), ('prefeitura', 'slam', .5), ('mil novecentos', 'tick', .7), ('todos a', 'dog', .4),
    ('holanda', 'whistle', .5), ('bicicletas', 'bell', .6), ('gente e', 'chicken', .4), ('magrela', 'cheer', .7), ('e você', 'swish', .6), ('sua cidade', 'cheer', .7))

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

# acentos nas coisas que aparecem sem rótulo (só quando o motion estiver ligado)
if M:
    M.accent('ring', at('trocar o nome') + 0.2, 300, 1370, 180)   # nome riscado na placa
    M.accent('sparkle', at('descarga') + 0.1, 810, 1550, 130)     # descarga
    M.accent('ring', at('processam'), 720, 1290, 110)             # processo dos pardais
    M.accent('ring', at('pontual'), 180, 1245, 120)               # relógio
    M.accent('sparkle', at('empina'), 700, 1400, 130)             # Filomena
    M.accent('sparkle', at('numa') + 1.3, 300, 1370, 170)         # placa da cidade
    M.accent('sparkle', at('dona zefinha') + 1.1, 810, 1500, 140) # privada nova
    M.accent('ring', at('os fios') - 4.3, 540, 420, 200)          # número de brasileiros

enxuga_sfx()
F.main(C, MUSIC)
