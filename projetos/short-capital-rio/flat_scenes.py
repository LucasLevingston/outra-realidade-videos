"""Short #119: E se a capital do Brasil ainda fosse o Rio de Janeiro? (2D flat, engine/py/flat2d.py + motion.py).
Fatos reais (lugares, 1960, 1950) misturados com personagens fictícios (Jurandir, Pitoco, Dona Celeste, Seu Tião). Nenhum político é desenhado."""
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

# ---------- desenhos do Rio
def P_(d, fill, sw=6, extra=''): return f'<path d="{d}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'
def L_(d, col=OL, sw=6, extra=''): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'
def C2(x, y, r, fill, sw=6): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def ceu(c1, c2, sol=(880, 320), lua=False):
    g = F.gid('rj')
    b = f'<defs>{F.grad(g, c1, c2)}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/><circle cx="{sol[0]}" cy="{sol[1]}" r="82" fill="#fff0b0"/>'
    for x, y in ((190, 520), (700, 640)):
        b += f'<g transform="translate({x},{y})" fill="#fff" opacity=".9"><ellipse rx="92" ry="40"/><ellipse cx="62" cy="-22" rx="62" ry="44"/><ellipse cx="-64" cy="6" rx="54" ry="30"/></g>'
    return b
def morros():
    """Corcovado com o Cristo (esquerda) e Pão de Açúcar com bondinho (direita)"""
    b = P_('M-60,1220 Q80,1120 170,860 Q200,790 235,830 Q300,1000 520,1220Z', '#3f8f5e')
    b += L_('M203,800 V735', '#f4f0e8', 16) + L_('M160,757 H246', '#f4f0e8', 13) + C2(203, 726, 11, '#f4f0e8', 4)
    b += P_('M520,1220 Q560,1080 650,1050 Q720,1045 760,1220Z', '#4f9a66')
    b += P_('M700,1220 C750,1100 770,800 870,780 C970,795 960,1090 1140,1220Z', '#6f8f78')
    b += L_('M800,900 q20,120 -10,250 M890,850 q35,140 25,300', '#557060', 9) + L_('M640,1052 L870,780', OL, 4)
    b += f'<g transform="translate(748,925)">{L_("M0,-22 V0", OL, 5)}<rect x="-34" y="0" width="68" height="42" rx="14" fill="#ffd23f" stroke="{OL}" stroke-width="5"/><rect x="-22" y="8" width="44" height="14" fill="#bfe8ff"/></g>'
    return b
def mar(y=1200, fim=1500):
    b = f'<rect x="-10" y="{y}" width="1100" height="{fim - y}" fill="#2f9fc4" stroke="{OL}" stroke-width="5"/>'
    b += ''.join(L_(f'M{x},{yy} q30,-22 60,0 t60,0', '#dff6ff', 8) for x, yy in ((40, y + 60), (420, y + 120), (800, y + 55), (180, y + 195), (660, y + 210)))
    b += P_('M620,1250 h150 l-26,46 h-98Z', '#e8483a') + P_('M690,1240 V1120 L770,1232Z', '#fff')
    return b
def calcadao(y=1500):
    """areia e o calçadão de ondas preto e branco de Copacabana"""
    b = f'<rect x="-10" y="{y - 90}" width="1100" height="100" fill="#f2d79a" stroke="{OL}" stroke-width="5"/>'
    b += f'<rect x="-10" y="{y}" width="1100" height="{H - y}" fill="#f4f0e8" stroke="{OL}" stroke-width="6"/>'
    for k in range(6):
        yy = y + 30 + k * 78
        b += L_(f'M-60,{yy} ' + 'q70,-58 140,0 t140,0 ' * 5, '#2a2840', 34)
    return b
def guarda_sol(x, y, c1, s=1.0):
    return (L_(f'M{x},{y} V{y - 170 * s}', '#f4f0e8', 12) + P_(f'M{x - 110 * s},{y - 160 * s} Q{x},{y - 290 * s} {x + 110 * s},{y - 160 * s}Z', c1)
            + P_(f'M{x - 40 * s},{y - 162 * s} Q{x},{y - 290 * s} {x + 40 * s},{y - 162 * s}Z', '#fff6e0', 4))
def bg_rio(mode='day'):
    c = {'day': ('#62c8f2', '#d6f4fb'), 'sunset': ('#f0785a', '#ffd79a')}[mode]
    b = ceu(*c) + morros() + mar() + calcadao()
    b += guarda_sol(90, 1430, '#e8483a') + guarda_sol(990, 1425, '#4a9be8') + guarda_sol(330, 1420, '#2fbf71', .6)
    b += CN.bandeirinhas(150, cores=('#2fbf71', '#ffd23f', '#1f4fa0', '#ffffff'), sag=40)
    return F.svg(b + CN.tag('rua'))
def palmeira(x, y=1520, h=820):
    b = L_(f'M{x},{y} V{y - h}', OL, 44) + L_(f'M{x},{y} V{y - h}', '#b59a6a', 30) + ''.join(L_(f'M{x - 15},{yy} h30', '#8a7450', 5) for yy in range(y - h + 40, y - 20, 58))
    for dx, dy in ((-150, 60), (-105, -60), (-5, -110), (100, -65), (155, 55)):
        d = f'M{x},{y - h} q{dx * .55},{dy - 70} {dx},{dy}'
        b += L_(d, OL, 36) + L_(d, '#2f9e56', 22)
    return b
