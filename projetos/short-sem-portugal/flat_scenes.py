"""Short #120: E se o Brasil nunca tivesse sido colonizado por Portugal? (2D flat, engine/py/flat2d.py). Caricaturas cartoon fictícias."""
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
F.CAST['jaciara'] = dict(skin='#b9784c', hair='liso_longo', hc='#1a1418', hs='#4a3540', shirt='#e8702a', pants='#2f5560', shoe='#f4f0e8', roupa='manga', brinco='argola', earrings=True, cilios=True, batom='#a83a48', rosto='oval', sobr='fina')
F.CAST['pierre'] = dict(skin='#f4cfae', hair='short', hc='#3a2616', shirt='#f4f0e8', pants='#2a2a4a', shoe='#1d1a26', bone='#22306a', estampa='listras', cor2='#1f4fa0', bigode=True, roupa='manga', rosto='fino')
F.CAST['hans'] = dict(skin='#f7d7b8', hair='topete', hc='#e8c15a', shirt='#ff8a2a', pants='#3c5a8a', shoe='#6a4632', sardas=True, roupa='polo', rosto='quadrado', iris='#3a7ab8')
F.CAST['joaquim'] = dict(skin='#e8b48a', hair='calvo', hc='#2a1c18', shirt='#4a9be8', pants='#8a7a5a', shoe='#1d1a26', bigode=True, glasses=True, roupa='polo', rosto='cheio', larg=1.12, rugas=True)

# ---------- objetos locais
def rede_moto(s=1.0):
    r = (f'<svg viewBox="0 0 640 420" width="{640*s:.0f}" height="{420*s:.0f}" style="display:block;overflow:visible">'
         f'<path d="M50,330 V60 M590,330 V60" stroke="{OL}" stroke-width="28" stroke-linecap="round"/><path d="M50,330 V60 M590,330 V60" stroke="#a26b45" stroke-width="15" stroke-linecap="round"/>'
         f'<path d="M50,90 Q320,330 590,90 Q320,430 50,90Z" fill="#e8483a" stroke="{OL}" stroke-width="9"/>'
         f'<path d="M80,126 Q320,352 560,126" fill="none" stroke="#ffd23f" stroke-width="16"/><path d="M104,156 Q320,378 536,156" fill="none" stroke="#2fbf71" stroke-width="12"/>'
         + ''.join(f'<path d="M{x},{y} l-4,42" stroke="#fff4d6" stroke-width="7" stroke-linecap="round"/>' for x, y in ((150, 232), (215, 264), (280, 283), (350, 285), (420, 268), (485, 236)))
         + rect(30, 330, 580, 44, '#1f4fa0', 20, 8) + rect(530, 262, 90, 74, '#8a86a8', 14, 7) + f'<path d="M620,285 h26 v-30" fill="none" stroke="{OL}" stroke-width="12"/>'
         + ''.join(f'<circle cx="{x}" cy="385" r="34" fill="#22213a" stroke="{OL}" stroke-width="8"/><circle cx="{x}" cy="385" r="12" fill="#c9c9d6"/>' for x in (110, 530)))
    return r + '</svg>'
