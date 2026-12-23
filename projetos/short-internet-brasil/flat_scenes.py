"""Short #125: E se o Brasil tivesse inventado a internet? (2D flat, engine/py/flat2d.py). Personagens fictícios."""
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

# ---------- elenco local (todos fictícios)
F.CAST['zuleide'] = dict(skin='#b87a50', hair='bun', hc='#c9c5d4', shirt='#f2a12e', pants='#3a6a8a', shoe='#e8483a', roupa='vestido', estampa='flores', cor2='#2fbf71', glasses=True, oculos='#c8304a', cilios=True, rugas=True, brinco='argola', batom='#c8304a', rosto='cheio', larg=1.1, alt=0.94)
F.CAST['biu'] = dict(skin='#8d5a3b', hair='short', hc='#5a5662', shirt='#e8483a', pants='#3a4a7a', shoe='#6a4632', roupa='manga', bigode=True, sobr='grossa', rugas=True, rosto='redondo', larg=1.14, alt=0.95, estampa='listras', cor2='#ffd23f')
F.CAST['nildinha'] = dict(skin='#8d5a3b', hair='trancas', hc='#1d1a26', shirt='#2fc4c9', pants='#8f4fc0', shoe='#ffd23f', roupa='vestido', estampa='flores', cor2='#ffd23f', glasses=True, oculos='#4a3a9a', sardas=True, cilios=True, rosto='crianca', larg=0.84, alt=0.86)
F.CAST['lab1'] = dict(skin='#f2c49b', hair='short', hc='#7a5030', shirt='#f4f0e8', pants='#4a4a62', shoe='#1d1a26', roupa='manga', glasses=True, oculos='#22213a', rosto='fino', larg=0.92, alt=1.02)
F.CAST['lab2'] = dict(skin='#e0a878', hair='bob', hc='#5a2a18', shirt='#d8d4e8', pants='#5a4a6a', shoe='#1d1a26', roupa='manga', cilios=True, brinco='perola', rosto='oval')

def zuleide(cid, x, y, s, pose='hang', face='happy', fio=False):
    """Dona Zuleide, a inventora: coque grisalho com chave de fenda e lápis, óculos vermelhos, avental de bolsos com alicate e fita"""
    ch = char(cid, 'zuleide', x, y, s, pose, face)
    corpo = path('M-58,-380 H58 L98,-140 Q0,-116 -98,-140Z', '#4a9be8', sw=8) + path('M-58,-380 L-36,-440 M58,-380 L36,-440', col='#4a9be8', sw=16)
    corpo += path('M-70,-262 H-6 V-190 Q-38,-178 -70,-190Z M8,-262 H72 V-190 Q40,-178 8,-190Z', '#7fc0f0', sw=6)
    corpo += path('M-52,-262 v-48 M-30,-262 v-48 M-52,-310 q11,-26 22,0', col='#e8483a', sw=11) + ci(40, -270, 24, '#ffd23f', 6) + ci(40, -270, 8, '#22213a', 3)
    corpo += path('M-92,-352 q92,70 184,-6', col='#e8483a', sw=9) + ci(0, -316, 9, '#ffd23f', 4)
    cab = path('M-40,-796 L86,-712', col='#c9c9d6', sw=13) + path('M-62,-812 L-22,-785', col='#ffd23f', sw=30) + path('M50,-800 L-56,-706', col='#2fbf71', sw=14) + path('M-56,-706 l-15,14', sw=9)
    return _na_cabeca(_no_corpo(ch, cid, corpo), cab)
def sanfona_corpo():
    b = path('M-150,-372 h74 v196 h-74Z', '#e8483a', sw=9) + path('M76,-372 h74 v196 h-74Z', '#e8483a', sw=9)
    b += ''.join(path(f'M{x},-366 L{x+15},-274 L{x},-182 L{x+30},-182 L{x+45},-274 L{x+30},-366Z', ('#fff6e0', '#22213a')[k % 2], sw=4) for k, x in enumerate(range(-76, 52, 26)))
    b += ''.join(ci(-124 + (k % 2) * 22, -344 + k * 30, 9, '#fff6e0', 4) for k in range(6)) + ''.join(path(f'M92,{y} h42', col='#fff', sw=15) + path(f'M92,{y+13} h24', col=OL, sw=9) for y in range(-350, -190, 28))
    return b
def biu(cid, x, y, s, pose='hug', face='laugh', sanfona=True):
    """Seu Biu, o sanfoneiro: chapéu de couro com estrela, colete, lenço verde e sanfona vermelha"""
    ch = char(cid, 'biu', x, y, s, pose, face)
    corpo = path('M-106,-386 L-36,-436 L-30,-206 L-96,-204Z M106,-386 L36,-436 L30,-206 L96,-204Z', '#8a5a3c', sw=7) + path('M-46,-436 L0,-380 L46,-436Z', '#2fbf71', sw=6)
    if sanfona: corpo += f'<g id="{cid}-san" transform="translate(0,0)">{sanfona_corpo()}</g>'
    ch = _no_corpo(ch, cid, corpo)
    if sanfona:  # as mãos ficam por cima da sanfona
        ch = _no_corpo(ch, cid, ci(-140, -262, 26, '#8d5a3b', 7) + ci(140, -262, 26, '#8d5a3b', 7))
    cab = path('M-196,-668 Q0,-752 196,-668 Q0,-628 -196,-668Z', '#a8683c', sw=9) + path('M-112,-682 Q-116,-812 0,-818 Q116,-812 112,-682 Q0,-716 -112,-682Z', '#c98a4a', sw=9)
    cab += path('M-112,-700 Q0,-736 112,-700', col='#6a4632', sw=16) + path('M0,-796 l11,27 29,2 -23,19 8,29 -25,-17 -25,17 8,-29 -23,-19 29,-2Z', '#ffd23f', sw=5)
    return _na_cabeca(ch, cab)
def nildinha(cid, x, y, s, pose='phone2', face='happy'):
    """Nildinha: tranças com laços, óculos redondos, vestido florido"""
    ch = char(cid, 'nildinha', x, y, s, pose, face)
    lacos = ''.join(path(f'M{q*176},-372 l{-42},-24 v48Z M{q*176},-372 l42,-24 v48Z', '#ef4f9a', sw=6) + ci(q * 176, -372, 13, '#ffd23f', 5) for q in (-1, 1))
    return _na_cabeca(ch, lacos)