def bg_catete():
    """fachada neoclássica do Palácio do Catete, com as águias no telhado"""
    b = ceu('#7fd0f5', '#e6f7fd', (140, 290)) + f'<rect x="90" y="760" width="900" height="760" fill="#e9b9a0" stroke="{OL}" stroke-width="8"/>'
    for y in (760, 1010, 1270): b += f'<rect x="66" y="{y - 26}" width="948" height="40" rx="6" fill="#fff6e6" stroke="{OL}" stroke-width="6"/>'
    for x in (130, 300, 470, 640, 810):
        for y in (810, 1060):
            b += P_(f'M{x},{y + 170} V{y + 50} Q{x + 65},{y - 25} {x + 130},{y + 50} V{y + 170}Z', '#7fb8d8') + L_(f'M{x + 65},{y + 14} V{y + 170}', '#fff6e6', 8)
            b += L_(f'M{x - 8},{y + 182} h146 M{x + 5},{y + 150} v30 M{x + 45},{y + 150} v30 M{x + 85},{y + 150} v30 M{x + 125},{y + 150} v30', OL, 5)
        b += f'<rect x="{x + 15}" y="1320" width="100" height="200" rx="48" fill="#6a4632" stroke="{OL}" stroke-width="6"/>'
    for x in (190, 370, 540, 710, 890):
        b += P_(f'M{x},{706} q-70,-66 -96,-18 q44,-6 62,34 l-8,22 h84 l-8,-22 q18,-40 62,-34 q-26,-48 -96,18Z', '#8a86a8', 5) + C2(x, 676, 17, '#8a86a8', 5)
    b += f'<rect x="250" y="540" width="580" height="86" rx="18" fill="#22306a" stroke="{OL}" stroke-width="7"/>' + txt(540, 600, 42, 'PALÁCIO DO CATETE', '#ffd23f')
    b += f'<rect x="-10" y="1520" width="1100" height="400" fill="#cfc6b8" stroke="{OL}" stroke-width="6"/>' + ''.join(L_(f'M{x},1530 l-70,390', '#aaa090', 4) for x in range(0, 1300, 150))
    return F.svg(b + palmeira(20, 1540, 900) + palmeira(1060, 1540, 860) + CN.tag('rua'))
def bg_arcos():
    """Arcos da Lapa (aqueduto branco em duas fileiras) com o casario da Lapa"""
    b = ceu('#6ccbf5', '#fdeecb', (900, 290))
    b += P_('M-40,1000 Q220,780 520,930 T1120,860 V1300 H-40Z', '#5a9e68')
    for k, (x, y, c) in enumerate(((40, 800, '#ff9a86'), (200, 760, '#ffd36a'), (360, 840, '#8fd0c0'), (700, 790, '#f2a6c4'), (880, 740, '#9db8ff'))):
        b += f'<rect x="{x}" y="{y}" width="140" height="190" fill="{c}" stroke="{OL}" stroke-width="5"/>' + P_(f'M{x - 12},{y} L{x + 70},{y - 60} L{x + 152},{y}Z', '#c9704a', 5) + f'<rect x="{x + 45}" y="{y + 50}" width="50" height="60" fill="#fff" stroke="{OL}" stroke-width="4"/>'
    b += f'<rect x="-20" y="1010" width="1120" height="520" fill="#f4f0e8" stroke="{OL}" stroke-width="8"/>'
    for x in range(10, 1080, 190): b += P_(f'M{x},1250 V1140 Q{x + 75},1040 {x + 150},1140 V1250Z', '#8fd4ee') + P_(f'M{x},1530 V1380 Q{x + 75},1260 {x + 150},1380 V1530Z', '#b9a88a')
    b += f'<rect x="-30" y="982" width="1140" height="42" fill="#e2dccb" stroke="{OL}" stroke-width="7"/><rect x="-30" y="1258" width="1140" height="36" fill="#e2dccb" stroke="{OL}" stroke-width="6"/>'
    b += f'<rect x="-10" y="1525" width="1100" height="400" fill="#8a8698" stroke="{OL}" stroke-width="6"/>' + ''.join(L_(f'M{x},{y} h70', '#f4f0e8', 10) for y in (1660, 1810) for x in range(20, W, 190))
    return F.svg(b + CN.tag('rua'))
def bondinho():
    b = f'<rect x="30" y="50" width="420" height="160" rx="26" fill="#ffd23f" stroke="{OL}" stroke-width="8"/><rect x="14" y="26" width="452" height="44" rx="20" fill="#e8a020" stroke="{OL}" stroke-width="7"/>'
    b += ''.join(f'<rect x="{x}" y="82" width="70" height="70" rx="8" fill="#bfe8ff" stroke="{OL}" stroke-width="5"/>' for x in (56, 154, 252, 350))
    rng = __import__('numpy').random.default_rng(3)
    b += ''.join(f'<svg x="{x}" y="84" width="70" height="66" viewBox="-35 -30 70 66">{CN.pessoa(0, 0, 20, rng, CN.CORES[k])}</svg>' for k, x in enumerate((56, 252, 350)))
    b += txt(240, 195, 34, 'SANTA TERESA') + C2(110, 222, 24, '#22213a') + C2(370, 222, 24, '#22213a') + L_('M240,26 L300,-30', OL, 8)
    return f'<svg viewBox="0 -40 480 290" width="480" height="290" style="display:block;overflow:visible">{b}</svg>'
