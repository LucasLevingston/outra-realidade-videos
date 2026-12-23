"""Short #121: E se o Brasil tivesse o dobro do seu território? (2D flat, engine/py/flat2d.py). Caricaturas cartoon fictícias."""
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
F.CAST['creuza'] = dict(skin='#9a5c3c', hair='trancas', hc='#1a1418', hs='#4a3540', shirt='#ffd23f', pants='#2a4a8a', shoe='#6a4632', roupa='polo', bone='#2a4a8a', brinco='ouro', cilios=True, batom='#a83a48', rosto='cheio', sobr='fina')
F.CAST['anacleto'] = dict(skin='#e8b48a', hair='calvo', hc='#b9b4c4', shirt='#6a4a8a', pants='#3c3c5a', shoe='#1d1a26', bigode=True, glasses=True, roupa='terno', gravata='#2fa050', rugas=True, rosto='fino')
F.CAST['genivaldo'] = dict(skin='#c98a5e', hair='bigcurly', hc='#3a2616', shirt='#ef6fa2', pants='#4a9be8', shoe='#f4f0e8', estampa='flores', cor2='#fff4a8', barba='rala', sobr='grossa', rosto='cheio', larg=1.14, roupa='manga', faixa='#ffd23f')

# ---------- mapa (contorno estilizado do Brasil, pontos em 0..100)
BR = [(30,3),(38,8),(45,6),(50,1),(56,10),(62,17),(72,18),(85,24),(97,30),(93,40),(86,48),(84,62),(78,68),(70,72),(64,78),(62,86),(52,98),(48,94),(42,88),(50,78),(45,72),(44,62),(38,60),(36,50),(26,48),(20,40),(10,40),(2,33),(6,24),(16,20),(18,10),(26,12)]
def poly(s, ox=0, oy=0): return ' '.join(f'{ox + x * s:.0f},{oy + y * s:.0f}' for x, y in BR)
def mapa(w=600, col='#2fa050'):
    return (f'<svg viewBox="-4 -4 108 108" width="{w}" height="{w}" style="display:block;overflow:visible"><polygon points="{poly(1)}" fill="{col}" stroke="{OL}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M8,30 Q30,22 48,30 T90,32" fill="none" stroke="#7fd0f5" stroke-width="1.8" stroke-linecap="round"/><circle cx="62" cy="58" r="2.6" fill="#ffd23f" stroke="{OL}" stroke-width="1"/></svg>')

# ---------- objetos locais
def jegue(s=1.0):
    r = (f'<svg viewBox="0 0 520 520" width="{520*s:.0f}" height="{520*s:.0f}" style="display:block;overflow:visible"><ellipse cx="270" cy="496" rx="200" ry="18" fill="#14101c" opacity=".18"/>'
         f'<path d="M420,270 q60,20 46,110" fill="none" stroke="{OL}" stroke-width="16" stroke-linecap="round"/><ellipse cx="466" cy="392" rx="20" ry="34" fill="#4a3a3a" stroke="{OL}" stroke-width="7"/>')
    r += ''.join(rect(x, 340, 40, 150, '#8a8290', 14, 8) + rect(x - 3, 466, 46, 30, '#3a3040', 8, 6) for x in (180, 250, 340, 400))
    r += (f'<path d="M150,260 Q170,200 300,215 Q440,215 440,310 Q440,390 320,390 H220 Q150,385 150,260Z" fill="#9a93a3" stroke="{OL}" stroke-width="9"/>'
          f'<path d="M150,290 L110,150 L200,130 L235,270Z" fill="#9a93a3" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
          f'<path d="M110,80 L80,-10 Q140,0 145,90Z M175,85 L215,0 Q240,60 205,105Z" fill="#9a93a3" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
          f'<path d="M108,70 L96,22 Q122,34 126,78Z M186,80 L208,30 Q216,62 198,92Z" fill="#e8a0a8"/>'
          f'<path d="M95,80 Q170,55 215,110 L190,220 Q150,270 70,245 Q30,215 50,170Z" fill="#a8a1b0" stroke="{OL}" stroke-width="9"/>'
          f'<ellipse cx="82" cy="212" rx="55" ry="40" fill="#e9e2d4" stroke="{OL}" stroke-width="7"/><circle cx="62" cy="204" r="8" fill="{OL}"/><circle cx="94" cy="200" r="8" fill="{OL}"/>'
          f'<path d="M58,232 q28,16 52,-4" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/><circle cx="128" cy="140" r="13" fill="{OL}"/><circle cx="132" cy="136" r="4" fill="#fff"/><path d="M106,124 q22,-12 44,2" fill="none" stroke="{OL}" stroke-width="10"/>'
          f'<path d="M145,70 q40,30 80,150" fill="none" stroke="#4a3a3a" stroke-width="20" stroke-linecap="round"/>'
          + rect(245, 205, 130, 100, '#c98f5e', 16, 8) + txt(310, 268, 30, 'CARTAS') + f'<path d="M245,235 h130" stroke="{OL}" stroke-width="6"/>')
    return r + '</svg>'