def capivara(s=1.0, farda=True):
    out = (f'<svg viewBox="0 0 420 520" width="{420*s:.0f}" height="{520*s:.0f}" style="display:block;overflow:visible">'
            f'<ellipse cx="210" cy="500" rx="170" ry="18" fill="#14101c" opacity=".18"/>'
            f'<path d="M80,500 Q40,300 130,240 L290,240 Q380,300 340,500Z" fill="#a8713f" stroke="{OL}" stroke-width="9"/><ellipse cx="210" cy="410" rx="80" ry="76" fill="#c99562"/>'
            f'<path d="M150,490 h-44 M270,490 h44" stroke="{OL}" stroke-width="30" stroke-linecap="round"/>'
            f'<ellipse cx="120" cy="80" rx="28" ry="36" fill="#8a5a32" stroke="{OL}" stroke-width="8"/><ellipse cx="300" cy="80" rx="28" ry="36" fill="#8a5a32" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M95,120 Q100,70 210,70 Q320,70 325,120 L335,230 Q330,295 210,295 Q90,295 85,230Z" fill="#b87f4a" stroke="{OL}" stroke-width="9"/>'
            f'<ellipse cx="210" cy="238" rx="84" ry="54" fill="#d2a472" stroke="{OL}" stroke-width="6"/><ellipse cx="210" cy="208" rx="34" ry="19" fill="#4a2e20"/>'
            f'<circle cx="197" cy="206" r="6" fill="{OL}"/><circle cx="223" cy="206" r="6" fill="{OL}"/><path d="M210,227 v22 M180,252 q15,16 30,-3 q15,19 30,3" fill="none" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M130,148 q22,-12 44,0 M246,148 q22,-12 44,0" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/><path d="M140,160 q12,8 24,0 M256,160 q12,8 24,0" fill="none" stroke="{OL}" stroke-width="6"/>'
            '')
    if farda:
        out += (f'<path d="M115,88 Q130,10 210,8 Q290,10 305,88Z" fill="#22306a" stroke="{OL}" stroke-width="8"/>' + rect(95, 82, 230, 24, '#141c44', 10, 7) + f'<circle cx="210" cy="48" r="18" fill="#ffd23f" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M150,296 L210,360 L270,296" fill="none" stroke="#e8483a" stroke-width="10"/>' + rect(168, 355, 84, 100, '#fff', 10, 6) + txt(210, 392, 24, 'FISCAL') + txt(210, 432, 22, 'BOLOTA', '#e8483a'))
    return out + '</svg>'
def carimbo(): return f'<svg viewBox="0 0 180 200" width="180" height="200" style="display:block"><circle cx="90" cy="38" r="30" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/>{rect(70,60,40,70,"#8a5a3c",8)}{rect(20,128,140,44,"#c8304a",10,7)}</svg>'
def passaporte(): return f'<svg viewBox="0 0 220 280" width="220" height="280" style="display:block">{rect(8,8,204,264,"#7a1f3a",18,8)}{txt(110,70,28,"PASSAPORTE","#ffd23f")}<circle cx="110" cy="150" r="50" fill="none" stroke="#ffd23f" stroke-width="7"/><path d="M60,150 h100 M110,100 q-44,50 0,100 q44,-50 0,-100" fill="none" stroke="#ffd23f" stroke-width="5"/></svg>'
def pipoca(s=1.0):
    return (f'<svg viewBox="0 0 180 230" width="{180*s:.0f}" height="{230*s:.0f}" style="display:block;overflow:visible">'
            + ''.join(f'<circle cx="{x}" cy="{y}" r="27" fill="#fff4c8" stroke="{OL}" stroke-width="6"/>' for x, y in ((45, 70), (90, 42), (135, 70), (68, 80), (112, 80)))
            + f'<path d="M20,85 H160 L140,220 H40Z" fill="#e8483a" stroke="{OL}" stroke-width="8"/><path d="M55,90 L65,215 M90,90 V215 M125,90 L115,215" stroke="#fff" stroke-width="16"/></svg>')
def guardachuva(c, s=1.0):
    return (f'<svg viewBox="0 0 240 240" width="{240*s:.0f}" height="{240*s:.0f}" style="display:block;overflow:visible"><path d="M120,100 V200 q0,26 -28,20" fill="none" stroke="{OL}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M14,110 Q30,18 120,18 Q210,18 226,110 q-26,-22 -53,0 q-26,-22 -53,0 q-26,-22 -53,0 q-26,-22 -53,0Z" fill="{c}" stroke="{OL}" stroke-width="8"/></svg>')