def mico(pasta=True, s=1.0):
    """Pitoco: mico-estrela com tufos brancos e a pasta de documentos"""
    b = L_('M95,215 Q10,240 20,150 Q28,95 75,115', OL, 34) + L_('M95,215 Q10,240 20,150 Q28,95 75,115', '#8a7a6a', 22)
    b += ''.join(L_(d, OL, 8) for d in ('M24,192 l22,-10', 'M20,150 l24,4', 'M40,112 l12,20'))
    b += f'<ellipse cx="135" cy="185" rx="55" ry="68" fill="#8a7a6a" stroke="{OL}" stroke-width="7"/><ellipse cx="142" cy="198" rx="30" ry="42" fill="#c9b79a"/>'
    b += L_('M110,235 L85,280 M165,235 L195,280', OL, 24) + L_('M110,235 L85,280 M165,235 L195,280', '#8a7a6a', 13)
    for q in (-1, 1): b += P_(f'M{140 + q * 45},75 l{q * 55},-35 l{-q * 8},28 l{q * 26},8 l{-q * 30},14 l{q * 10},24 l{-q * 52},-8Z', '#fff', 5)
    b += C2(140, 90, 58, '#6a5a4e', 7) + f'<ellipse cx="140" cy="103" rx="40" ry="36" fill="#e8d4b8"/>' + P_('M128,48 h24 l-12,26Z', '#fff', 3)
    b += C2(122, 94, 12, '#fff', 4) + C2(158, 94, 12, '#fff', 4) + C2(124, 95, 6, OL, 0) + C2(156, 95, 6, OL, 0) + L_('M122,118 Q140,140 160,118', OL, 6) + C2(140, 109, 6, '#3a2a2a', 0)
    if pasta:
        b += L_('M168,165 Q210,160 228,185', OL, 22) + L_('M168,165 Q210,160 228,185', '#8a7a6a', 12)
        b += f'<rect x="196" y="175" width="110" height="82" rx="10" fill="#7a4a2a" stroke="{OL}" stroke-width="7"/>' + L_('M230,175 v-18 h40 v18', OL, 8) + txt(251, 228, 22, 'SIGILOSO', '#ffd23f')
    return f'<svg viewBox="0 0 320 300" width="{320 * s:.0f}" height="{300 * s:.0f}" style="display:block;overflow:visible">{b}</svg>'
def galao(txt_, col, s=1.0):
    b = P_('M30,60 Q30,30 80,30 Q130,30 130,60 V230 Q130,255 80,255 Q30,255 30,230Z', col, 7) + f'<rect x="55" y="8" width="50" height="28" rx="8" fill="#c9c9d6" stroke="{OL}" stroke-width="6"/>'
    b += L_('M30,90 h100 M30,200 h100', '#fff', 7) + txt(80, 155, 34, txt_, '#fff') + L_('M118,235 h34 v18', OL, 9) + L_('M30,60 Q-6,130 30,225', OL, 9)
    return f'<svg viewBox="-10 0 180 265" width="{180 * s:.0f}" height="{265 * s:.0f}" style="display:block;overflow:visible">{b}</svg>'
def saco_biscoito():
    b = P_('M20,30 L40,18 L60,32 L80,18 L100,32 L120,20 L134,30 L144,200 H12Z', '#fff6e0', 6) + f'<rect x="18" y="70" width="120" height="50" fill="#2fbf71" stroke="{OL}" stroke-width="5"/>' + txt(78, 104, 24, 'POLVILHO', '#fff')
    b += ''.join(f'<circle cx="{x}" cy="{y}" r="17" fill="none" stroke="#e8a848" stroke-width="12"/>' for x, y in ((55, 158), (100, 170)))
    return f'<svg viewBox="0 0 156 210" width="170" height="228" style="display:block">{b}</svg>'
def folhinha(ano):
    return (f'<svg viewBox="0 0 300 320" width="360" height="384" style="display:block">{rect(10,30,280,280,"#fff",26,9)}{rect(10,30,280,86,"#e8483a",26,9)}'
            f'{L_("M80,10 v50 M220,10 v50", OL, 16)}{txt(150,92,42,"ABRIL","#fff")}{txt(150,235,96,ano)}</svg>')
def mapa_brasilia():
    """planta em forma de avião, a lápis, na prancheta"""
    b = rect(10, 10, 560, 400, '#bfe0f5', 24, 9) + L_('M290,60 V360', '#1f4fa0', 26) + L_('M70,250 Q290,90 510,250', '#1f4fa0', 26)
    b += ''.join(L_(f'M{x},{y} h40', '#fff', 8) for x, y in ((130, 310), (400, 320), (100, 110), (420, 100))) + txt(150, 385, 34, 'PROJETO: BRASÍLIA', '#1f4fa0', 'start')
    return f'<svg viewBox="0 0 580 420" width="660" height="478" style="display:block">{b}</svg>'