def cafe(s=1.0):
    return (f'<svg viewBox="0 0 160 180" width="{160*s:.0f}" height="{180*s:.0f}" style="display:block;overflow:visible"><path d="M40,30 q-18,-22 0,-44 M78,30 q-18,-22 0,-44 M112,30 q-18,-22 0,-44" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M22,50 H128 L112,150 H40Z" fill="#fff6e0" stroke="{OL}" stroke-width="8"/><ellipse cx="75" cy="52" rx="52" ry="11" fill="#5a3018" stroke="{OL}" stroke-width="6"/><path d="M126,70 q34,6 -8,50" fill="none" stroke="{OL}" stroke-width="10"/><ellipse cx="76" cy="162" rx="70" ry="12" fill="#e8483a" stroke="{OL}" stroke-width="6"/></svg>')
def carta(s=1.0):
    return (f'<svg viewBox="0 0 220 150" width="{220*s:.0f}" height="{150*s:.0f}" style="display:block;overflow:visible">{rect(6,6,208,138,"#fff6e0",10,8)}<path d="M8,10 L110,92 L212,10" fill="none" stroke="{OL}" stroke-width="8"/>'
            f'<circle cx="110" cy="92" r="24" fill="#e8483a" stroke="{OL}" stroke-width="6"/><path d="M110,104 q-30,-18 -8,-25 q8,0 8,7 q0,-7 8,-7 q22,7 -8,25Z" fill="#fff"/>{rect(166,100,36,32,"#4a9be8",4,4)}</svg>')
def bolo(s=1.0):
    return (f'<svg viewBox="0 0 220 210" width="{220*s:.0f}" height="{210*s:.0f}" style="display:block;overflow:visible">{rect(20,100,180,96,"#f6a8c0",16,8)}<path d="M22,106 q22,44 44,0 q22,44 44,0 q22,44 44,0 q22,44 44,0" fill="#fff6e0" stroke="{OL}" stroke-width="6"/>'
            + ''.join(rect(x, 48, 16, 56, c, 5, 5) + f'<path d="M{x+8},14 q20,24 0,32 q-20,-8 0,-32Z" fill="#ffb347" stroke="{OL}" stroke-width="5"/>' for x, c in ((58, '#4a9be8'), (102, '#2fbf71'), (146, '#ffd23f'))) + '</svg>')
def cabra(s=1.0):
    return (f'<svg viewBox="0 0 360 340" width="{360*s:.0f}" height="{340*s:.0f}" style="display:block;overflow:visible">'
            + ''.join(rect(x, 220, 30, 110, '#f4f0e8', 10, 7) + rect(x - 3, 312, 36, 22, '#4a3a3a', 6, 5) for x in (120, 170, 250, 290))
            + f'<path d="M100,170 Q120,120 230,140 Q330,140 325,210 Q320,260 230,258 H150 Q100,250 100,170Z" fill="#fbf7ee" stroke="{OL}" stroke-width="8"/><path d="M320,160 q34,-30 30,-52" fill="none" stroke="{OL}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M70,62 Q40,0 5,30 M130,62 Q160,0 196,30" fill="none" stroke="{OL}" stroke-width="22" stroke-linecap="round"/><path d="M70,62 Q40,0 5,30 M130,62 Q160,0 196,30" fill="none" stroke="#c9a877" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M55,70 Q100,35 150,70 L140,170 Q100,215 60,170Z" fill="#fbf7ee" stroke="{OL}" stroke-width="8"/><ellipse cx="38" cy="100" rx="36" ry="17" fill="#e9d8c8" stroke="{OL}" stroke-width="6"/><ellipse cx="164" cy="100" rx="36" ry="17" fill="#e9d8c8" stroke="{OL}" stroke-width="6"/>'
            f'<circle cx="80" cy="105" r="11" fill="{OL}"/><circle cx="122" cy="105" r="11" fill="{OL}"/><circle cx="83" cy="101" r="4" fill="#fff"/><circle cx="125" cy="101" r="4" fill="#fff"/><ellipse cx="100" cy="163" rx="27" ry="18" fill="#f2b8b8" stroke="{OL}" stroke-width="5"/><path d="M90,197 l10,42 l12,-42Z" fill="#e9e2d4" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M62,205 Q100,232 140,205" fill="none" stroke="#e8483a" stroke-width="13"/><circle cx="102" cy="236" r="17" fill="#ffd23f" stroke="{OL}" stroke-width="5"/>{txt(228, 214, 42, "SHEILA", "#e8483a")}</svg>')
