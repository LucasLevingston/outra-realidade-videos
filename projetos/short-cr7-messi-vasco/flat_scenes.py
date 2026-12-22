"""Short #110: E se CR7 e Messi tivessem jogado juntos no Vasco? — modo 2D flat (engine/py/flat2d.py).
Protagonista: Jurema, roupeira do clube; os craques são 'sete' e 'argd' (cartoons genéricos, camisa preta lisa, números 7 e 10).
A legenda sai do ROTEIRO (script/short.txt) alinhado por difflib aos tempos de audio/words.json; as cenas só usam essas palavras."""
import os, sys, json, re, unicodedata, difflib
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
import cenario as CN
from flat2d import esc, OL, W, H

# ================================================================ roteiro alinhado aos tempos do words.json
fold = lambda w: re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if unicodedata.category(c) != 'Mn'))
PARS = [p.split() for p in open(os.path.join(PROJ, 'script', 'short.txt'), encoding='utf-8').read().strip().split('\n\n')]
SCRIPT = [(w, k) for k, p in enumerate(PARS) for w in p]          # (palavra do roteiro, parágrafo)
ASR = [w for w in json.load(open(os.path.join(PROJ, 'audio', 'words.json'), encoding='utf-8'))['short'] if fold(w[0])]

def align():
    """Cada palavra do ROTEIRO recebe o tempo do words.json. O que o Whisper errou (algarismo, palavra grudada ou trocada)
    reparte o intervalo falado proporcionalmente ao tamanho das palavras."""
    a = [fold(w) for w, _ in SCRIPT]; b = [fold(w[0]) for w in ASR]; out = [None] * len(a)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal':
            for d in range(i2 - i1): out[i1 + d] = [ASR[j1 + d][1], ASR[j1 + d][2]]
        elif tag == 'replace':
            t0, t1 = ASR[j1][1], ASR[j2 - 1][2]
            tot = sum(len(a[i]) + 1 for i in range(i1, i2)); c = 0
            for i in range(i1, i2):
                n = len(a[i]) + 1; out[i] = [t0 + (t1 - t0) * c / tot, t0 + (t1 - t0) * (c + n) / tot]; c += n
    i = 0
    while i < len(out):                                            # palavra que o Whisper engoliu: divide o vão entre as vizinhas
        if out[i] is None:
            j = i
            while j < len(out) and out[j] is None: j += 1
            t0 = out[i - 1][1] if i else 0.0
            t1 = out[j][0] if j < len(out) else ASR[-1][2]
            t1 = max(t1, t0 + 0.08 * (j - i))
            for k in range(i, j): out[k] = [t0 + (t1 - t0) * (k - i) / (j - i), t0 + (t1 - t0) * (k - i + 1) / (j - i)]
            i = j
        else: i += 1
    return [(w, round(o[0], 3), round(o[1], 3), k) for (w, k), o in zip(SCRIPT, out)]
WORDS = align()
END = WORDS[-1][2]; TOTAL = round(END + 0.62, 2)
C = F.Comp(PROJ, TOTAL)
def _nid(p='e'):                                                   # ids do motor com prefixo próprio: 's2' de cena nunca bate com 's2' de personagem
    C.n += 1; return f'q{p}{C.n}'
C.nid = _nid
_seen = {}; _tween0 = C.tween
def _tween(sel, frm, to, t):
    """2º movimento do mesmo objeto em diante não pode aplicar o estado inicial antes da hora"""
    if _seen.setdefault(sel, set()) & set(frm): to = dict(to, immediateRender=False)
    _seen[sel] |= set(frm); _tween0(sel, frm, to, t)
C.tween = _tween

def T(par, word=None, n=1):
    """início da n-ésima ocorrência da palavra no parágrafo `par` do roteiro (sem palavra: início do parágrafo)"""
    ws = [w for w in WORDS if w[3] == par]
    if word is None: return ws[0][1]
    return [w for w in ws if fold(w[0]) == fold(word)][n - 1][1]
def cut(par, word=None, n=1): return T(par, word, n) - 0.08

def captions(pats, keys):
    pats = [(p.split(), r) for p, r in pats]; cap = []; i = 0
    while i < len(WORDS):
        for p, r in pats:
            if [fold(w[0]) for w in WORDS[i:i + len(p)]] == [fold(x) for x in p]:
                cap.append((r, WORDS[i][1], WORDS[i + len(p) - 1][2])); i += len(p); break
        else:
            cap.append((WORDS[i][0].strip(',.'), WORDS[i][1], WORDS[i][2])); i += 1
    C.caption(cap, keys, y=830)

# ================================================================ personagens: número na camisa e avental (só deste projeto)
def ch(cid, who, x, y, s=1.0, pose='hang', face='happy', num=None, apron=None, **k):
    o = F.char(cid, who, x, y, s, pose, face, **k)
    # o GSAP + transform-box:fill-box joga os olhos para fora do rosto na piscada: tira o CSS e define a origem pelo próprio GSAP
    o = re.sub(r' style="transform-box:fill-box;transform-origin:50% \d+%"', '', o)
    C.tl.append(f'gsap.set("#{cid}-eyes",{{transformOrigin:"50% 50%"}});gsap.set("#{cid}-h",{{transformOrigin:"50% 90%"}});')
    ins = ''
    if num is not None:
        dark = F.CAST[who]['shirt'] in ('#1d1a26', '#2a2a3a')
        ins += f'<text x="0" y="-270" font-family="Pop" font-size="104" text-anchor="middle" fill="{"#f4f0e8" if dark else OL}">{num}</text>'
    if apron:
        ins += f'<path d="M-62,-372 L62,-372 L84,-190 L-84,-190Z" fill="{apron}" stroke="{OL}" stroke-width="7"/><rect x="-36" y="-290" width="72" height="50" rx="10" fill="none" stroke="{OL}" stroke-width="6"/>'
    return o.replace(f'<g id="{cid}-h"', ins + f'<g id="{cid}-h"', 1)

# ================================================================ textos com tamanho automático (nunca passam da tela)
def fit(text, size, maxw=900, k=0.66): return int(min(size, maxw / (k * max(1, len(text)))))
def centered(): C.els[-1] = C.els[-1].replace('style="', 'style="left:540px;translate:-50% 0;', 1)
def tilt(text, t, t1, y, x=None, size=76, col='#ffd23f', rot=-5, sound='pop', vol=0.5, maxw=900, anim='pop'):
    i = C.add(f'<div class="tilt" style="font-size:{fit(text, size, maxw)}px;color:{col}">{esc(text)}</div>', t, t1, x=x, y=y, rot=rot, sound=sound, vol=vol, anim=anim)
    if x is None: centered()
    return i