def bg_tiradentes():
    b = ceu('#8fc8f0', '#f6e8c8', (900, 300))
    b += P_('M340,720 Q350,440 540,420 Q730,440 740,720Z', '#c9b896', 8) + L_('M540,420 V360', OL, 12) + C2(540, 352, 18, '#ffd23f', 5)
    b += f'<rect x="60" y="720" width="960" height="800" fill="#e8d6b4" stroke="{OL}" stroke-width="8"/>' + P_('M200,760 L540,620 L880,760Z', '#f4e8cc', 8) + f'<rect x="180" y="760" width="720" height="92" fill="#f4e8cc" stroke="{OL}" stroke-width="7"/>' + txt(540, 824, 44, 'PALÁCIO TIRADENTES')
    for x in range(215, 900, 124): b += f'<rect x="{x}" y="870" width="54" height="500" fill="#fff6e6" stroke="{OL}" stroke-width="6"/><rect x="{x - 12}" y="852" width="78" height="26" fill="#fff6e6" stroke="{OL}" stroke-width="5"/>'
    for k in range(4): b += f'<rect x="{120 - k * 30}" y="{1370 + k * 42}" width="{840 + k * 60}" height="42" fill="#cfc0a0" stroke="{OL}" stroke-width="5"/>'
    b += f'<rect x="-10" y="1538" width="1100" height="382" fill="#b9b2a8" stroke="{OL}" stroke-width="5"/>'
    return F.svg(b + palmeira(10, 1560, 600) + palmeira(1070, 1560, 620) + CN.tag('rua'))
def bg_gabinete():
    b = f'<rect width="{W}" height="{H}" fill="#e9c9a0"/>' + ''.join(L_(f'M{x},0 V1400', '#d8b488', 26) for x in range(30, W, 150))
    b += rect(150, 470, 780, 640, '#7fd0f5', 20, 12)
    b += f'<svg x="160" y="480" width="760" height="620" viewBox="0 560 1080 880">{ceu("#62c8f2", "#d6f4fb")}{morros()}{mar(1200, 1460)}</svg>'
    b += L_('M540,470 V1110 M150,790 H930', '#8a5a3c', 18) + rect(150, 470, 780, 640, 'none', 20, 14)
    for x, c in ((60, '#2fa050'), (940, '#2fa050')): b += P_(f'M{x},430 q70,300 0,700 h110 q-60,-400 0,-700Z', c)
    b += rect(-10, 1500, 1100, 420, '#8a5a3c')
    for x in (30, 790): b += ''.join(rect(x + (k % 2) * 14, 1460 - k * 42, 230, 40, '#f4f0e8', 6, 5) for k in range(6 if x < 100 else 4))
    return F.svg(b + CN.tag('interior'))
def mesa():
    b = rect(0, 30, 1100, 70, '#a26b45', 16, 8) + rect(50, 100, 1000, 330, '#8a5a3c', 10, 8) + rect(120, 150, 380, 220, '#a26b45', 10) + rect(600, 150, 380, 220, '#a26b45', 10)
    return f'<svg viewBox="0 0 1100 430" width="1100" height="430" style="display:block">{b}</svg>'
def carimbo():
    b = C2(75, 40, 34, '#7a4a2a') + P_('M55,62 h40 l14,70 h-68Z', '#a26b45') + rect(14, 132, 122, 48, '#e8483a', 8, 7)
    return f'<svg viewBox="0 0 150 190" width="150" height="190" style="display:block">{b}</svg>'
def folha(t=''):
    return f'<svg viewBox="0 0 150 190" width="150" height="190" style="display:block">{rect(8,8,134,174,"#fff",8,6)}' + ''.join(L_(f'M28,{y} h94', '#9a96a8', 7) for y in (40, 66, 92, 118)) + (f'<g transform="rotate(-18 75 145)">{rect(22,126,106,38,"none",8,5)}{txt(75,154,22,t,"#e8483a")}</g>' if t else '') + '</svg>'
def ventilador(fid):
    pas = ''.join(f'<ellipse cx="100" cy="60" rx="26" ry="46" fill="#bfe8ff" stroke="{OL}" stroke-width="5" transform="rotate({a} 100 100)"/>' for a in (0, 120, 240))
    return (f'<svg viewBox="0 0 200 330" width="240" height="396" style="display:block;overflow:visible">{L_("M100,185 V300", OL, 18)}{rect(45,295,110,28,"#8a86a8",12)}{C2(100,100,94,"#ffffff55",8)}'
            f'<g id="{fid}">{pas}</g>{C2(100,100,18,"#e8483a")}</svg>')