def relogio(h, col='#fff6e0', w=250):
    import math
    a = math.radians(h * 30 - 90)
    return (f'<svg viewBox="0 0 200 200" width="{w}" height="{w}" style="display:block;overflow:visible"><circle cx="100" cy="100" r="88" fill="{col}" stroke="{OL}" stroke-width="10"/>'
            + ''.join(f'<circle cx="{100 + 68 * math.cos(math.radians(k * 30)):.0f}" cy="{100 + 68 * math.sin(math.radians(k * 30)):.0f}" r="5" fill="{OL}"/>' for k in range(12))
            + f'<path d="M100,100 L{100 + 46 * math.cos(a):.0f},{100 + 46 * math.sin(a):.0f} M100,100 V36" stroke="{OL}" stroke-width="11" stroke-linecap="round"/><circle cx="100" cy="100" r="10" fill="#e8483a"/></svg>')
def aviao(s=1.0):
    return (f'<svg viewBox="0 0 400 200" width="{400*s:.0f}" height="{200*s:.0f}" style="display:block;overflow:visible"><path d="M30,100 Q40,60 120,62 L330,70 Q385,100 330,125 L110,130 Q40,130 30,100Z" fill="#fff6e0" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M170,105 L130,190 L190,190 L250,108Z M50,75 L30,10 L80,12 L120,65Z" fill="#e8483a" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
            + ''.join(f'<circle cx="{x}" cy="90" r="11" fill="#7fd0f5" stroke="{OL}" stroke-width="5"/>' for x in (160, 205, 250, 295)) + '</svg>')
def canoa(s=1.0):
    return (f'<svg viewBox="0 0 640 170" width="{640*s:.0f}" height="{170*s:.0f}" style="display:block;overflow:visible"><path d="M10,30 Q320,90 630,30 Q560,150 320,155 Q80,150 10,30Z" fill="#a26b45" stroke="{OL}" stroke-width="10"/>'
            f'<path d="M60,70 Q320,120 580,70" fill="none" stroke="#ffd23f" stroke-width="14"/>{txt(320, 135, 40, "VAI QUE VAI", "#fff6e0")}</svg>')
def ovo(c, s=1.0):
    return (f'<svg viewBox="0 0 100 130" width="{100*s:.0f}" height="{130*s:.0f}" style="display:block;overflow:visible"><path d="M50,6 Q94,40 92,82 Q90,124 50,124 Q10,124 8,82 Q6,40 50,6Z" fill="{c}" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M12,70 l14,-12 l12,12 l12,-12 l12,12 l12,-12 l14,12" fill="none" stroke="#fff6e0" stroke-width="9"/></svg>')
def mascara(s=1.0):
    return (f'<svg viewBox="0 0 220 110" width="{220*s:.0f}" height="{110*s:.0f}" style="display:block;overflow:visible"><path d="M10,40 Q60,0 110,35 Q160,0 210,40 Q200,100 150,96 Q120,92 110,70 Q100,92 70,96 Q20,100 10,40Z" fill="#7a3ac0" stroke="{OL}" stroke-width="8"/>'
            f'<ellipse cx="68" cy="52" rx="24" ry="15" fill="#fff6e0" stroke="{OL}" stroke-width="5"/><ellipse cx="152" cy="52" rx="24" ry="15" fill="#fff6e0" stroke="{OL}" stroke-width="5"/></svg>')

