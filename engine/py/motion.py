"""Camada de motion graphics/FX dos Shorts 2D flat: transições entre cenas, entradas de elementos e acentos de impacto,
cada um com o seu efeito sonoro no mesmo quadro, com limite de densidade e sem cobrir rostos nem a legenda.

uso no flat_scenes.py do projeto (1 linha; projetos sem ela não mudam em nada):
    C = F.Comp(PROJ, TOTAL)
    import motion; M = motion.enable(C)          # o resto do projeto fica igual; F.main(C, MUSIC) aplica sozinho

O que é automático (planejado no build/mix, depois que todas as cenas e elementos existem):
  - cada dissolve vira uma transição (whip pan, zoom-through, íris, faixa diagonal, em rodízio) e o whoosh padrão é trocado
    pelo som próprio dela; cortes secos continuam secos e ganham linhas de velocidade nas bordas;
  - entradas 'pop' de C.add ganham variação (queda com mola, deslize, carimbo, virada de card, balão) e, quando o som era o
    'pop' padrão, o som combinando (sons escolhidos pelo projeto, como cash/cheer, ficam);
  - anel de traços / brilhos em carimbos, números finais e cards, no máximo 1 a cada `gap` s, longe de rostos e legenda.

opções:  motion.enable(C, styles=('whip','zoom','iris','band'), gap=2.4, entrances=True, accents=True)
ajustes: M.transition(t, 'iris' | None)            força/desliga a transição da cena que começa em t (±0,3 s)
         M.accent('sparkle'|'ring'|'speed', t, x, y, r=130)   acento manual (também evita rostos/legenda)
         M.pop(sel, t) / M.slide(sel, t, 'left') / M.stamp(sel, t)   entrada com som em elemento próprio do projeto
"""
import re, math
import numpy as np

W, H = 1080, 1920
D = 0.36                              # duração da transição (cabe na sobreposição de 0,4 s do dissolve)
CAPTION = (90, 770, 990, 1010)        # faixa da legenda karaokê (y=830)
COLS = ('#ffd23f', '#ffffff', '#2fbf71', '#4a9be8', '#ef6fa2')
SOUND = {'drop': 'fx_drop', 'slide': 'fx_slide', 'stamp': 'stamp', 'flip': 'fx_flip', 'spring': 'fx_spring'}


def sfx_extra():
    """sons das transições e entradas (rng próprio: não altera o som dos outros efeitos)"""
    from scipy.signal import butter, sosfilt
    SR = 48000; rng = np.random.default_rng(11)
    tt = lambda d: np.arange(int(SR * d)) / SR
    bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    sweep = lambda f0, f1, x: np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * x / x[-1]) / SR)
    noise = lambda x: rng.standard_normal(len(x))
    L = {}
    x = tt(D); e = np.sin(np.pi * x / D)
    L['fx_whip'] = (bp(noise(x), 500, 3000) * (1 - x / D) + bp(noise(x), 2000, 8000) * x / D) * e ** 3
    L['fx_zoom'] = (bp(noise(x), 200, 1800) * 0.6 + sweep(120, 620, x) * 0.5) * e ** 2
    L['fx_iris'] = (sweep(320, 1250, x) + 0.35 * sweep(640, 2500, x)) * e ** 2 * 0.6 + bp(noise(x), 1500, 6000) * e ** 4 * 0.4
    L['fx_band'] = bp(noise(x), 1200, 6500) * e ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 22 * x))
    x = tt(0.3); L['fx_drop'] = sweep(900, 240, x) * np.exp(-x * 11) * np.minimum(1, x / 0.01)
    x = tt(0.24); L['fx_slide'] = bp(noise(x), 900, 4000) * np.sin(np.pi * x / 0.24) ** 2 * 0.8 + sweep(500, 900, x) * np.exp(-x * 14) * 0.25
    x = tt(0.14); L['fx_flip'] = bp(noise(x), 1500, 7000) * (np.exp(-x * 45) + 0.7 * np.exp(-np.maximum(0, x - 0.07) * 55) * (x > 0.07))
    x = tt(0.32); L['fx_spring'] = np.sin(2 * np.pi * np.cumsum(380 + 420 * x / 0.32 + 90 * np.sin(2 * np.pi * 16 * x) * np.exp(-x * 7)) / SR) * np.exp(-x * 9)
    x = tt(0.55); L['fx_sparkle'] = sum(np.sin(2 * np.pi * f * x) * np.exp(-np.maximum(0, x - d) * 13) * (x > d) for f, d in ((2637, 0), (3136, .05), (3951, .1), (4699, .15))) * 0.4
    x = tt(0.3); L['fx_ring'] = np.sin(2 * np.pi * (140 + 500 * np.exp(-x * 30)) * x) * np.exp(-x * 13) + bp(noise(x), 2500, 8000) * np.exp(-x * 28) * 0.4
    return L