def pill(label, value, t, t1, y, size=90, sound='ting', vol=0.7, col='#3ee08a'):
    i = C.add(f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:{fit(value, size, 840)}px;color:{col}"><span class="l">{esc(label)}</span>{esc(value)}</div>', t, t1, x=None, y=y, sound=sound, vol=vol)
    centered(); return i
def card(svg_, title, t, t1, x, y, rot=-6, sound='pop', sub='', vol=0.7):
    return C.add(f'<div class="card">{svg_}<div>{esc(title)}</div>' + (f'<div class="s" style="color:#2fa86a">{esc(sub)}</div>' if sub else '') + '</div>', t, t1, x=x, y=y, rot=rot, sound=sound, vol=vol)
def clock(txt, t, t1, y, x=None, size=140):
    C.add(f'<div style="background:#22213a;color:#fff;border:8px solid #f4f0e8;border-radius:36px;font-size:{size}px;line-height:1.25;padding:0 46px;white-space:nowrap;box-shadow:0 10px 0 rgba(20,16,28,.3)">{txt}</div>', t, t1, x=x, y=y, sound='tick')
    if x is None: centered()
def bubble(name, text, t, t1, y=330, col='#3a8dde', size=60):
    C.add(f'<div class="bubble" style="position:relative;left:0;translate:none;font-size:{size}px;width:860px"><div class="tag" style="background:{col}">{esc(name)}</div>{esc(text)}<div class="tail"></div></div>', t, t1, x=110, y=y, anim='up', sound='pop')
def counter(label, n, t, t1, y, step, size=100, sound='tick', unit=''):
    """pílula que conta 1..n, um passo a cada `step` s, e fica no valor final"""
    for k in range(1, n + 1):
        a = t + (k - 1) * step; b = t1 if k == n else t + k * step
        C.add(f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:{size}px"><span class="l">{esc(label)}</span>{k}{esc(unit)}</div>', a, b, x=None, y=y, anim='pop' if k in (1, n) else 'none', sound=sound, vol=0.5); centered()

# ================================================================ objetos (SVG próprio, sem marca)
def sv(w, h, body, s=1.0): return f'<svg viewBox="0 0 {w} {h}" width="{w * s:.0f}" height="{h * s:.0f}" style="overflow:visible;display:block">{body}</svg>'
def obj(id_, svg_, x, y): return f'<div id="{id_}" style="position:absolute;left:{x}px;top:{y}px">{svg_}</div>'
def ball(s=1.0):
    return sv(120, 120, f'<circle cx="60" cy="60" r="54" fill="#fff" stroke="{OL}" stroke-width="7"/><path d="M60,38 L81,53 L73,78 L47,78 L39,53Z" fill="{OL}"/>'
              + ''.join(f'<path d="{d}" stroke="{OL}" stroke-width="6" fill="none"/>' for d in ('M60,38 L60,10', 'M81,53 L108,44', 'M73,78 L90,102', 'M47,78 L30,102', 'M39,53 L12,44'))
              + '<path d="M22,40 Q34,18 56,12" stroke="#fff" stroke-width="6" fill="none" opacity=".8"/>', s)
def shirt(num, col='#1d1a26', s=1.0):
    fg = '#f4f0e8' if col == '#1d1a26' else OL
    return sv(220, 220, f'<path d="M70,16 Q110,44 150,16 L212,58 L184,104 L164,92 L164,208 L56,208 L56,92 L36,104 L8,58Z" fill="{col}" stroke="{OL if col != "#1d1a26" else "#6b6878"}" stroke-width="8" stroke-linejoin="round"/>'
              f'<text x="110" y="158" font-family="Pop" font-size="92" text-anchor="middle" fill="{fg}">{num}</text>', s)
def goal(s=1.0):
    net = ''.join(f'<line x1="{x}" y1="20" x2="{x}" y2="330" stroke="#fff" stroke-width="4" opacity=".7"/>' for x in range(50, 690, 40)) + ''.join(f'<line x1="20" y1="{y}" x2="700" y2="{y}" stroke="#fff" stroke-width="4" opacity=".7"/>' for y in range(50, 330, 40))
    return sv(720, 340, f'{net}<path d="M20,336 L20,20 L700,20 L700,336" fill="none" stroke="{OL}" stroke-width="30" stroke-linejoin="round"/><path d="M20,336 L20,20 L700,20 L700,336" fill="none" stroke="#fff" stroke-width="17" stroke-linejoin="round"/>', s)
def trophy(s=1.0):
    return sv(240, 280, f'<path d="M60,50 Q-10,50 20,110 Q36,142 78,140 M180,50 Q250,50 220,110 Q204,142 162,140" fill="none" stroke="{OL}" stroke-width="24"/><path d="M60,50 Q-10,50 20,110 Q36,142 78,140 M180,50 Q250,50 220,110 Q204,142 162,140" fill="none" stroke="#ffd23f" stroke-width="11"/>'
              f'<path d="M54,20 L186,20 Q190,170 120,186 Q50,170 54,20Z" fill="#ffd23f" stroke="{OL}" stroke-width="8"/><path d="M76,38 Q74,120 104,156" fill="none" stroke="#fff" stroke-width="10" opacity=".7" stroke-linecap="round"/>'
              f'<rect x="104" y="182" width="32" height="44" fill="#e8a82e" stroke="{OL}" stroke-width="7"/><rect x="62" y="224" width="116" height="40" rx="8" fill="#8a5a3c" stroke="{OL}" stroke-width="8"/>', s)
def note(col='#ffd23f', s=1.0):
    return sv(90, 110, f'<path d="M34,88 L34,20 L80,10 L80,76" fill="none" stroke="{OL}" stroke-width="20" stroke-linejoin="round"/><path d="M34,88 L34,20 L80,10 L80,76" fill="none" stroke="{col}" stroke-width="9" stroke-linejoin="round"/>'
              f'<ellipse cx="22" cy="90" rx="19" ry="15" fill="{col}" stroke="{OL}" stroke-width="6"/><ellipse cx="68" cy="78" rx="19" ry="15" fill="{col}" stroke="{OL}" stroke-width="6"/>', s)
COLS = ['#e8483a', '#ffd23f', '#4a9be8', '#2fbf71', '#ef6fa2', '#ffb347', '#f4f0e8', '#8f6cc9']
SK = list(F.SKIN.values())
def crowd(id_, y, n=9, r=44, seed=1, shirts=COLS, arms=True, x0=-20, x1=1100):
    """fileira de torcedores detalhados (engine/py/cenario.py); pula com jump(id_)"""
    return CN.figurantes(id_, y, n, r, seed, shirts, arms, x0, x1)
def rep(t0, t1, d): return max(1, int((t1 - t0) / d) + 1)
def jump(id_, t0, t1, h=22, d=0.3): C.tween('#' + id_, {'y': 0}, {'y': -h, 'duration': d, 'repeat': rep(t0, t1, d), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def fly(id_, pts, t):
    """percurso de um objeto: pts = [(dx, dy, dur, ease)] a partir da posição inicial"""
    px, py = 0, 0
    for dx, dy, d, e in pts:
        C.tween('#' + id_, {'x': px}, {'x': dx, 'duration': d, 'ease': 'none'}, t)
        C.tween('#' + id_, {'y': py}, {'y': dy, 'duration': d, 'ease': e}, t)
        px, py = dx, dy; t += d
    return t
def spin(id_, t0, t1, deg=360): C.tween('#' + id_ + ' svg', {'rotation': 0}, {'rotation': deg, 'duration': round(t1 - t0, 3), 'ease': 'none', 'transformOrigin': '50% 50%'}, t0)
_cf = [0]
def confetti(t0, t1, n=26):
    _cf[0] += 1; p = f'cf{_cf[0]}'; out = ''
    for k in range(n):
        x = (k * 137 + 40) % 1060; y0 = -((k * 211) % 900) - 40; w = 18 + (k % 3) * 8
        out += f'<div id="{p}_{k}" style="position:absolute;left:{x}px;top:{y0}px;width:{w}px;height:{w * .6:.0f}px;background:{COLS[k % 8]};border:3px solid {OL}"></div>'
        C.tween(f'#{p}_{k}', {'y': 300, 'rotation': 0}, {'y': 300 + 420 * (t1 - t0 + .4), 'rotation': 500 * (1 if k % 2 else -1), 'duration': round(t1 - t0 + .4, 3), 'ease': 'none'}, max(0, t0 - .2))
    return out
def room(wall, floor, body, fy=1380):
    return F.svg(f'<rect width="{W}" height="{H}" fill="{wall}"/><rect x="0" y="{fy}" width="{W}" height="{H - fy}" fill="{floor}"/><rect x="0" y="{fy - 10}" width="{W}" height="22" fill="#fff" opacity=".55"/>{body}')
def talk_all(cid, t0, t1): return [(w[1], w[2]) for w in WORDS if t0 <= w[1] < t1]

# ================================================================ elenco, cenários e objetos deste vídeo
# caricaturas de CR7 e Messi adultos (engine/py/elenco.py), camisa e calção pretos, sem escudo nem marca
F.CAST['sete'] = F.jogador('cr7', 'adulto', shirt='#1d1a26', pants='#1d1a26', trim='#f4f0e8', meia='#1d1a26')
F.CAST['argd'] = F.jogador('messi', 'adulto', shirt='#1d1a26', pants='#1d1a26', trim='#f4f0e8', meia='#1d1a26', shoe='#ffd23f')
F.CAST['jurema'] = dict(skin='c', hair='bun', hc='#4a2a3a', shirt='#ff9f43', pants='#4a6a8a', shoe='#ffffff', glasses=True, earrings=True, brinco='argola', lenco='#8f6cc9', fita=True, cilios=True, roupa='polo', batom='#b8324a', rugas=True, larg=1.08)
F.CAST['vizinha'] = dict(skin='b', hair='bob', hc='#b9b4c4', shirt='#ef6fa2', pants='#6a3a5a', shoe='#3a2a4a', roupa='vestido', estampa='flores', glasses=True, rugas=True, cilios=True, brinco='perola', avental='#fff6e0')

def plane(s=1.0):
    return sv(620, 260, f'<path d="M70,40 L140,40 L190,130 L110,130Z" fill="#e8483a" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/><path d="M60,150 Q70,110 160,108 L480,108 Q590,112 606,160 Q590,196 480,200 L150,200 Q80,196 60,150Z" fill="#f4f0e8" stroke="{OL}" stroke-width="9"/>'
              f'<path d="M520,118 Q572,126 584,150 L520,150Z" fill="#7fd6ff" stroke="{OL}" stroke-width="6"/>' + ''.join(f'<circle cx="{x}" cy="146" r="13" fill="#7fd6ff" stroke="{OL}" stroke-width="5"/>' for x in range(200, 500, 42))
              + f'<path d="M260,172 L400,172 L250,256 L196,256Z" fill="#c9d4e0" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>', s)
def aeroporto_extra():
    rng = F.np.random.default_rng(33)
    b = f'<rect x="950" y="760" width="50" height="230" fill="#e9e2d4" stroke="{OL}" stroke-width="7"/><path d="M915,700 h120 l-18,64 h-84Z" fill="#7fd6ff" stroke="{OL}" stroke-width="7"/><path d="M975,700 v-40" stroke="{OL}" stroke-width="7"/><circle cx="975" cy="656" r="10" fill="#e8483a"/>'
    b += ''.join(CN.pessoa(x, y, 28, rng, c) for x, y, c in ((95, 1250, '#1d1a26'), (175, 1262, '#f4f0e8'), (290, 1248, '#1d1a26'), (790, 1256, '#f4f0e8'), (880, 1246, '#1d1a26'), (975, 1262, '#e8483a')))
    b += ''.join(f'<path d="M{x},1190 v-70" stroke="{OL}" stroke-width="6"/><rect x="{x - 62}" y="1096" width="124" height="54" rx="8" fill="#fff6e0" stroke="{OL}" stroke-width="5"/><text x="{x}" y="1136" font-family="Pop" font-size="34" text-anchor="middle" fill="{OL}">{t}</text>' for x, t in ((150, 'VEM!'), (920, '7 + 10')))
    b += f'<path d="M20,1340 H1060" stroke="#8a5a3c" stroke-width="10"/>' + ''.join(f'<path d="M{x},1330 v70" stroke="{OL}" stroke-width="12"/><circle cx="{x}" cy="1326" r="11" fill="#ffd23f" stroke="{OL}" stroke-width="4"/>' for x in range(40, W, 200))
    b += ''.join(f'<rect x="{x}" y="{1600 - h}" width="{w}" height="{h}" rx="16" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x + w / 2 - 18},{1600 - h} v-22 h36 v22" fill="none" stroke="{OL}" stroke-width="7"/>' for x, w, h, c in ((30, 110, 140, '#e8483a'), (150, 80, 100, '#4a9be8'), (950, 100, 130, '#2fbf71')))
    return b + CN.tag('ceu')
def bg_airport():
    glass = f'<rect x="40" y="980" width="1000" height="360" rx="14" fill="#c6eefc" stroke="{OL}" stroke-width="9"/>' + ''.join(f'<line x1="{x}" y1="980" x2="{x}" y2="1340" stroke="{OL}" stroke-width="7"/>' for x in (240, 440, 640, 840))
    clouds = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="110" ry="40" fill="#fff" opacity=".9"/><ellipse cx="{x + 60}" cy="{y - 24}" rx="70" ry="42" fill="#fff" opacity=".9"/>' for x, y in ((180, 420), (840, 700), (420, 760)))
    return room('#8fd6f5', '#7a7f96', clouds + f'<rect x="-20" y="990" width="1120" height="420" fill="#e9e2d4" stroke="{OL}" stroke-width="8"/>' + glass
                + f'<rect x="330" y="1000" width="420" height="84" rx="14" fill="#22213a" stroke="#ffd23f" stroke-width="7"/><text x="540" y="1062" font-family="Pop" font-size="56" text-anchor="middle" fill="#ffd23f">CHEGADAS</text>'
                + ''.join(f'<rect x="{x}" y="1660" width="130" height="18" rx="6" fill="#f4f0e8"/>' for x in range(30, W, 220)) + aeroporto_extra())
def openbus(s=1.0):
    return sv(1000, 420, f'<rect x="10" y="40" width="980" height="300" rx="34" fill="#22213a" stroke="{OL}" stroke-width="10"/><rect x="10" y="40" width="980" height="44" rx="20" fill="#f4f0e8" stroke="{OL}" stroke-width="7"/>'
              f'<text x="450" y="238" font-family="Pop" font-size="104" text-anchor="middle" fill="#ffd23f">OS DOIS!</text><rect x="800" y="116" width="150" height="130" rx="16" fill="#c6eefc" stroke="{OL}" stroke-width="7"/>'
              + ''.join(f'<circle cx="{x}" cy="345" r="58" fill="{OL}" stroke="#6b6878" stroke-width="6"/><circle cx="{x}" cy="345" r="24" fill="#9aa3b8"/>' for x in (210, 800)), s)
def bg_roupa(light='day'):
    wall, sky = (('#f2d9c2', '#8fd6f5') if light == 'day' else ('#4a4378', '#1b1840'))
    rack = f'<rect x="60" y="1000" width="960" height="18" rx="8" fill="#9aa3b8" stroke="{OL}" stroke-width="6"/>' + ''.join(
        f'<path d="M{x},1016 l-34,30 l0,200 l100,0 l0,-200 l-34,-30Z" fill="{c}" stroke="{OL}" stroke-width="7"/><text x="{x + 16}" y="1160" font-family="Pop" font-size="60" text-anchor="middle" fill="{"#f4f0e8" if c == "#1d1a26" else OL}">{n}</text>'
        for x, c, n in ((110, '#1d1a26', 7), (250, '#f4f0e8', 10), (390, '#1d1a26', 10), (560, '#f4f0e8', 7), (700, '#1d1a26', 7), (860, '#f4f0e8', 10)))
    win = f'<rect x="700" y="230" width="280" height="260" rx="12" fill="{sky}" stroke="{OL}" stroke-width="9"/><line x1="840" y1="230" x2="840" y2="490" stroke="{OL}" stroke-width="7"/>' + (f'<circle cx="910" cy="300" r="34" fill="#fff3c4"/>' if light != 'day' else f'<ellipse cx="770" cy="400" rx="46" ry="20" fill="#fff"/>')
    shelf = f'<rect x="80" y="440" width="420" height="26" fill="#a26b45" stroke="{OL}" stroke-width="6"/>' + ''.join(f'<rect x="{x}" y="{440 - h}" width="86" height="{h}" rx="10" fill="{c}" stroke="{OL}" stroke-width="6"/>' for x, h, c in ((100, 90, '#e8483a'), (200, 130, '#4a9be8'), (300, 70, '#ffd23f'), (400, 110, '#2fbf71')))
    extra = ''.join(f'<circle cx="{x}" cy="{y}" r="30" fill="{c}" stroke="{OL}" stroke-width="6"/><circle cx="{x}" cy="{y}" r="9" fill="#fff6e0" stroke="{OL}" stroke-width="4"/>' for x, y, c in ((570, 300, '#e8483a'), (640, 300, '#1d1a26'), (570, 372, '#f4f0e8'), (640, 372, '#ffd23f')))
    extra += f'<circle cx="590" cy="560" r="64" fill="#fff" stroke="{OL}" stroke-width="8"/><path d="M590,560 v-40 M590,560 l26,14" stroke="{OL}" stroke-width="7"/>'
    extra += f'<rect x="720" y="560" width="260" height="190" rx="8" fill="#d9b48a" stroke="{OL}" stroke-width="7"/>' + ''.join(f'<rect x="{x}" y="{y}" width="66" height="54" fill="#fff6e0" stroke="{OL}" stroke-width="3" transform="rotate({a} {x + 33} {y + 27})"/>' for x, y, a in ((740, 580, -7), (828, 586, 5), (900, 578, -3), (760, 668, 6), (870, 662, -8)))
    extra += ''.join(f'<path d="M{x},1470 h180 l-22,130 h-136Z" fill="#c9904a" stroke="{OL}" stroke-width="7"/><path d="M{x + 14},1470 q30,-60 70,-18 q40,-46 82,14Z" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x + 30},1500 v80 M{x + 90},1500 v80 M{x + 150},1500 v80" stroke="{OL}" stroke-width="4" opacity=".5"/>' for x, c in ((20, '#f4f0e8'), (880, '#1d1a26')))
    extra += ''.join(f'<path d="M0,{y} H{W}" stroke="{OL}" stroke-width="3" opacity=".2"/>' for y in (1500, 1620, 1760))
    return room(wall, '#c98f5e' if light == 'day' else '#2f2a55', win + shelf + rack + extra + CN.tag('interior'))
def machine(s=1.0):
    return sv(480, 420, f'<rect x="10" y="260" width="460" height="36" rx="10" fill="#a26b45" stroke="{OL}" stroke-width="8"/><path d="M50,296 L30,416 M430,296 L450,416" stroke="{OL}" stroke-width="18"/>'
              f'<path d="M90,258 L90,220 L320,220 L320,120 L150,120 Q110,118 110,70 Q112,30 160,30 L370,30 Q404,34 404,80 L404,258Z" fill="#2fa8a0" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/><g id="agulha"><rect x="138" y="116" width="14" height="92" fill="#c9d4e0" stroke="{OL}" stroke-width="5"/></g>'
              f'<circle cx="420" cy="90" r="46" fill="#ffd23f" stroke="{OL}" stroke-width="8"/><circle cx="420" cy="90" r="12" fill="{OL}"/>', s)
def pile(n, s=1.0):
    return sv(300, 60 * n + 20, ''.join(f'<rect x="{10 + (k % 3) * 8}" y="{60 * k + 10}" width="260" height="58" rx="20" fill="{("#1d1a26", "#f4f0e8")[k % 2]}" stroke="{OL if k % 2 else "#6b6878"}" stroke-width="7"/>' for k in range(n)), s)
def quintal_extra():
    b = CN.arvore(365, 1420, 1.1) + CN.arvore(760, 1420, .8, '#e8483a') + CN.poste_fios(690, 800, 1420)
    b += ''.join(f'<path d="M{x},1440 v-92 l18,-18 18,18 v92Z" fill="#fff6e0" stroke="{OL}" stroke-width="5"/>' for x in range(0, W, 58))
    b += f'<path d="M0,1388 H{W}" stroke="{OL}" stroke-width="6"/>'
    b += CN.galinha(170, 1600, 1.0) + CN.galinha(930, 1560, .85) + CN.cachorro(880, 1780, .9) + CN.vaso(60, 1520, 1.6) + CN.vaso(520, 1500, 1.3, '#ffd23f')
    return b + CN.tag('campo')
def bg_yard():
    houses = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{1420 - y}" fill="{c}" stroke="{OL}" stroke-width="8"/><path d="M{x - 24},{y} L{x + w / 2},{y - 110} L{x + w + 24},{y}Z" fill="#c0586a" stroke="{OL}" stroke-width="8"/><rect x="{x + w / 2 - 50}" y="{y + 60}" width="100" height="100" fill="#c6eefc" stroke="{OL}" stroke-width="7"/>' for x, y, w, c in ((-30, 1080, 330, '#ffcf5a'), (400, 1040, 300, '#7ec8a0'), (790, 1090, 330, '#f59ac0')))
    return room('#8fd6f5', '#5fae57', f'<circle cx="900" cy="210" r="90" fill="#ffe36a"/>' + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="120" ry="42" fill="#fff"/>' for x, y in ((200, 300), (760, 520))) + houses + quintal_extra(), 1410)
def varal():
    ys = lambda x: 1130 + 46 * (1 - ((x - 540) / 560) ** 2)
    out = f'<path d="M-20,1130 Q540,1222 1100,1130" fill="none" stroke="{OL}" stroke-width="8"/>'
    for x, w, h, c in ((40, 190, 240, '#4a9be8'), (270, 170, 190, '#ffd23f'), (660, 170, 200, '#ef6fa2'), (870, 180, 230, '#2fbf71')):
        y = ys(x + w / 2); out += f'<path d="M{x},{y:.0f} L{x + w},{y:.0f} L{x + w - 6},{y + h:.0f} Q{x + w / 2},{y + h + 24:.0f} {x + 6},{y + h:.0f}Z" fill="{c}" stroke="{OL}" stroke-width="7"/><rect x="{x + 14}" y="{y - 18:.0f}" width="14" height="40" rx="5" fill="#a26b45" stroke="{OL}" stroke-width="4"/><rect x="{x + w - 28}" y="{y - 18:.0f}" width="14" height="40" rx="5" fill="#a26b45" stroke="{OL}" stroke-width="4"/>'
    return f'<svg id="varal" class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{out}</svg>'
def placar():
    """placar de madeira com ganchos; o espaço do 9 está vazio"""
    cells = ''
    for k, (x, y) in enumerate(((x, y) for y in (1080, 1250) for x in (110, 270, 430, 590, 750))):
        n = str((k + 1) % 10); miss = n == '9'
        cells += f'<rect x="{x}" y="{y}" width="140" height="150" rx="12" fill="{"#5a3a26" if miss else "#f4f0e8"}" stroke="{OL}" stroke-width="7"/>' + ('' if miss else f'<text x="{x + 70}" y="{y + 114}" font-family="Pop" font-size="110" text-anchor="middle" fill="{OL}">{n}</text>')
    return f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="140" y="1400" width="40" height="500" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/><rect x="820" y="1400" width="40" height="500" fill="#8a5a3c" stroke="{OL}" stroke-width="7"/><rect x="70" y="1020" width="860" height="420" rx="18" fill="#a26b45" stroke="{OL}" stroke-width="11"/>{cells}</svg>'
def bg_river():
    stars = ''.join(f'<circle class="tw" cx="{(k * 173) % W}" cy="{60 + (k * 97) % 740}" r="{2 + k % 3}" fill="#fff"/>' for k in range(46))
    trees = ''.join(f'<ellipse cx="{x}" cy="{1110 - (k % 3) * 22}" rx="90" ry="{100 + (k % 3) * 26}" fill="{("#1c4a45", "#225a4e", "#1a3f48")[k % 3]}" stroke="{OL}" stroke-width="6"/>' for k, x in enumerate(range(-20, 1120, 104)))
    waves = ''.join(f'<path d="M{x},{y} q30,-16 60,0 t60,0" fill="none" stroke="#7fc0ff" stroke-width="7" stroke-linecap="round" opacity=".55"/>' for y in range(1250, 1900, 90) for x in range(-20 + (y // 90 % 2) * 80, W, 190))
    casas = ''.join(f'<path d="M{x + 10},1180 v-44 M{x + 90},1180 v-44" stroke="{OL}" stroke-width="9"/><rect x="{x}" y="1070" width="100" height="72" fill="{c}" stroke="{OL}" stroke-width="5"/><path d="M{x - 12},1074 l62,-44 62,44Z" fill="#7a5138" stroke="{OL}" stroke-width="5"/><rect x="{x + 36}" y="1094" width="30" height="30" fill="#ffd98a" stroke="{OL}" stroke-width="4"/><ellipse cx="{x + 50}" cy="1230" rx="16" ry="40" fill="#ffd98a" opacity=".3"/>' for x, c in ((60, '#c0586a'), (250, '#4a9be8'), (690, '#2fbf71'), (890, '#ffb347')))
    casas += f'<path d="M0,940 Q540,1030 1080,930" fill="none" stroke="{OL}" stroke-width="4"/>' + ''.join(f'<circle cx="{x}" cy="{940 + 46 * (1 - ((x - 540) / 540) ** 2):.0f}" r="11" fill="{("#ffd23f", "#e8483a", "#7fd6ff")[k % 3]}" stroke="{OL}" stroke-width="3"/>' for k, x in enumerate(range(30, W, 60)))
    waves += casas
    g = F.gid('rv')
    return F.svg(f'<defs>{F.grad(g, "#14123a", "#4a3a86")}</defs><rect width="{W}" height="{H}" fill="url(#{g})"/>{stars}<circle cx="860" cy="230" r="76" fill="#fff3c4" stroke="{OL}" stroke-width="5"/>{trees}<rect x="0" y="1170" width="{W}" height="750" fill="#23458a"/><rect x="0" y="1166" width="{W}" height="12" fill="{OL}"/>{waves}{CN.tag("ceu")}')
def boat():
    rng = F.np.random.default_rng(37)
    heads = ''.join(CN.pessoa(x, 240 + (k % 2) * 22, 40, rng, c) for k, (x, c) in enumerate(((225, '#1d1a26'), (335, '#f4f0e8'), (445, '#1d1a26'), (555, '#ffd23f'), (660, '#e8483a'))))
    return sv(880, 560, f'<path d="M150,120 L730,120 L730,150 L150,150Z" fill="#e8483a" stroke="{OL}" stroke-width="8"/><path d="M170,150 L170,390 M710,150 L710,390" stroke="{OL}" stroke-width="16"/>{heads}<path d="M20,380 L860,380 Q820,540 720,546 L160,546 Q60,540 20,380Z" fill="#f4f0e8" stroke="{OL}" stroke-width="10"/><path d="M34,420 L846,420 L838,456 L46,456Z" fill="#2fbf71" stroke="{OL}" stroke-width="6"/>'
              f'<text x="440" y="522" font-family="Pop" font-size="50" text-anchor="middle" fill="{OL}">BARCO DA TORCIDA</text>', 1.12)
def firework(id_, x, y, col, t, t1):
    b = ''.join(f'<line x1="150" y1="150" x2="{150 + 130 * F.np.cos(a):.0f}" y2="{150 + 130 * F.np.sin(a):.0f}" stroke="{col if k % 2 else "#fff6c8"}" stroke-width="13" stroke-linecap="round" stroke-dasharray="70 14 26"/>' for k, a in enumerate(F.np.linspace(0, 6.283, 15)[:-1]))
    C.tween('#' + id_, {'scale': 0, 'opacity': 1}, {'scale': 2.1, 'opacity': 0.15, 'duration': 1.0, 'ease': 'power2.out', 'repeat': rep(t, t1, 1.0) - 1}, t); C.sfx(t, 'thud', .45); C.sfx(t + .1, 'sparkle', .4)
    return f'<div id="{id_}" style="position:absolute;left:{x}px;top:{y}px;transform:scale(0)">' + sv(300, 300, b) + '</div>'

def dupla(cid, y=1910, s=1.0, pa='up', pb='up', fa='laugh', fb='laugh', dx=245): return [ch(cid + 'a', 'sete', 540 - dx, y, s, pa, fa, num=7), ch(cid + 'b', 'argd', 540 + dx, y, s, pb, fb, num=10)]
def vida(cid, t0, t1, bob=8): C.life(cid + 'a', t0, t1, bob=bob); C.life(cid + 'b', t0, t1, bob=bob + 3)

def gancho(t0, t1, first=True):
    cid = 's1' if first else 's99'
    C.scene(t0, t1, F.bg_sunburst('#ffd84d', '#ff8f3a'), dupla(cid, 1930, 1.04) + [obj(cid + 'k', ball(1.15), 471, 1720)], amb='stadium', cam='push', amount=.06, whoosh=not first)
    vida(cid, t0, t1, 12); C.tween(f'#{cid}k', {'y': 0}, {'y': -110, 'duration': .4, 'repeat': rep(t0, t1, .4), 'yoyo': True, 'ease': 'sine.out'}, t0)
    tilt('CR7 + MESSI', 0 if first else t0 + .03, t1, 230, size=130, rot=-5, sound='pop' if first else None, col='#fff', anim='none')

# ================================================================ 1 GANCHO
t1 = cut(0, 'numa')
gancho(0, t1); C.sfx(0, 'riser', .5); C.flash(T(0, 'vasco') - .03); C.sfx(T(0, 'vasco'), 'cheer', .5)
tilt('NO MESMO TIME', T(0, 'juntos'), t1, 430, size=80, sound='ting'); tilt('NO VASCO?', T(0, 'vasco'), t1, 590, size=130, rot=5, sound='sparkle')

# ================================================================ 2 ACONTECIMENTOS
# desembarque no Galeão
t0, t1 = t1, cut(0, 'trinta')
C.scene(t0, t1, bg_airport(), [obj('av', plane(1.15), 180, 560)] + dupla('s2', 1900, .92, 'wave', 'wave', 'happy', 'happy'), cam='push', amount=.07, amb='street', dust=8)
C.tween('#av', {'x': -900, 'y': -160, 'rotation': 8}, {'x': 20, 'y': 40, 'rotation': 2, 'duration': round(t1 - t0, 3), 'ease': 'power2.out'}, t0); vida('s2', t0, t1)
for c_ in 'ab': C.tween(f'#s2{c_}', {'opacity': 0, 'y': 120}, {'opacity': 1, 'y': 0, 'duration': .3, 'ease': 'back.out(1.5)'}, T(0, 'dois') + (.15 if c_ == 'b' else 0))
C.sfx(T(0, 'dois'), 'pop', .6)
pill('AEROPORTO DO GALEÃO', 'TERÇA-FEIRA', t0 + .15, t1, 230, 92, 'chime', .5)

# trinta mil pessoas e o ônibus
t0, t1 = t1, cut(1)
C.scene(t0, t1, F.bg_city('day', 21), [crowd('m3', 1130, 11, 36, 21), obj('bs', '<div style="position:relative;height:600px">' + ''.join(ch(f's3{c}', w, x, 340, .5, 'up', 'laugh', num=n) for c, w, x, n in (('a', 'sete', 330, 7), ('b', 'argd', 600, 10))) + f'<div style="position:absolute;left:0;top:230px">{openbus(.98)}</div></div>', 50, 1130), crowd('m3b', 1770, 9, 46, 22)], cam='panR', amb='street', dust=6)
C.tween('#bs', {'x': -260}, {'x': 60, 'duration': round(t1 - t0, 3), 'ease': 'sine.out'}, t0); jump('m3', t0, t1); jump('m3b', t0, t1, 26, .27); vida('s3', t0, t1)
pill('NA RUA', '30 MIL PESSOAS', T(0, 'trinta'), t1, 230, 92, 'cheer', .5); tilt('TRÂNSITO PARADO', T(0, 'transito'), t1, 600, size=80, sound='buzz')

# Jurema, a roupeira
t0, t1 = t1, cut(1, 'recebe')
C.scene(t0, t1, bg_roupa(), [ch('s4', 'jurema', 540, 1950, 1.18, 'hip', 'happy')], cam='push', amount=.09, amb='room', beams=F.beams_svg(780, 240, 2, '#fff6c8', 20, .25), dust=12)
C.life('s4', t0, t1)
pill('ROUPEIRA DO CLUBE', 'JUREMA', t0 + .15, t1, 230, 110, 'pop'); tilt('26 ANOS DE CASA', T(1, 'vinte'), t1, 600, size=84, sound='ting')

# a missão: costurar os nomes
t0, t1 = t1, cut(1, 'as')
C.scene(t0, t1, bg_roupa(), [ch('s5', 'jurema', 310, 1900, 1.02, 'point', 'surprise'), obj('mq', machine(1.05), 490, 1380)], cam='panL', amb='room', dust=8)
C.life('s5', t0, t1); C.tween('#agulha', {'y': 0}, {'y': 34, 'duration': .08, 'repeat': rep(t0, t1, .08), 'yoyo': True}, t0)
C.tween('#mq', {'rotation': -.6}, {'rotation': .6, 'duration': .07, 'repeat': rep(t0, t1, .07), 'yoyo': True}, t0)
for k in range(3): C.sfx(T(1, 'costurar') + .5 * k, 'typing', .35)
tilt('A MISSÃO', T(1, 'missao'), t1, 120, x=80, size=72, col='#fff')
C.add(shirt(7, s=1.45), T(1, 'dois'), t1, x=170, y=270, rot=-7, sound='pop'); C.add(shirt(10, '#f4f0e8', 1.45), T(1, 'nomes'), t1, x=590, y=270, rot=7, sound='pop')

# três da manhã, faltam quatro mil
t0, t1 = t1, cut(2)
C.scene(t0, t1, bg_roupa('night'), [obj('pl1', pile(9, .95), 30, 1330), obj('pl2', pile(8, .95), 770, 1390), ch('s6', 'jurema', 540, 1950, 1.12, 'temple', 'worried')], cam='push', amount=.09, amb='room', beams=F.beams_svg(780, 240, 2, '#c9d4ff', 20, .2), dust=8, dust_col='#c9d4ff')
C.life('s6', t0, t1)
clock('03:00', t0 + .1, t1, 140, size=130); pill('AINDA FALTAM', '4.000 CAMISAS', T(1, 'quatro'), t1, 560, 92, 'buzz', .5); C.sfx(t0 + .6, 'tick', .5); C.sfx(t0 + 1.1, 'tick', .5)

# primeiro treino: cruzamento e cabeçada
t0, t1 = t1, cut(2, 'com')
tc, th, tf = T(2, 'cruza'), T(2, 'cabeceia'), T(2, 'fura')
C.scene(t0, t1, F.bg_stadium('day', 4), [obj('g7', goal(1.15), 126, 1110), ch('s7a', 'argd', 250, 1900, .92, 'run', 'happy', num=10), ch('s7b', 'sete', 800, 1880, .92, 'cheer', 'laugh', num=7), obj('b7', ball(.9), 360, 1800)], cam='push', amount=.07, shake=(tf + .12,), amb='stadium', dust=6)
C.life('s7a', t0, t1); C.life('s7b', t0, t1)
C.tween('#b7', {'x': 0}, {'x': 390, 'duration': round(th - tc, 3), 'ease': 'none'}, tc); C.tween('#b7', {'y': 0}, {'y': -720, 'duration': round((th - tc) * .6, 3), 'ease': 'sine.out'}, tc)
C.tween('#b7', {'y': -720}, {'y': -690, 'duration': round((th - tc) * .4, 3), 'ease': 'sine.in'}, tc + (th - tc) * .6); C.sfx(tc, 'whoosh', .6)
C.tween('#s7b', {'y': 0}, {'y': -90, 'duration': .22, 'yoyo': True, 'repeat': 1, 'ease': 'sine.out'}, th - .2); C.sfx(th, 'boing', .6)
C.tween('#b7', {'x': 390, 'y': -690, 'scale': 1}, {'x': 120, 'y': -560, 'scale': .55, 'duration': .3, 'ease': 'power2.in'}, tf - .15)
tilt('PRIMEIRO TREINO', t0 + .1, t1, 120, x=80, size=64, col='#fff'); tilt('CRUZOU…', tc, t1, 250, x=90, size=88); tilt('CABECEOU!', th, t1, 390, x=440, size=88, rot=5)
C.add('<div class="stamp" style="font-size:84px">FUROU A REDE!</div>', tf + .15, t1, x=None, y=590, anim='stamp', rot=-4, sound=None); centered()

# a bola no varal da vizinha
t0, t1 = t1, cut(3)
tv = T(2, 'varal')
C.scene(t0, t1, bg_yard(), [varal(), ch('s8', 'vizinha', 690, 1930, 1.02, 'temple', 'surprise'), obj('b8', ball(1.2), 390, 1150)], cam='panR', amb='street', dust=6)
C.life('s8', t0, t1); C.tween('#b8', {'x': -560, 'y': -900, 'rotation': -500}, {'x': 0, 'y': 40, 'rotation': 0, 'duration': round(tv - t0, 3), 'ease': 'power1.in'}, t0)
C.tween('#varal', {'y': 0}, {'y': 30, 'duration': .12, 'yoyo': True, 'repeat': 5, 'ease': 'sine.inOut'}, tv); C.tween('#b8', {'y': 40}, {'y': 76, 'duration': .12, 'yoyo': True, 'repeat': 5, 'ease': 'sine.inOut'}, tv); C.sfx(tv, 'boing', .8); C.sfx(t0 + .1, 'whoosh', .7)
tilt('QUE FORÇA!', T(2, 'forca'), t1, 250, size=110, sound='pop'); pill('A BOLA FOI PARAR', 'NO VARAL DA VIZINHA', tv, t1, 560, 90, 'ting')

# noventa dias, cento e doze gols
t0, t1 = t1, cut(3, 'placar')
tg = T(3, 'cento')
C.scene(t0, t1, F.bg_stadium('sunset', 12), [crowd('m9', 1070, 10, 40, 31)] + dupla('s9', 1900, .98, 'up', 'cheer') + [obj(f'b9{k}', ball(.6), 60 + 170 * k, 1750 + 50 * (k % 2)) for k in range(6)], cam='push', amount=.08, amb='stadium', dust=8, dust_col='#ffd9a0')
vida('s9', t0, t1, 16); jump('m9', t0, t1)
for k in range(6): C.tween(f'#b9{k}', {'y': 0}, {'y': -90, 'duration': .3 + .03 * k, 'repeat': rep(t0, t1, .3), 'yoyo': True, 'ease': 'sine.out'}, t0)
pill('EM APENAS', '90 DIAS', T(3, 'noventa'), t1, 170, 96, 'tick')
vs = (14, 38, 67, 91, 112); st = .15
for k, n in enumerate(vs):
    C.add(f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:130px;color:#ffd23f"><span class="l">O TIME SOMA</span>{n} GOLS</div>', tg + st * k, t1 if k == 4 else tg + st * (k + 1), x=None, y=480, anim='pop' if k in (0, 4) else 'none', sound='tick' if k < 4 else 'sparkle'); centered()

# o placar sem o número nove
t0, t1 = t1, cut(4)
tp = T(3, 'jurema')
C.scene(t0, t1, F.bg_stadium('sunset', 12), [placar(), obj('nv', sv(150, 160, f'<text x="70" y="114" font-family="Pop" font-size="112" text-anchor="middle" fill="#ffd23f" stroke="{OL}" stroke-width="10" paint-order="stroke">9</text>'), 590, 1250), ch('s10', 'jurema', 330, 2010, .82, 'wave', 'happy'),
        obj('pin', sv(120, 120, f'<path d="M10,112 L70,52" stroke="{OL}" stroke-width="24" stroke-linecap="round"/><path d="M10,112 L70,52" stroke="#a26b45" stroke-width="12" stroke-linecap="round"/><path d="M58,40 L84,66 L112,12Z" fill="#ffd23f" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>', 1.5), 480, 1350)], cam='push', amount=.08, amb='stadium')
C.life('s10', t0, t1)
C.tween('#nv', {'opacity': 0, 'scale': .4}, {'opacity': 1, 'scale': 1, 'duration': .3, 'ease': 'back.out(2)'}, T(3, 'faltam')); C.sfx(T(3, 'faltam'), 'sparkle', .6)
C.tween('#pin', {'x': -14, 'y': 12}, {'x': 14, 'y': -12, 'duration': .22, 'repeat': rep(tp, t1, .22), 'yoyo': True, 'ease': 'sine.inOut'}, tp)
pill('NO PLACAR DE MADEIRA', 'ACABOU O 9', T(3, 'numero'), t1, 230, 96, 'buzz', .5); tilt('PINTADO À MÃO', T(3, 'pinta'), t1, 590, size=88, sound='pop')

# final em Manaus: a tabela
t0, t1 = t1, cut(4, 'gol')
tb = T(4, 'tabelam')
C.scene(t0, t1, F.bg_stadium('night', 15), [crowd('m11', 1070, 10, 40, 41)] + dupla('s11', 1900, .98, 'run', 'point', 'happy', 'happy', 270) + [obj('b11', ball(.9), 330, 1710)], cam='push', amount=.1, amb='stadium', beams=F.beams_svg(120, 80, 1, '#fff6c8', -22, .3) + F.beams_svg(960, 80, 1, '#fff6c8', 22, .3), dust=8)
vida('s11', t0, t1, 14); jump('m11', t0, t1)
dt = max(.13, (t1 - tb - .1) / 7)
for k in range(7): C.tween('#b11', {'x': 0 if k % 2 == 0 else 320}, {'x': 320 if k % 2 == 0 else 0, 'duration': round(dt * .95, 3), 'ease': 'none'}, tb + dt * k)
spin('b11', t0, t1, 1400)
tilt('FINAL EM MANAUS', t0 + .1, t1, 120, x=80, size=70, col='#fff'); clock("48' DO 2º TEMPO", T(4, 'quarenta'), tb - .02, 290, size=84); counter('TABELAS SEGUIDAS', 7, tb, t1, 270, dt, 140, 'click')

# o gol (fato mais forte)
t0, t1 = t1, cut(4, 'barco')
C.silence(t0, .6); C.sfx(t0 - 1.2, 'riser', .5)
C.scene(t0, t1, F.bg_stadium('night', 15), [crowd('m12', 1060, 9, 44, 42), obj('g12', goal(1.1), 144, 1120), obj('b12', ball(1.0), 480, 1300)] + dupla('s12', 1980, 1.08, 'up', 'up', dx=250), cam='drama', rot=3, amount=.07, shake=(t0 + .05,), amb='stadium', trans='cut')
vida('s12', t0, t1, 24); jump('m12', t0, t1, 34, .22); C.flash(t0); C.sfx(t0 + .1, 'cheer', .8); C.tween('#b12', {'scale': 1.5, 'y': 220}, {'scale': .8, 'y': -80, 'duration': .28, 'ease': 'power2.out'}, t0)
tilt('GOOOL!', t0 + .02, t1, 360, size=200, rot=-7, sound=None)

# o barco da torcida
t0, t1 = t1, cut(5) - .1
tfg = T(4, 'fogos')
fw = [firework(f'fw{k}', x, y, c, T(4, 'solta') + .28 * k, t1) for k, (x, y, c) in enumerate(((60, 420, '#ff6f6f'), (700, 440, '#ffd23f'), (390, 640, '#7fe0c0'), (740, 90, '#ef6fa2')))]
C.scene(t0, t1, bg_river(), fw + [obj('bt', boat(), 45, 1200)], cam='push', amount=.09, amb='waves', dust=6)
C.tween('#bt', {'x': -90}, {'x': 40, 'duration': round(t1 - t0, 3), 'ease': 'none'}, t0); C.tween('#bt', {'y': 0, 'rotation': -1.5}, {'y': 18, 'rotation': 1.5, 'duration': .8, 'repeat': rep(t0, t1, .8), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
tilt('FESTA NO RIO', t0 + .1, t1, 200, size=110, sound='cheer')

# ================================================================ 3 PERGUNTA FINAL
t0, t1 = t1, END + .08
C.scene(t0, t1, F.bg_sunburst('#ffd84d', '#ff8f3a'), [ch('s14', 'jurema', 540, 2330, 1.6, 'point', 'happy')], amb='room', cam='push', amount=.05)
C.life('s14', t0, t1, talk=[(T(5), END)]); C.sfx(t0 + .05, 'notif', .8)
tilt('E VOCÊ?', T(5, 'voce'), t1, 130, size=110, rot=-7, sound='sparkle'); bubble('JUREMA', 'QUAL NOME IRIA NA SUA CAMISA?', T(5, 'qual'), t1, 330, '#ff7a2e')
C.add(shirt(7, s=.95), T(5, 'dois'), t1, x=70, y=590, rot=-8, sound='pop'); C.add(shirt(10, s=.95), T(5, 'nomes'), t1, x=800, y=590, rot=8, sound='pop')
gancho(t1, TOTAL, first=False)

# ---------- efeitos ligados a cada acontecimento
for quando, nome, vol in (
    ((0, 'se', 1), 'whistle', 0.7), ((0, 'messi', 1), 'applause', 0.7), ((0, 'juntos', 1), 'drumroll', 0.6),
    ((0, 'numa', 1), 'swish', 0.6), ((0, 'galeao', 1), 'horn', 0.6), ((0, 'transito', 1), 'horn', 0.8),
    ((0, 'onibus', 1), 'horn', 0.6), ((1, 'jurema', 1), 'bell', 0.5), ((1, 'anos', 1), 'tick', 0.6),
    ((1, 'recebe', 1), 'notif', 0.6), ((1, 'costurar', 1), 'typing', 0.5), ((1, 'nomes', 1), 'stamp', 0.6),
    ((1, 'manha', 1), 'bell', 0.6), ((1, 'camisas', 1), 'thud', 0.6), ((2, 'treino', 1), 'whistle', 0.8),
    ((2, 'cruza', 1), 'kick', 0.9), ((2, 'cabeceia', 1), 'kick', 0.9), ((2, 'rede', 1), 'slam', 0.7),
    ((2, 'parar', 1), 'swish', 0.7), ((2, 'varal', 1), 'chicken', 0.7), ((2, 'vizinha', 1), 'dog', 0.6),
    ((3, 'noventa', 1), 'applause', 0.7), ((3, 'cento', 1), 'kick', 0.9), ((3, 'gols', 1), 'cheer', 0.7),
    ((3, 'placar', 1), 'slam', 0.5), ((3, 'nove', 1), 'wrong', 0.6), ((3, 'jurema', 1), 'swish', 0.6),
    ((3, 'mao', 1), 'stamp', 0.6), ((4, 'final', 1), 'whistle', 0.9), ((4, 'manaus', 1), 'applause', 0.8),
    ((4, 'quarenta', 1), 'drumroll', 0.7), ((4, 'tabelam', 1), 'kick', 0.8), ((4, 'sete', 1), 'kick', 0.8),
    ((4, 'vezes', 1), 'swish', 0.7), ((4, 'gol', 1), 'kick', 1.0), ((4, 'sai', 1), 'applause', 1.0),
    ((4, 'barco', 1), 'horn', 0.8), ((4, 'fogos', 1), 'thunder', 0.5), ((4, 'rio', 1), 'applause', 0.8),
    ((5, 'voce', 1), 'swish', 0.6), ((5, 'nomes', 1), 'camera', 0.6), ((5, 'camisa', 1), 'applause', 0.7)):
    C.sfx(max(0.0, T(*quando) - .04), nome, vol)

captions([('trinta mil', '30 MIL'), ('vinte e seis', '26'), ('às três', 'ÀS 3'), ('quatro mil', '4.000'), ('noventa', '90'), ('cento e doze', '112'), ('número nove', 'NÚMERO 9'), ('quarenta e oito', '48'), ('sete', '7')],
         ['CRISTIANO', 'RONALDO', 'MESSI', 'VASCO', 'GALEÃO', '30 MIL', 'JUREMA', '26', 'ÀS 3', '4.000', 'CAMISAS', 'FURA', 'REDE', 'VARAL', '90', '112', 'GOLS', 'NÚMERO 9', 'MANAUS', '48', '7', 'GOL', 'BARCO', 'FOGOS', 'VOCÊ', 'CAMISA'])
F.main(C, [(0, T(3) - .1, 'comedy'), (T(3) - .1, TOTAL, 'sport')])