def bg_cerrado():
    b = ceu('#8fd0f5', '#ffe2a8', (180, 320))
    # o que "podia ter sido": contorno pontilhado do Congresso e da Esplanada
    g = 'stroke="#1f4fa0" stroke-width="14" stroke-dasharray="26 22" fill="none" stroke-linecap="round"'
    b += f'<g id="fantasma" opacity=".95"><path d="M470,1150 V760 H530 V1150 M555,1150 V760 H615 V1150" {g}/><path d="M250,1110 Q340,990 440,1110Z M645,1040 Q740,1180 845,1040Z M200,1150 H900" {g}/></g>'
    b += P_('M-40,1180 Q260,1110 560,1170 T1120,1140 V1920 H-40Z', '#c9a24e') + P_('M-40,1450 Q300,1390 700,1460 T1120,1430 V1920 H-40Z', '#b9643c')
    for x, y, s in ((90, 1290, 1.0), (990, 1250, 1.15), (800, 1190, .6), (300, 1180, .55)):
        d = f'M{x},{y} q{-30 * s},{-90 * s} {10 * s},{-150 * s} q{30 * s},{-40 * s} {-20 * s},{-110 * s} M{x + 6 * s},{y - 130 * s} q{60 * s},{-20 * s} {70 * s},{-90 * s}'
        b += L_(d, OL, int(34 * s)) + L_(d, '#8a5a3c', int(20 * s))
        for dx, dy in ((-10, -265), (80, -235), (30, -285)): b += f'<ellipse cx="{x + dx * s}" cy="{y + dy * s}" rx="{80 * s}" ry="{46 * s}" fill="#5a9e56" stroke="{OL}" stroke-width="6"/>'
    b += rect(60, 1330, 250, 170, '#e9c9a0', 6) + P_('M40,1340 L185,1230 L330,1340Z', '#c9704a') + rect(150, 1400, 70, 100, '#7a5138', 4)
    b += ''.join(L_(f'M{x},{y} l-12,-34 M{x},{y} v-42 M{x},{y} l14,-32', '#7a8a3a', 7) for x, y in ((420, 1480), (980, 1520), (640, 1420), (40, 1620)))
    return F.svg(b + CN.tag('campo'))
def pintinhos(y=1800):
    return ''.join(CN.galinha(x, y + dy, s) for x, dy, s in ((110, 0, 1.7), (870, 30, 1.9), (990, -130, 1.2), (330, 70, 1.4)))

def chapeu_palha():
    return f'<svg viewBox="0 0 340 130" width="340" height="130" style="display:block">{P_("M10,100 Q170,140 330,100 Q300,80 250,78 Q240,10 170,10 Q100,10 90,78 Q40,80 10,100Z", "#e8c15a", 7)}{L_("M92,70 Q170,92 248,70", "#8a3a2e", 16)}</svg>'

F.CAST['jurandir'] = dict(skin='c', hair='short', hc='#2a1a16', shirt='#ff8a2a', pants='#f4f0e8', shoe='#4a9be8', bone='#ff8a2a', bigode=True, roupa='manga', sobr='grossa', boca='sorrisao')
F.CAST['celeste'] = dict(skin='b', hair='bob', hc='#b9b4c4', shirt='#8f6cc9', pants='#5a4688', shoe='#ff8fb8', roupa='vestido', estampa='flores', cilios=True, rugas=True, brinco='perola', batom='#c8304a')
F.CAST['tiao'] = dict(skin='c', hair='calvo', hc='#d8d4e0', shirt='#4a9be8', pants='#6a4a3a', shoe='#3a2616', estampa='listras', cor2='#dff0ff', bigode=True, rugas=True, roupa='manga')

def mate(p, x, y, s=1.0):
    """Jurandir com os dois galões a tiracolo"""
    return [char(p, 'jurandir', x, y, s, 'hip', 'laugh'), pos(galao('MATE', '#e8a020', s), x - int(245 * s), y - int(430 * s), p + 'g1'), pos(galao('LIMÃO', '#2fbf71', s), x + int(75 * s), y - int(430 * s), p + 'g2')]

def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    C.scene(t0, t1, bg_rio('day'), mate(p + 'j', 540, 1880, 1.05), cam='push', amount=0.08, whoosh=not first, amb='waves', dust=8)
    C.life(p + 'j', t0, t1); gira(f'#{p}jg1', t0, t1, 4, 0.45, '50% 0%'); gira(f'#{p}jg2', t0, t1, 4, 0.45, '50% 0%')
    cen(tilt('E SE A CAPITAL', 106, '#fff'), t0 if first else t0 + 0.05, t1, 290, rot=-4, sound='pop' if first else None)
    cen(tilt('AINDA FOSSE O RIO?', 98), at('ainda') if first else t0 + 0.1, t1, 450, rot=4, sound='sparkle' if first else None)

# 1 GANCHO
t1 = at('em mil')
gancho(0, t1); C.sfx(0.0, 'riser', 0.45); C.flash(at('rio'))

# 1960: a mudança cancelada (fato real de cabeça para baixo)
t0, t1 = t1, at('e o jurandir')
C.scene(t0, t1, F.bg_navy('#2a2f66'), [pos(mapa_brasilia(), 210, 1030, 'mp'), pos(folhinha('1960'), 360, 1450, 'fo')], cam='push', amount=0.08, amb='room', dust=8)
surge('#fo', t0 + 0.1); gira('#fo', t0 + 0.4, t1, 4, 0.5, '50% 0%'); surge('#mp', at('a mudança'), 0.35)
cen(pillv('O ANO ERA', '1960', 150), t0 + 0.15, at('seria'), 280, sound='bell')
cen('<div class="stamp">CANCELADA!</div>', at('cancelada'), t1, 560, anim='stamp', rot=-9, sound='stamp', vol=1.0)
C.sfx(at('cancelada') + 0.1, 'wrong', 0.7)

