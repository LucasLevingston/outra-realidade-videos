"""Kit dos Shorts de futebol (2D flat): o vídeo é uma sequência de ACONTECIMENTOS (companheiros, rivais, partidas, placares, títulos) com jogadores
reais nomeados em caricatura, sem escudo nem marca. Uso: K = Kit(PROJ); K.gancho(...); K.cena(...); K.pergunta(...); K.fim(...)."""
import os, json, re, unicodedata, difflib
import flat2d as F
import cenario as CN
from flat2d import char, esc, OL, W, H

fold = lambda w: ''.join(c for c in unicodedata.normalize('NFD', re.sub(r'[^\wà-ú]', '', w.lower())) if unicodedata.category(c) != 'Mn')

# ---------- uniformes (só cores e listras)
def _u(shirt, pants, trim, meia=None, listras=None):
    d = dict(shirt=shirt, pants=pants, trim=trim, meia=meia or shirt)
    if listras: d.update(estampa='listras', cor2=listras)
    return d
KIT = {
    'brasil': _u('#ffd23f', '#3a6fd0', '#1f7a45', '#f4f0e8'), 'milan': _u('#d0342c', '#f4f0e8', '#1d1a26', '#1d1a26', '#1d1a26'),
    'inter': _u('#2457b8', '#1d1a26', '#f4f0e8', '#1d1a26', '#1d1a26'), 'liverpool': _u('#c4182c', '#c4182c', '#f4f0e8'),
    'franca': _u('#1f3a7a', '#f4f0e8', '#e8483a', '#e8483a'), 'italia': _u('#1f62c8', '#f4f0e8', '#ffffff', '#1f62c8'),
    'flamengo': _u('#c8102e', '#f4f0e8', '#1d1a26', '#1d1a26', '#1d1a26'), 'santos': _u('#f4f0e8', '#f4f0e8', '#1d1a26'),
    'penarol': _u('#ffd23f', '#1d1a26', '#1d1a26', '#1d1a26', '#1d1a26'), 'barca': _u('#1f3f94', '#1f2a6a', '#ffd23f', '#1f2a6a', '#9a1f4a'),
    'argentina': _u('#8ccdf0', '#1d1a26', '#f4f0e8', '#f4f0e8', '#f4f0e8'), 'alemanha': _u('#f4f0e8', '#1d1a26', '#c4182c'),
    'roma': _u('#8a1f36', '#8a1f36', '#ffb347'), 'bayern': _u('#d8232a', '#d8232a', '#f4f0e8'), 'tottenham': _u('#f4f0e8', '#1f2a5a', '#1f2a5a'),
    'real': _u('#f8f6f0', '#f8f6f0', '#8f6cc9'), 'napoli': _u('#4ab8ec', '#f4f0e8', '#f4f0e8'), 'portugal': _u('#c4182c', '#1f6a40', '#ffd23f'),
    'holanda': _u('#ff7a1a', '#f4f0e8', '#1d1a26', '#ff7a1a'), 'yashin': _u('#22202e', '#22202e', '#f4f0e8', '#22202e'), 'mundo': _u('#3a4fb8', '#f4f0e8', '#ffd23f', '#3a4fb8'),
    'verde': _u('#3f9e6a', '#f4f0e8', '#f4f0e8', '#3f9e6a'),
    'goleiro_v': _u('#2fbf71', '#2fbf71', '#1d1a26'), 'goleiro_p': _u('#2a2a3a', '#2a2a3a', '#ffd23f'), 'goleiro_l': _u('#ff8a2a', '#ff8a2a', '#1d1a26'),
}

def ball(size=130):
    return (f'<svg viewBox="0 0 100 100" width="{size}" height="{size}" style="display:block;overflow:visible"><circle cx="50" cy="50" r="45" fill="#fff" stroke="{OL}" stroke-width="6"/>'
            f'<polygon points="50,32 67,45 60,65 40,65 33,45" fill="{OL}"/><path d="M50,32 L50,8 M67,45 L90,37 M60,65 L74,85 M40,65 L26,85 M33,45 L10,37" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M82,20 Q100,52 78,84 Q90,50 82,20Z" fill="#14101c" opacity=".15"/></svg>')
