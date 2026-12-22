"""Short #107: E se Neymar tivesse escolhido o Vasco em vez do Santos? — modo 2D flat (engine/py/flat2d.py).
Protagonista: Léo ('leo'), pipoqueiro do portão; o craque é 'dez' (cartoon genérico, camisa branca lisa com o 10).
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
# caricatura do Neymar por idade (engine/py/elenco.py); camisa branca e calção preto, sem escudo nem marca
F.CAST['dez'] = F.jogador('neymar', 'jovem', shirt='#f4f0e8', pants='#1d1a26', trim='#1d1a26', meia='#f4f0e8')
F.CAST['dez_mini'] = F.jogador('neymar', 'crianca', shirt='#f4f0e8', pants='#1d1a26', trim='#1d1a26', meia='#f4f0e8')
F.CAST['leo'] = dict(F.CAST['leo'], avental='#e8483a')
F.CAST['vovo'] = dict(skin='b', hair='mohawk', hc='#f2d25a', shirt='#6fbf9f', pants='#4a4a5a', shoe='#3a2a4a', glasses=True, bigode=True, bc='#eceaf2', sobr_c='#c9c5d6', rugas=True, roupa='polo', brinco='ouro')
F.CAST['seg'] = dict(skin='c', hair='calvo', hc='#1d1a26', shirt='#2a2a3a', pants='#2a2a3a', shoe='#1d1a26', roupa='terno', gravata='#ffd23f', barba='cavanhaque', larg=1.16, sobr='grossa')
for k_, (sk_, sh_, extra_) in enumerate((('a', '#4a9be8', dict(barba='rala')), ('d', '#e8483a', dict(sardas=True, rosto='crianca', larg=0.86)), ('c', '#2fbf71', dict(bigode=True, glasses=True)))):
    F.CAST[f'cli{k_}'] = dict(skin=sk_, hair='mohawk', hc='#f2d25a' if k_ == 1 else '#1d1a26', shirt=sh_, pants='#3c3c5a', shoe='#1d1a26', **extra_)
for k_, base_ in enumerate(('p1', 'p2', 'beto')):
    F.CAST[f'adv{k_}'] = dict(F.CAST[base_], roupa='uni', pants='#2a2a3a', estampa=None)

def portao_vida():
    rng = F.np.random.default_rng(15); b = CN.bandeirinhas(968, cores=('#1d1a26', '#f4f0e8'), sag=18, n=20)
    b += ''.join(CN.pessoa(x, y, 27, rng, c) for x, y, c in ((230, 1418, '#f4f0e8'), (292, 1432, '#1d1a26'), (790, 1424, '#1d1a26'), (855, 1438, '#e8483a'), (1010, 1420, '#f4f0e8')))
    for x in (60, 890):
        b += ''.join(f'<path d="M{x + 14},{1150 + 40 * k} h100" stroke="{OL}" stroke-width="5" opacity=".35"/>' for k in range(4))
    b += CN.arvore(20, 1525, .95) + CN.luminaria(205, 1190) + CN.bicicleta(935, 1525, .85, '#2a2a3a') + CN.vaso(355, 1528, 1.1) + CN.vaso(725, 1528, 1.1, '#ffd23f')
    return F.svg(b + CN.tag('rua'))
def bg_gate(light='day', seed=5):
    return F.bg_city(light, seed).replace(CN.tag('cidade'), '') + F.svg(
        f'<rect x="-40" y="1000" width="1160" height="530" fill="#f4f0e8" stroke="{OL}" stroke-width="8"/><rect x="-40" y="1000" width="1160" height="34" fill="#2a2a3a"/>'
        f'<path d="M330,1530 L330,1270 Q540,1090 750,1270 L750,1530Z" fill="#3a3a5a" stroke="{OL}" stroke-width="9"/>'
        + ''.join(f'<line x1="{x}" y1="1210" x2="{x}" y2="1530" stroke="{OL}" stroke-width="8"/>' for x in range(400, 740, 56))
        + f'<rect x="400" y="1060" width="280" height="76" rx="14" fill="#ffd23f" stroke="{OL}" stroke-width="7"/><text x="540" y="1117" font-family="Pop" font-size="52" text-anchor="middle" fill="{OL}">PORTÃO 7</text>'
        + ''.join(f'<rect x="{x}" y="1130" width="130" height="190" rx="8" fill="#c9d4e0" stroke="{OL}" stroke-width="6"/>' for x in (60, 890))) + portao_vida()
def bus(s=1.0):
    return sv(900, 420, f'<rect x="10" y="20" width="880" height="330" rx="46" fill="#e8483a" stroke="{OL}" stroke-width="10"/><rect x="10" y="240" width="880" height="34" fill="#f4f0e8"/>'
              + ''.join(f'<rect x="{x}" y="70" width="120" height="120" rx="16" fill="#c6eefc" stroke="{OL}" stroke-width="7"/>' for x in (50, 195, 340, 485)) +
              f'<rect x="640" y="66" width="110" height="280" rx="12" fill="#c6eefc" stroke="{OL}" stroke-width="7"/><rect x="775" y="70" width="100" height="130" rx="16" fill="#c6eefc" stroke="{OL}" stroke-width="7"/>'
              + ''.join(f'<circle cx="{x}" cy="350" r="56" fill="{OL}"/><circle cx="{x}" cy="350" r="26" fill="#9aa3b8"/>' for x in (200, 560)), s)
def backpack(s=1.0):
    return sv(120, 130, f'<path d="M38,24 Q60,-8 82,24" fill="none" stroke="{OL}" stroke-width="10"/><rect x="12" y="20" width="96" height="104" rx="30" fill="#4a9be8" stroke="{OL}" stroke-width="7"/><rect x="28" y="70" width="64" height="42" rx="12" fill="#7fc0ff" stroke="{OL}" stroke-width="6"/>', s)
def boot(s=1.0):
    return sv(170, 110, f'<path d="M14,18 L66,14 Q74,44 120,52 Q160,60 156,84 L18,84 Q8,50 14,18Z" fill="#ffd23f" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/><path d="M70,32 L56,46 M86,42 L72,56" stroke="{OL}" stroke-width="6"/>' + ''.join(f'<rect x="{x}" y="84" width="16" height="16" fill="{OL}"/>' for x in (26, 60, 104, 134)), s)
def popbag(s=1.0):
    return sv(200, 260, ''.join(f'<circle cx="{x}" cy="{y}" r="30" fill="#fff6d6" stroke="{OL}" stroke-width="6"/>' for x, y in ((50, 70), (150, 70), (100, 40), (75, 60), (125, 62), (100, 80)))
              + f'<path d="M20,84 L180,84 L160,250 L40,250Z" fill="#fff" stroke="{OL}" stroke-width="8"/>' + ''.join(f'<path d="M{x},88 L{x + 22},88 L{x2 + 17},246 L{x2},246Z" fill="#e8483a"/>' for x, x2 in ((40, 56), (90, 92), (140, 128))), s)
def cart(s=1.0):
    return sv(420, 600, f'<path d="M20,110 L400,110 L360,20 L60,20Z" fill="#e8483a" stroke="{OL}" stroke-width="9"/><path d="M116,110 L140,20 L200,20 L190,110Z M260,110 L250,20 L310,20 L336,110Z" fill="#fff"/>'
              f'<rect x="50" y="110" width="320" height="230" fill="#c6eefc" fill-opacity=".75" stroke="{OL}" stroke-width="8"/>' + ''.join(f'<circle cx="{75 + (k * 53) % 275}" cy="{320 - (k // 6) * 34}" r="26" fill="#fff6d6" stroke="{OL}" stroke-width="5"/>' for k in range(18))
              + f'<rect x="30" y="340" width="360" height="150" rx="14" fill="#ffd23f" stroke="{OL}" stroke-width="9"/><text x="210" y="440" font-family="Pop" font-size="66" text-anchor="middle" fill="{OL}">PIPOCA</text>'
              + ''.join(f'<circle cx="{x}" cy="530" r="54" fill="none" stroke="{OL}" stroke-width="16"/><circle cx="{x}" cy="530" r="10" fill="{OL}"/>' for x in (110, 310)), s)
def ticket(s=1.0):
    return sv(170, 100, f'<path d="M8,10 L162,10 L162,36 Q142,50 162,64 L162,92 L8,92 L8,64 Q28,50 8,36Z" fill="#ffd23f" stroke="{OL}" stroke-width="7"/><path d="M46,52 L56,34 L66,52 L86,54 L70,66 L76,84 L56,74 L38,84 L42,66 L28,54Z" fill="{OL}" transform="translate(26,-8)"/>', s)
def pole(id_, x, y):
    return obj(id_, sv(90, 330, f'<rect x="18" y="40" width="54" height="250" fill="#fff" stroke="{OL}" stroke-width="7"/>' + ''.join(f'<path d="M21,{y_} L69,{y_ - 36} L69,{y_ - 14} L21,{y_ + 22}Z" fill="{c}"/>' for y_, c in zip(range(90, 270, 34), ['#e8483a', '#4a9be8'] * 3)) + f'<circle cx="45" cy="28" r="26" fill="#ffd23f" stroke="{OL}" stroke-width="7"/><rect x="8" y="286" width="74" height="30" rx="8" fill="#9aa3b8" stroke="{OL}" stroke-width="7"/>'), x, y)
def bg_barber():
    b = ''.join(f'<rect x="{x}" y="1010" width="270" height="260" rx="22" fill="#c6eefc" stroke="{OL}" stroke-width="10"/><path d="M{x + 30},1210 L{x + 150},1040" stroke="#fff" stroke-width="22" opacity=".7"/>' for x in (70, 405, 740))
    tiles = ''.join(f'<rect x="{x}" y="{1395 + 90 * r}" width="90" height="90" fill="#2a2a3a"/>' for r in range(6) for x in range(90 * (r % 2), W, 180))
    posters = ''.join(f'<rect x="{x}" y="250" width="200" height="240" rx="10" fill="{c}" stroke="{OL}" stroke-width="7"/><circle cx="{x + 100}" cy="390" r="54" fill="#e0a878" stroke="{OL}" stroke-width="6"/><path d="M{x + 80},348 Q{x + 68},290 {x + 100},284 Q{x + 132},290 {x + 120},348Z" fill="{OL}"/>' for x, c in ((90, '#ffd23f'), (440, '#7ec8a0'), (790, '#ef6fa2')))
    rng = F.np.random.default_rng(19)
    extra = f'<rect x="0" y="1290" width="{W}" height="44" fill="#a26b45" stroke="{OL}" stroke-width="7"/>'
    extra += ''.join(f'<rect x="{x}" y="{1290 - h}" width="34" height="{h}" rx="9" fill="{c}" stroke="{OL}" stroke-width="5"/><rect x="{x + 9}" y="{1272 - h}" width="16" height="20" fill="#c9c9d6" stroke="{OL}" stroke-width="4"/>' for x, h, c in ((60, 70, '#4a9be8'), (105, 54, '#e8483a'), (150, 82, '#2fbf71'), (880, 62, '#ffd23f'), (925, 84, '#8f6cc9'), (975, 58, '#ef6fa2')))
    extra += f'<circle cx="340" cy="700" r="74" fill="#fff" stroke="{OL}" stroke-width="9"/><path d="M340,700 V654 M340,700 L374,716" stroke="{OL}" stroke-width="8"/>'
    extra += f'<rect x="640" y="630" width="300" height="200" rx="16" fill="#22213a" stroke="{OL}" stroke-width="9"/><rect x="660" y="650" width="260" height="160" fill="#3f9e4d"/><circle cx="790" cy="730" r="38" fill="none" stroke="#fff" stroke-width="5"/><path d="M790,650 v160" stroke="#fff" stroke-width="5"/>'
    extra += CN.vaso(70, 700, 1.3, '#e8483a') + CN.vaso(1010, 700, 1.3, '#ffd23f')
    extra += ''.join(CN.pessoa(x, 1420, 40, rng, c, bracos=False) for x, c in ((120, '#ffb347'), (960, '#8f6cc9')))
    extra += ''.join(f'<path d="M{x},{y} q14,-8 30,2" fill="none" stroke="#3a2616" stroke-width="7" stroke-linecap="round"/>' for x, y in ((180, 1620), (420, 1830), (700, 1700), (860, 1860), (300, 1760), (560, 1650)))
    return room('#9fd8cc', '#f4f0e8', tiles + posters + b + extra + CN.tag('interior'))

def gancho(t0, t1, first=True):
    cid = 's1' if first else 's99'; bid = cid + 'b'
    C.scene(t0, t1, F.bg_sunburst(), [ch(cid, 'dez', 540, 1930, 1.18, 'up', 'laugh', num=10), obj(bid, ball(1.25), 800, 1010)], amb='stadium', cam='push', amount=0.06, whoosh=not first)
    C.life(cid, t0, t1); C.tween('#' + bid, {'y': 0}, {'y': -120, 'duration': .42, 'repeat': rep(t0, t1, .42), 'yoyo': True, 'ease': 'sine.out'}, t0)
    tilt('NO VASCO?', T(0, 'vasco') if first else t0 + .05, t1, 590, size=120, rot=-7, sound='pop' if first else None)

# ================================================================ 1 GANCHO
t1 = cut(0, 'aos')
gancho(0, t1); C.sfx(0, 'riser', .5); C.sfx(1.2, 'thud', .3); C.flash(T(0, 'vasco') - .03); C.sfx(T(0, 'vasco'), 'cheer', .5)
C.add(shirt(10, '#f4f0e8', 1.25), 0, t1, x=130, y=250, rot=-8, sound='pop', anim='none')
C.add(sv(130, 90, f'<path d="M8,32 L70,32 L70,8 L122,45 L70,82 L70,58 L8,58Z" fill="#e8483a" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>', 1.2), T(0, 'escolhido'), t1, x=462, y=330, sound='whoosh')
C.add(shirt(10, '#1d1a26', s=1.25), T(0, 'vasco'), t1, x=650, y=250, rot=8, sound='sparkle')

# ================================================================ 2 ACONTECIMENTOS
# aos onze anos, chega de ônibus
t0, t1 = t1, cut(0, 'mochila')
C.scene(t0, t1, bg_gate(), [obj('bus1', bus(1.0), 60, 1200), ch('s2', 'dez_mini', 620, 1890, .82, 'wave', 'laugh', num=11)], cam='push', amount=.07, amb='street', dust=8)
C.tween('#bus1', {'x': -1000}, {'x': 0, 'duration': .8, 'ease': 'power2.out'}, t0); C.life('s2', t0, t1)
C.tween('#s2', {'opacity': 0, 'x': -10}, {'opacity': 1, 'x': 0, 'duration': .2}, T(0, 'desce')); C.sfx(T(0, 'desce'), 'slam', .5)
tilt('RIO DE JANEIRO', t0 + .1, t1, 120, x=80, size=60, col='#fff'); pill('NEYMAR', '11 ANOS', T(0, 'onze'), t1, 250, 100)
tilt('SÃO JANUÁRIO', T(0, 'januario'), t1, 600, size=84)
t0, t1 = t1, cut(1)
C.scene(t0, t1, bg_gate(), [ch('s2c', 'dez_mini', 540, 2010, 1.3, 'hip', 'happy', num=11)], cam='push', amount=.1, amb='street', dust=8)
C.life('s2c', t0, t1)
card(backpack(1.1), 'MOCHILA', T(0, 'mochila'), t1, 150, 220, -6, 'pop'); card(boot(1.0), 'CHUTEIRA', T(0, 'chuteira'), t1, 660, 220, 6, 'ting')
tilt('E UM SONHO', T(0, 'ombro'), t1, 620, size=84, sound='sparkle')

# Léo vende pipoca no portão
t0, t1 = t1, cut(1, 'driblar')
C.scene(t0, t1, bg_gate(), [obj('cart', cart(1.05), 590, 1230), ch('s3', 'leo', 330, 1900, 1.02, 'wave', 'happy')], cam='panR', amb='street', dust=8)
C.life('s3', t0, t1); C.tween('#s3', {'x': -60}, {'x': 0, 'duration': .5}, t0)
pill('PIPOQUEIRO', 'LÉO', t0 + .15, t1, 250, 110, 'pop'); tilt('PIPOCA QUENTINHA', T(1, 'pipoca'), t1, 600, size=72, sound='coin')

# o menino dribla quatro seguranças
t0, t1 = t1, cut(1, 'decide')
g = [ch(f'sg{k}', 'seg', 190 + 235 * k, 1660, .62, ('shrug', 'temple', 'shrug', 'temple')[k], 'surprise') for k in range(4)]
C.scene(t0, t1, bg_gate(), g + [obj('mov', ch('s4', 'dez_mini', 100, 1880, .85, 'run', 'laugh', num=11), 0, 0), obj('b4', ball(.8), 200, 1760)], cam='push', amount=.05, amb='street')
for k in range(4): C.life(f'sg{k}', t0, t1)
C.life('s4', t0, t1, bob=18); d = t1 - t0
C.tween('#mov', {'x': 0}, {'x': 860, 'duration': round(d, 3), 'ease': 'none'}, t0); C.tween('#b4', {'x': 0}, {'x': 860, 'duration': round(d, 3), 'ease': 'none'}, t0)
C.tween('#b4', {'y': 0}, {'y': -70, 'duration': .22, 'repeat': rep(t0, t1, .22) - 2, 'yoyo': True}, t0); spin('b4', t0, t1, 1000)
counter('SEGURANÇAS DRIBLADOS', 4, t0 + .15, t1, 250, d * .2, 130, 'boing')
tilt('SÓ PRA BUSCAR A BOLA', T(1, 'buscar'), t1, 600, size=64)

# o primeiro saquinho
t0, t1 = t1, cut(2)
C.scene(t0, t1, bg_gate('sunset'), [obj('cart2', cart(.95), 640, 1080), ch('s5', 'leo', 330, 1920, 1.1, 'point', 'happy'), ch('s5b', 'dez_mini', 800, 1900, .82, 'cheer', 'laugh', num=11), obj('bag', popbag(.8), 480, 1290)], cam='push', amount=.09, amb='street',
        beams=F.beams_svg(780, 300, 2, '#ffd9a0', -18, .2), dust=10, dust_col='#ffd9a0')
C.life('s5', t0, t1); C.life('s5b', t0, t1); C.tween('#bag', {'y': 0, 'rotation': -6}, {'y': -24, 'rotation': 6, 'duration': .5, 'repeat': rep(t0, t1, .5), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
pill('PRA ELE', '1º SAQUINHO', T(1, 'primeiro'), t1, 250, 100, 'sparkle'); tilt('TODOS OS DIAS', T(1, 'todos'), t1, 600, size=84, sound='tick'); C.sfx(T(1, 'guardar'), 'pop', .6)

# estreia aos dezessete: três gols em vinte minutos
t0, t1 = t1, cut(2, 'fila')
gols = [T(2, 'tres'), T(2, 'tres') + .45, T(2, 'tres') + .9]
C.scene(t0, t1, F.bg_stadium('night') , [crowd('cr6', 1080, 9, 40, 3), obj('gl6', goal(1.0), 180, 1130), ch('s6', 'dez', 400, 1900, 1.0, 'run', 'laugh', num=10), obj('b6', ball(.95), 590, 1740)], cam='push', amount=.08, shake=gols[-1:], amb='stadium',
        beams=F.beams_svg(120, 80, 1, '#fff6c8', -22, .3) + F.beams_svg(960, 80, 1, '#fff6c8', 22, .3), dust=8)
C.life('s6', t0, t1, bob=14); jump('cr6', t0, t1)
for a in gols:
    C.tween('#b6', {'x': 0, 'y': 0, 'scale': 1}, {'x': 120, 'y': -430, 'scale': .6, 'duration': .3, 'ease': 'power2.out'}, a); C.sfx(a + .28, 'cheer', .45)
clock('17 ANOS', t0 + .1, t1, 130, size=84); C.add(shirt(10, '#f4f0e8', .95), T(2, 'camisa'), T(2, 'tres') - .05, x=430, y=360, rot=6, sound='sparkle')
for k, a in enumerate(gols): C.add(f'<div class="stamp" style="font-size:74px;color:#2fa86a;border-color:#2fa86a">GOL {k + 1}</div>', a, t1, x=70 + 320 * k, y=360, anim='stamp', rot=(-6, 4, -4)[k], sound=None)
pill('EM APENAS', '20 MINUTOS', T(2, 'vinte'), t1, 590, 84, 'tick')

# fila de sete voltas
t0, t1 = t1, cut(3)
C.scene(t0, t1, F.bg_city('day', 11), [crowd('q1', 1230, 11, 36, 11, arms=False), crowd('q2', 1430, 9, 46, 12, arms=False), crowd('q3', 1660, 7, 60, 13)], cam='panL', amb='street', dust=6)
for q, dx in (('q1', 60), ('q2', -60), ('q3', 60)): C.tween('#' + q, {'x': -dx}, {'x': dx, 'duration': round(t1 - t0, 3), 'ease': 'none'}, t0)
C.add(ticket(1.5), T(2, 'ingresso'), T(2, 'sete') - .05, x=410, y=250, rot=-8, sound='coin')
counter('VOLTAS NO QUARTEIRÃO', 7, T(2, 'sete'), t1, 250, .14, 150); tilt('FILA PRO JOGO', t0 + .1, t1, 600, size=84)

# um corte só na barbearia
t0, t1 = t1, cut(3, 'ate')
C.scene(t0, t1, bg_barber(), [pole('pl', 40, 1020)] + [ch(f'cl{k}', f'cli{k}', 230 + 310 * k, 1900, .84, ('hip', 'wave', 'cheer')[k], 'happy') for k in range(3)], cam='panR', amb='room', beams=F.beams_svg(780, 200, 2, '#fff6c8', -18, .18), dust=8)
for k in range(3):
    C.life(f'cl{k}', t0, t1); C.tween(f'#cl{k}', {'opacity': 0, 'y': 160}, {'opacity': 1, 'y': 0, 'duration': .3, 'ease': 'back.out(1.6)'}, t0 + .25 + .55 * k); C.sfx(t0 + .25 + .55 * k, 'pop', .5)
tilt('NO ANO SEGUINTE', t0 + .1, t1, 120, x=80, size=64, col='#fff'); pill('BARBEARIA DO BAIRRO', '1 CORTE SÓ', T(3, 'corte'), t1, 540, 96, 'ting')

# o avô de moicano loiro
t0, t1 = t1, cut(4)
C.scene(t0, t1, bg_barber(), [ch('s9', 'vovo', 640, 2050, 1.3, 'hip', 'laugh'), ch('s9b', 'leo', 200, 1880, .82, 'temple', 'surprise')], cam='drama', rot=-3, amount=.06, amb='room', dust=8)
C.life('s9', t0, t1, bob=12); C.life('s9b', t0, t1)
pill('AVÔ DO LÉO', '82 ANOS', T(3, 'oitenta'), t1, 250, 110, 'boing'); tilt('MOICANO LOIRO!', T(3, 'moicano'), t1, 600, size=92, sound='sparkle')

# final: sessenta mil, seis jogadores
t0, t1 = t1, cut(4, 'marca')
C.scene(t0, t1, F.bg_stadium('night', 9), [crowd('cr10', 1060, 10, 38, 5)] + [ch(f'r{k}', f'adv{k % 3}', 130 + 165 * k, 1560 + 40 * (k % 2), .48, 'shrug', 'surprise') for k in range(6)]
        + [obj('m10', ch('s10', 'dez', 120, 1900, .95, 'run', 'laugh', num=10), 0, 0), obj('b10', ball(.85), 260, 1740)], cam='panR', amb='stadium', beams=F.beams_svg(120, 80, 1, '#fff6c8', -22, .3) + F.beams_svg(960, 80, 1, '#fff6c8', 22, .3), dust=8)
jump('cr10', t0, t1); C.life('s10', t0, t1, bob=18)
for k in range(6): C.life(f'r{k}', t0, t1)
a = T(4, 'passa') - .1
C.tween('#m10', {'x': 0}, {'x': 760, 'duration': round(t1 - a, 3), 'ease': 'none'}, a); C.tween('#b10', {'x': 0}, {'x': 760, 'duration': round(t1 - a, 3), 'ease': 'none'}, a); spin('b10', t0, t1, 1100)
tilt('A FINAL', t0 + .05, t1, 120, x=80, size=76, col='#fff'); C.sfx(T(4, 'final'), 'crowd', .6)
pill('NO ESTÁDIO', '60 MIL PESSOAS', T(4, 'sessenta'), a - .02, 270, 90, 'cheer', .5); counter('JOGADORES PRA TRÁS', 6, a, t1, 270, max(.16, (t1 - a) * .13), 140, 'boing')

# gol no último minuto (fato mais forte)
t0, t1 = t1, cut(4, 'bairro') - .1
C.silence(t0, .6); C.sfx(t0 - 1.2, 'riser', .5)
C.scene(t0, t1, F.bg_stadium('night', 9), [crowd('cr11', 1060, 9, 42, 6), obj('gl11', goal(1.1), 144, 1120), obj('b11', ball(1.0), 480, 1330), ch('s11', 'dez', 540, 2060, 1.25, 'up', 'laugh', num=10)], cam='drama', rot=3, amount=.07, shake=(t0 + .05,), amb='stadium', trans='cut')
C.life('s11', t0, t1, bob=20); jump('cr11', t0, t1, 34, .22); C.flash(t0); C.sfx(t0 + .1, 'cheer', .8)
C.tween('#b11', {'scale': 1.5, 'y': 200}, {'scale': .8, 'y': -120, 'duration': .3, 'ease': 'power2.out'}, t0)
tilt('GOOOL!', t0 + .02, t1, 330, size=190, rot=-7, sound=None); clock("90'", T(4, 'ultimo'), t1, 130, size=100); tilt('ÚLTIMO MINUTO', T(4, 'minuto'), t1, 620, size=80, sound='tick')

# cinco dias de festa
t0, t1 = t1, cut(5) - .1
C.scene(t0, t1, F.bg_city('night', 7), [crowd('cr12', 1260, 9, 42, 8), ch('s12c', 'vovo', 860, 1840, .82, 'up', 'laugh'), ch('s12b', 'tia', 210, 1840, .82, 'cheer', 'laugh'), ch('s12', 'leo', 540, 1910, 1.05, 'up', 'laugh'), confetti(t0, t1)], cam='push', amount=.08, amb='street', dust=8)
for c_ in ('s12', 's12b', 's12c'): C.life(c_, t0, t1, bob=26)
jump('cr12', t0, t1, 26, .25)
counter('DIAS DE FESTA', 5, T(4, 'cinco'), t1, 250, .16, 150, 'sparkle'); tilt('O BAIRRO TODO', T(4, 'inteiro'), t1, 610, size=84); C.sfx(T(4, 'danca'), 'cheer', .5)
C.add(note('#ffd23f', 1.2), T(4, 'danca'), t1, x=130, y=340, rot=-10, sound='pop'); C.add(note('#ef6fa2', 1.2), T(4, 'rua'), t1, x=850, y=340, rot=10, sound='pop')

# ================================================================ 3 PERGUNTA FINAL
t0, t1 = t1, END + .08
C.scene(t0, t1, F.bg_sunburst(), [ch('s13', 'leo', 540, 2330, 1.75, 'point', 'happy')], amb='street', cam='push', amount=.05)
C.life('s13', t0, t1, talk=[(T(5), END)]); C.sfx(t0 + .05, 'notif', .8)
tilt('E VOCÊ?', T(5, 'voce'), t1, 140, size=120, rot=-7, sound='sparkle'); bubble('LÉO', 'IRIA VER ESSE MENINO JOGAR?', T(5, 'iria'), t1, 360)
gancho(t1, TOTAL, first=False)

# ---------- efeitos ligados a cada acontecimento
for quando, nome, vol in (
    ((0, 'se', 1), 'whistle', 0.6), ((0, 'santos', 1), 'applause', 0.6), ((0, 'aos', 1), 'horn', 0.5),
    ((0, 'onibus', 1), 'horn', 0.7), ((0, 'mochila', 1), 'thud', 0.5), ((0, 'chuteira', 1), 'kick', 0.7),
    ((0, 'ombro', 1), 'bird', 0.6), ((1, 'leo', 1), 'bell', 0.5), ((1, 'portao', 1), 'dog', 0.5),
    ((1, 'menino', 1), 'whistle', 0.5), ((1, 'driblar', 1), 'swish', 0.8), ((1, 'quatro', 1), 'swish', 0.7),
    ((1, 'segurancas', 1), 'horn', 0.4), ((1, 'bola', 1), 'kick', 0.9), ((1, 'saquinho', 1), 'coin', 0.7),
    ((1, 'dias', 1), 'bird', 0.6), ((2, 'dezessete', 1), 'whistle', 0.7), ((2, 'estreia', 1), 'applause', 0.8),
    ((2, 'tres', 1), 'kick', 0.9), ((2, 'gols', 1), 'kick', 0.9), ((2, 'minutos', 1), 'kick', 0.9),
    ((2, 'fila', 1), 'crowd', 0.6), ((2, 'ingresso', 1), 'cash', 0.6), ((2, 'voltas', 1), 'horn', 0.5),
    ((2, 'quarteirao', 1), 'dog', 0.5), ((3, 'seguinte', 1), 'bird', 0.5), ((3, 'barbeiro', 1), 'bell', 0.5),
    ((3, 'corte', 1), 'swish', 0.8), ((3, 'cabelo', 1), 'click', 0.9), ((3, 'avo', 1), 'ting', 0.5),
    ((3, 'moicano', 1), 'boing', 0.7), ((3, 'loiro', 1), 'camera', 0.7), ((4, 'final', 1), 'whistle', 0.9),
    ((4, 'sessenta', 1), 'drumroll', 0.6), ((4, 'passa', 1), 'swish', 0.8), ((4, 'jogadores', 1), 'kick', 0.8),
    ((4, 'marca', 1), 'kick', 1.0), ((4, 'minuto', 1), 'applause', 1.0), ((4, 'bairro', 1), 'drumroll', 0.6),
    ((4, 'rua', 1), 'horn', 0.6), ((4, 'dias', 1), 'applause', 0.8), ((5, 'estadio', 1), 'applause', 0.7),
    ((5, 'menino', 1), 'kick', 0.7), ((5, 'jogar', 1), 'whistle', 0.6)):
    C.sfx(max(0.0, T(*quando) - .04), nome, vol)

captions([('são januário', 'SÃO JANUÁRIO'), ('aos onze', 'AOS 11'), ('quatro', '4'), ('aos dezessete', 'AOS 17'), ('camisa dez', 'CAMISA 10'), ('três gols', '3 GOLS'), ('vinte', '20'), ('sete', '7'),
          ('oitenta e dois', '82'), ('sessenta mil', '60 MIL'), ('seis', '6'), ('cinco', '5')],
         ['NEYMAR', 'VASCO', 'SANTOS', 'AOS 11', 'SÃO JANUÁRIO', 'LÉO', 'PIPOCA', '4', 'SAQUINHO', 'AOS 17', 'CAMISA 10', '3 GOLS', '20', '7', 'BARBEIRO', '82', 'MOICANO', 'LOIRO', '60 MIL', '6', 'ÚLTIMO', '5', 'FESTA', 'VOCÊ', 'JOGAR'])
F.main(C, [(0, TOTAL, 'sport')])