def _hits(px, py, boxes, pad=0):
    return any(a - pad <= px <= c + pad and b - pad <= py <= d + pad for a, b, c, d in boxes)


class Motion:
    def __init__(s, C, styles, gap, entrances, accents):
        s.C = C; s.styles = styles; s.gap = gap; s.do_ent = entrances; s.do_acc = accents
        s.force = []; s.manual = []; s.done = False; s.n = 0; s.log = []

    # ---------------- ajustes manuais
    def transition(s, t, style):
        s.force.append((t, style))

    def accent(s, kind, t, x=540, y=600, r=130):
        s.manual.append((t, kind, (x - r, y - r, x + r, y + r)))

    def _enter(s, sel, t, kind, frm, to, vol):
        s.C.tween(sel, frm, to, t); s.C.sfx(t, SOUND[kind], vol)

    def pop(s, sel, t, vol=0.5):
        s._enter(sel, t, 'spring', {'scale': 0, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': 0.55, 'ease': 'elastic.out(1,0.55)'}, vol)

    def slide(s, sel, t, side='left', vol=0.5):
        dx = -800 if side == 'left' else 800
        s._enter(sel, t, 'slide', {'x': dx, 'skewX': -dx / 50}, {'x': 0, 'skewX': 0, 'duration': 0.42, 'ease': 'back.out(1.3)'}, vol)

    def stamp(s, sel, t, vol=0.6):
        s._enter(sel, t, 'stamp', {'scale': 2.4, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': 0.2, 'ease': 'power3.in'}, vol)

    # ---------------- leitura do que o projeto montou
    def _scenes(s):
        out = []
        for t0, t1, i in s.C.scenes:
            el = next(e for e in s.C.els if e.startswith(f'<div id="{i}" class="clip scene"'))
            fade = next((l for l in s.C.tl if l.startswith(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,')), None)
            faces = []
            for m in re.finditer(r'class="ch" viewBox="-280 -800 560 830" width="(\d+)" height="\d+" style="left:(-?\d+)px;top:(-?\d+)px', el):
                k = int(m[1]) / 560; x, y = int(m[2]), int(m[3])
                faces.append((x + 115 * k - 20, y + 60 * k - 20, x + 445 * k + 20, y + 390 * k + 20))
            out.append(dict(t0=t0, t1=t1, id=i, fade=fade, faces=faces))
        return out

    def _overlays(s):
        out = []
        for e in s.C.els:
            m = re.match(r'<div id="(\w+)" class="clip ov [^"]*" data-start="([\d.]+)" data-duration="([\d.]+)" style="([^"]*)">(.*)</div>$', e, re.S)
            if not m: continue
            i, t, d, st, inner = m[1], float(m[2]), float(m[3]), m[4], m[5]
            k = re.match(r'<div class="(pillv|tilt|card|bubble)[" ]', inner)
            kind = k[1] if k else None
            num = lambda rx, src, v: float(mm[1]) if (mm := re.search(rx, src)) else v
            x = num(r'(?:^|;)left:(-?[\d.]+)px', st, None); y = num(r'(?:^|;)top:(-?[\d.]+)px', st, None)
            box = label = None
            if kind and y is not None:
                head = inner[:inner.find('>')]
                size = num(r'font-size:([\d.]+)px', head, {'pillv': 96, 'tilt': 74}.get(kind, 50))
                text = re.sub(r'<span class="l">.*?</span>|<[^>]+>', '', inner)
                if kind == 'pillv':
                    w, h = min(960, len(text) * size * 0.65 + 110), size + 90; lm = re.search(r'<span class="l">(.*?)</span>', inner); label = lm and lm[1]
                elif kind == 'tilt': w, h = min(1000, len(text) * size * 0.66), size * 1.25
                elif kind == 'card': w, h = 270, 300
                else: w, h = num(r'[;"]width:([\d.]+)px', head, 880), 230
                cx = 540 if ('translate:-50%' in st or x is None) else x + w / 2
                box = (cx - w / 2, y, cx + w / 2, y + h)
            out.append(dict(id=i, t=t, end=t + d, kind=kind, box=box, label=label, el=e))
        return out

    # ---------------- aplicação (uma vez, antes do primeiro build/mix)
    def apply(s):
        if s.done: return
        s.done = True
        scenes = s._scenes(); ovs = s._overlays()
        trans_t = s._transitions(scenes)
        cands = []                                  # (prioridade, t, tipo, caixa, id_do_elemento_ou_cena, manual)
        if s.do_ent: s._entrances(ovs, cands)
        if s.do_acc:
            for sc in scenes[1:]:
                if not sc['fade']: cands.append((4, sc['t0'], 'speed', None, sc['id'], False))
        cands += [(9, t, k, box, None, True) for t, k, box in s.manual]
        taken = []; limit = max(1, int(s.C.total / 3))
        for pr, t, kind, box, anchor, manual in sorted(cands, key=lambda c: (-c[0], c[1])):
            if not manual and (len(taken) >= limit or any(abs(t - u) < s.gap for u in taken)
                               or (kind != 'speed' and any(abs(t - u) < 0.45 for u in trans_t))):
                continue
            faces = [f for sc in scenes if sc['t0'] <= t < sc['t1'] for f in sc['faces']]
            others = [o['box'] for o in ovs if o['box'] and o['t'] <= t + 0.1 < o['end'] and o['id'] != anchor]
            if s._draw(kind, t, box, faces + [CAPTION] + others + ([box] if box and kind != 'speed' else []), anchor):
                taken.append(t); s.log.append(f'{t:6.2f}s acento {kind}')
        print(f'motion: {len(trans_t)} transições, {len(taken)} acentos')
        for l in sorted(s.log): print('  ', l)

    def _replace_sfx(s, t, names, new=None, vol=None):
        """troca (ou remove, new=None) o efeito `names` marcado em t; devolve True se achou"""
        for k, (u, n, v) in enumerate(s.C.sfx_list):
            if n in names and abs(u - max(0.0, t)) < 0.005:
                if new: s.C.sfx_list[k] = (u, new, vol if vol is not None else v)
                else: del s.C.sfx_list[k]
                return True
        return False

    def _insert(s, html_, after=None, before=None):
        """põe o enfeite logo depois da cena `after` ou logo antes do elemento `before` (fica atrás do texto e da legenda)"""
        ref = after or before
        k = next((k for k, e in enumerate(s.C.els) if ref and e.startswith(f'<div id="{ref}" ')), None)
        if k is None: s.C.els.append(html_)
        else: s.C.els.insert(k + 1 if after else k, html_)

    def _clip(s, t0, dur, inner):
        s.n += 1
        return (f'<div id="mfx{s.n}" class="clip" data-start="{t0:.3f}" data-duration="{dur:.3f}" '
                f'style="left:0;top:0;width:{W}px;height:{H}px;pointer-events:none">{inner}</div>')

    def _tw(s, sel, frm, to, t, later=False):
        if later: to = dict(to, immediateRender=False)
        s.C.tween(sel, frm, to, t)

    def _transitions(s, scenes):
        done = []; k = 0; side = 1
        for prev, sc in zip(scenes, scenes[1:]):
            t0 = sc['t0']
            if not sc['fade'] or sc['t1'] - t0 < 0.8 or t0 - prev['t0'] < 0.8: continue
            forced = [st for t, st in s.force if abs(t - t0) <= 0.3]
            if forced: style = forced[-1]
            elif s.styles: style = s.styles[k % len(s.styles)]; k += 1
            else: style = None
            if not style: continue
            a = round(t0 - D / 2, 3); i = '#' + sc['id']; p = '#' + prev['id']
            s.C.tl.remove(sc['fade'])
            s._replace_sfx(t0 - 0.08, ('whoosh',))
            if style == 'whip':
                for sel, x0, x1, late in ((i, side * W, 0, False), (p, 0, -side * W, True)):
                    s._tw(sel, {'x': x0}, {'x': x1, 'duration': D, 'ease': 'power3.inOut'}, a, late)
                lines = ''
                for n in range(9):
                    lid = f'mfxw{sc["id"]}_{n}'; y = 130 + n * 205 + (n * 67) % 90; w = 260 + (n * 131) % 320
                    lines += f'<div id="{lid}" style="position:absolute;left:0;top:{y}px;width:{w}px;height:{6 + n % 3 * 4}px;border-radius:8px;background:#fff;opacity:0"></div>'
                    s._tw('#' + lid, {'x': W if side > 0 else -w, 'opacity': 0.75}, {'x': -w if side > 0 else W, 'opacity': 0.75, 'duration': D * 0.8, 'ease': 'none'}, a + D * 0.1 + (n % 3) * 0.02)
                s._insert(s._clip(a, D, lines), after=sc['id']); side = -side
            elif style == 'zoom':
                s._tw(p, {'scale': 1}, {'scale': 1.55, 'duration': D, 'ease': 'power2.in'}, a, True)
                s._tw(i, {'opacity': 0, 'scale': 1.4}, {'opacity': 1, 'scale': 1, 'duration': D, 'ease': 'power2.inOut'}, a)
            elif style == 'iris':
                cx, cy, R = 540, 700, 1360
                s._tw(i, {'clipPath': f'circle(0px at {cx}px {cy}px)'}, {'clipPath': f'circle({R}px at {cx}px {cy}px)', 'duration': D, 'ease': 'power2.in'}, a)
                rid = f'mfxi{sc["id"]}'
                s._insert(s._clip(a, D, f'<div id="{rid}" style="position:absolute;left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px;border:40px solid #ffd23f;border-radius:50%;box-sizing:border-box;box-shadow:0 0 0 16px #24203a"></div>'), after=sc['id'])
                s._tw('#' + rid, {'scale': 0.001}, {'scale': 1, 'duration': D, 'ease': 'power2.in'}, a)
            elif style == 'band':
                poly = lambda x: f'polygon(-40% 0%, {x}% 0%, {x - 30}% 100%, -40% 100%)'
                s._tw(i, {'clipPath': poly(0)}, {'clipPath': poly(135), 'duration': D, 'ease': 'power1.inOut'}, a)
                bars = ''
                for n, (off, w, col) in enumerate(((-30, 90, '#ffd23f'), (60, 40, '#ffffff'))):
                    bid = f'mfxb{sc["id"]}_{n}'
                    bars += f'<div id="{bid}" style="position:absolute;left:0;top:0;width:{w}px;height:{H}px;background:{col};border-left:7px solid #24203a;border-right:7px solid #24203a"></div>'
                    s._tw('#' + bid, {'x': off, 'skewX': -9.6, 'transformOrigin': '0 0'}, {'x': off + 1.35 * W, 'skewX': -9.6, 'transformOrigin': '0 0', 'duration': D, 'ease': 'power1.inOut'}, a)
                s._insert(s._clip(a, D, bars), after=sc['id'])
            else:
                raise ValueError(f'motion: transição desconhecida {style!r}')
            s.C.sfx(a, 'fx_' + style, 0.65)
            done.append(t0); s.log.append(f'{t0:6.2f}s transição {style}')
        return done

    def _entrances(s, ovs, cands):
        n_tilt = n_card = 0
        for o in ovs:
            i, t, kind = o['id'], o['t'], o['kind']
            if not kind or t < 0.1: continue          # o quadro 0 (gancho/capa) fica como o projeto fez
            sounds = [n for u, n, _ in s.C.sfx_list if abs(u - t) < 0.005]
            final = any(n in ('ting', 'cash', 'bell', 'cheer', 'applause', 'sparkle', 'horn', 'chime') for n in sounds)
            if s.do_acc and o['box']:
                if 'stamp' in sounds: cands.append((3, t, 'ring', o['box'], i, False))
                elif kind == 'pillv' and final: cands.append((2, t, 'sparkle', o['box'], i, False))
                elif kind == 'tilt' and final: cands.append((1.5, t, 'ring', o['box'], i, False))
                elif kind == 'card': cands.append((1, t, 'sparkle', o['box'], i, False))
            k = next((k for k, l in enumerate(s.C.tl) if l.startswith(f'tl.fromTo("#{i}",{{scale:0.2,opacity:0,')), None)
            if k is None: continue                    # entrada escolhida pelo projeto (up, left, stamp, none…): não mexe
            # passos de um contador (mesma etiqueta colada na anterior) continuam no pop curto, sem pular
            if kind == 'pillv' and any(p['label'] == o['label'] and abs(p['end'] - t) < 0.02 for p in ovs if p is not o): continue
            rot = float(re.search(r'\{scale:1,opacity:1,rotation:(-?[\d.]+)', s.C.tl[k])[1])
            sel = f'#{i}>*:first-child'
            if 'stamp' in sounds: ent = 'stamp'
            elif kind == 'pillv': ent = 'drop'
            elif kind == 'card': ent = ('flip', 'spring')[n_card % 2]; n_card += 1
            elif kind == 'bubble': ent = 'spring'
            else: ent = ('slide', 'spring')[n_tilt % 2]; n_tilt += 1
            frm, to = {
                'stamp': ({'scale': 2.4, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': 0.2, 'ease': 'power3.in'}),
                'drop': ({'y': -150, 'scaleX': 0.7, 'scaleY': 1.3, 'opacity': 0}, {'y': 0, 'scaleX': 1, 'scaleY': 1, 'opacity': 1, 'duration': 0.55, 'ease': 'elastic.out(1,0.6)'}),
                'flip': ({'scaleX': 0, 'y': 60}, {'scaleX': 1, 'y': 0, 'duration': 0.34, 'ease': 'back.out(2)'}),
                'spring': ({'scale': 0.2, 'opacity': 0}, {'scale': 1, 'opacity': 1, 'duration': 0.55, 'ease': 'elastic.out(1,0.55)'}),
                'slide': ({'x': -900 if n_tilt % 4 == 1 else 900, 'skewX': 16 if n_tilt % 4 == 1 else -16}, {'x': 0, 'skewX': 0, 'duration': 0.4, 'ease': 'back.out(1.2)'}),
            }[ent]
            s.C.tl[k] = f'tl.set("#{i}",{{rotation:{rot}}},{t:.3f});'
            s.C.tween(sel, frm, to, t)
            if not s._replace_sfx(t, ('pop',), SOUND[ent]) and not sounds:
                s.C.sfx(t, SOUND[ent], 0.45)

    def _draw(s, kind, t, box, safe, anchor):
        """desenha o acento; partículas que passariam por rosto, legenda ou outro texto são descartadas"""
        parts = []                                    # (x0, y0, x1, y1, html_do_formato)
        if kind == 'speed':
            for n in range(28):
                ang = 2 * math.pi * (n + 0.3 * (n % 3)) / 28; c, q = math.cos(ang), math.sin(ang)
                r = min(560 / max(abs(c), 1e-6), 980 / max(abs(q), 1e-6)); ln = 150 + (n * 47) % 130
                x, y = 540 + c * r, 960 + q * r
                if _hits(x - c * ln, y - q * ln, safe) or _hits(x - c * ln / 2, y - q * ln / 2, safe): continue
                parts.append((x, y, x - c * 40, y - q * 40,
                              f'width:{ln}px;height:{7 + n % 3 * 3}px;margin:-5px 0 0 {-ln / 2}px;background:#fff;border-radius:50%;rotate:{math.degrees(ang):.0f}deg'))
        else:
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; rx, ry = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
            n_p = 16 if kind == 'ring' else 10
            for n in range(n_p):
                ang = 2 * math.pi * (n + 0.5) / n_p; c, q = math.cos(ang), math.sin(ang)
                x0, y0 = cx + c * (rx * 1.08 + 20), cy + q * (ry * 1.2 + 20); go = 70 if kind == 'ring' else 95 + (n % 3) * 25
                x1, y1 = x0 + c * go, y0 + q * go
                if not (10 < x1 < W - 10 and 10 < y1 < H - 10) or _hits(x0, y0, safe, 10) or _hits(x1, y1, safe, 24): continue
                col = COLS[n % len(COLS)]
                if kind == 'ring':
                    css = f'width:52px;height:14px;margin:-7px 0 0 -26px;background:{col};border:4px solid #24203a;border-radius:10px;rotate:{math.degrees(ang):.0f}deg'
                else:
                    d = 34 + (n % 3) * 14
                    css = (f'width:{d}px;height:{d}px;margin:{-d / 2}px 0 0 {-d / 2}px;background:{col};'
                           'clip-path:polygon(50% 0,62% 38%,100% 50%,62% 62%,50% 100%,38% 62%,0 50%,38% 38%)')
                parts.append((x0, y0, x1, y1, css))
        if len(parts) < 3: return False               # sem espaço livre: melhor nada
        dur = 0.45; inner = ''
        for n, (x0, y0, x1, y1, css) in enumerate(parts):
            pid = f'mfxa{s.n}_{n}'
            inner += f'<div id="{pid}" style="position:absolute;left:{x0:.0f}px;top:{y0:.0f}px;{css}"></div>'
            s._tw('#' + pid, {'x': 0, 'y': 0, 'scale': 0.4, 'opacity': 1}, {'x': round(x1 - x0), 'y': round(y1 - y0), 'scale': 1.1, 'opacity': 0, 'duration': dur, 'ease': 'power1.out'}, t)
        html_ = s._clip(t, dur, inner)
        if kind == 'speed': s._insert(html_, after=anchor)
        else: s._insert(html_, before=anchor)
        if kind != 'speed':                           # no corte seco o baque da própria cena já é o som, no mesmo quadro
            s.C.sfx(t, 'fx_' + kind, 0.45)
        elif not any(abs(u - t) < 0.02 for u, _, _ in s.C.sfx_list):
            s.C.sfx(t, 'fx_ring', 0.45)
        return True


def enable(C, styles=('whip', 'zoom', 'iris', 'band'), gap=2.4, entrances=True, accents=True):
    """liga a camada de motion nesta composição; devolve o objeto Motion para ajustes"""
    M = Motion(C, styles, gap, entrances, accents)
    build, mix = C.build, C.mix

    def build_(*a, **k):
        M.apply(); return build(*a, **k)

    def mix_(*a, **k):
        import longaudio as LA
        M.apply()
        base = LA.sfx_lib
        LA.sfx_lib = lambda: {**base(), **sfx_extra()}
        try:
            return mix(*a, **k)
        finally:
            LA.sfx_lib = base

    C.build, C.mix = build_, mix_
    return M