def trofeu(size=260, c1='#e6e9f2', c2='#aab0c4', orelhas=True):
    a = (f'<path d="M45,40 Q0,30 12,88 Q24,130 72,118 M155,40 Q200,30 188,88 Q176,130 128,118" fill="none" stroke="{OL}" stroke-width="22" stroke-linecap="round"/>'
         f'<path d="M45,40 Q0,30 12,88 Q24,130 72,118 M155,40 Q200,30 188,88 Q176,130 128,118" fill="none" stroke="{c2}" stroke-width="10" stroke-linecap="round"/>') if orelhas else ''
    return (f'<svg viewBox="0 0 200 240" width="{size}" height="{size * 1.2:.0f}" style="display:block;overflow:visible">{a}'
            f'<path d="M40,20 L160,20 Q160,130 100,140 Q40,130 40,20Z" fill="{c1}" stroke="{OL}" stroke-width="7"/><path d="M125,24 L156,24 Q154,120 104,136 Q128,96 125,24Z" fill="{c2}"/>'
            f'<path d="M56,34 Q56,88 76,112" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'
            f'<ellipse cx="100" cy="21" rx="60" ry="9" fill="{c2}" stroke="{OL}" stroke-width="5"/><path d="M42,46 Q100,60 158,46 M47,64 Q100,78 153,64" fill="none" stroke="{OL}" stroke-width="2.5" opacity=".6"/><path d="M60,104 Q100,150 140,104" fill="none" stroke="{OL}" stroke-width="2.5" opacity=".5"/>'
            f'<path d="M100,70 l7,15 16,2 -12,11 3,16 -14,-8 -14,8 3,-16 -12,-11 16,-2Z" fill="#fff6c8" stroke="{OL}" stroke-width="3" stroke-linejoin="round"/><path d="M68,42 Q67,70 76,92" fill="none" stroke="#fff" stroke-width="3" opacity=".7" stroke-linecap="round"/>'
            f'<rect x="88" y="138" width="24" height="40" fill="{c2}" stroke="{OL}" stroke-width="6"/><rect x="52" y="176" width="96" height="46" rx="8" fill="#6a4632" stroke="{OL}" stroke-width="7"/><ellipse cx="100" cy="160" rx="19" ry="8" fill="{c1}" stroke="{OL}" stroke-width="4"/><rect x="72" y="188" width="56" height="21" rx="4" fill="#ffd98a" stroke="{OL}" stroke-width="3.5"/><path d="M80,195 h40 M84,202 h32" stroke="{OL}" stroke-width="2.5"/><path d="M60,184 v28" stroke="#fff" stroke-width="4" opacity=".35"/></svg>')
TACA = {'champions': lambda: trofeu(250), 'mundo': lambda: trofeu(230, '#ffd23f', '#d89a20', False), 'ouro': lambda: trofeu(230, '#ffd23f', '#d89a20'), 'liberta': lambda: trofeu(230, '#d8c9a0', '#9a8458')}
def gol(s=1.0):
    net = ''.join(f'<line x1="{x}" y1="20" x2="{x}" y2="330" stroke="#fff" stroke-width="4" opacity=".75"/>' for x in range(50, 690, 40)) + ''.join(f'<line x1="20" y1="{y}" x2="700" y2="{y}" stroke="#fff" stroke-width="4" opacity=".75"/>' for y in range(50, 330, 40))
    return (f'<svg viewBox="0 0 720 340" width="{720 * s:.0f}" height="{340 * s:.0f}" style="overflow:visible;display:block">{net}'
            f'<path d="M20,336 V20 H700 V336" fill="none" stroke="{OL}" stroke-width="30"/><path d="M20,336 V20 H700 V336" fill="none" stroke="#fff" stroke-width="17"/></svg>')
def estadio(light, cores, seed):
    s = F.bg_stadium(light, seed); k = [0]
    def rep(m): k[0] += 1; return f'r="16" fill="{cores[(k[0] * 7 + k[0] // 5) % len(cores)]}"'
    s = re.sub(r'r="16" fill="#\w+"', rep, s)
    if light == 'night': s = re.sub(r'<circle cx="880" cy="300" r="80"[^>]+/>', '', s)
    return s