def chuva(sid, t0, t1, n=34):
    out = ''
    for k in range(n):
        x = (k * 197 + 23) % 1070; y = (k * 331) % 1500
        out += f'<div id="{sid}g{k}" style="position:absolute;left:{x}px;top:{y}px;width:6px;height:44px;border-radius:4px;background:#d8f2ff;opacity:.75;rotate:12deg"></div>'
        C.tween(f'#{sid}g{k}', {'y': -260, 'x': 40}, {'y': 260, 'x': -40, 'duration': 0.55, 'repeat': max(1, int((t1 - t0) / 0.55)), 'ease': 'none'}, max(0, t0 - 0.2 + (k % 5) * 0.05))
    return out

# ---------- cenários locais
def arv(x, y, s):
    return (f'<path d="M{x},{y} q-6,-{90*s:.0f} 8,-{190*s:.0f}" stroke="{OL}" stroke-width="{34*s:.0f}" fill="none"/><path d="M{x},{y} q-6,-{90*s:.0f} 8,-{190*s:.0f}" stroke="#8a5a3c" stroke-width="{20*s:.0f}" fill="none"/>'
            + ''.join(f'<circle cx="{x+dx*s:.0f}" cy="{y-(230+dy)*s:.0f}" r="{r*s:.0f}" fill="{c}" stroke="{OL}" stroke-width="6"/>' for dx, dy, r, c in ((-62, -16, 66, '#2f9e56'), (68, -8, 62, '#2f9e56'), (4, 44, 84, '#3fae66'))))