# Jurandir abastece o Catete
t0, t1 = t1, at('toda reunião')
C.scene(t0, t1, bg_catete(), mate('cj', 560, 1900, 1.05) + [CN.figurantes('cf', 1500, 4, 36, 33, ['#22306a', '#3a3a4e', '#f4f0e8'], bracos=False, x0=10, x1=280)], cam='push', amount=0.08, amb='street', dust=8)
C.life('cj', t0, t1, bob=14); gira('#cjg1', t0, t1, 7, 0.3, '50% 0%'); gira('#cjg2', t0, t1, 7, 0.3, '50% 0%')
cen(pillv('MATE DO', 'JURANDIR', 100), t0 + 0.05, at('o palácio'), 280, sound='pop')
cen(tilt('MATE NO PALÁCIO!', 100, '#fff'), at('o palácio'), at('com dois'), 340, rot=-4, sound='chime')
cen(pillv('ENTREGA', '2 GALÕES', 130), at('dois'), t1, 280, sound='ting')
C.sfx(at('dois'), 'thud', 0.6); C.sfx(at('galões'), 'coin', 0.8)

# gabinete em confusão: o mico aparece
t0, t1 = t1, at('pelos arcos')
C.scene(t0, t1, bg_gabinete(), [char('gj', 'jurandir', 250, 1830, 0.9, 'shrug', 'surprise'), char('gc', 'celeste', 850, 1830, 0.9, 'up', 'surprise'), pos(mesa(), -10, 1520, 'ms'),
        pos(saco_biscoito(), 140, 1360, 'sb'), pos(galao('MATE', '#e8a020', .8), 800, 1345, 'gm'), pos(mico(True, 1.15), 360, 1270, 'mk')], cam='push', amount=0.1, amb='room', dust=8)
C.life('gj', t0, t1, bob=10); C.life('gc', t0, t1, bob=18)
C.tween('#mk', {'y': -900, 'rotation': -40}, {'y': 0, 'rotation': 0, 'duration': 0.5, 'ease': 'bounce.out'}, max(t0 + 0.1, at('um mico') - 0.3))
C.tween('#mk', {'x': 0}, {'x': 900, 'duration': 0.5, 'ease': 'power2.in', 'immediateRender': False}, t1 - 0.5)
C.sfx(at('um mico'), 'boing', 0.9); C.sfx(at('fugir'), 'swish', 0.9)
cen(tilt('CONFUSÃO!', 130, '#ff8a7a'), at('confusão'), at('um mico'), 300, rot=-6, sound='wrong')
cen(pillv('MICO', 'PITOCO', 140), at('pitoco'), t1, 280, sound='ting')
for k, (x, y) in enumerate(((60, 1150), (870, 1100), (480, 1050), (700, 1220))):
    a = at('fugir') + 0.12 * k; C.add(folha(), a, t1, x=x, y=y, anim='pop', rot=-20 + 13 * k, sound='swish' if k == 0 else None)

# fuga pelos Arcos da Lapa com o bondinho
t0, t1 = t1, at('no palácio tiradentes')
C.scene(t0, t1, bg_arcos(), [pos(bondinho(), 0, 750, 'bd'), pos(mico(True, 0.85), 0, 745, 'mk2'), CN.figurantes('af', 1800, 6, 66, 44, ['#e8483a', '#ffd23f', '#4a9be8', '#2fbf71'])], cam='push', amount=0.06, amb='street', dust=8, shake=(at('bondinho'),))
C.tween('#mk2', {'x': -120}, {'x': 840, 'duration': t1 - t0, 'ease': 'none'}, t0)
C.tween('#mk2', {'y': 0}, {'y': -90, 'duration': 0.22, 'repeat': max(1, int((t1 - t0) / 0.22)), 'yoyo': True, 'ease': 'power2.out'}, t0)
C.tween('#bd', {'x': -520}, {'x': 420, 'duration': t1 - t0, 'ease': 'power1.out'}, t0); bal('#bd', t0, t1, -8, 0.15); bal('#af', t0, t1, -26, 0.24)
C.sfx(t0 + 0.1, 'whistle', 0.7); C.sfx(at('documentos'), 'boing', 0.7); C.sfx(at('bondinho'), 'bell', 0.9); C.sfx(at('bondinho') + 0.35, 'crowd', 0.6)
cen(tilt('PEGA O MICO!', 112), at('com a pasta'), at('arcos'), 540, rot=-5, sound='crowd')
cen(pillv('FUGA PELOS', 'ARCOS DA LAPA', 100), at('arcos'), t1, 280, sound='horn')

# Palácio Tiradentes -> Dona Celeste carimbando
t0, t1 = t1, at('a dona celeste')
C.scene(t0, t1, bg_tiradentes(), [CN.figurantes('tf', 1700, 7, 52, 57, ['#22306a', '#f4f0e8', '#e8483a', '#4a9be8'], bracos=False)], cam='panR', amb='street', dust=8)
bal('#tf', t0, t1, -12, 0.35)
cen(tilt('AQUI SE REUNIAM OS DEPUTADOS', 62, '#fff'), at('onde'), t1, 260, rot=-3, sound='chime')
C.sfx(at('tiradentes'), 'applause', 0.55)
t0, t1 = t1, at('no lugar')
C.scene(t0, t1, bg_gabinete(), [char('dc', 'celeste', 540, 1900, 1.12, 'knock', 'happy', props=('sunglasses',)), pos(mesa(), -10, 1520, 'ms2'), pos(folha('APROVADO'), 700, 1420, 'fa'),
        pos(carimbo(), 730, 1150, 'cb'), pos(ventilador('pas'), 40, 1180, 'vt'), pos(f'<svg width="260" height="120" viewBox="0 0 260 120"><ellipse cx="80" cy="60" rx="72" ry="36" fill="#ff8fb8" stroke="{OL}" stroke-width="7"/><ellipse cx="180" cy="64" rx="72" ry="36" fill="#ff8fb8" stroke="{OL}" stroke-width="7"/>{L_("M45,45 L80,70 L115,45 M145,49 L180,74 L215,49", "#fff", 10)}</svg>', 390, 1770, 'ch')], cam='push', amount=0.08, amb='room', dust=8)