# ---------- cenários locais
def nuvem(x, y, s=1.0, c='#fff'):
    return f'<g transform="translate({x},{y}) scale({s})" fill="{c}"><ellipse rx="90" ry="44"/><ellipse cx="70" cy="-20" rx="66" ry="46"/><ellipse cx="-70" cy="8" rx="60" ry="34"/></g>'
def arv(x, y, s, c='#2f9e56'):
    return (f'<path d="M{x},{y} v-{170*s:.0f}" stroke="{OL}" stroke-width="{34*s:.0f}"/><path d="M{x},{y} v-{170*s:.0f}" stroke="#8a5a3c" stroke-width="{20*s:.0f}"/>'
            + ''.join(f'<circle cx="{x+dx*s:.0f}" cy="{y-(210+dy)*s:.0f}" r="{r*s:.0f}" fill="{c}" stroke="{OL}" stroke-width="6"/>' for dx, dy, r in ((-60, -16, 66), (66, -8, 62), (2, 46, 84))))
def casa(x, y, w, c, t='#c8603a'):
    return (rect(x, y, w, 260, c, 8) + f'<path d="M{x-24},{y} L{x+w/2:.0f},{y-140} L{x+w+24},{y}Z" fill="{t}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
            + rect(x + 30, y + 120, 66, 140, '#6a4632', 10) + rect(x + w - 96, y + 70, 66, 66, '#c6eefc', 8))
def ceu(c1, c2):
    g = F.gid('cz'); return f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
def bg_altamira():
    b = ceu('#6ccbf5', '#fdeecb') + f'<circle cx="890" cy="300" r="82" fill="#fff0b0"/>' + nuvem(220, 360) + nuvem(700, 620, .7)
    b += ''.join(arv(x, 1180, s, c) for x, s, c in ((40, 1.4, '#1f7a45'), (220, 1.0, '#2f9e56'), (880, 1.2, '#2f9e56'), (1050, 1.5, '#1f7a45'), (700, .9, '#3fae66')))
    b += rect(-10, 1140, 1100, 200, '#3a9ad0') + ''.join(f'<path d="M{x},{y} q30,-18 60,0 t60,0" fill="none" stroke="#fff" stroke-width="9" opacity=".7"/>' for x, y in ((80, 1200), (500, 1270), (820, 1190)))
    b += casa(30, 1150, 260, '#ffd98a') + casa(790, 1160, 270, '#8fd0c0', '#a0405a') + rect(-10, 1400, 1100, 520, '#d8a868') + rect(350, 880, 380, 100, '#fff6e0', 20, 8) + txt(540, 950, 56, 'ALTAMIRA', '#1f4fa0') + f'<path d="M390,980 V1400 M690,980 V1400" stroke="{OL}" stroke-width="14"/>'
    return F.svg(b + CN.bandeirinhas(780, sag=40, n=15) + CN.galinha(930, 1560, 1.1) + CN.tag('rua'))
def bg_estrada(mode='day'):
    c1, c2 = {'day': ('#8fd8f8', '#fff0c8'), 'sunset': ('#f07a6a', '#ffd79a'), 'night': ('#1b1840', '#5a3f8a')}[mode]
    b = ceu(c1, c2) + f'<circle cx="200" cy="330" r="80" fill="#fff0b0"/>' + nuvem(780, 420) + nuvem(360, 640, .7)
    b += f'<path d="M-20,1100 Q260,880 560,1050 T1100,990 V1400 H-20Z" fill="#6ab87a" stroke="{OL}" stroke-width="6"/>' + arv(110, 1240, .9) + arv(970, 1210, 1.1)
    b += rect(-10, 1240, 1100, 680, '#c98f5e') + f'<path d="M430,1240 L650,1240 L1000,1920 L80,1920Z" fill="#8a7a7a" stroke="{OL}" stroke-width="7"/><path d="M540,1270 V1900" stroke="#fff4d6" stroke-width="18" stroke-dasharray="70 60"/>'
    b += ''.join(f'<path d="M{x},{y} q0,-90 0,-150 M{x},{y-80} h-40 v-50 M{x},{y-60} h40 v-44" fill="none" stroke="#2f8f52" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>' for x, y in ((70, 1500), (1010, 1440)))
    b += rect(690, 1050, 280, 130, '#2fa050', 14, 8) + txt(830, 1105, 34, 'PRÓXIMA CIDADE', '#fff') + txt(830, 1155, 40, '9.000 km', '#ffd23f') + f'<path d="M830,1180 V1260" stroke="{OL}" stroke-width="16"/>'
    return F.svg(b + CN.tag('campo'))