def bg_cidade_verde(mode='day'):
    s1, s2 = {'day': ('#6ccbf5', '#e8fbe8'), 'sunset': ('#f58a6a', '#ffd79a')}[mode]; g = F.gid('cv')
    b = f'<defs>{F.grad(g, s1, s2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="880" cy="300" r="82" fill="#fff0b0"/>'
    b += f'<path d="M-40,1120 Q200,900 480,1040 T1120,960 L1120,1520 L-40,1520Z" fill="#6ab87a" stroke="{OL}" stroke-width="5"/>'
    for k, (x, w, top) in enumerate(((-30, 250, 880), (260, 200, 720), (520, 230, 940), (790, 310, 780))):
        c = ('#f2b272', '#8fd0c0', '#f6d79a', '#e8917a')[k]
        b += rect(x, top, w, 1500 - top, c, 30)
        b += ''.join(rect(x + 26 + j * 68, y, 44, 60, '#c6eefc', 10, 4) for y in range(top + 60, 1360, 120) for j in range(int((w - 30) // 68)))
        b += ''.join(f'<circle cx="{x + 24 + j * 48}" cy="{top - 6 - (j % 2) * 16}" r="34" fill="#3fae66" stroke="{OL}" stroke-width="5"/>' for j in range(int(w // 48)))
    b += arv(70, 1510, 1.1) + arv(1020, 1510, 1.2) + rect(-10, 1500, 1100, 420, '#c9a877') + f'<path d="M-10,1640 H1100" stroke="#fff4d6" stroke-width="14" stroke-dasharray="70 60"/>'
    return F.svg(b + CN.bandeirinhas(800, cores=('#ffd23f', '#e8483a', '#2fbf71'), sag=34, n=16) + CN.tag('rua'))
def bg_porto(placa_='PORTO'):
    g = F.gid('pt')
    b = f'<defs>{F.grad(g, "#7fd0f5", "#fdeecb")}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="170" cy="300" r="80" fill="#fff0b0"/>'
    b += rect(-10, 1000, 1100, 360, '#3a9ad0') + ''.join(f'<path d="M{x},{y} q30,-20 60,0 t60,0" fill="none" stroke="#fff" stroke-width="9" opacity=".7"/>' for x, y in ((60, 1080), (420, 1160), (760, 1100), (240, 1260), (880, 1280)))
    for x, y, s in ((120, 1000, 1.0), (760, 1040, .75)):
        b += (f'<g transform="translate({x},{y}) scale({s})"><path d="M-60,0 H260 L220,70 H-20Z" fill="#8a5a3c" stroke="{OL}" stroke-width="8"/><path d="M100,0 V-240" stroke="{OL}" stroke-width="12"/>'
              f'<path d="M106,-230 Q240,-140 106,-40Z M94,-210 Q-20,-130 94,-50Z" fill="#fff6e0" stroke="{OL}" stroke-width="7"/></g>')
    b += rect(330, 560, 420, 110, '#fff', 20, 8) + txt(540, 640, 64, placa_, '#22306a') + f'<path d="M370,670 V1000 M710,670 V1000" stroke="{OL}" stroke-width="16"/>'
    b += rect(-10, 1360, 1100, 560, '#b98a62') + ''.join(f'<path d="M-10,{y} H1100" stroke="{OL}" stroke-width="5" opacity=".4"/>' for y in range(1430, 1900, 80))
    b += ''.join(rect(x, 1300, 44, 130, '#6a4632', 14) for x in (20, 500, 1020)) + rect(880, 1430, 170, 150, '#c98f5e', 8) + rect(40, 1560, 150, 130, '#c98f5e', 8)
    return F.svg(b + CN.tag('ceu'))
def bg_rio():
    g = F.gid('ri')
    b = f'<defs>{F.grad(g, "#4a6a9a", "#a8c8d8")}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>'
    b += ''.join(f'<g transform="translate({x},{y})"><ellipse rx="150" ry="62" fill="#8a9ab8"/><ellipse cx="100" cy="-30" rx="100" ry="66" fill="#8a9ab8"/><ellipse cx="-110" cy="6" rx="90" ry="46" fill="#8a9ab8"/></g>' for x, y in ((200, 330), (760, 420)))
    b += ''.join(arv(x, 1200, s) for x, s in ((60, 1.3), (250, .9), (470, 1.15), (700, .95), (900, 1.25), (1060, .9)))
    b += rect(-10, 1180, 1100, 330, '#4aa87a') + rect(-10, 1500, 1100, 420, '#3a8ab0') + ''.join(f'<path d="M{x},{y} q30,-18 60,0 t60,0" fill="none" stroke="#fff" stroke-width="9" opacity=".65"/>' for x, y in ((60, 1580), (500, 1690), (820, 1600), (240, 1800)))
    return F.svg(b + CN.tag('ceu'))
def bg_padoca():
    b = F.svg(rect(250, 700, 580, 130, '#22306a', 20, 8) + txt(540, 788, 58, 'PADARIA NOVA', '#ffd23f') + ''.join(f'<path d="M{x},830 h82 v46 q-41,34 -82,0Z" fill="{"#e8483a" if i % 2 else "#fff6e0"}" stroke="{OL}" stroke-width="5"/>' for i, x in enumerate(range(246, 820, 82))))
    return bg_cidade_verde('sunset') + b

SUBS = {}
KEYS = ['BRASIL', 'PORTUGAL', 'CENTENAS', 'LEGENDA', 'JACIARA', 'REDE', 'INDÍGENA', 'MOTOR', 'BOLOTA', 'CAPIVARA', 'SONECA', 'FRANCESES', 'PIPOCA', 'TUPI', 'HOLANDESES', 'HANS', 'MOLHAR', 'PORTUGUÊS', 'PADARIA', 'PÃO']
nome_pill = lambda label, v, a, b, y=280, s=110, snd='ting': cen(pillv(label, v, s), a, b, y, sound=snd)

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, F.bg_sunburst('#ffd23f', '#1f8a4c'), [pos(bandeira_br(440), 320, 640, p + 'f'), confete(p, t0, t1), char(p + 'n', 'jaciara', 540, 1960, 1.14, 'shrug', 'surprise')], cam='push', amount=0.07, whoosh=not first, amb='street')
    C.life(p + 'n', t0, t1); gira('#' + p + 'f', t0, t1, 5, 0.6, '0% 50%')
    cen(tilt('E SE O BRASIL', 112, '#fff'), t0 if first else t0 + 0.05, t1, 270, rot=-4, sound='pop' if first else None)
    cen(tilt('SEM PORTUGAL?', 108), at('nunca') if first else t0 + 0.1, t1, 440, rot=4, sound='stamp' if first else None)

# 1 GANCHO
t1 = at('numa')
gancho(0, t1); C.sfx(0.0, 'riser', 0.5); C.flash(at('portugal'))

# centenas de línguas
t0, t1 = t1, at('jaciara')
C.scene(t0, t1, bg_cidade_verde(), [CN.figurantes('b1', 1560, 8, 46, 31, ['#e8483a', '#ffd23f', '#4a9be8', '#2fbf71']), char('l1', 'p2', 260, 1900, 0.95, 'wave', 'laugh'), char('l2', 'vo', 810, 1900, 0.95, 'wave', 'happy')], cam='panL', amb='street', dust=10)
C.life('l1', t0, t1); C.life('l2', t0, t1); bal('#b1', t0, t1, -16, 0.3)
nome_pill('AQUI SE FALA', 'CENTENAS DE LÍNGUAS', at('fala'), at('e até'), 270, 80)
cen(bubble('VIZINHO', 'Bom dia!', '#2fa86a', 70, 520), at('bom dia'), t1, 330, sound='notif')
cen(tilt('[LEGENDA: bom dia]', 64, '#fff'), at('com legenda'), t1, 600, rot=-3, sound='typing')

# Jaciara e a rede com motor
t0, t1 = t1, at('coloca')
C.scene(t0, t1, bg_cidade_verde('sunset'), [pos(rede_moto(1.25), 140, 1180, 'rm'), char('j1', 'jaciara', 540, 1900, 0.98, 'hip', 'happy')], cam='push', amount=0.09, amb='street', dust=10)
C.life('j1', t0, t1); surge('#rm', at('a rede'), 0.35)
nome_pill('ENGENHEIRA DE MANAUS', 'JACIARA', t0 + 0.05, at('a rede'), 270, 130, 'bell')
cen(tilt('REDE DE DORMIR', 100, '#fff'), at('a rede'), at('invenção'), 300, rot=-4, sound='boing')
nome_pill('VIDA REAL', 'INVENÇÃO INDÍGENA', at('invenção'), t1, 270, 92, 'chime')

t0, t1 = t1, at('no porto')
C.scene(t0, t1, bg_cidade_verde(), [CN.figurantes('m0', 1420, 9, 40, 44, ['#4a9be8', '#ef6fa2', '#ffb347']), f'<div id="veic" style="position:absolute;left:0;top:0">{char("j2", "jaciara", 500, 1620, 0.8, "up", "laugh")}{pos(rede_moto(1.15), 130, 1270)}</div>'], cam='push', amount=0.06, amb='street', dust=8, shake=(at('motor') + 0.05,))
C.life('j2', t0, t1, bob=14); bal('#m0', t0, t1, -20, 0.28)
C.tween('#veic', {'x': -900}, {'x': 0, 'duration': 0.8, 'ease': 'power3.out'}, t0)
C.tween('#veic', {'y': 0}, {'y': -16, 'duration': 0.16, 'repeat': max(1, int((t1 - t0) / 0.16)), 'yoyo': True}, t0)
C.sfx(t0 + 0.05, 'horn', 0.8); C.sfx(at('motor') + 0.3, 'swish', 0.8)
cen(tilt('COM MOTOR!', 130), at('motor'), at('o transporte'), 300, rot=-6, sound='slam')
contador(['12', '480', '9 MIL', '1 MILHÃO'], at('o transporte'), t1, at('do país'), 'PESSOAS NA FILA DA REDE', 270, 120, 'tick')

# Capitã Bolota
t0, t1 = t1, at('os franceses')
C.scene(t0, t1, bg_porto(), [pos(capivara(1.35), 250, 1050, 'cp'), pos(passaporte(), 60, 1500, 'ps'), pos(carimbo(), 830, 1300, 'cr')], cam='push', amount=0.09, amb='waves', dust=8, trans='cut', shake=(at('carimba') + 0.12,))
surge('#cp', t0 + 0.05, 0.4); gira('#cp', t0 + 0.6, t1, 2.5, 0.7); surge('#ps', at('só carimba'), 0.3)
C.tween('#cr', {'y': -180}, {'y': 90, 'x': -600, 'duration': 0.22, 'ease': 'power3.in'}, at('carimba') - 0.1)
C.sfx(at('carimba') + 0.1, 'stamp', 1.0)
nome_pill('CHEFE DO PORTO', 'CAPITÃ BOLOTA', at('a capitã'), at('que só'), 270, 100, 'bell')
cen(tilt('CARIMBO SÓ', 100), at('só carimba'), at('depois'), 300, rot=-4, sound=None)
cen(tilt('DEPOIS DA SONECA', 80, '#fff'), at('depois'), t1, 300, rot=4, sound='pop')
for k in range(3):
    cen(tilt('z' * (k + 1), 70 + 14 * k, '#fff'), at('soneca') + 0.18 * k, t1, 760 - 90 * k, anim='up', sound=None)

# franceses
t0, t1 = t1, at('os holandeses')
C.scene(t0, t1, bg_porto('FILA'), [CN.figurantes('f0', 1430, 7, 46, 55, ['#2fbf71', '#ffd23f', '#e8483a']), char('pi', 'pierre', 310, 1900, 1.02, 'phone', 'worried'), char('fj', 'jaciara', 800, 1900, 0.95, 'point', 'happy', flip=True), pos(pipoca(1.3), 450, 1520, 'pp')], cam='panR', amb='street', dust=8)
C.life('pi', t0, t1); C.life('fj', t0, t1); bal('#f0', t0, t1, -14, 0.4); surge('#pp', at('pipoca') - 0.05, 0.35); quica('pp', at('pipoca') + 0.35, t1, 40, 0.3)
nome_pill('VIDA REAL', 'JÁ TENTARAM FICAR', at('que na vida'), at('voltam'), 270, 90, 'chime')
cen(tilt('DE NOVO?!', 120), at('voltam'), at('o pierre'), 300, rot=-6, sound='wrong')
nome_pill('SENHA DO PIERRE', 'Nº 8.432', at('o pierre'), at('palavra que'), 270, 120, 'notif')
cen(bubble('PIERRE', 'Pi... po... ca?', '#1f4fa0', 64, 640), at('provar'), at('palavra que'), 560, sound='pop')
nome_pill('PALAVRA QUE VEM DO', 'TUPI', at('palavra que'), t1, 270, 150, 'sparkle')

# holandeses
t0, t1 = t1, at('até um')
u = [pos(guardachuva(c, 1.0), x, y, f'gc{k}') for k, (c, x, y) in enumerate((('#ff8a2a', 30, 700), ('#4a9be8', 800, 660), ('#ef6fa2', 760, 960)))]
C.scene(t0, t1, bg_rio(), u + [char('ha', 'hans', 300, 1800, 0.98, 'cheer', 'happy'), pos(capivara(0.72, False), 620, 1370, 'c2'), pos(capivara(0.45, False), 870, 1600, 'c3'), chuva('ch', t0, t1)], cam='push', amount=0.08, amb='rain')
C.life('ha', t0, t1); bal('#c2', at('gosta'), t1, -50, 0.25); bal('#c3', at('gosta') + 0.1, t1, -40, 0.22)
for k in range(3): surge(f'#gc{k}', at('guarda-chuva') + 0.15 * k - 0.1, 0.3); gira(f'#gc{k}', at('guarda-chuva') + 0.4, t1, 9, 0.5, '50% 80%')
C.sfx(t0 + 0.1, 'thunder', 0.5)
nome_pill('VIDA REAL', 'TAMBÉM TENTARAM', at('que também'), at('mandam'), 270, 90, 'chime')
nome_pill('PROMOÇÃO DO HANS', 'GUARDA-CHUVA', at('mandam'), at('mas capivara'), 270, 100, 'cash')
cen(tilt('VENDAS: ZERO', 100, '#ff9a86'), at('mas capivara'), at('gosta'), 320, rot=-5, sound='buzz')
cen(tilt('CAPIVARA AMA ÁGUA!', 80), at('gosta'), t1, 320, rot=5, sound='cheer')

# turista português
t0, t1 = t1, at('e você')
C.scene(t0, t1, bg_padoca(), [CN.figurantes('pv', 1500, 10, 46, 66, ['#e8483a', '#ffd23f', '#4a9be8', '#2fbf71']), char('jo', 'joaquim', 330, 1900, 1.0, 'hug', 'happy'), char('jc', 'jaciara', 800, 1900, 0.92, 'cheer', 'laugh'), pos(pao(1.8), 390, 1500, 'p1'), confete('pd', at('aprova'), t1, 22)], cam='push', amount=0.09, amb='street', dust=10)
C.life('jo', t0, t1); C.life('jc', t0, t1, bob=18); bal('#pv', at('aprova'), t1, -30, 0.24); surge('#p1', at('padaria'), 0.35)
nome_pill('TURISTA', 'SEU JOAQUIM', t0 + 0.2, at('pede'), 270, 100, 'bell')
cen(bubble('SEU JOAQUIM', 'Com licença, posso?', '#1f4fa0', 56, 760), at('pede'), at('e todo mundo'), 290, sound='pop')
cen(tilt('APROVADO!', 130, '#7fe0a0'), at('aprova'), at('porque'), 320, rot=-6, sound='applause')
cen(tilt('PÃO QUENTINHO!', 100), at('pão quentinho'), t1, 320, rot=4, sound='sparkle')

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, F.bg_sunburst('#ffd23f', '#1f4fa0'), [confete('q', t0, t2, 16), char('q1', 'jaciara', 540, 2040, 1.36, 'point', 'happy')], cam='push', amount=0.08, amb='street')
C.life('q1', t0, t2); C.mouth('q1', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('JACIARA', 'Rede com motor ou carimbo da capivara?', '#c8304a', 56), t0 + 0.15, t2, x=110, y=230, anim='up', sound='notif')
C.add(card(rede_moto(0.34), 'REDE', 'com motor'), at('de rede'), t2, x=60, y=540, rot=-7, sound='boing')
C.add(card(capivara(0.3), 'CARIMBO', 'da Bolota'), at('o carimbo'), t2, x=750, y=540, rot=7, sound='stamp')
gancho(t2, TOTAL, first=False)
MUSIC = [(0, at('numa'), 'mystery'), (at('numa'), at('no porto'), 'day'), (at('no porto'), at('até um'), 'comedy'), (at('até um'), TOTAL, 'day')]

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (   # enxuto: só o que não repete um som de rótulo/transição vizinho
    ('e se', 'bell', .7), ('sido', 'drumroll', .5), ('centenas', 'crowd', .6), ('até o bom', 'dog', .5),
    ('manda', 'whistle', .7), ('fiscal', 'camera', .7), ('soneca', 'boing', .6), ('tupi', 'applause', .5),
    ('molhar', 'applause', .6), ('padaria', 'bell', .6), ('recusa', 'pop', .6), ('da capivara', 'cheer', .7))

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    C.sfx(max(0.0, at(quando) - 0.04), nome_, vol)

def enxuga_sfx():
    """depois do motion: tira som que dobra outro no mesmo instante (o efeito visual fica)"""
    M.apply()
    fica = []
    for t, n, v in sorted(C.sfx_list, key=lambda x: (x[1].startswith('fx_') or x[1] in ('thud', 'pop'), x[0])):   # sons do projeto primeiro
        jan = {'fx_ring': 0.3, 'fx_sparkle': 0.3, 'thud': 0.1, 'pop': 0.1, 'fx_spring': 0.5, 'fx_slide': 0.5, 'fx_drop': 0.5, 'fx_flip': 0.5}.get(n, 0)
        if not any(abs(t - u) < jan for u, _, _ in fica): fica.append((t, n, v))
    C.sfx_list[:] = sorted(fica)

enxuga_sfx()
F.main(C, MUSIC)