def bandeiroes(cores):
    """bandeirões da torcida atrás dos jogadores"""
    out = ''
    for k, x in enumerate((60, 330, 760, 990)):
        c, d = cores[k % len(cores)], cores[(k + 1) % len(cores)]
        out += (f'<g class="band"><path d="M{x},1080 V690" stroke="{OL}" stroke-width="10"/><path d="M{x},700 q50,-30 100,0 q50,30 100,0 v96 q-50,30 -100,0 q-50,-30 -100,0Z" fill="{c}" stroke="{OL}" stroke-width="6"/>'
                f'<path d="M{x + 6},746 q46,-28 94,0 q50,30 94,0" fill="none" stroke="{d}" stroke-width="24"/></g>')
    return F.svg(out)
def fachos(): return F.beams_svg(200, 90, 2, '#fff6d8', -14, 0.26) + F.beams_svg(900, 90, 2, '#fff6d8', 14, 0.26)
def _fit(text, size, wmax=940): return min(size, int(wmax / (max(1, len(str(text))) * 0.70)))

class Kit:
    def __init__(s, proj):
        s.proj = proj; s.n = 0; s.auto = []
        ASR = [w for w in json.load(open(os.path.join(proj, 'audio', 'words.json'), encoding='utf-8'))['short'] if fold(w[0])]
        TXT = [t for t in open(os.path.join(proj, 'script', 'short.txt'), encoding='utf-8').read().split() if fold(t)]
        s.N = N = [fold(t) for t in TXT]; out = [None] * len(TXT)
        def spread(i1, i2, a, b):
            ln = [len(N[i]) + 1.5 for i in range(i1, i2)]; t = a
            for i, l in zip(range(i1, i2), ln):
                d = (b - a) * l / sum(ln); out[i] = [TXT[i], t, t + d]; t += d
        for tag_, i1, i2, j1, j2 in difflib.SequenceMatcher(None, N, [fold(w[0]) for w in ASR], autojunk=False).get_opcodes():
            if tag_ == 'equal':
                for i, j in zip(range(i1, i2), range(j1, j2)): out[i] = [TXT[i], ASR[j][1], ASR[j][2]]
            elif tag_ == 'replace': spread(i1, i2, ASR[j1][1], ASR[j2 - 1][2])
            elif tag_ == 'delete':
                a = ASR[j1 - 1][2] if j1 else 0.0; b = ASR[j1][1] if j1 < len(ASR) else ASR[-1][2]
                if b - a >= 0.12 * (i2 - i1): spread(i1, i2, a, b)
                elif i1: spread(i1 - 1, i2, out[i1 - 1][1], max(b, out[i1 - 1][2]))
                else: spread(i1, i2, 0.0, max(b, 0.1 * (i2 - i1)))
        s.words = out; s.total = round(out[-1][2] + 0.62, 2)
        s.C = F.Comp(proj, s.total)

    # ---------- âncoras
    def at(s, phrase, n=1):
        p = [fold(x) for x in phrase.split()]
        hits = [i for i in range(len(s.N) - len(p) + 1) if s.N[i:i + len(p)] == p]
        if len(hits) < n: raise KeyError(phrase)
        return max(0.0, s.words[hits[n - 1]][1] - 0.06)
    def t(s, v): return s.at(v) if isinstance(v, str) else v

    # ---------- elementos de tela
    def cen(s, html_, t0, t1, y, **k):
        s.C.add(html_, t0, t1, x=None, y=y, **k); s.C.els[-1] = s.C.els[-1].replace('style="', 'style="left:540px;translate:-50% 0;', 1)
    def titulo(s, text, t0, t1, y=210, size=100, col='#ffd23f', rot=-4, sound='pop'):
        s.cen(f'<div class="tilt" style="font-size:{_fit(text, size)}px;color:{col}">{esc(text)}</div>', t0, t1, y, rot=rot, sound=sound)
    def pill(s, label, value, t0, t1, y=360, size=96, sound='ting'):
        s.cen(f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:{_fit(value, size, 860)}px"><span class="l">{esc(label)}</span>{esc(value)}</div>', t0, t1, y, sound=sound)
    def placar(s, a, ga, gb, b, t0, t1, y=520, sound='stamp'):
        fs = 46 if max(len(a), len(b)) > 8 else 56
        nome = lambda n: f'<span style="display:inline-block;min-width:270px;text-align:center;font-size:{fs}px">{esc(n)}</span>'
        s.cen(f'<div style="display:flex;align-items:center;gap:16px;background:#14101c;border:8px solid #f4f0e8;border-radius:28px;padding:10px 22px;color:#fff;font-family:Pop;white-space:nowrap">{nome(a)}'
              f'<span style="background:#ffd23f;color:#14101c;border-radius:16px;padding:0 22px;font-size:74px">{ga} × {gb}</span>{nome(b)}</div>', t0, t1, y, anim='up', sound=sound, vol=0.6)
    def nome(s, text, x, y, t0, t1, size=36):
        w = 440
        s.C.add(f'<div style="width:{w}px;text-align:center"><span style="display:inline-block;background:#14101c;color:#fff;border:5px solid #ffd23f;border-radius:30px;padding:2px 20px;font-family:Pop;font-size:{size}px;white-space:nowrap">{esc(text)}</span></div>',
                t0, t1, x=x - w // 2, y=y, anim='pop', sound=None, z=3)
    def stamp(s, text, t0, t1, x, y, col='#2fa86a', rot=-6, size=76, sound='stamp'):
        s.C.add(f'<div class="stamp" style="font-size:{size}px;color:{col};border-color:{col}">{esc(text)}</div>', t0, t1, x=x, y=y, anim='stamp', rot=rot, sound=sound, vol=0.6)

    def confete(s, sid, t0, t1, n=24, cols=('#ffd23f', '#2fbf71', '#4a9be8', '#ffffff')):
        out = ''
        for k in range(n):
            x = (k * 173 + 40) % 1060; y = (k * 311) % 1700 - 200
            out += f'<div id="{sid}cf{k}" style="position:absolute;left:{x}px;top:{y}px;width:18px;height:28px;background:{cols[k % len(cols)]};border:3px solid {OL}"></div>'
            s.C.tween(f'#{sid}cf{k}', {'y': -300, 'rotation': k * 40}, {'y': 520, 'x': (k % 5 - 2) * 40, 'rotation': k * 40 + 360, 'duration': round(t1 - t0 + 0.4, 3), 'ease': 'none'}, max(0, t0 - 0.2))
        return out

    # ---------- jogadores
    def _jog(s, cid, who, kit, num, x, y, sc, pose, face, idade='adulto', over=None):
        key = f'{who}_{kit}_{idade}'
        F.CAST[key] = F.jogador(who, idade, **dict(KIT[kit], **(over or {})))
        ch = char(cid, key, x, y, sc, pose, face)
        if num:
            col = '#14101c' if KIT[kit]['shirt'] in ('#f4f0e8', '#ffd23f', '#f8f6f0', '#8ccdf0') else '#ffffff'
            ch = ch.replace(f'<g id="{cid}-h"', f'<text x="0" y="-270" font-family="Pop" font-size="86" font-weight="700" text-anchor="middle" fill="{col}" stroke="{OL}" stroke-width="{3 if col == "#ffffff" else 0}">{num}</text><g id="{cid}-h"', 1)
        return ch
    LAYOUT = {1: ([540], 1.12, 1800), 2: ([290, 790], 0.90, 1800), 3: ([190, 540, 890], 0.72, 1800), 4: ([150, 410, 670, 930], 0.56, 1790)}

    def _fila(s, p, jogadores, t0, t1, y=None, sc=None, xs=None, nomes=True):
        """jogadores: dict(who, kit, num, pose, face, nome, quando, idade, over, x). quando: âncora em que entra."""
        lx, lsc, ly = s.LAYOUT[len(jogadores)]; xs = xs or lx; sc = sc or lsc; y = y or ly; out = []; ids = []
        for k, j in enumerate(jogadores):
            cid = f'{p}j{k}'; x = xs[k]
            yy = y + (60 if len(jogadores) == 3 and k == 1 else 0)
            out.append(s._jog(cid, j['who'], j['kit'], j.get('num'), x, yy, sc * j.get('s', 1.0), j.get('pose', 'hang'), j.get('face', 'happy'), j.get('idade', 'adulto'), j.get('over')))
            a = max(t0, s.t(j.get('quando', t0))); ids.append((cid, a))
            if a > t0 + 0.05:
                s.C.tween('#' + cid, {'y': 700, 'opacity': 0}, {'y': 0, 'opacity': 1, 'duration': 0.3, 'ease': 'back.out(1.4)'}, a); s.C.sfx(a, 'pop', 0.6)
            if nomes and j.get('nome'): s.nome(j['nome'], x, min(yy + 8, 1822), a, t1, 34 if len(jogadores) == 4 else 42)
        for k, (cid, a) in enumerate(ids): s.C.life(cid, t0, t1, bob=8 + 3 * (k % 3))
        return out

    def _bola(s, bid, quando, t0, de, para, dur=0.4, sound='kick', curva=0):
        a = s.t(quando); x0, y0 = de; x1, y1 = para
        s.C.tween('#' + bid, {'x': 0, 'y': 0, 'rotation': 0}, {'x': x1 - x0, 'y': y1 - y0, 'rotation': 720, 'duration': dur, 'ease': 'power2.out'}, a)
        if sound: s.C.sfx(a, sound, 0.9)

    # ---------- cenas
    def cena(s, t0, t1, jogadores, cores=('#ffd23f', '#2fbf71', '#4a9be8', '#f4f0e8'), light='night', cam='push', trave=False, fila=None,
             gols=(), passes=(), taca=None, arranca=None, drible=None, chuva=None, festa=None, flash=None, shake=(), silencio=False, extra=()):
        """gols/passes: âncoras. gols = bola no gol; passes = bola entre jogadores. taca=(tipo, âncora). arranca=(índice, âncora). drible=(índice do marcador, âncora)."""
        C = s.C; s.n += 1; p = f'c{s.n}'; t0 = s.t(t0); t1 = s.t(t1)
        if silencio: C.silence(t0, 0.5)
        chars = [bandeiroes(cores)]
        if trave or gols: chars.append(f'<div style="position:absolute;left:180px;top:1010px">{gol(1.0)}</div>')
        js = s._fila(p, jogadores, t0, t1, **(fila or {}))
        chars += js
        xs = (fila or {}).get('xs') or s.LAYOUT[len(jogadores)][0]
        if gols or passes:
            chars.append(f'<div id="{p}b" style="position:absolute;left:{xs[0] + 40}px;top:1690px">{ball(110)}</div>')
        if festa or taca: chars.append(s.confete(p, s.t(festa or taca[1]), t1, 22, cores))
        C.scene(t0, t1, estadio(light, cores, 11 + s.n), chars, cam=cam, amount=0.09, amb='stadium', beams=fachos() if light == 'night' else '', dust=8,
                trans='cut' if silencio else 'dissolve', shake=[s.t(v) for v in shake], rot=2 if cam == 'drama' else 0)
        C.sfx(t0 + 0.12, 'crowd', 0.35)
        for i, sel in enumerate(('.band',)):
            C.tween(f'#{C.scenes[-1][2]}c {sel}', {'y': 0}, {'y': -18, 'duration': 0.4, 'repeat': max(1, int((t1 - t0) / 0.4)), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
        for v in list(gols) + list(passes) + [x for x in (taca and taca[1], festa, flash) if x] + list(shake):
            assert t0 - 0.2 <= s.t(v) < t1, f'âncora fora da cena: {v!r} ({s.t(v):.2f} fora de {t0:.2f}-{t1:.2f})'
        for k, v in enumerate(gols):
            a = s.t(v)
            s._bola(p + 'b', a, t0, (xs[0] + 40, 1690), (430 + (k % 3 - 1) * 170, 1080), 0.34)
            C.sfx(a + 0.3, 'cheer', 0.5); s.stamp('GOL!' if len(gols) == 1 else f'GOL {k + 1}', a + 0.25, t1, 70 + (k % 3) * 340 if len(gols) > 1 else 370, 660 if k < 3 else 700, rot=(-7, 5, -4)[k % 3], size=68)
        for k, v in enumerate(passes):
            a = s.t(v); i0, i1 = k % len(xs), (k + 1) % len(xs)
            s._bola(p + 'b', a, t0, (xs[0] + 40, 1690), (xs[i1] - 30, 1620), 0.3); C.sfx(a + 0.28, 'click', 0.5)
        if arranca:
            i, v = arranca; a = s.t(v)
            C.tween(f'#{p}j{i}', {'x': -340}, {'x': 60, 'duration': round(min(1.3, t1 - a), 3), 'ease': 'power2.in'}, a); C.sfx(a, 'swish', 0.9)
        if drible:
            i, v = drible; a = s.t(v)
            C.tween(f'#{p}j{i}', {'rotation': 0, 'x': 0}, {'rotation': 24, 'x': 60, 'transformOrigin': '50% 95%', 'duration': 0.3, 'ease': 'power2.out'}, a); C.sfx(a, 'swish', 0.8); C.sfx(a + 0.15, 'boing', 0.6)
        if taca:
            tipo, v = taca; a = s.t(v)
            s.C.add(TACA[tipo](), a, t1, x=420, y=990, anim='up', sound='sparkle'); C.sfx(a + 0.2, 'applause', 0.7); C.sfx(a + 0.45, 'camera', 0.5)
        if flash: C.flash(s.t(flash))
        return p

    def gancho(s, t0, t1, jogadores, linhas, first=True, sun=('#ffe36a', '#2fbf71')):
        C = s.C; s.n += 1; p = f'g{s.n}'; t0 = s.t(t0); t1 = s.t(t1)
        xs, sc, y = s.LAYOUT[len(jogadores)]
        js = s._fila(p, [dict(j, quando=t0) for j in jogadores], t0, t1, y=1800, nomes=True)
        C.scene(t0, t1, F.bg_sunburst(*sun), [s.confete(p, t0, t1, 22)] + js, cam='push', amount=0.07, whoosh=not first, amb='stadium')
        C.add(ball(140), t0, t1, x=470, y=620, rot=-10, anim='none' if first else 'pop', sound=None)
        for k, (txt, col, sz) in enumerate(linhas):
            s.titulo(txt, t0 + 0.02 * k, t1, 250 + 170 * k, sz, col, rot=(-4, 4, -2)[k % 3], sound='pop' if k == 0 else 'sparkle')

    def pergunta(s, t0, t1, texto, jogadores, opcoes=(), sun=('#ffe36a', '#4a9be8')):
        C = s.C; s.n += 1; p = f'q{s.n}'; t0 = s.t(t0)
        js = s._fila(p, jogadores, t0, t1)
        C.scene(t0, t1, F.bg_sunburst(*sun), js, cam='push', amount=0.08, amb='stadium')
        C.add(f'<div class="bubble" style="position:relative;left:0;translate:none;font-size:54px;width:860px"><div class="tag" style="background:#8f6cc9">VOCÊ DECIDE</div>{esc(texto)}<div class="tail"></div></div>',
              t0 + 0.15, t1, x=110, y=230, anim='up', sound='notif')
        for k, (txt, quando) in enumerate(opcoes):
            n = len(opcoes); a = s.t(quando)
            s.cen(f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:{_fit(txt, 64, 780)}px">{esc(txt)}</div>', a, t1, 520 + 130 * k if n < 3 else 500 + 108 * k, sound='pop')

    def fim(s, keys, subs, efeitos, musica):
        """fecha: legenda, efeitos ancorados e mix/build"""
        C = s.C; pats = sorted(((tuple(fold(x) for x in k.split()), v) for k, v in subs.items()), key=lambda p: -len(p[0]))
        cap = []; i = 0; W_ = s.words
        while i < len(W_):
            for p, rep in pats:
                if tuple(s.N[i:i + len(p)]) == p:
                    cap.append((rep + ('?' if W_[i + len(p) - 1][0].endswith('?') else ''), W_[i][1], W_[i + len(p) - 1][2])); i += len(p); break
            else:
                cap.append((W_[i][0].strip(',.'), W_[i][1], W_[i][2])); i += 1
        k0 = len(C.els); C.caption(cap, keys, y=830)
        for j in range(k0, len(C.els)):
            n = len(re.sub(r'<[^>]+>', '', C.els[j]))
            if n > 12: C.els[j] = C.els[j].replace('style="', f'style="font-size:{int(106 * 12 / n)}px;', 1)
        import longaudio as LA
        lib = LA.sfx_lib()
        for quando, nome, vol in efeitos: C.sfx(max(0.0, s.at(quando) - 0.04), nome, vol)
        ruins = {n for _, n, _ in C.sfx_list if n not in lib}
        if ruins: raise SystemExit(f'efeito fora da biblioteca: {ruins}')
        F.main(C, [(s.t(a), s.t(b), m) for a, b, m in musica])

def thumb(proj, linhas, pill, jogadores, sun=('#ffe36a', '#2fbf71'), taca=None, fundo=None):
    """capa 1080x1920 no mesmo estilo. fundo: SVG pronto (estadio(...), bg_city, cenário do vídeo); sem ele usa os raios nas cores de `sun`. Variar entre vídeos."""
    import asyncio
    from pathlib import Path
    from playwright.async_api import async_playwright
    at = lambda h, x, y, r=0: f'<div style="position:absolute;left:{x}px;top:{y}px;rotate:{r}deg">{h}</div>'
    n = len(jogadores); xs = {1: [540], 2: [300, 780], 3: [200, 540, 880], 4: [165, 415, 665, 915]}[n]; sc = {1: 1.08, 2: 1.05, 3: .9, 4: .68}[n]
    frente = ''
    for k, j in enumerate(jogadores):
        key = f'th{k}'; F.CAST[key] = F.jogador(j['who'], j.get('idade', 'adulto'), **dict(KIT[j['kit']], **(j.get('over') or {})))
        frente += char(f't{k}', key, xs[k], (1690 if n == 1 else 1650) + (70 if n == 3 and k == 1 else 0) + (60 if n == 4 and k in (1, 2) else 0), sc, j.get('pose', 'up'), j.get('face', 'laugh'))
    T = os.path.join(proj, '_thumb_tmp'); os.makedirs(T, exist_ok=True)
    font = Path(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'Poppins-Bold.ttf').resolve().as_uri()
    ln = ''.join(f'<div class="t" style="top:{290 + 122 * k}px;color:{c};font-size:{sz}px">{t}</div>' for k, (t, c, sz) in enumerate(linhas))
    extra = at(ball(160), 40, 880, -12) + (at(TACA[taca](), 815, 860, 10) if taca else at(ball(120), 900, 900, 14))
    html = f'''<html><head><meta charset="utf-8"><style>@font-face{{font-family:Pop;src:url({font})}}
body{{margin:0}}#r{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Pop}}
.ch{{position:absolute;overflow:visible}} .bg{{position:absolute;left:0;top:0}}
.t{{position:absolute;left:0;width:1080px;text-align:center;line-height:1.02;white-space:nowrap;-webkit-text-stroke:18px #14101c;paint-order:stroke fill;text-shadow:0 10px 0 rgba(20,16,28,.45)}}
.pill{{position:absolute;left:50%;translate:-50% 0;background:#22213a;border:8px solid #f4f0e8;border-radius:70px;padding:8px 46px 14px;color:#ffd23f;font-size:{_fit(pill[1], 80, 860)}px;line-height:1.15;white-space:nowrap;text-align:center}}
.pill span{{display:block;color:#f4f0e8;font-size:28px;letter-spacing:3px;text-align:center}}
.ft{{position:absolute;left:50%;translate:-50% 0;bottom:120px;background:#14101c;color:#fff;font-size:40px;letter-spacing:4px;padding:10px 34px;border-radius:16px;white-space:nowrap}}
</style></head><body><div id="r">{fundo or F.bg_sunburst(*sun)}{extra}{ln}<div class="pill" style="top:668px;rotate:-4deg"><span>{pill[0]}</span>{pill[1]}</div>{frente}<div class="ft">OUTRA REALIDADE</div></div></body></html>'''
    open(os.path.join(T, 'thumb.html'), 'w', encoding='utf-8').write(html)
    async def main():
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--allow-file-access-from-files'])
            pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
            await pg.goto(Path(T, 'thumb.html').resolve().as_uri()); await pg.wait_for_timeout(500)
            await pg.screenshot(path=os.path.join(T, 'thumb.png')); await b.close()
    asyncio.run(main())
    os.system(f'ffmpeg -v error -y -i "{os.path.join(T, "thumb.png")}" -q:v 2 "{os.path.join(proj, "thumb.jpg")}"')
    print('thumb ok')