def bg_monte():
    b = ceu('#4a7ac0', '#cfe8f8') + nuvem(180, 380, 1.1) + nuvem(850, 300) + nuvem(620, 560, .6)
    b += f'<path d="M-60,1300 L250,720 L390,900 L560,600 L860,1060 L960,940 L1140,1300Z" fill="#6a7ab0" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/><path d="M495,704 L560,600 L640,724 L596,700 L560,736 L528,696Z" fill="#fff" stroke="{OL}" stroke-width="5"/>'
    b += rect(-10, 1180, 1100, 240, '#3fae66') + ''.join(arv(x, 1320, s, '#1f7a45') for x, s in ((50, 1.0), (180, .8), (900, .9), (1040, 1.1)))
    b += rect(-10, 1340, 1100, 580, '#3a8ab0') + ''.join(f'<path d="M{x},{y} q30,-18 60,0 t60,0" fill="none" stroke="#fff" stroke-width="10" opacity=".65"/>' for x, y in ((60, 1430), (520, 1500), (850, 1420), (200, 1760), (700, 1820)))
    b += rect(540, 790, 420, 90, '#fff6e0', 18, 7) + txt(750, 853, 46, 'MONTE CABURAÍ', '#22306a') + f'<path d="M620,880 V1200" stroke="{OL}" stroke-width="12"/>'
    return F.svg(b + CN.tag('ceu'))
def bg_folia():
    b = ceu('#f58a6a', '#ffe0a6') + nuvem(240, 340, .8) + nuvem(860, 560, .7)
    for x, w, c, t in ((-20, 270, '#8fd0c0', '#a0405a'), (270, 250, '#ffd98a', '#c8603a'), (545, 270, '#f59ac0', '#5a4a8a'), (840, 260, '#7aa8ff', '#c8603a')):
        b += casa(x, 1100, w, c, t)
    b += rect(-10, 1360, 1100, 560, '#b98a9a') + ''.join(f'<path d="M-10,{y} H1100" stroke="{OL}" stroke-width="5" opacity=".3"/>' for y in range(1440, 1900, 90))
    b += rect(210, 560, 660, 120, '#7a3ac0', 24, 8) + txt(540, 645, 66, 'CARNAVAL', '#ffd23f')
    return F.svg(b + CN.bandeirinhas(760, sag=60, n=15) + CN.bandeirinhas(900, cores=('#ef6fa2', '#4a9be8', '#ffd23f'), sag=40, n=16) + CN.tag('rua'))

SUBS = {'dezessete milhões de': '17 MILHÕES DE'}
KEYS = ['BRASIL', 'DOBRO', '17 MILHÕES DE', 'RÚSSIA', 'TETO', 'CREUZA', 'ALTAMIRA', 'PORTUGAL', 'FOGUETE', 'CAFEZINHO', 'TRÊS', 'CABURAÍ', 'SHEILA', 'CARNAVAL', 'PÁSCOA', 'GENIVALDO', 'MÊS']
nome_pill = lambda label, v, a, b, y=280, s=110, snd='ting': cen(pillv(label, v, s), a, b, y, sound=snd)

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffd23f', '#1f4fa0'), [pos(mapa(560, '#2fa050'), 260, 640, p + 'm'), confete(p, t0, t1, 18), char(p + 'n', 'creuza', 540, 2010, 1.12, 'shrug', 'surprise')], cam='push', amount=0.07, whoosh=not first, amb='street')
    C.life(p + 'n', t0, t1)
    if first: C.tween('#' + p + 'm', {'scale': 0.6}, {'scale': 1.35, 'duration': 0.7, 'ease': 'back.out(1.8)'}, at('o dobro'))
    else: C.tween('#' + p + 'm', {'scale': 1}, {'scale': 1.35, 'duration': max(0.3, t1 - t0), 'ease': 'sine.out'}, t0)
    cen(tilt('E SE O BRASIL', 112, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None)
    cen(tilt('FOSSE O DOBRO?', 108), at('o dobro') if first else t0 + 0.1, t1, 440, rot=4, sound='stamp' if first else None)

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('o dobro'))