C.life('dc', t0, t1)
C.tween('#cb', {'y': 0}, {'y': 100, 'duration': 0.2, 'repeat': max(1, int((t1 - t0) / 0.2)), 'yoyo': True, 'ease': 'power3.in'}, t0)
C.tween('#pas', {'rotation': 0}, {'rotation': 1800, 'svgOrigin': '100 100', 'duration': t1 - t0, 'ease': 'none'}, t0)
C.sfx(at('carimbaria'), 'stamp', 0.9); C.sfx(at('papelada'), 'stamp', 0.8); C.sfx(at('papelada') + 0.4, 'typing', 0.6)
cen(pillv('CARIMBO DA', 'DONA CELESTE', 100), t0 + 0.05, at('de óculos'), 280, sound='pop')
cen(tilt('ÓCULOS ESCUROS', 92), at('óculos'), t1, 290, rot=-5, sound='camera')
cen(tilt('E CHINELO!', 120, '#ff8fb8'), at('chinelo'), t1, 480, rot=5, sound='boing')
surge('#ch', at('chinelo'), 0.3)

# cerrado sem Brasília
t0, t1 = t1, at('e em dia')
C.scene(t0, t1, bg_cerrado(), [char('st', 'tiao', 540, 1860, 1.05, 'wave', 'happy'), pos(chapeu_palha(), 362, 1063, 'cp'), F.svg(pintinhos(1840))], cam='push', amount=0.08, amb='street', dust=12, dust_col='#ffe0a0')
C.life('st', t0, t1, bob=6); bal('#cp', t0, t1, -6, 0.9)
C.tween('#fantasma', {'opacity': 0.95}, {'opacity': 0.25, 'duration': 0.4, 'repeat': max(1, int((t1 - t0) / 0.4)), 'yoyo': True}, t0)
C.sfx(t0 + 0.2, 'bird', 0.8); C.sfx(at('galinhas'), 'chicken', 0.9); C.sfx(at('cerrado'), 'dog', 0.6)
cen(tilt('AQUI SERIA BRASÍLIA', 80, '#fff'), t0 + 0.1, at('o seu tião'), 300, rot=-4, sound='glitch')
cen(pillv('NO CERRADO', 'SEU TIÃO', 130), at('o seu tião'), at('criando'), 280, sound='pop')
cen(tilt('SÓ GALINHA!', 120), at('galinhas'), t1, 310, rot=5, sound='chicken')

# Maracanã (fato real de 1950)
t0, t1 = t1, at('que em mil')
C.scene(t0, t1, bg_estadio('day', ('#2fbf71', '#ffd23f', '#1f4fa0', '#ffffff')), [CN.figurantes('m1', 1560, 9, 52, 61, ['#ffd23f', '#2fbf71', '#f4f0e8']), char('mj', 'jurandir', 300, 1900, 0.95, 'up', 'laugh'), char('mc', 'celeste', 780, 1900, 0.92, 'cheer', 'laugh', props=('sunglasses',))], cam='push', amount=0.09, amb='stadium', dust=10)
C.life('mj', t0, t1, bob=26); C.life('mc', t0, t1, bob=20); bal('#m1', t0, t1, -30, 0.25)
C.sfx(at('todo mundo'), 'whistle', 0.6); C.sfx(at('maracanã'), 'cheer', 0.9)
cen(tilt('SAIU MAIS CEDO!', 92), at('sairia'), at('maracanã') - 0.05, 300, rot=-5, sound='swish')
cen(tilt('MARACANÃ!', 140), at('maracanã'), t1, 290, rot=4, sound='applause')
t0, t1 = t1, at('e você')
C.silence(t0, 0.35)
C.scene(t0, t1, bg_estadio('night', ('#f4f0e8', '#d8d0c0', '#9a96a8', '#c9a877')), [fachos(), CN.figurantes('n1', 1560, 11, 42, 63, ['#f4f0e8', '#c9a877', '#9a96a8']), CN.figurantes('n2', 1800, 7, 64, 64, ['#d8d0c0', '#8a86a8', '#f4f0e8'])], cam='drama', rot=3, amount=0.07, trans='cut', amb='stadium', shake=(at('duzentas'),), dust=18)
C.flash(t0); bal('#n1', t0, t1, -20, 0.28); bal('#n2', t0, t1, -28, 0.25)
cen(pillv('NA COPA DE', '1950', 150), t0 + 0.05, at('quase'), 280, sound='bell')
contador(['40 MIL', '90 MIL', '150 MIL', '200 MIL'], at('quase'), t1, at('mil pessoas'), 'QUASE', 280, 150, 'coin')
cen(tilt('DE VERDADE!', 100, '#fff'), at('pessoas'), t1, 560, rot=-7, sound='stamp')
C.sfx(at('duzentas'), 'crowd', 0.9)