def caramelo(s=1.0, rid='rabo', feliz=True):
    """Caramelo, o cachorro: vira-lata caramelo sentado, coleira vermelha com plaquinha"""
    b = el(180, 388, 150, 20, '#8a6a4a', 0) + f'<g id="{rid}">' + path('M262,310 Q356,280 330,188', col=OL, sw=46) + path('M262,310 Q356,280 330,188', col='#d8923c', sw=30) + '</g>'
    b += el(196, 286, 94, 98, '#d8923c', 9) + el(182, 312, 50, 66, '#f6d9a8', 5) + el(266, 344, 46, 40, '#d8923c', 8)
    b += ''.join(path(f'M{x},280 V372', col=OL, sw=44) + path(f'M{x},280 V372', col='#d8923c', sw=30) + el(x - 4, 380, 30, 17, '#f6d9a8', 6) for x in (140, 214))
    b += path('M84,74 Q22,58 30,160 Q68,168 100,128Z M270,74 Q334,58 326,160 Q288,168 254,128Z', '#a8682a', sw=9) + el(177, 130, 104, 96, '#d8923c', 9) + el(177, 174, 62, 46, '#f6d9a8', 6)
    b += el(177, 152, 25, 17, '#22213a', 4) + ''.join(ci(x, 108, 17, '#22213a', 0) + ci(x + 5, 102, 6, '#fff', 0) for x in (136, 218))
    b += path('M118,82 q18,-14 36,-2 M200,80 q18,-12 36,2', sw=8) + (path('M145,184 q32,26 64,0', sw=7) + path('M162,196 q15,44 34,2', '#ef6f8a', sw=6) if feliz else path('M150,196 h54', sw=7))
    b += path('M96,208 Q177,260 258,208', col=OL, sw=30) + path('M96,208 Q177,260 258,208', col='#e8483a', sw=18) + ci(177, 250, 21, '#ffd23f', 6)
    return S_(360, 410, s, b)

# ---------- objetos
def computador(s=1.0, tela='', cor='#e8dcc0'):
    """computador antigo genérico: monitor de tubo, gabinete deitado e teclado"""
    b = rect(40, 10, 300, 240, cor, 26, 9) + rect(66, 34, 248, 176, '#123a34', 18, 7) + path('M82,60 q20,-16 56,-16', col='#8ff0c0', sw=7)
    b += (txt(190, 140, 62, tela, '#5ff0a0') if tela else ''.join(path(f'M92,{y} h{w}', col='#5ff0a0', sw=10) for y, w in ((90, 120), (120, 180), (150, 80), (180, 140)))) + ci(300, 230, 9, '#2fbf71', 3) + path('M80,230 h60', sw=6)
    b += rect(140, 250, 100, 22, cor, 4, 6) + rect(20, 272, 340, 64, cor, 12, 8) + rect(44, 290, 110, 14, '#22213a', 4, 0) + ''.join(ci(x, 304, 8, c, 3) for x, c in ((290, '#e8483a'), (320, '#ffd23f')))
    b += path('M30,356 H350 L374,414 H6Z', cor, sw=8) + ''.join(rect(48 + k * 29 - r * 8, 364 + r * 16, 22, 11, '#fff6e0', 3, 3) for r in range(3) for k in range(10))
    return S_(380, 420, s, b)
def caixote(s=1.0):
    return S_(300, 180, s, rect(6, 6, 288, 168, '#c98a4a', 8, 9) + path('M6,62 H294 M6,118 H294', col='#8a5a3c', sw=8) + path('M40,6 V174 M260,6 V174 M40,174 L260,6', col='#8a5a3c', sw=12) + ''.join(ci(x, y, 5, '#c9c9d6', 3) for x in (22, 278) for y in (34, 90, 146)))
def varal(y=1080):
    """fio do varal que sai de um computador e chega no outro, com roupa e pregadores"""
    fio = f'M230,{y+330} C60,{y+100} 80,{y} 250,{y+20} Q540,{y+150} 830,{y+20} C1000,{y} 1030,{y+100} 850,{y+330}'
    b = path(fio, col=OL, sw=16) + path(fio, col='#ffd23f', sw=7)
    def preg(x, yy): return rect(x, yy - 18, 16, 42, '#e8a848', 4, 4)
    b += path(f'M300,{y+52} l52,8 40,-4 24,40 -28,18 v70 h-76 v-74 l-34,-8Z', '#ef4f9a', sw=7) + preg(308, y + 52) + preg(380, y + 66)
    b += path(f'M470,{y+84} h96 l10,120 h-38 l-18,-78 -18,78 h-40Z', '#4a9be8', sw=7) + preg(478, y + 84) + preg(540, y + 84)
    b += path(f'M660,{y+74} l86,-14 v104 q-20,26 -40,4 l-6,-30 -40,6Z', '#fff6e0', sw=7) + preg(668, y + 70) + preg(724, y + 62)
    return F.svg(b)
def faisca(s=1.0, c='#ffd23f'):
    return S_(100, 100, s, path('M50,2 L60,36 L94,20 L70,50 L98,70 L62,66 L56,98 L42,66 L8,82 L30,52 L2,30 L40,36Z', c, sw=6))
def filtro(s=1.0):
    """filtro de barro (o roteador): duas talhas, tampa, torneirinha, duas antenas e luzinhas"""
    b = path('M96,70 L20,-70 M264,70 L340,-70', sw=18) + ci(20, -72, 16, '#e8483a') + ci(340, -72, 16, '#e8483a')
    b += path('M76,80 Q48,190 90,252 H270 Q312,190 284,80Z', '#c8663a', sw=10) + path('M70,250 Q40,390 92,446 H268 Q320,390 290,250Z', '#c8663a', sw=10)
    b += rect(66, 236, 228, 30, '#a84e2a', 12, 8) + el(180, 80, 112, 22, '#a84e2a', 9) + ci(180, 46, 22, '#a84e2a', 8)
    b += path('M104,120 Q92,176 112,222 M100,292 Q84,356 108,414', col='#e8966a', sw=14) + ''.join(path(f'M{x},176 q14,-18 28,0 t28,0', col='#ffd9b0', sw=7) for x in (152,))
    b += ''.join(ci(x, 318, 12, c, 5) for x, c in ((146, '#3ee08a'), (180, '#ffd23f'), (214, '#3ee08a')))
    b += rect(160, 392, 40, 40, '#f4f0e8', 8, 7) + path('M180,432 v34 h34', sw=18) + path('M180,432 v34 h34', col='#c9c9d6', sw=8) + path('M164,384 h32', sw=12)
    b += rect(60, 446, 240, 26, '#8a5a3c', 8, 8)
    return S_(360, 480, s, b)