# 2 ACONTECIMENTOS — o mapa estica
t0, t1 = t1, at('e o professor')
dash = f'<svg viewBox="-4 -4 108 108" width="520" height="520" style="display:block;overflow:visible"><polygon points="{poly(1)}" fill="none" stroke="#fff" stroke-width="1.6" stroke-dasharray="4 3"/></svg>'
C.scene(t0, t1, F.bg_navy(), [pos(mapa(520), 280, 900, 'mg'), pos(dash, 280, 900, 'md'), char('a0', 'anacleto', 170, 1980, 0.72, 'point', 'surprise')], cam='push', amount=0.06, amb='room', dust=16)
C.life('a0', t0, t1); C.tween('#mg', {'scale': 1}, {'scale': 1.414, 'duration': 1.6, 'ease': 'elastic.out(1,0.6)'}, at('dezessete'))
contador(['8,5 MILHÕES', '11 MILHÕES', '14 MILHÕES', '17 MILHÕES'], t0 + 0.1, t1, at('milhões'), 'TERRITÓRIO EM km²', 280, 100, 'tick')
cen(tilt('QUASE UMA RÚSSIA!', 90), at('quase'), t1, 560, rot=-4, sound='boing')

# professor e o mapa no teto
t0, t1 = t1, at('dona creuza')
C.scene(t0, t1, F.bg_room('classroom'), [pos(mapa(900), 90, 120, 'mt'), pos(mapa(420, '#ffd23f'), 330, 620, 'mq'), CN.figurantes('al', 1640, 7, 52, 71, ['#e8483a', '#4a9be8', '#2fbf71']), char('a1', 'anacleto', 300, 1900, 1.0, 'up', 'worried')], cam='panR', amb='room', dust=10, shake=(at('no teto') + 0.15,))
C.life('a1', t0, t1)
C.tween('#mt', {'y': -700}, {'y': 0, 'duration': 0.6, 'ease': 'bounce.out'}, at('pendurar'))
C.tween('#mq', {'y': 0, 'rotation': 0}, {'y': 620, 'rotation': 40, 'duration': 0.55, 'ease': 'power2.in'}, at('no teto'))
C.sfx(at('pendurar'), 'swish', 0.8); C.sfx(at('pendurar') + 0.45, 'slam', 0.7)
cen(bubble('PROF. ANACLETO', 'Sobrou Brasil!', '#6a4a8a', 68, 640), at('o resto'), t1, 1020, sound='notif')

# Creuza em Altamira
t0, t1 = t1, at('o jegue')
C.scene(t0, t1, bg_altamira(), [CN.figurantes('v1', 1470, 6, 40, 12, ['#4a9be8', '#ef6fa2', '#2fbf71']), char('c1', 'creuza', 330, 1900, 1.02, 'wave', 'happy'), pos(carta(1.2), 640, 1300, 'ct'), pos(bolo(1.35), 700, 1550, 'bl')], cam='push', amount=0.08, amb='street', dust=10)
C.life('c1', t0, t1); bal('#ct', t0, t1, -36, 0.4); surge('#bl', at('aniversário') - 0.05, 0.35)
nome_pill('CARTEIRA', 'DONA CREUZA', t0 + 0.05, at('município'), 280, 110, 'bell')
nome_pill('VIDA REAL: ALTAMIRA', 'MAIOR QUE PORTUGAL', at('município'), at('agora'), 280, 86, 'chime')
cen(tilt('FELIZ ANIVERSÁRIO...', 82, '#fff'), at('cartão'), at('já no'), 300, rot=-4, sound='applause')
cen(tilt('DO ANO PASSADO!', 96), at('já no'), t1, 320, rot=5, sound='wrong')