# 3 PERGUNTA FINAL
t0, t2 = t1, TOTAL - 0.45
C.scene(t0, t2, bg_rio('sunset'), mate('qj', 360, 1900, 1.02) + [char('qc', 'celeste', 830, 1900, 0.95, 'point', 'happy', props=('sunglasses',))], cam='push', amount=0.08, amb='waves', dust=10)
C.life('qj', t0, t2); C.life('qc', t0, t2); C.mouth('qj', [w for w in WORDS if t0 <= w[1] < t2])
C.add(bubble('JURANDIR', 'Trabalho ou praia?', '#e8742a', 60), t0 + 0.1, t2, x=110, y=250, anim='up', sound='notif')
C.add(card(folha().replace('width="150" height="190"', 'width="120" height="152"'), 'PAPÉIS', ''), at('despachar'), t2, x=80, y=520, rot=-7, sound='click')
C.add(card(f'<svg width="170" height="170" viewBox="0 0 170 170">{L_("M85,160 V60", OL, 10)}{P_("M10,82 Q18,8 85,8 Q152,8 160,82Z", "#e8483a")}{P_("M58,82 Q62,8 85,8 Q108,8 112,82Z", "#fff6e0", 4)}{L_("M20,162 h130", "#e8a848", 14)}</svg>', 'PRAIA', ''), at('correr'), t2, x=730, y=520, rot=7, sound='pop')
gancho(t2, TOTAL, first=False)

MUSIC = [(0, at('em mil'), 'sport'), (at('em mil'), at('e o jurandir'), 'retro'), (at('e o jurandir'), at('toda reunião'), 'comedy'), (at('toda reunião'), at('no palácio tiradentes'), 'tension'),
         (at('no palácio tiradentes'), at('no lugar'), 'comedy'), (at('no lugar'), at('e em dia'), 'day'), (at('e em dia'), at('e você'), 'epic'), (at('e você'), TOTAL, 'day')]

SUBS = {'mil novecentos e sessenta': '1960', 'mil novecentos e cinquenta': '1950', 'duzentas mil': '200 MIL'}
KEYS = ['BRASIL', 'RIO', '1960', 'CANCELADA', 'JURANDIR', 'MATE', 'CATETE', 'CONFUSÃO', 'MICO', 'PITOCO', 'LAPA', 'TIRADENTES', 'CELESTE', 'CHINELO', 'TIÃO', 'GALINHAS', 'CERRADO', 'MARACANÃ', '1950', '200 MIL', 'PRAIA']

# ---------- efeitos ligados a cada acontecimento
EFEITOS = (
    ('e se', 'bell', .6), ('brasil', 'applause', .5), ('rio', 'cheer', .55), ('brasília', 'click', .6), ('seria', 'buzz', .5), ('vendedor', 'horn', .5), ('copacabana', 'bird', .7),
    ('abasteceria', 'swish', .6), ('catete', 'sparkle', .6), ('toda reunião', 'drumroll', .7), ('chamado', 'bird', .5), ('pasta', 'slam', .7), ('lapa', 'crowd', .5),
    ('no palácio tiradentes', 'bell', .5), ('deputados', 'click', .5), ('dona celeste', 'ting', .6), ('escuros', 'sparkle', .5), ('brasília#2', 'wrong', .45), ('continuaria', 'bird', .6),
    ('no meio', 'chicken', .6), ('decisão', 'whistle', .8), ('lotar', 'drumroll', .6), ('quase', 'riser', .7), ('pessoas', 'cheer', .8),
    ('e você', 'swish', .6), ('vista', 'bird', .7), ('os papéis', 'typing', .5), ('praia', 'cheer', .7))

def enxuga_sfx(folga=0.62):
    """depois do motion: ~1 som por segundo. Ficam as transições e os sons que contam a piada; o que cairia
    a menos de `folga` s de um som mais importante sai (o efeito visual continua)."""
    M.apply()
    historia = {'boing', 'chicken', 'coin', 'whistle', 'horn', 'cheer', 'crowd', 'wrong'}
    enfeite = {'pop', 'thud', 'ting', 'click', 'sparkle', 'swish', 'fx_ring', 'fx_sparkle', 'fx_drop', 'fx_spring', 'fx_slide', 'fx_flip'}
    peso = lambda n: 0 if n in ('fx_whip', 'fx_zoom', 'fx_iris', 'fx_band', 'whoosh', 'stamp') else 1 if n in historia else 3 if n in enfeite else 2
    fica = []
    for t, n, v in sorted(C.sfx_list, key=lambda x: (peso(x[1]), x[0])):
        if not any(abs(t - u) < (0.45 if peso(n) == 0 == peso(m) else folga) for u, m, _ in fica): fica.append((t, n, v))
    C.sfx_list[:] = sorted(fica)

legenda(SUBS, KEYS)
for quando, nome_, vol in EFEITOS:
    q, n = (quando.split('#') + ['1'])[:2]
    assert nome_ in __import__('longaudio').sfx_lib(), nome_
    C.sfx(max(0.0, at(q, int(n)) - 0.04), nome_, vol)
enxuga_sfx()
F.main(C, MUSIC)