def copo(s=1.0):
    return S_(130, 170, s, path('M10,14 H120 L104,160 H26Z', '#cfeaff', sw=8) + path('M21,86 Q65,72 109,86 L100,152 H30Z', '#4a9be8', sw=0) + txt(65, 130, 36, '101', '#fff') + path('M30,30 l8,90', col='#fff', sw=8))
def gota(s=1.0, t='1'):
    return S_(80, 104, s, path('M40,4 Q74,56 72,70 Q70,100 40,100 Q10,100 8,70 Q6,56 40,4Z', '#7fd0f5', sw=7) + txt(40, 84, 38, t))
def nota(s=1.0, c='#ffd23f'):
    return S_(90, 120, s, path('M42,92 V14 Q62,34 78,46', col=OL, sw=18) + path('M42,92 V14 Q62,34 78,46', col=c, sw=8) + el(28, 94, 22, 17, c, 7))
def lua_janela():
    return rect(80, 560, 300, 330, '#1a1850', 10, 12) + ci(250, 660, 62, '#fff3c4') + ci(278, 640, 52, '#1a1850', 0) + ''.join(ci(x, y, r, '#fff', 0) for x, y, r in ((130, 610, 6), (160, 760, 4), (330, 790, 5), (340, 600, 4), (120, 830, 4))) + path('M230,560 V890 M80,725 H380', col='#c9a882', sw=10)
def relogio(s=1.0, idp='pont'):
    b = ci(150, 160, 130, '#e8483a', 10) + ci(150, 160, 104, '#fff6e0', 8) + ci(62, 46, 40, '#ffd23f', 8) + ci(238, 46, 40, '#ffd23f', 8) + path('M150,30 V12', sw=14)
    b += ''.join(path(f'M150,66 v14', sw=8).replace('<path ', f'<path transform="rotate({a} 150 160)" ') for a in range(0, 360, 30))
    b += f'<g id="{idp}">' + path('M150,160 V78', col='#22213a', sw=11) + '</g>' + path('M150,160 V100', sw=16) + ci(150, 160, 13, '#ffd23f', 5) + path('M70,268 L50,304 M230,268 L250,304', sw=18)
    return S_(300, 320, s, b)
def virus(s=1.0):
    """o vírus educado: bolota verde com antenas, chapéu na mão e xicrinha"""
    import math
    b = ''.join(path(f'M{170+110*math.cos(a):.0f},{180+110*math.sin(a):.0f} L{170+152*math.cos(a):.0f},{180+152*math.sin(a):.0f}', sw=20) + ci(round(170 + 156 * math.cos(a)), round(180 + 156 * math.sin(a)), 19, '#a8e04a', 7) for a in [k * math.pi / 5 for k in range(10) if k not in (2, 3)])
    b += path('M130,280 v70 h-22 M210,280 v70 h22', sw=20) + ci(170, 180, 118, '#7fc93a', 10) + ''.join(ci(x, y, r, '#5a9a2a', 0) for x, y, r in ((100, 130, 14), (235, 120, 10), (110, 240, 9), (250, 215, 15)))
    b += ci(132, 156, 30, '#fff', 6) + ci(212, 156, 30, '#fff', 6) + ci(138, 160, 13, '#22213a', 0) + ci(206, 160, 13, '#22213a', 0) + path('M100,116 q30,-24 58,-6 M188,110 q30,-18 56,6', sw=10)
    b += path('M130,214 q40,40 82,0', '#fff', sw=8) + path('M58,210 Q10,250 40,296 M282,210 Q330,232 322,270', sw=18) + path('M8,298 h70 l-8,-42 q-27,-16 -54,0Z', '#6a4632', sw=7)
    return S_(360, 370, s, b)
def xicara(s=1.0, vid='vap'):
    b = f'<g id="{vid}">' + ''.join(path(f'M{x},56 q-18,-20 0,-38 q18,-18 0,-36', col='#fff', sw=9) for x in (56, 90, 124)) + '</g>'
    b += path('M140,86 q46,0 34,34 q-10,24 -44,20', sw=16) + path('M24,70 H150 Q150,166 87,170 Q24,166 24,70Z', '#fff6e0', sw=9) + el(87, 72, 62, 13, '#6a4632', 7) + path('M40,110 h94', col='#e8483a', sw=14) + el(88, 182, 100, 16, '#4a9be8', 7)
    return S_(190, 200, s, b)