# jegue Foguete
t0, t1 = t1, at('e os dois')
C.scene(t0, t1, bg_estrada(), [pos(jegue(1.35), 280, 1190, 'jg'), char('c2', 'creuza', 200, 1900, 0.9, 'hip', 'worried'), pos(cafe(1.4), 800, 1640, 'cf')], cam='push', amount=0.09, amb='street', dust=8)
C.life('c2', t0, t1); surge('#jg', t0 + 0.05, 0.4); surge('#cf', at('cafezinho') - 0.1, 0.3)
C.tween('#jg', {'x': 0}, {'x': -70, 'duration': 0.5, 'ease': 'back.out(2)'}, at('cafezinho') + 0.3)
C.sfx(t0 + 0.35, 'kick', 0.6); C.sfx(at('anda'), 'cough', 0.6)
nome_pill('O JEGUE', 'FOGUETE', t0 + 0.05, at('só anda'), 280, 130, 'bell')
cen(tilt('SÓ ANDA DEPOIS...', 88, '#fff'), at('só anda'), at('do cafezinho'), 300, rot=-4, sound='buzz')
cen(tilt('DO CAFEZINHO!', 110), at('do cafezinho'), t1, 320, rot=5, sound='sparkle')

# fusos
t0, t1 = t1, at('pro extremo')
rel = [pos(relogio(h, c), x, y, f'rl{k}') for k, (h, c, x, y) in enumerate(((11, '#fff6e0', 40, 560), (12, '#ffd23f', 415, 470), (13, '#8fd0c0', 790, 560)))]
C.scene(t0, t1, bg_estrada('sunset'), rel + [pos(jegue(0.95), 520, 1320, 'jg2'), char('c3', 'creuza', 300, 1880, 1.0, 'hug', 'laugh'), pos(pao(1.9), 150, 1520, 'pf')], cam='panL', amb='street', dust=10)
C.life('c3', t0, t1, bob=16); bal('#jg2', t0, t1, -14, 0.3)
for k in range(3): surge(f'#rl{k}', t0 + 0.1 + 0.2 * k, 0.3); gira(f'#rl{k}', t0 + 0.5, t1, 8, 0.25, '50% 50%'); C.sfx(t0 + 0.12 + 0.2 * k, 'tick', 0.7)
cen(tilt('FUSO ATRÁS DE FUSO', 86, '#fff'), at('cruzam'), at('que almoçam'), 300, rot=-3, sound='glitch')
contador(['1º ALMOÇO', '2º ALMOÇO', '3º ALMOÇO'], at('almoçam'), t1, at('três') + 0.15, 'MESMO DIA', 280, 110, 'coin')

# extremo norte
t0, t1 = t1, at('ela pega')
C.scene(t0, t1, bg_monte(), [char('c4', 'creuza', 330, 1880, 0.95, 'point', 'happy'), pos(carta(0.9), 660, 1420, 'ct2')], cam='push', amount=0.1, amb='street', dust=10)
C.life('c4', t0, t1); bal('#ct2', t0, t1, -24, 0.4)
nome_pill('VIDA REAL: EXTREMO NORTE', 'MONTE CABURAÍ', at('que na vida'), at('e não'), 280, 100, 'chime')
cen(tilt('NÃO É O OIAPOQUE!', 90), at('e não'), t1, 320, rot=-5, sound='stamp')

# avião, canoa, cabra
t0, t1 = t1, at('lá em cima')
C.scene(t0, t1, bg_monte(), [pos(aviao(1.1), 0, 420, 'av'), f'<div id="cn" style="position:absolute;left:0;top:0">{char("c5", "creuza", 330, 1640, 0.78, "up", "laugh")}{pos(canoa(1.0), 40, 1540)}</div>', pos(cabra(1.15), 640, 1260, 'cb')], cam='panR', amb='waves', dust=8, trans='cut')
C.life('c5', t0, t1, bob=12); bal('#cn', t0, t1, -18, 0.35)
C.tween('#av', {'x': -520}, {'x': 1150, 'duration': 1.6, 'ease': 'none'}, at('avião') - 0.2); C.sfx(at('avião'), 'swish', 0.8)
C.tween('#cn', {'x': -800}, {'x': 0, 'duration': 0.6, 'ease': 'power3.out'}, at('canoa') - 0.2)
surge('#cb', at('a cabra') - 0.1, 0.35); quica('cb', at('a cabra') + 0.35, t1, 50, 0.26)
cen(tilt('AVIÃO!', 120, '#fff'), at('avião'), at('canoa'), 260, rot=-5, sound='whistle')
cen(tilt('CANOA!', 120), at('canoa'), at('e carona'), 280, rot=4, sound='boing')
nome_pill('CARONA COM A CABRA', 'SHEILA', at('e carona'), t1, 280, 140, 'bell')

