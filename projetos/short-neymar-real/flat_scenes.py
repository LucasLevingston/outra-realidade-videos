"""Short #112: E se Neymar tivesse jogado no Real Madrid? — modo 2D flat (engine/py/flat2d.py).
Protagonista: Tainá ('taina'), garçonete recifense em Madri; o craque é 'onze' (cartoon genérico, uniforme branco liso).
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
# caricatura do Neymar jovem (engine/py/elenco.py), uniforme branco sem escudo nem marca
F.CAST['onze'] = F.jogador('neymar', 'jovem', shirt='#f4f0e8', pants='#f4f0e8', trim='#8f6cc9', meia='#f4f0e8', shoe='#ffd23f')
F.CAST['taina'] = dict(skin='a', hair='bigcurly', hc='#2a1a22', hs='#6a3a4a', shirt='#ffd23f', pants='#3a5a8a', shoe='#ffffff', earrings=True, brinco='argola', cilios=True, sardas=True, batom='#c8304a', faixa='#e8483a')
F.CAST['zag'] = dict(skin='d', hair='short', hc='#5a3a22', shirt='#8f6cc9', pants='#3a2a5a', shoe='#1d1a26', roupa='uni', barba='cheia', sobr='grossa', larg=1.14, estampa='listras', cor2='#6a4aa8')
for k_, (sk_, h_, hc_, sh_) in enumerate((('b', 'bob', '#3a2616', '#e8483a'), ('c', 'curly', '#1d1a26', '#4a9be8'), ('d', 'short', '#e0b040', '#2fbf71'), ('a', 'bun', '#1d1a26', '#ef6fa2'))):
    F.CAST[f'kid{k_}'] = dict(skin=sk_, hair=h_, hc=hc_, shirt=sh_, pants='#3c3c5a', shoe='#ffffff', rosto='crianca', nariz='botao', larg=0.84, alt=0.95,
                              sardas=k_ == 2, cilios=k_ in (0, 3), glasses=k_ == 3, estampa='listras' if k_ == 1 else None)
SKY = ('#8fe0ff', '#4aa8f0')

def speaker(s=1.0):
    return sv(260, 300, f'<path d="M70,30 Q130,-20 190,30" fill="none" stroke="{OL}" stroke-width="16"/><rect x="14" y="30" width="232" height="256" rx="34" fill="#e8483a" stroke="{OL}" stroke-width="10"/><rect x="40" y="50" width="180" height="26" rx="10" fill="#ffd23f" stroke="{OL}" stroke-width="5"/>'
              f'<g class="cone"><circle cx="130" cy="180" r="82" fill="{OL}"/><circle cx="130" cy="180" r="60" fill="#5a5880"/><circle cx="130" cy="180" r="26" fill="{OL}"/></g>', s)
def bg_bar(light='day'):
    w1, w2 = '#f7d9a0', '#e2553f'
    tiles = ''.join(f'<rect x="{x}" y="{1110 + 60 * r}" width="60" height="60" fill="{("#fff", "#4aa8f0")[(x // 60 + r) % 2]}" stroke="{OL}" stroke-width="3"/>' for r in range(4) for x in range(0, W, 60))
    bottles = ''.join(f'<rect x="{x}" y="{500 - h}" width="42" height="{h}" rx="10" fill="{c}" stroke="{OL}" stroke-width="5"/><rect x="{x + 12}" y="{470 - h}" width="18" height="34" fill="{c}" stroke="{OL}" stroke-width="5"/>' for k, (x, h) in enumerate(((60, 120), (125, 90), (190, 130), (850, 110), (915, 130), (980, 90))) for c in (COLS[k % 6],))
    lamps = ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="110" stroke="{OL}" stroke-width="6"/><path d="M{x - 60},170 Q{x},60 {x + 60},170Z" fill="#ffd23f" stroke="{OL}" stroke-width="7"/>' for x in (230, 850))
    flags = f'<path d="M0,560 Q540,650 1080,560" fill="none" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{x},{566 + 42 * (1 - ((x - 540) / 540) ** 2):.0f} l56,0 l-28,60Z" fill="{COLS[(k * 3) % 8]}" stroke="{OL}" stroke-width="5"/>' for k, x in enumerate(range(10, 1060, 88)))
    return room(w1, '#a26b45', f'<rect x="30" y="500" width="250" height="22" fill="#8a5a3c" stroke="{OL}" stroke-width="6"/><rect x="820" y="500" width="240" height="22" fill="#8a5a3c" stroke="{OL}" stroke-width="6"/>' + bottles + lamps + flags + tiles
                + f'<rect x="-20" y="1350" width="1120" height="54" fill="#8a5a3c" stroke="{OL}" stroke-width="8"/>' + bar_extra())
def bar_extra():
    rng = F.np.random.default_rng(43)
    b = f'<rect x="370" y="560" width="340" height="230" rx="18" fill="#22213a" stroke="{OL}" stroke-width="9"/><rect x="392" y="582" width="296" height="186" fill="#3f9e4d"/><path d="M540,582 v186" stroke="#fff" stroke-width="5"/><circle cx="540" cy="675" r="42" fill="none" stroke="#fff" stroke-width="5"/>'
    b += ''.join(f'<path d="M{x},600 v34" stroke="{OL}" stroke-width="6"/><path d="M{x - 22},640 q-22,88 22,112 q44,-24 22,-112 q-22,-16 -44,0Z" fill="#b8564a" stroke="{OL}" stroke-width="5"/>' for x in (90, 160, 930, 1000))
    b += ''.join(CN.pessoa(x, 1210 + (k % 2) * 18, 36, rng, c, bracos=False) for k, (x, c) in enumerate(((90, '#4a9be8'), (200, '#f4f0e8'), (880, '#8f6cc9'), (995, '#2fbf71'))))
    b += ''.join(f'<ellipse cx="{x}" cy="1330" rx="130" ry="24" fill="#fff6e0" stroke="{OL}" stroke-width="6"/><rect x="{x - 44}" y="1290" width="30" height="36" rx="6" fill="#ffd23f" stroke="{OL}" stroke-width="4"/><ellipse cx="{x + 30}" cy="1322" rx="36" ry="10" fill="#e8a848" stroke="{OL}" stroke-width="4"/>' for x in (145, 935))
    return b + CN.tag('vapor')
def balcao(): return f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect x="-60" y="1700" width="1200" height="280" fill="#c0503c" stroke="{OL}" stroke-width="9"/><rect x="-60" y="1660" width="1200" height="56" rx="10" fill="#a26b45" stroke="{OL}" stroke-width="9"/></svg>'
def paes(s=1.0):
    return sv(300, 200, ''.join(f'<circle cx="{x}" cy="{y}" r="44" fill="#f2c25a" stroke="{OL}" stroke-width="7"/><path d="M{x - 22},{y - 16} Q{x - 8},{y - 32} {x + 10},{y - 28}" fill="none" stroke="#fff3c4" stroke-width="8" stroke-linecap="round"/>' for x, y in ((90, 120), (210, 120), (150, 118), (120, 62), (184, 62)))
              + f'<path d="M10,140 L290,140 Q270,192 220,192 L80,192 Q30,192 10,140Z" fill="#fff" stroke="{OL}" stroke-width="8"/>', s)
def churros(s=1.0):
    return sv(240, 240, ''.join(f'<g transform="rotate({a} 120 220)"><rect x="98" y="20" width="44" height="180" rx="20" fill="#c9803e" stroke="{OL}" stroke-width="7"/><path d="M112,40 L112,180 M127,40 L127,180" stroke="#f2c98a" stroke-width="6" stroke-linecap="round"/></g>' for a in (-24, 0, 24))
              + f'<path d="M50,130 L190,130 L166,232 L74,232Z" fill="#4a9be8" stroke="{OL}" stroke-width="8"/><path d="M66,160 L176,160" stroke="#fff" stroke-width="12"/>', s)
def trio(s=1.0):
    """trio elétrico: caminhão com palco e caixas de som"""
    cx = ''.join(f'<rect x="{x}" y="{y}" width="92" height="104" rx="12" fill="#3a3a5a" stroke="{OL}" stroke-width="7"/><circle cx="{x + 46}" cy="{y + 60}" r="32" fill="{OL}"/><circle cx="{x + 46}" cy="{y + 60}" r="15" fill="#8f8cb0"/>' for x in (40, 142, 548, 650) for y in (180, 290))
    luz = ''.join(f'<circle cx="{x}" cy="158" r="13" fill="{COLS[k % 6]}" stroke="{OL}" stroke-width="5"/>' for k, x in enumerate(range(50, 760, 48)))
    return sv(1000, 540, f'<rect x="20" y="140" width="750" height="300" rx="20" fill="#ef6fa2" stroke="{OL}" stroke-width="10"/><rect x="20" y="138" width="750" height="40" fill="#22213a" stroke="{OL}" stroke-width="8"/>{luz}{cx}'
              f'<rect x="246" y="200" width="292" height="180" rx="20" fill="#ffd23f" stroke="{OL}" stroke-width="8"/><text x="392" y="278" font-family="Pop" font-size="62" text-anchor="middle" fill="{OL}">TRIO</text><text x="392" y="342" font-family="Pop" font-size="54" text-anchor="middle" fill="{OL}">ELÉTRICO</text>'
              f'<path d="M786,440 L786,210 L900,210 Q960,250 976,330 L976,440Z" fill="#4a9be8" stroke="{OL}" stroke-width="10"/><path d="M830,236 L892,236 Q930,266 942,322 L830,322Z" fill="#c6eefc" stroke="{OL}" stroke-width="7"/><circle cx="962" cy="380" r="14" fill="#fff6c8" stroke="{OL}" stroke-width="5"/>'
              + ''.join(f'<circle cx="{x}" cy="450" r="58" fill="{OL}" stroke="#6b6878" stroke-width="6"/><circle cx="{x}" cy="450" r="24" fill="#9aa3b8"/>' for x in (150, 290, 870)), s)
def notas(pref, t0, t1, pts):
    """notas musicais subindo em laço"""
    out = ''
    for k, (x, y) in enumerate(pts):
        C.tween(f'#{pref}{k}', {'y': 40, 'rotation': -12, 'opacity': 1}, {'y': -130, 'rotation': 14, 'opacity': .15, 'duration': 1.1, 'repeat': rep(t0, t1, 1.1), 'ease': 'sine.out'}, t0 + .18 * k)
        out += obj(f'{pref}{k}', note(COLS[(k * 2 + 1) % 8], 1.0), x, y)
    return out
def bate(id_, t0, t1): C.tween('#' + id_, {'scale': 1}, {'scale': 1.09, 'duration': .2, 'repeat': rep(t0, t1, .2), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
LUZ = lambda: F.beams_svg(120, 80, 1, '#fff6c8', -22, .3) + F.beams_svg(960, 80, 1, '#fff6c8', 22, .3)

def gancho(t0, t1, first=True):
    cid = 's1' if first else 's99'
    C.scene(t0, t1, F.bg_sunburst(*SKY), [ch(cid, 'onze', 540, 1950, 1.12, 'up', 'laugh', num=11), obj(cid + 'bola', ball(1.25), 820, 1080)], amb='stadium', cam='push', amount=.06, whoosh=not first)
    C.life(cid, t0, t1); C.tween(f'#{cid}bola', {'y': 0}, {'y': -120, 'duration': .42, 'repeat': rep(t0, t1, .42), 'yoyo': True, 'ease': 'sine.out'}, t0)
    tilt('NEYMAR', 0 if first else t0 + .03, t1, 240, size=150, sound='pop' if first else None, col='#fff', anim='none')

# ================================================================ 1 GANCHO
t1 = cut(0, 'na')
gancho(0, t1); C.sfx(0, 'riser', .5); C.flash(T(0, 'real') - .03); C.sfx(T(0, 'real'), 'cheer', .5)
C.add(shirt(11, '#f4f0e8', 1.0), T(0, 'jogado'), T(0, 'real') - .05, x=430, y=520, rot=5, sound='pop'); tilt('NO REAL MADRID?', T(0, 'real'), t1, 530, size=104, sound='sparkle')

# ================================================================ 2 ACONTECIMENTOS
# apresentação: oitenta mil pessoas
t0, t1 = t1, cut(0, 'ele')
C.scene(t0, t1, F.bg_stadium('day', 33), [crowd('a1', 1080, 12, 34, 51), crowd('a2', 1270, 10, 44, 52), crowd('a3', 1500, 8, 54, 53), crowd('a4', 1770, 6, 68, 54)], cam='pull', amount=.09, amb='stadium', dust=8)
for k in range(4): jump(f'a{k + 1}', t0 + .07 * k, t1, 18 + 5 * k, .28)
tilt('APRESENTAÇÃO', t0 + .1, t1, 120, x=80, size=66, col='#fff'); pill('NO ESTÁDIO', '80 MIL PESSOAS', T(0, 'oitenta'), t1, 250, 92, 'cheer', .6); tilt('LOTADO!', T(0, 'estadio'), t1, 590, size=110, sound='thud')

# a caixa de som tocando samba
t0, t1 = t1, cut(1)
C.scene(t0, t1, F.bg_stadium('day', 33), [ch('s3', 'onze', 350, 1900, 1.08, 'wave', 'laugh', num=11), obj('cx', speaker(1.35), 640, 1490), notas('nt', t0, t1, ((640, 1290), (780, 1330), (910, 1270), (720, 1180)))], cam='push', amount=.09, amb='stadium', dust=8)
C.life('s3', t0, t1, bob=22); bate('cx', t0, t1)
C.tween('#s3', {'x': -120}, {'x': 0, 'duration': .6, 'ease': 'power2.out'}, t0)
tilt('CHEGOU COM SOM', T(0, 'caixa'), t1, 250, size=92, sound='pop'); pill('TOCANDO', 'SAMBA', T(0, 'samba'), t1, 540, 120, 'sparkle')

# Tainá, garçonete em Madri
t0, t1 = t1, cut(1, 've')
C.scene(t0, t1, bg_bar(), [ch('s4', 'taina', 540, 1980, 1.18, 'hip', 'happy', apron='#f4f0e8')], cam='push', amount=.08, amb='room', beams=F.beams_svg(780, 240, 2, '#fff6c8', 20, .22), dust=10)
C.life('s4', t0, t1)
pill('GARÇONETE EM MADRI', 'TAINÁ', t0 + .15, t1, 230, 116, 'pop'); tilt('DE RECIFE', T(1, 'recifense'), t1, 660, size=96, sound='ting')

# bar lotado às nove
t0, t1 = t1, cut(1, 'em', 2)
C.scene(t0, t1, bg_bar(), [crowd('f1', 1180, 9, 42, 61), crowd('f2', 1400, 8, 52, 62), balcao(), ch('s5', 'taina', 540, 2070, 1.0, 'temple', 'surprise', apron='#f4f0e8')], cam='panR', amb='room', dust=6)
C.life('s5', t0, t1); jump('f1', t0, t1); jump('f2', t0, t1, 26, .26); C.sfx(T(1, 'lotar'), 'crowd', .6)
pill('BAR', 'LOTADO', T(1, 'lotar'), t1, 500, 110, 'pop'); clock('09:00', T(1, 'nove'), t1, 230, size=130)

# pão de queijo × churros
t0, t1 = t1, cut(2)
tq = T(1, 'pao')
C.scene(t0, t1, F.bg_navy(), [F.svg(CN.bandeirinhas(120, sag=50, n=18)), CN.figurantes('fila_bar', 1700, 8, 50, 47, COLS, False), f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><line x1="90" y1="1560" x2="990" y2="1560" stroke="#f4f0e8" stroke-width="10" stroke-linecap="round"/></svg>',
        obj('br1', f'<div style="width:300px;height:520px;background:#ffd23f;border:9px solid {OL};border-radius:26px 26px 0 0"></div>', 150, 1033), obj('br2', f'<div style="width:300px;height:170px;background:#c9803e;border:9px solid {OL};border-radius:26px 26px 0 0"></div>', 620, 1383),
        obj('pq', paes(1.0), 160, 1100), obj('chu', churros(.95), 665, 1140)], cam='push', amount=.06, amb='room', dust=8)
for i_, a in (('br1', tq), ('br2', t0 + .2)): C.tween('#' + i_, {'scaleY': .06, 'transformOrigin': '50% 100%'}, {'scaleY': 1, 'transformOrigin': '50% 100%', 'duration': .5, 'ease': 'back.out(1.4)'}, a)
C.tween('#pq', {'scale': 0}, {'scale': 1, 'duration': .3, 'ease': 'back.out(2)'}, tq + .1); C.tween('#chu', {'scale': 0}, {'scale': 1, 'duration': .3, 'ease': 'back.out(2)'}, t0 + .3); C.sfx(tq, 'coin', .6); C.sfx(t0 + .3, 'pop', .6); C.sfx(T(1, 'churros'), 'ting', .5)
C.add('<div style="width:420px;text-align:center;color:#f4f0e8;font-size:46px">PÃO DE QUEIJO</div>', tq, t1, x=100, y=1590, sound=None); C.add('<div style="width:420px;text-align:center;color:#f4f0e8;font-size:46px">CHURROS</div>', t0 + .3, t1, x=570, y=1590, sound=None)
pill('NO CARDÁPIO', '1 MÊS DEPOIS', t0 + .1, t1, 230, 92, 'tick'); tilt('O MAIS VENDIDO!', T(1, 'vende'), t1, 580, size=90, sound='cash')

# estreia: chapéu em dois zagueiros
t0, t1 = t1, cut(2, 'faz')
th = T(2, 'chapeu')
C.scene(t0, t1, F.bg_stadium('sunset', 35), [crowd('e1', 1070, 10, 40, 71), ch('z1', 'zag', 430, 1800, .74, 'temple', 'surprise', num=4), ch('z2', 'zag', 680, 1800, .74, 'shrug', 'surprise', num=5), obj('mvo', ch('s7', 'onze', 170, 1930, .92, 'run', 'laugh', num=11), 0, 0), obj('bc', ball(.9), 250, 1760)],
        cam='push', amount=.06, amb='stadium', dust=8, dust_col='#ffd9a0')
C.life('s7', t0, t1, bob=14); C.life('z1', t0, t1); C.life('z2', t0, t1); jump('e1', t0, t1); d = round(max(.8, t1 - th - .1), 3)
C.tween('#bc', {'x': 0}, {'x': 640, 'duration': d, 'ease': 'none'}, th); C.tween('#bc', {'y': 0}, {'y': -700, 'duration': round(d / 2, 3), 'ease': 'sine.out'}, th); C.tween('#bc', {'y': -700}, {'y': 0, 'duration': round(d / 2, 3), 'ease': 'sine.in'}, th + d / 2)
C.tween('#mvo', {'x': 0}, {'x': 640, 'duration': d, 'ease': 'sine.inOut'}, th + .1); C.sfx(th, 'boing', .7)
tilt('ESTREIA', t0 + .1, t1, 120, x=80, size=76, col='#fff'); tilt('CHAPÉU!', th, t1, 270, size=150, rot=-6, sound='pop'); counter('ZAGUEIROS PRA TRÁS', 2, T(2, 'dois'), t1, 520, .35, 110, 'tick')

# gol de calcanhar
t0, t1 = t1, cut(2, 'cidade')
C.scene(t0, t1, F.bg_stadium('sunset', 35), [crowd('e2', 1050, 10, 40, 72), obj('g8', goal(1.1), 144, 1110), ch('s8', 'onze', 540, 2010, 1.12, 'shrug', 'laugh', num=11), obj('bg8', ball(.95), 730, 1780)], cam='drama', rot=3, amount=.07, shake=(T(2, 'gol') + .28,), amb='stadium')
C.life('s8', t0, t1, bob=18); jump('e2', t0, t1, 30, .24); C.sfx(T(2, 'gol') + .3, 'cheer', .6)
C.tween('#bg8', {'x': 0, 'y': 0, 'scale': 1}, {'x': 110, 'y': -580, 'scale': .6, 'duration': .3, 'ease': 'power2.out'}, T(2, 'gol'))
tilt('GOL!', T(2, 'gol') + .2, t1, 240, size=190, rot=-6, sound=None); tilt('DE CALCANHAR', T(2, 'calcanhar'), t1, 550, size=100, rot=4, sound='ting')

# a cidade aplaude onze minutos
t0, t1 = t1, cut(3)
C.scene(t0, t1, F.bg_city('sunset', 27), [crowd('p1', 1160, 10, 40, 81), ch('s9b', 'p3', 210, 1850, .84, 'hug', 'laugh'), ch('s9c', 'pai', 870, 1850, .84, 'hug', 'laugh'), ch('s9', 'taina', 540, 1920, 1.02, 'hug', 'laugh', apron='#f4f0e8')], cam='panL', amb='street', dust=8, dust_col='#ffd9a0')
for c_ in ('s9', 's9b', 's9c'): C.life(c_, t0, t1, bob=14)
jump('p1', t0, t1, 24, .22)
for k in range(int((t1 - t0) / .5)): C.sfx(t0 + .3 + .5 * k, 'crowd', .3)
tilt('A CIDADE TODA', t0 + .1, t1, 120, x=80, size=66, col='#fff'); counter('APLAUSOS DE PÉ', 11, T(2, 'onze'), t1, 250, .1, 130, 'tick', ' MIN'); tilt('CLAP! CLAP!', T(2, 'aplaudindo'), t1, 570, size=100, sound='pop')

# escola: aula de drible
t0, t1 = t1, cut(3, 'quatrocentas')
def cones(): return f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + ''.join(f'<path d="M{x},1840 L{x + 34},1730 L{x + 68},1840Z" fill="#ff8f3a" stroke="{OL}" stroke-width="7"/><path d="M{x + 18},1786 L{x + 50},1786" stroke="#fff" stroke-width="13"/>' for x in (420, 620, 820)) + '</svg>'
C.scene(t0, t1, F.bg_room('classroom', 'day').replace('2x + 3 = 11', 'AULA DE HOJE:').replace('x = ?', 'DRIBLE'), [ch('s10', 'prof', 260, 1880, .98, 'point', 'happy'), cones(), obj('mk', ch('s10b', 'kid1', 600, 1830, .72, 'run', 'laugh'), 0, 0), obj('bk', ball(.75), 690, 1770)], cam='push', amount=.07, amb='room', dust=8)
C.life('s10', t0, t1); C.life('s10b', t0, t1, bob=16)
for i_ in ('mk', 'bk'): C.tween('#' + i_, {'x': 0}, {'x': 280, 'duration': 1.3, 'repeat': rep(t0, t1, 1.3), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
spin('bk', t0, t1, 900); C.sfx(T(3, 'dezembro'), 'tick', .5)
tilt('DEZEMBRO', T(3, 'dezembro'), T(3, 'recreio') - .03, 120, x=80, size=80, col='#fff')
pill('EM DEZEMBRO', 'SEM RECREIO', T(3, 'recreio'), t1, 760 - 640, 80, 'chime', .4); C.sfx(T(3, 'drible'), 'boing', .6); C.add(ball(1.1), T(3, 'drible'), t1, x=790, y=480, sound='pop')

# quatrocentas crianças cantando em português
t0, t1 = t1, cut(4)
C.scene(t0, t1, F.bg_room('classroom', 'day').replace('2x + 3 = 11', 'BOM DIA!').replace('x = ?', 'SAUDADE'), [crowd('k0', 1130, 11, 36, 91)] + [ch(f'kd{k}', f'kid{k}', 160 + 253 * k, 1850 + 50 * (k % 2), .74, ('up', 'cheer', 'wave', 'up')[k], 'laugh') for k in range(4)] + [notas('nk', t0, t1, ((70, 1180), (330, 1140), (640, 1140), (920, 1180)))], cam='panR', amb='room', dust=8)
for k in range(4): C.life(f'kd{k}', t0, t1, bob=20, talk=[(t0 + .3 + .1 * k, t1 - .2)])
jump('k0', t0, t1)
pill('APRENDENDO PORTUGUÊS', '400 CRIANÇAS', T(3, 'quatrocentas'), t1, 120, 92, 'sparkle'); tilt('SÓ PRA CANTAR!', T(3, 'cantar'), t1, 620, size=96, sound='ting')

# final da Europa: três gols numa noite (fato mais forte)
t0, t1 = t1, cut(4, 'festa')
tt3 = T(4, 'tres'); C.silence(tt3, .55); C.sfx(tt3 - 1.2, 'riser', .5)
C.scene(t0, t1, F.bg_stadium('night', 37), [crowd('fi', 1060, 9, 44, 95), obj('g12', goal(1.1), 144, 1120), obj('b12', ball(1.0), 480, 1700), ch('s12', 'onze', 540, 2020, 1.14, 'up', 'laugh', num=11), confetti(tt3, t1, 20)], cam='drama', rot=3, amount=.07, shake=(tt3 + .05,), amb='stadium', beams=LUZ(), dust=8)
C.life('s12', t0, t1, bob=22); jump('fi', t0, t1, 32, .23); C.flash(tt3)
tilt('FINAL DA EUROPA', t0 + .1, t1, 120, x=80, size=70, col='#fff')
for k in range(3):
    a = tt3 + .05 + .4 * k; C.sfx(a, 'cheer', .5)
    C.add(ball(1.9), a, t1, x=110 + 310 * k, y=290, anim='stamp', sound='thud', vol=.5)
pill('EM UMA NOITE', '3 GOLS', T(4, 'uma'), t1, 570, 110, 'sparkle')

# o trio elétrico na avenida
t0, t1 = t1, cut(4, 'cinco')
C.scene(t0, t1, F.bg_city('night', 17), [crowd('r1', 1200, 11, 34, 97), obj('tr', f'<div style="position:relative;width:1000px;height:760px">{ch("s13", "onze", 250, 390, .52, "up", "laugh", num=11)}{ch("s13b", "taina", 520, 390, .52, "up", "laugh", apron="#f4f0e8")}<div style="position:absolute;left:0;top:235px">{trio(.98)}</div></div>', 40, 1080), crowd('r2', 1800, 8, 50, 98), notas('nr', t0, t1, ((960, 1040), (850, 1080), (760, 1010)))], cam='panR', amb='street', dust=8)
C.tween('#tr', {'x': -420}, {'x': 20, 'duration': round(t1 - t0, 3), 'ease': 'sine.out'}, t0); C.life('s13', t0, t1, bob=20); C.life('s13b', t0, t1, bob=24); jump('r1', t0, t1); jump('r2', t0, t1, 28, .25)
clock('02:00', T(4, 'duas'), t1, 230, size=140); tilt('TRIO ELÉTRICO EM MADRI', T(4, 'trio'), t1, 580, size=80, sound='cheer')

# cinco milhões até o amanhecer
t0, t1 = t1, cut(5) - .1
C.scene(t0, t1, F.bg_city('sunset', 17), [crowd('u1', 1090, 13, 32, 101), crowd('u2', 1250, 11, 40, 102), crowd('u3', 1450, 9, 50, 103), crowd('u4', 1700, 7, 62, 104), confetti(t0, t1)], cam='pull', amount=.1, amb='street', dust=8, dust_col='#ffd9a0')
for k in range(4): jump(f'u{k + 1}', t0 + .06 * k, t1, 20 + 5 * k, .25)
pill('SAMBANDO NA RUA', '5 MILHÕES', T(4, 'cinco'), t1, 250, 110, 'cheer', .6); tilt('ATÉ O AMANHECER', T(4, 'ate'), t1, 590, size=92, sound='sparkle')

# ================================================================ 3 PERGUNTA FINAL
t0, t1 = t1, END + .08
C.scene(t0, t1, F.bg_sunburst(*SKY), [ch('s15', 'taina', 540, 2330, 1.62, 'point', 'happy', apron='#f4f0e8')], amb='room', cam='push', amount=.05)
C.life('s15', t0, t1, talk=[(T(5), END)]); C.sfx(t0 + .05, 'notif', .8)
tilt('E VOCÊ?', T(5, 'voce'), t1, 140, size=120, rot=-7, sound='sparkle'); bubble('TAINÁ', 'O CRAQUE EM MADRI OU NO BRASIL?', T(5, 'preferia'), t1, 370, '#e8483a')
gancho(t1, TOTAL, first=False)

# ---------- efeitos ligados a cada acontecimento
for quando, nome, vol in (
    ((0, 'se', 1), 'whistle', 0.7), ((0, 'jogado', 1), 'kick', 0.7), ((0, 'madrid', 1), 'applause', 0.8),
    ((0, 'manha', 1), 'bird', 0.6), ((0, 'oitenta', 1), 'drumroll', 0.6), ((0, 'entra', 1), 'applause', 0.8),
    ((0, 'gramado', 1), 'swish', 0.6), ((0, 'caixa', 1), 'click', 0.8), ((0, 'samba', 1), 'applause', 0.6),
    ((1, 'taina', 1), 'bell', 0.5), ((1, 'madri', 1), 'horn', 0.5), ((1, 'bar', 1), 'click', 0.8),
    ((1, 'nove', 1), 'bell', 0.7), ((1, 'mes', 1), 'tick', 0.7), ((1, 'queijo', 1), 'ting', 0.6),
    ((1, 'vende', 1), 'cash', 0.7), ((1, 'churros', 1), 'coin', 0.6), ((2, 'estreia', 1), 'whistle', 0.8),
    ((2, 'chapeu', 1), 'kick', 0.9), ((2, 'zagueiros', 1), 'swish', 0.8), ((2, 'gol', 1), 'kick', 1.0),
    ((2, 'calcanhar', 1), 'applause', 0.9), ((2, 'cidade', 1), 'horn', 0.5), ((2, 'minutos', 1), 'applause', 0.9),
    ((3, 'escola', 1), 'bell', 0.9), ((3, 'recreio', 1), 'whistle', 0.6), ((3, 'drible', 1), 'kick', 0.8),
    ((3, 'quatrocentas', 1), 'applause', 0.5), ((3, 'portugues', 1), 'chime', 0.6), ((3, 'cantar', 1), 'cheer', 0.6),
    ((4, 'final', 1), 'whistle', 0.9), ((4, 'europa', 1), 'drumroll', 0.7), ((4, 'tres', 1), 'kick', 1.0),
    ((4, 'gols', 1), 'kick', 0.9), ((4, 'noite', 1), 'applause', 1.0), ((4, 'festa', 1), 'thunder', 0.4),
    ((4, 'avenida', 1), 'horn', 0.7), ((4, 'madrugada', 1), 'bell', 0.6), ((4, 'trio', 1), 'drumroll', 0.6),
    ((4, 'sambando', 1), 'applause', 0.8), ((4, 'amanhecer', 1), 'bird', 0.8), ((5, 'voce', 1), 'swish', 0.6),
    ((5, 'madri', 1), 'camera', 0.7), ((5, 'brasil', 1), 'applause', 0.8)):
    C.sfx(max(0.0, T(*quando) - .04), nome, vol)

captions([('oitenta mil', '80 MIL'), ('às nove', 'ÀS 9'), ('dois', '2'), ('onze', '11'), ('quatrocentas', '400'), ('três gols', '3 GOLS'), ('às duas', 'ÀS 2'), ('cinco milhões', '5 MILHÕES')],
         ['NEYMAR', 'REAL', 'MADRID', '80 MIL', 'SAMBA', 'TAINÁ', 'MADRI', 'ÀS 9', 'PÃO', 'QUEIJO', 'CHURROS', 'CHAPÉU', '2', 'GOL', 'CALCANHAR', '11', 'DRIBLE', '400', 'PORTUGUÊS', 'EUROPA', '3 GOLS', 'ÀS 2', 'TRIO', 'ELÉTRICO', '5 MILHÕES', 'AMANHECER', 'VOCÊ', 'BRASIL'])
F.main(C, [(0, T(1) - .1, 'epic'), (T(1) - .1, T(2) - .1, 'comedy'), (T(2) - .1, TOTAL, 'sport')])