import cenario as CN
# ---------- cenários (nada de placa ou letreiro entre y=780 e 1000, onde fica a legenda)
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def tijolos(y0, y1, c1, c2):
    return rect(-10, y0, 1100, y1 - y0, c1, 0, 0) + ''.join(rect(x - (j % 2) * 70, y, 134, 58, c2, 8, 0) for j, y in enumerate(range(y0 + 6, y1 - 50, 66)) for x in range(0, 1180, 142) if (x // 142 * 3 + j) % 4 == 0) + ''.join(path(f'M-10,{y} H1090', col='#8a4a3a', sw=4) for y in range(y0 + 66, y1, 66))
def bg_garagem():
    """garagem no fim de tarde: tijolo, quadro de ferramentas, prateleira com potes, portão aberto pra cidade na serra, bicicleta, piso"""
    b = tijolos(0, 1500, '#c96a4a', '#d8805a')
    b += rect(40, 340, 350, 330, '#e8c98a', 12, 9) + ''.join(ci(70 + i * 58, 366 + j * 58, 5, '#8a6a4a', 0) for i in range(6) for j in range(6))
    b += path('M90,400 v170 M66,400 h50', col='#9aa0b8', sw=22) + path('M160,390 v70 q28,20 56,0 v-70 M188,470 v150', col='#8a8a9a', sw=18) + path('M260,400 h96 v40 h-96Z', '#e8483a') + path('M308,440 v160', col='#a26b45', sw=22) + ci(128, 624, 30, 'none', 12)
    b += rect(430, 360, 590, 420, '#5a3a5a', 0, 12) + ceu_vao() + path('M446,376 H1004', sw=10) + ''.join(rect(436, 318 + k * 14, 578, 14, '#9aa0b8', 0, 4) for k in range(3))
    b += rect(40, 700, 350, 26, '#8a5a3c', 4, 7) + ''.join(rect(x, 700 - h, 58, h, c, 12, 6) + rect(x + 8, 700 - h - 12, 42, 14, '#c9c9d6', 3, 5) for x, h, c in ((60, 70, '#4a9be8'), (140, 52, '#ffd23f'), (220, 82, '#2fbf71'), (300, 60, '#ef6fa2')))
    b += rect(-10, 1500, 1100, 430, '#a89a90') + ''.join(path(f'M{x},1500 l{(x-540)*.5:.0f},430', col='#8a7a74', sw=6) for x in range(0, W + 1, 180)) + path('M-10,1660 H1090', col='#8a7a74', sw=6)
    b += el(150, 1830, 90, 24, '#6a5a5a', 0) + ci(940, 1330, 92, 'none', 16) + ci(940, 1330, 16, '#9aa0b8') + path('M940,1238 v184 M848,1330 h184 M875,1265 l130,130 M1005,1265 l-130,130', col='#9aa0b8', sw=5)
    return F.svg(b + CN.tag('interior'))
def ceu_vao():
    """vista pelo portão: céu laranja, serra, casinhas e um açude"""
    b = rect(446, 376, 558, 404, '#ffb36a', 0, 0) + rect(446, 376, 558, 130, '#e8748a', 0, 0) + ci(860, 540, 62, '#ffe36a', 0)
    b += path('M446,640 Q570,540 690,630 Q830,520 1004,620 V780 H446Z', '#7a5a8a', sw=0)
    b += ''.join(rect(x, 700 - h, 74, h + 80, c, 0, 5) + path(f'M{x-8},{700-h} l45,-38 45,38Z', '#c8483a', sw=5) + rect(x + 24, 722 - h, 24, 30, '#ffe36a', 2, 4) for x, h, c in ((466, 44, '#2fc4c9'), (560, 20, '#ffd98a'), (900, 50, '#ef6fa2')))
    b += path('M446,742 H1004 V780 H446Z', '#4a9be8', sw=0)
    return b
def bg_lab():
    """laboratório de 1969: armários de computador com rolos de fita e luzinhas, relógio, piso"""
    b = f'<rect width="{W}" height="{H}" fill="#2c3560"/>' + ''.join(path(f'M{x},0 V1500', col='#384478', sw=5) for x in range(0, W + 1, 135))
    for k, x in enumerate((20, 250, 830)):
        b += rect(x, 620 if k != 2 else 560, 220, 900, '#8a93b0', 16, 9)
        y = 700 if k != 2 else 640
        b += rect(x + 20, y - 46, 180, 190, '#c9cfe0', 10, 6) + ''.join(ci(x + 66 + i * 90, y + 44, 40, '#4a4870', 6) + ci(x + 66 + i * 90, y + 44, 12, '#c9c9d6', 4) for i in range(2))
        b += ''.join(ci(x + 36 + i * 30, y + 190 + j * 34, 9, ('#ffd23f', '#e8483a', '#3ee08a', '#4a9be8')[(i + 2 * j + k) % 4], 3) for i in range(6) for j in range(5))
        b += ''.join(path(f'M{x+28},{y+390+j*34} h164', col='#5a628a', sw=10) for j in range(6))
    b += ci(650, 640, 78, '#f4f0e8', 10) + path('M650,640 v-50 M650,640 l34,16', sw=10)
    b += rect(-10, 1500, 1100, 430, '#6a6478') + ''.join(rect(i * 135, 1500 + j * 90, 135, 90, '#57526a', 0, 0) for i in range(8) for j in range(5) if (i + j) % 2)
    return F.svg(b)
def terminal(s=1.0):
    b = rect(10, 10, 420, 300, '#c9c2a8', 30, 10) + rect(48, 44, 344, 220, '#0e2a22', 16, 8) + path('M70,70 q30,-16 70,-14', col='#2a6a52', sw=8)
    b += path('M170,310 h100 l16,60 h-132Z', '#a8a290', sw=8) + rect(40, 370, 360, 50, '#c9c2a8', 10, 8) + ''.join(rect(58 + k * 33, 382, 24, 16, '#fff6e0', 3, 3) for k in range(10))
    return S_(440, 430, s, b)
def bg_varanda():
    """varanda de casa de manhã: parede azul, janela com floreira, rede, vasos de cacto e piso de ladrilho"""
    b = f'<rect width="{W}" height="{H}" fill="#7fd0e8"/>' + rect(-10, -10, 1100, 200, '#c8483a', 0, 8) + ''.join(path(f'M{x},190 q45,60 90,0', '#c8483a') for x in range(-10, 1100, 90))
    b += rect(60, 420, 300, 330, '#8a5a3c', 10, 10) + rect(86, 446, 248, 278, '#3a3a6a', 0, 6) + path('M210,446 V724 M86,580 H334', col='#8a5a3c', sw=14) + path('M60,460 L-10,450 V740 L60,720 M360,460 L440,450 V740 L360,720', '#2fbf71', sw=9)
    b += rect(50, 750, 320, 54, '#c96a3a', 8, 8) + ''.join(ci(80 + i * 52, 748, 22, ('#ef4f9a', '#ffd23f', '#e8483a')[i % 3], 6) for i in range(6))
    b += path('M660,440 L700,620 M1070,440 L1030,620', sw=8) + path('M700,620 Q865,800 1030,620 Q900,700 700,620Z', '#ef6fa2', sw=9) + path('M720,646 Q865,760 1010,646', col='#ffd23f', sw=12) + ''.join(path(f'M{x},{y} v46', col='#fff6e0', sw=8) for x, y in ((760, 672), (820, 696), (880, 700), (940, 684)))
    b += rect(-10, 1420, 1100, 510, '#e8b870') + ''.join(path(f'M{x},{y} l60,45 -60,45 -60,-45Z', '#c96a4a', sw=4) for x in range(60, 1100, 190) for y in range(1450, 1900, 130))
    for x, sc in ((90, 1.0), (990, .85)):
        b += path(f'M{x},1420 V{1420-240*sc:.0f} M{x},{1420-140*sc:.0f} h-54 v-60 M{x},{1420-180*sc:.0f} h50 v-50', sw=44 * sc) + path(f'M{x},1420 V{1420-240*sc:.0f} M{x},{1420-140*sc:.0f} h-54 v-60 M{x},{1420-180*sc:.0f} h50 v-50', col='#3f9e5a', sw=28 * sc) + path(f'M{x-60},1400 h120 l-18,100 h-84Z', '#c96a3a', sw=8)
    return F.svg(b + CN.tag('rua'))
def bg_cozinha():
    """cozinha de casa: azulejo azul e branco, panelas penduradas, janela com cortina, pia, armários e piso"""
    b = f'<rect width="{W}" height="{H}" fill="#fff6e0"/>' + ''.join(rect(x, y, 120, 120, '#fff6e0', 0, 0) + path(f'M{x+60},{y+18} L{x+102},{y+60} L{x+60},{y+102} L{x+18},{y+60}Z', '#8fc0ee', sw=0) + ci(x + 60, y + 60, 14, '#1f5fa8', 0) for x in range(0, W, 120) for y in range(480, 1320, 120))
    b += rect(-10, -10, 1100, 490, '#f2b45a', 0, 0) + rect(-10, 462, 1100, 24, '#a26b45', 4, 6)
    b += rect(690, 560, 320, 300, '#8fd8f5', 8, 12) + path('M850,560 V860 M690,710 H1010', sw=10) + path('M670,540 Q730,700 670,880 H760 Q735,700 790,540Z M1030,540 Q970,700 1030,880 H940 Q965,700 910,540Z', '#e8483a', sw=8)
    b += path('M50,580 H390', col='#8a5a3c', sw=16) + ''.join(path(f'M{x},588 v40', sw=8) + ci(x, 628 + r, r, c, 8) + ci(x, 628 + r, r // 2, '#5a628a', 4) for x, r, c in ((100, 44, '#9aa0b8'), (215, 56, '#c9c9d6'), (335, 36, '#9aa0b8')))
    b += rect(-10, 1330, 1100, 46, '#a8683c', 6, 8) + rect(-10, 1376, 1100, 290, '#2f8f8a') + ''.join(rect(x, 1400, 240, 240, '#3aa8a0', 14, 7) + ci(x + 200, 1520, 14, '#ffd23f', 5) for x in range(10, 1080, 268))
    b += rect(-10, 1666, 1100, 270, '#c96a4a') + ''.join(path(f'M{x},1666 l{(x-540)*.3:.0f},270', col='#a84e3a', sw=6) for x in range(0, W + 1, 150)) + path('M-10,1790 H1090', col='#a84e3a', sw=6)
    return F.svg(b + CN.tag('interior'))
def bg_arraial():
    """arraial de noite: estrelas, casinhas acesas, bandeirinhas, gambiarra e terreiro de barro"""
    b = ceu('#161044', '#5a3478') + ''.join(ci((k * k * 89 + k * 131 + 30) % 1080, (k * k * 47 + k * 211 + 40) % 1100, 3 + k % 3, '#fff', 0) for k in range(55))
    b += ''.join(rect(x, 1400 - h, 220, h, c, 6, 7) + path(f'M{x-16},{1400-h} L{x+110},{1400-h-100} L{x+236},{1400-h}Z', '#8a3a3a') + rect(x + 34, 1430 - h, 60, 66, '#ffd54a', 6, 6) + rect(x + 134, 1290, 56, 110, '#5a3a2a', 6, 6) for x, h, c in ((-30, 230, '#2f6a8a'), (230, 190, '#8a4a7a'), (650, 250, '#3a7a5a'), (900, 200, '#a8603a')))
    b += rect(-10, 1400, 1100, 530, '#b8704a') + ''.join(el((k * 263) % 1080, 1440 + (k * 97) % 450, 20, 8, '#9a5a3a', 0) for k in range(40))
    b += CN.bandeirinhas(520) + CN.bandeirinhas(660, ('#ef4f9a', '#2fc4c9', '#ffd23f', '#8f6cc9'), 80)
    b += path('M-10,380 Q540,520 1090,380', sw=5) + ''.join(ci(x, round(385 + 140 * 2 * (x / 1080) * (1 - x / 1080)), 17, '#ffe36a', 4) for x in range(60, 1080, 120))
    return F.svg(b)
def fogueira(s=1.0, fid='chama'):
    b = el(150, 300, 180, 30, '#ffb347', 0) + f'<g id="{fid}">' + path('M60,270 Q20,170 100,110 Q90,180 130,160 Q100,60 180,4 Q170,100 220,130 Q250,110 244,80 Q310,190 240,270Z', '#ff7a2a', sw=8) + path('M100,268 Q80,200 134,170 Q134,220 158,208 Q150,140 188,110 Q190,180 214,200 Q232,240 200,268Z', '#ffd23f', sw=0) + '</g>'
    b += path('M40,250 L270,310 M260,250 L30,310', col=OL, sw=44) + path('M40,250 L270,310 M260,250 L30,310', col='#8a5a3c', sw=30)
    return S_(300, 340, s, b)
def bg_noite():
    """quarto à meia-noite: janela com lua, estante, cortina, cama com colcha de retalhos, tapete"""
    b = f'<rect width="{W}" height="{H}" fill="#3a3478"/>' + ''.join(path(f'M{x},{y} l8,18 18,8 -18,8 -8,18 -8,-18 -18,-8 18,-8Z', '#4a4494', sw=0) for x in range(60, 1100, 170) for y in range(80, 1400, 200))
    b += lua_janela() + path('M60,540 Q120,720 60,900 H110 Q150,720 130,540Z M400,540 Q340,720 400,900 H350 Q310,720 330,540Z', '#8f4fc0', sw=8)
    b += rect(700, 620, 330, 24, '#8a5a3c', 4, 7) + ''.join(rect(720 + k * 38, 620 - (80 + (k * 23) % 50), 34, 80 + (k * 23) % 50, ('#e8483a', '#ffd23f', '#2fc4c9', '#2fbf71', '#ef6fa2')[k % 5], 4, 5) for k in range(7)) + ci(1000, 588, 30, '#4a9be8')
    b += rect(-10, 1450, 1100, 480, '#6a4a6a') + ''.join(path(f'M-10,{y} H1090', col='#553a58', sw=6) for y in range(1540, 1920, 90)) + el(540, 1800, 440, 90, '#2f8f8a') + el(540, 1800, 300, 54, '#ffd23f')
    b += rect(-30, 1250, 360, 320, '#8a5a3c', 30, 10) + rect(-20, 1330, 330, 220, '#e8483a', 24, 9) + ''.join(rect(x, y, 100, 66, c, 6, 4) for x, y, c in ((0, 1350, '#ffd23f'), (100, 1416, '#2fc4c9'), (200, 1350, '#2fbf71'), (0, 1482, '#8f6cc9'), (200, 1482, '#4a9be8'))) + el(100, 1310, 90, 40, '#fff6e0')
    return F.svg(b)
def bg_sala():
    """sala com porta aberta, sofá com crochê, mesa com toalha de chita, quadro e piso de taco"""
    b = f'<rect width="{W}" height="{H}" fill="#f2a98a"/>' + ''.join(path(f'M{x},0 V1450', col='#e8967a', sw=26) for x in range(40, W, 140))
    b += rect(650, 480, 390, 970, '#8a5a3c', 12, 12) + rect(680, 510, 330, 940, '#8fd8f5', 0, 6) + ci(940, 620, 52, '#ffe36a', 0) + path('M680,1180 Q800,1060 900,1170 Q960,1110 1010,1150 V1450 H680Z', '#3fae66', sw=6)
    b += path('M680,510 L590,560 V1490 L680,1450Z', '#2f6a8a', sw=9) + ci(612, 1030, 14, '#ffd23f', 5)
    b += rect(90, 520, 300, 260, '#ffd23f', 12, 10) + rect(118, 548, 244, 204, '#fff6e0', 0, 5) + ci(190, 640, 36, '#d8923c') + path('M170,612 l-24,-20 6,40 M210,612 l24,-20 -6,40', sw=8) + path('M262,720 v-80 M262,664 q40,-10 46,-46', sw=12)
    b += rect(-10, 1450, 1100, 480, '#c98f5e') + ''.join(path(f'M{x},{y} l60,60 M{x+60},{y+60} l60,-60', col='#a26b45', sw=8) for x in range(-10, 1100, 120) for y in range(1470, 1900, 110))
    b += rect(-20, 1170, 470, 280, '#4a7ac0', 60, 10) + rect(-20, 1330, 500, 170, '#5a8ad8', 30, 10) + path('M80,1172 h240 q-10,80 -40,40 q-20,70 -50,6 q-20,70 -50,0 q-20,60 -50,0 q-40,40 -50,-46Z', '#fff6e0', sw=6)
    return F.svg(b + CN.tag('interior'))

SUBS = {'mil novecentos e sessenta e nove': '1969'}
KEYS = ['BRASIL', 'INTERNET', 'CAMPINA', 'GRANDE', 'ZULEIDE', 'VARAL', '1969', 'LOGIN', 'TRAVOU', 'OXE', 'FILTRO', 'BARRO', 'SANFONA', 'BIU', 'FORRÓ', 'MEIA-NOITE', 'DISCADA', 'VÍRUS', 'CAFEZINHO', 'SENHA', 'CARAMELO', 'PRIMEIRO', 'BRASILEIRA']

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#2fbf71', '#146a4a'), [confete(p, t0, t1, 20, ('#ffd23f', '#4a9be8', '#ffffff', '#ef4f9a')),
        quadro(p + 'pc', pos(computador(1.05), 330, 1010)), quadro(p + 'fi', pos(filtro(0.48), 60, 1040)), quadro(p + 'sn', pos(nota(1.4), 880, 1060)),
        zuleide(p + 'z', 320, 2000, 1.1, 'up', 'laugh'), pos(caramelo(1.15, p + 'rb'), 640, 1500)], cam='push', amount=0.07, whoosh=not first, amb='room')
    C.life(p + 'z', t0, t1, bob=16); gira('#' + p + 'rb', t0, t1, 14, 0.18, '10% 90%'); bal(f'#{p}fi', t0, t1, -26, 0.4); bal(f'#{p}sn', t0, t1, -34, 0.3)
    if first: C.tween('#' + p + 'pc', {'scale': 0.3, 'rotation': -12, 'transformOrigin': '540px 1230px'}, {'scale': 1, 'rotation': 0, 'duration': 0.8, 'ease': 'back.out(1.8)'}, 0.1)
    cen(tilt('E SE O BRASIL TIVESSE', 92, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None, anim='pop' if first else 'none')
    cen(tilt('INVENTADO A INTERNET?', 100), at('tivesse') if first else t0 + 0.1, t1, 430, rot=4, sound='stamp' if first else None, anim='pop' if first else 'none')

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('internet'))

# 2 ACONTECIMENTOS — garagem: o fio do varal
t0, t1 = t1, at('na vida')
C.scene(t0, t1, bg_garagem(), [pos(caixote(0.95), 40, 1500), pos(caixote(0.95), 760, 1500), pos(computador(0.72), 75, 1225), quadro('pc2', pos(computador(0.72, '', '#c9d8e8'), 735, 1225)),
    quadro('vr', varal(1080)), zuleide('z2', 540, 1975, 1.0, 'shrug', 'laugh'), quadro('f1', pos(faisca(1.1), 175, 1180)), quadro('f2', pos(faisca(1.1), 815, 1180))], cam='push', amount=0.07, amb='street', dust=10)
C.life('z2', t0, t1)
q = at('liga')
C.tween('#vr', {'opacity': 0, 'y': -120}, {'opacity': 1, 'y': 0, 'duration': 0.5, 'ease': 'bounce.out'}, q)
for i_ in ('f1', 'f2'): surge(f'#{i_} svg', at('fio'), 0.25); pulsa(at('fio') + 0.3, t1, f'#{i_} svg', 1.35)
C.sfx(q, 'swish', 0.7); C.sfx(at('fio'), 'glitch', 0.6); C.sfx(at('varal'), 'boing', 0.8); C.sfx(t0 + 0.15, 'bird', 0.6)
nome_pill('NUMA GARAGEM EM', 'CAMPINA GRANDE', t0 + 0.05, at('onde'), 280, 100, 'chime')
nome_pill('A INVENTORA', 'DONA ZULEIDE', at('onde'), at('com o fio'), 280, 116, 'bell')
cen(tilt('FIO DO VARAL!', 130), at('com o fio'), t1, 320, rot=-4, sound='cheer')

# vida real: 1969
t0, t1 = t1, at('aqui')
tela = lambda s, c='#5ff0a0', z=120: f'<div style="font-size:{z}px;color:{c};width:340px;text-align:center;line-height:1">{s}</div>'
C.scene(t0, t1, bg_lab(), [pos(terminal(1.05), 309, 1045), quadro('tl1', pos(tela('L'), 359, 1140)), quadro('tl2', pos(tela('LO'), 359, 1140)), quadro('tl3', pos(tela('TRAVOU', '#ff6a5a', 74), 359, 1165)),
    char('l1', 'lab1', 170, 1960, 0.86, 'point', 'happy'), char('l2', 'lab2', 920, 1960, 0.86, 'temple', 'surprise')], cam='push', amount=0.06, amb='room', dust=10, dust_col='#bfe8ff')
C.life('l1', t0, t1); C.life('l2', t0, t1, bob=16)
ql, qt = at('login'), at('travou')
def mostra(sel, a, b=None):
    C.tween(sel, {'opacity': 0}, {'opacity': 0, 'duration': 0.01}, t0)
    C.tween(sel, {'opacity': 0}, {'opacity': 1, 'duration': 0.03}, a)
    if b: C.tween(sel, {'opacity': 1}, {'opacity': 0, 'duration': 0.03}, b)
mostra('#tl1', ql, ql + 0.3); mostra('#tl2', ql + 0.3, qt); mostra('#tl3', qt)
C.sfx(t0 + 0.2, 'typing', 0.7); C.sfx(ql, 'click', 0.7); C.sfx(ql + 0.3, 'click', 0.7); C.sfx(qt, 'buzz', 0.9); C.sfx(qt + 0.55, 'wrong', 0.7)
nome_pill('VIDA REAL', '1969', t0 + 0.05, at('era'), 280, 150, 'bell')
cen(tilt('ERA PRA SER "LOGIN"', 100, '#fff'), at('era'), qt, 320, rot=-3, sound='notif')
cen(tilt('TRAVOU!', 170, '#ff8a7a'), qt, at('depois'), 300, rot=5, sound='slam')
nome_pill('SÓ CHEGARAM', 'DUAS LETRAS', at('depois'), t1, 290, 120, 'ting')

# oxe
t0, t1 = t1, at('o roteador')
C.scene(t0, t1, bg_varanda(), [nildinha('n4', 300, 1960, 1.02, 'phone2', 'laugh'), pos(caixote(0.9), 620, 1650), pos(computador(0.85, 'OXE'), 600, 1310), pos(caramelo(0.55, 'rb4'), 440, 1680),
    quadro('e1', pos(faisca(0.8), 590, 1190)), quadro('e2', pos(faisca(0.65, '#ffffff'), 900, 1220))], cam='push', amount=0.08, amb='street', dust=8)
C.life('n4', t0, t1, bob=14); gira('#rb4', t0, t1, 14, 0.16, '10% 90%')
for i_ in ('e1', 'e2'): surge(f'#{i_} svg', at('oxe')); pulsa(at('oxe') + 0.3, t1, f'#{i_} svg', 1.3)
C.sfx(t0 + 0.15, 'typing', 0.6); C.sfx(at('chega'), 'sparkle', 0.8)
nome_pill('AQUI A 1ª MENSAGEM É', 'OXE!', t0 + 0.05, at('e chega'), 280, 170, 'notif')
cen(tilt('CHEGOU INTEIRINHA!', 106), at('e chega'), t1, 320, rot=-4, sound='cheer')

# filtro de barro
t0, t1 = t1, at('o barulho')
C.scene(t0, t1, bg_cozinha(), [pos(filtro(1.0), 500, 1010), quadro('cp', pos(copo(1.0), 665, 1545)), zuleide('z5', 240, 1975, 0.95, 'point', 'happy'),
    quadro('g1', pos(gota(0.75, '1'), 700, 1460)), quadro('g2', pos(gota(0.75, '0'), 700, 1460))], cam='push', amount=0.07, amb='room', dust=8)
C.life('z5', t0, t1)
for k, g in enumerate(('g1', 'g2')):
    a = at('pinga') - 0.45 + k * 0.45
    C.tween('#' + g, {'opacity': 0}, {'opacity': 0, 'duration': 0.01}, t0)
    C.tween('#' + g, {'y': 0, 'opacity': 1}, {'y': 120, 'opacity': 1, 'duration': 0.5, 'repeat': max(1, int((t1 - a) / 0.9)), 'repeatDelay': 0.4, 'ease': 'power2.in'}, a)
    C.sfx(a + 0.5, 'tick', 0.8); C.sfx(a + 1.4, 'tick', 0.6)
C.sfx(at('fresquinha'), 'sparkle', 0.8)
nome_pill('O ROTEADOR É UM', 'FILTRO DE BARRO', t0 + 0.05, at('a internet pinga'), 280, 96, 'boing')
cen(tilt('PING... PING...', 130, '#fff'), at('a internet pinga'), at('mas vem'), 320, rot=-4, sound='chime')
cen(tilt('FRESQUINHA!', 130), at('mas vem'), t1, 320, rot=4, sound='applause')

# forró
t0, t1 = t1, at('meia-noite')
C.scene(t0, t1, bg_arraial(), [quadro('fg', pos(fogueira(0.9), 790, 1480)), biu('b6', 440, 1975, 1.08), zuleide('z6', 150, 1900, 0.72, 'up', 'laugh'), nildinha('n6', 790, 1990, 0.7, 'cheer', 'laugh'),
    quadro('nt1', pos(nota(1.2), 90, 1120)), quadro('nt2', pos(nota(0.9, '#2fc4c9'), 730, 1080)), quadro('nt3', pos(nota(1.05, '#ef4f9a'), 900, 1220))], cam='push', amount=0.07, amb='street', dust=16, dust_col='#ffb347')
C.life('b6', t0, t1, bob=14); C.life('z6', t0, t1, bob=30); C.life('n6', t0, t1, bob=34)
gira('#b6-b', t0, t1, 2.5, 0.35); gira('#z6-b', t0, t1, 5, 0.3); gira('#n6-b', t0, t1, 6, 0.3)
C.tween('#b6-san', {'scaleX': 0.86, 'svgOrigin': '0 -274'}, {'scaleX': 1.1, 'svgOrigin': '0 -274', 'duration': 0.3, 'repeat': max(1, int((t1 - t0) / 0.3)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
gira('#chama', t0, t1, 3, 0.14)
for k, n_ in enumerate(('nt1', 'nt2', 'nt3')): voa('#' + n_, {'y': 40}, {'y': -160, 'x': (-40, 30, -30)[k]}, t0 + k * 0.25, max(0.8, t1 - t0 - k * 0.25), 'none')
C.sfx(t0 + 0.15, 'horn', 0.5); C.sfx(at('queda'), 'glitch', 0.8); C.sfx(at('forró'), 'crowd', 0.7); C.sfx(at('sanfona'), 'bell', 0.6)
nome_pill('NO SOM DA CONEXÃO', 'SEU BIU', t0 + 0.05, at('e cada'), 280, 140, 'chime')
cen(tilt('CAIU O SINAL?', 120, '#fff'), at('e cada'), at('vira'), 320, rot=-4, sound='wrong')
cen(tilt('VIRA FORRÓ!', 150), at('vira'), t1, 310, rot=5, sound='cheer')

# meia-noite
t0, t1 = t1, at('vírus')
C.scene(t0, t1, bg_noite(), [pos(relogio(0.92, 'ponteiro'), 420, 1010), pos(caixote(1.0), 700, 1620), pos(computador(0.82), 695, 1280), nildinha('n7', 500, 1975, 0.96, 'phone2', 'surprise'),
    pos(caramelo(0.6, 'rb7', False), 100, 1660), quadro('zz', pos(tela('z z z', '#fff', 60), 100, 1580))], cam='push', amount=0.07, amb='room', dust=10, dust_col='#bfe8ff')
C.life('n7', t0, t1, bob=10)
C.tween('#ponteiro', {'rotation': -330, 'svgOrigin': '150 160'}, {'rotation': 0, 'svgOrigin': '150 160', 'duration': 1.2, 'ease': 'power2.in'}, t0)
voa('#zz', {'y': 0, 'opacity': 1}, {'y': -90, 'opacity': 0.2}, t0, t1 - t0, 'none')
C.sfx(t0 + 1.2, 'bell', 0.9); C.sfx(at('discada'), 'typing', 0.6); C.sfx(at('discada') + 0.5, 'glitch', 0.6); C.sfx(at('pagar'), 'coin', 0.9)
nome_pill('CONTINUA SAGRADA', 'MEIA-NOITE', t0 + 0.05, at('porque'), 280, 120, 'chime')
nome_pill('VIDA REAL', 'INTERNET DISCADA', at('porque'), at('esperava'), 280, 96, 'notif')
cen(tilt('ESPERAR A HORA...', 104, '#fff'), at('esperava'), at('pra pagar'), 320, rot=-3, sound='tick')
cen(tilt('PRA PAGAR MENOS!', 110), at('pra pagar'), t1, 320, rot=4, sound='cash')

# vírus e senha
t0, t1 = t1, at('e a senha')
C.scene(t0, t1, bg_sala(), [quadro('vi', pos(virus(1.0), 660, 1230)), zuleide('z8', 280, 1975, 1.02, 'point', 'happy'), quadro('xc', pos(xicara(0.95), 440, 1400))], cam='push', amount=0.07, amb='room', dust=10)
C.life('z8', t0, t1)
voa('#vi', {'x': 500, 'rotation': 0}, {'x': 0, 'rotation': -6, 'transformOrigin': '840px 1420px'}, t0, 0.8, 'back.out(1.3)'); bal('#vi svg', t0 + 0.8, t1, -24, 0.3)
surge('#xc svg', at('aceitar')); gira('#vap', t0, t1, 4, 0.3)
C.sfx(t0 + 0.1, 'thud', 0.7); C.sfx(t0 + 0.6, 'cough', 0.5); C.sfx(at('aceitar'), 'ting', 0.9)
nome_pill('NA PORTA DE CASA', 'VÍRUS', t0 + 0.05, at('se aceitar'), 280, 140, 'buzz')
cen(tilt('SÓ COM CAFEZINHO!', 104), at('se aceitar'), t1, 320, rot=-4, sound='boing')

t0, t1 = t1, at('e você')
C.scene(t0, t1, F.bg_sunburst('#ffb347', '#c8663a'), [confete('s', t0, t1, 22), pos(caramelo(1.75, 'rb9'), 225, 1150), quadro('k1', pos(faisca(1.3), 110, 1100)), quadro('k2', pos(faisca(1.0, '#fff'), 870, 1150))], cam='push', amount=0.09, amb='room')
gira('#rb9', t0, t1, 16, 0.15, '10% 90%')
for i_ in ('k1', 'k2'): surge(f'#{i_} svg', at('caramelo')); pulsa(at('caramelo') + 0.3, t1, f'#{i_} svg', 1.3)
C.sfx(at('cachorro'), 'dog', 0.9); C.sfx(at('caramelo'), 'sparkle', 0.8); C.sfx(at('caramelo') + 0.55, 'dog', 0.7)
nome_pill('SENHA DO MUNDO INTEIRO', '********', t0 + 0.05, at('caramelo'), 280, 140, 'typing')
nome_pill('SENHA DO MUNDO INTEIRO', 'CARAMELO', at('caramelo'), t1, 280, 130, 'slam')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#2fbf71', '#1f4fa0'), [confete('q', t0, t2, 16), zuleide('q1', 470, 2060, 1.25, 'point', 'happy'), pos(caramelo(0.85, 'rbq'), 740, 1560)], cam='push', amount=0.08, amb='room')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2]); gira('#rbq', t0, t2, 14, 0.18, '10% 90%')
C.add(bubble('DONA ZULEIDE', 'Ia fazer o quê primeiro?', '#c93480', 60), t0 + 0.15, t2, x=110, y=220, anim='up', sound='notif')
C.add(card(filtro(0.36), 'FILTRO', 'navegar'), at('fazer') - 0.2, t2, x=60, y=500, rot=-7, sound='coin')
C.add(card(xicara(0.8, 'vapq'), 'CAFEZINHO', 'convidar'), at('primeiro'), t2, x=750, y=500, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('na vida'), 'comedy'), (at('na vida'), at('aqui'), 'mystery'), (at('aqui'), at('vírus'), 'comedy'), (at('vírus'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('brasil', 'swish', .6), ('outra realidade', 'sparkle', .5), ('garagem', 'thud', .5), ('dois computadores', 'click', .6),
    ('primeira mensagem', 'riser', .5), ('duas letras', 'tick', .7), ('inteirinha', 'chime', .6), ('devagar', 'whistle', .5),
    ('conexão', 'swish', .6), ('sagrada', 'sparkle', .5), ('muita gente', 'pop', .5), ('mundo inteiro', 'riser', .4), ('brasileira', 'cheer', .6))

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
    M.accent('ring', at('varal'), 540, 1150, 180)
    M.accent('sparkle', at('oxe'), 760, 1450, 150)
    M.accent('sparkle', at('caramelo'), 540, 1400, 200)

enxuga_sfx()
F.main(C, MUSIC)