# Carnaval em plena Páscoa
t0, t1 = t1, at('porque o aviso')
ovos = [pos(ovo(c, 1.3), x, y, f'ov{k}') for k, (c, x, y) in enumerate((('#4a9be8', 40, 1560), ('#2fbf71', 850, 1620), ('#e8483a', 930, 1470)))]
C.scene(t0, t1, bg_folia(), [CN.figurantes('fo', 1520, 10, 46, 91, ['#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2']), char('g1', 'genivaldo', 540, 1900, 1.08, 'cheer', 'laugh'), pos(mascara(0.9), 40, 780, 'ms')] + ovos + [confete('cv', t0, t1, 30)], cam='push', amount=0.09, amb='stadium')
C.life('g1', t0, t1, bob=24); bal('#fo', t0, t1, -34, 0.24); gira('#ms', t0, t1, 14, 0.3, '50% 50%')
for k in range(3): surge(f'#ov{k}', at('páscoa') + 0.14 * k - 0.1, 0.3)
C.sfx(t0 + 0.1, 'drumroll', 0.7)
nome_pill('LÁ NO TOPO DO MAPA', 'SEU GENIVALDO', at('o seu'), at('carnaval'), 280, 100, 'bell')
cen(tilt('CARNAVAL', 130), at('carnaval'), at('em plena'), 290, rot=-6, sound='cheer')
cen(tilt('EM PLENA PÁSCOA!', 92, '#fff'), at('em plena'), t1, 310, rot=4, sound='wrong')

# o aviso na estrada
t0, t1 = t1, at('e você')
C.scene(t0, t1, bg_estrada('night'), [pos(jegue(1.1), 430, 1300, 'jg3'), pos(carta(1.6), 120, 1120, 'av2'), pos(cafe(1.2), 120, 1640, 'cf2'), char('c6', 'creuza', 300, 1960, 0.8, 'hang', 'sleepy')], cam='push', amount=0.1, amb='room', dust=14, dust_col='#cfe0ff')
C.life('c6', t0, t1); bal('#av2', t0, t1, -20, 0.6)
cen(pillv('AVISO DO FIM DA FESTA', 'A CAMINHO', 120), t0 + 0.1, t1, 280, sound='notif')
for k in range(3):
    cen(tilt('z' * (k + 1), 70 + 14 * k, '#fff'), at('continua') + 0.22 * k, t1, 760 - 90 * k, anim='up', sound=None)
C.sfx(at('continua'), 'bird', 0.4); C.sfx(at('estrada'), 'horn', 0.5)

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffd23f', '#1f8a4c'), [confete('q', t0, t2, 16), char('q1', 'creuza', 540, 2040, 1.36, 'point', 'happy')], cam='push', amount=0.08, amb='street')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('DONA CREUZA', 'Mais Brasil ou entrega no mesmo mês?', '#1f4fa0', 56), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
C.add(card(mapa(150), 'BRASIL', 'em dobro'), at('mais brasil'), t2, x=60, y=540, rot=-7, sound='boing')
C.add(card(carta(0.95), 'ENTREGA', 'no mesmo mês'), at('a encomenda'), t2, x=750, y=540, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('o jegue'), 'day'), (at('o jegue'), at('pro extremo'), 'comedy'), (at('pro extremo'), at('lá em cima'), 'epic'), (at('lá em cima'), TOTAL, 'comedy')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (   # enxuto: só o que não repete um som de rótulo/transição vizinho
    ('e se', 'bell', .7), ('seu território', 'drumroll', .4), ('chega', 'riser', .5), ('rússia', 'applause', .4),
    ('professor', 'click', .6), ('teto', 'glitch', .5), ('altamira', 'bird', .5), ('cartão', 'sparkle', .5),
    ('seguinte', 'buzz', .5), ('jegue', 'dog', .4), ('foguete', 'swish', .7), ('tantos', 'tick', .7), ('dia', 'bell', .5),
    ('monte', 'whistle', .5), ('oiapoque', 'boing', .6), ('sheila', 'chicken', .4), ('genivaldo', 'whistle', .7),
    ('páscoa', 'chime', .6), ('estrada', 'tick', .6), ('pra viajar', 'swish', .6), ('mesmo mês', 'cheer', .7))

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

enxuga_sfx()
F.main(C, MUSIC)
