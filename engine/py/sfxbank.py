"""Banco de efeitos sonoros sintetizados por código (48 kHz, numpy/scipy, nada baixado).

Cada nome tem várias variações de TIMBRE (não só de afinação). Uso:
    import sfxbank as SB
    banco = SB.Picker('short-xyz')     # rodízio semeado pelo nome do projeto: reproduzível, diferente entre vídeos
    y = banco.pick('pop', t)           # nunca a mesma variação duas vezes seguidas; micro-variação de pitch/ganho
    SB.render('pop', 3)                # uma variação específica (pico <= 1, já pronta para multiplicar pelo volume)
    SB.lib()['pop']                    # compatível com o antigo longaudio.sfx_lib() (variação 0)
"""
import zlib
from collections.abc import Mapping
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter

SR = 48000
BANK = {}       # nome -> [funções]
_cache = {}


# ============================================================ blocos básicos
def T(d): return np.arange(int(SR * d)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, min(f, 22000), 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, min(b, 22000)], 'band', fs=SR, output='sos'), x)


class S:
    """gerador com semente própria de uma (família, variação): o som é sempre o mesmo"""
    def __init__(s, key): s.r = np.random.default_rng(zlib.crc32(key.encode()))
    def noise(s, x): return s.r.standard_normal(len(x) if hasattr(x, '__len__') else int(SR * x))
    def u(s, a, b): return float(s.r.uniform(a, b))


def ph(f, x=None):
    """fase de um oscilador com frequência variável (array) ou fixa (f, x)"""
    if np.isscalar(f): return 2 * np.pi * f * x
    return 2 * np.pi * np.cumsum(f) / SR


def sine(f, x=None): return np.sin(ph(f, x))


def harm(f, x=None, n=12, power=1.0, odd=False):
    """onda rica sem aliasing: soma de harmônicos abaixo de 16 kHz (power 1 = serra/quadrada; maior = mais doce)"""
    p = ph(f, x); top = max(1, int(16000 / float(np.max(f))))
    ks = range(1, min(n, top) + 1, 2 if odd else 1)
    return sum(np.sin(k * p) / k ** power for k in ks)


def glide(x, f0, f1, curve=1.0): return f0 * (f1 / f0) ** (np.clip(x / x[-1], 0, 1) ** curve)


def ad(x, a=0.002, k=10.0): return np.minimum(1, x / a) * np.exp(-x * k)
def hump(x, p=2.0): return np.sin(np.pi * np.clip(x / (x[-1] + 1 / SR), 0, 1)) ** p
def gate(x, a=0.005, r=0.02): return np.clip(np.minimum(x / a, (x[-1] - x) / r), 0, 1)
def at(x, t0): return np.maximum(0, x - t0), (x >= t0)


def put(buf, y, t0, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf): return buf
    j = min(len(buf), i + len(y)); buf[i:j] += y[:j - i] * g
    return buf


def seq(d, items):
    """items: [(t0, som, ganho)]"""
    out = np.zeros(int(SR * d))
    for t0, y, g in items: put(out, y, t0, g)
    return out


def modal(d, f, partials, k=8.0, a=0.001):
    """objeto percutido: parciais (razão, amplitude, multiplicador do decaimento)"""
    x = T(d)
    return sum(amp * np.sin(2 * np.pi * f * r * x + r) * np.exp(-x * k * dk) for r, amp, dk in partials if f * r < 18000) * np.minimum(1, x / a)


GLASS = ((1, 1, 1), (2.32, .5, 1.6), (4.25, .25, 2.4), (6.63, .12, 3))
WOOD = ((1, 1, 1), (3.99, .35, 3), (9.2, .12, 5))
BAR = ((1, 1, 1), (2.76, .45, 2.2), (5.4, .2, 3.5), (8.9, .08, 5))     # barra de metal (sininho)
BELL = ((.5, .35, .7), (1, 1, 1), (1.19, .5, 1.2), (1.5, .3, 1.5), (2, .45, 1.8), (2.74, .2, 2.5), (3.76, .1, 3))


def click(s, d=0.012, lo=1500, hi=9000, k=500):
    x = T(d); return bp(s.noise(x), lo, hi) * np.exp(-x * k) * np.minimum(1, x / 0.0006)


def burst(s, d, lo, hi, k, a=0.002):
    x = T(d); return bp(s.noise(x), lo, hi) * ad(x, a, k)


def body(d, f0, f1, k=20, drop=40, a=0.002):
    """corpo grave com queda de afinação (bumbo, baque)"""
    x = T(d); return sine(f1 + (f0 - f1) * np.exp(-x * drop)) * ad(x, a, k)


def reverb(x, s, size=0.25, wet=0.18, tone=6000):
    n = int(SR * size); t = np.arange(n) / SR
    ir = lp(s.noise(t), tone) * np.exp(-t * 6.9 / size); ir[:int(SR * .006)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    y = fftconvolve(x, ir)
    out = np.zeros(len(y)); out[:len(x)] = x
    return out + y * wet


def pluck(s, f, d, damp=0.996, bright=6000):
    """corda pinçada (Karplus-Strong)"""
    n = max(2, int(SR / f)); x = np.zeros(int(SR * d)); x[:n] = lp(s.noise(n / SR + 1e-4)[:n], bright)
    a = np.zeros(n + 2); a[0] = 1; a[n] = -damp / 2; a[n + 1] = -damp / 2
    return lfilter([1], a, x)


VOW = {'a': ((750, 1.0), (1150, .6), (2600, .25)), 'e': ((420, 1.0), (1900, .55), (2600, .3)), 'i': ((300, 1.0), (2250, .5), (3000, .3)),
       'o': ((460, 1.0), (850, .7), (2500, .12)), 'u': ((330, 1.0), (700, .45), (2300, .08))}


def voice(s, f, vowel='a', scale=1.0, breath=0.08, power=1.1):
    """vozinha de desenho: fonte com harmônicos + formantes de vogal. f: array de frequência"""
    x = np.arange(len(f)) / SR
    f = f * (1 + 0.012 * np.sin(2 * np.pi * s.u(4.5, 6.5) * x + s.u(0, 6)))
    src = harm(f, n=24, power=power) + breath * s.noise(x)
    return sum(a * bp(src, fr * scale * .86, fr * scale * 1.14, 1) for fr, a in VOW[vowel]) * 2.2


def sound(name):
    def deco(f): BANK.setdefault(name, []).append(f); return f
    return deco


def family(name, builder, params):
    """várias variações de um mesmo construtor (cada linha de params muda o timbre)"""
    for p in params: BANK.setdefault(name, []).append(lambda s, p=p: builder(s, *p))


# ============================================================ POP
@sound('pop')      # boca: bolha que sobe
def _(s):
    x = T(.11); return seq(.14, [(0, click(s, k=700), .35), (0, sine(glide(x, 260, 1100, .7)) * hump(x, 1.2) * np.exp(-x * 12), 1)])
@sound('pop')      # rolha: estalo seco + cavidade
def _(s): return reverb(seq(.16, [(0, click(s, .02, 800, 6000, 260), .8), (0, body(.12, 620, 380, 38, 90), 1), (.001, modal(.1, 910, WOOD, 60), .4)]), s, .12, .14)
@sound('pop')      # gota d'água
def _(s):
    x = T(.16); return reverb(sine(glide(x, 480, 1750, 2.6)) * ad(x, .004, 22) * gate(x), s, .25, .22)
@sound('pop')      # plástico-bolha: estalo com papel
def _(s): return seq(.09, [(0, click(s, .03, 2500, 12000, 180), 1), (.004, body(.05, 900, 500, 90), .6), (.018, click(s, .02, 3000, 9000, 300), .4)])
@sound('pop')      # sopro de tubo (marimba oca)
def _(s): return reverb(seq(.2, [(0, modal(.18, 392, ((1, 1, 1), (3.0, .25, 3)), 24), 1), (0, burst(s, .05, 300, 1200, 90), .7)]), s, .15, .15)
@sound('pop')      # beijinho elástico (quadrada filtrada)
def _(s):
    x = T(.1); return lp(harm(glide(x, 190, 520, .5), n=15, odd=True), 2200) * hump(x, .8) * np.exp(-x * 10)
@sound('pop')      # plim de borracha com duas bolhas
def _(s):
    x = T(.06); b = lambda f: sine(glide(x, f, f * 2.2)) * hump(x, 1)
    return seq(.14, [(0, b(380), 1), (.055, b(590), .75)])

# ============================================================ TING
family('ting', lambda s, f, par, k, size, wet, strike: reverb(seq(.8, [(0, modal(.7, f, par, k), 1), (0, click(s, .008, 4000, 12000, 700), strike)]), s, size, wet), [
    (1760, BAR, 7, .5, .15, .3),                                   # sininho de metal
    (2250, GLASS, 9, .35, .2, .25),                                # taça de vidro
    (1320, ((1, 1, 1), (2, .2, 1.5), (3, .08, 2)), 6, .6, .2, 0),   # diapasão
    (1975, ((1, 1, 1), (1.006, .9, 1), (2.01, .3, 1.8)), 7, .4, .2, .15),  # dois sinos desafinados (cintila)
    (1046, ((1, 1, 1), (3.93, .3, 2.6), (9.6, .1, 5)), 10, .3, .15, .5),   # vibrafone curto
    (2793, ((1, 1, 1), (1.5, .4, 1.3), (2.67, .3, 2), (3.8, .15, 3)), 12, .25, .12, .7),   # moedinha/triângulo
])
@sound('ting')     # caixinha de música: duas notas
def _(s): return reverb(seq(.8, [(0, pluck(s, 1568, .5, .995, 9000), .8), (0, modal(.5, 1568, BAR, 9), .5), (.09, modal(.6, 2093, BAR, 8), .8)]), s, .4, .18)

# ============================================================ SPARKLE
def _spark(s, notes, par, step, k, noise_g, size, shim=0):
    d = step * len(notes) + .55; out = np.zeros(int(SR * d))
    for i, f in enumerate(notes): put(out, modal(.45, f, par, k), i * step, .8 - .2 * i / len(notes))
    x = T(d); out += hp(s.noise(x), 7000) * hump(x, 2) * noise_g
    if shim: out *= 1 - .45 * (.5 + .5 * np.sin(2 * np.pi * shim * x))
    return reverb(out, s, size, .25, 11000)


family('sparkle', _spark, [
    ((2349, 2794, 3136), ((1, 1, 1),), .06, 12, .02, .4),                                     # três pontinhos
    ((1568, 1976, 2349, 3136, 3951), BAR, .045, 11, .03, .5),                                 # glissando de sininho
    ((3520, 3136, 3729, 2637, 4186, 3322, 4699), ((1, 1, 1), (2.32, .2, 2)), .033, 16, .05, .45),   # pó de fada aleatório
    ((2093, 2637, 3136, 4186), GLASS, .07, 9, .0, .7),                                        # harpa de vidro
    ((2093, 2349, 2637, 3136), ((1, 1, 1),), .025, 22, .03, .35, 26),                         # cintilar com chiado
    ((1760, 2637, 3520), ((1, 1, 1), (1.008, 1, 1), (2.0, .25, 2)), .085, 7, .01, .6, 11),    # brilho ondulante
    ((3951, 2349, 3951, 2349, 4699), WOOD, .04, 25, .04, .3),                                 # plim-plim de madeira
])


# ============================================================ GRITO / PALMAS / TORCIDA
def _claps(s, d, n, lo, hi, env=None, size=.0):
    out = np.zeros(int(SR * d))
    base = [burst(s, .035, lo * s.u(.7, 1.4), hi * s.u(.7, 1.3), s.u(110, 220), .0008) for _ in range(9)]
    for i in range(n):
        t = s.u(0, d - .08); e = env(t / d) if env else np.sin(np.pi * (t + .05) / (d + .05))
        put(out, base[i % 9], t, float(e) * s.u(.3, 1))
    return reverb(out, s, size, .25, 7000) if size else out


def _crowdv(s, d, n, f0, f1, vowel, shape=(1, 1.15, .9), spread=.18, att=.12, k=1.0, scale=(.95, 1.15), vowel2=None):
    """n vozes gritando juntas, cada uma entrando num instante e com contorno de afinação próprio"""
    out = np.zeros(int(SR * d))
    for _ in range(n):
        t0 = s.u(0, spread); x = T(d - t0); base = s.u(f0, f1)
        f = base * np.interp(x / x[-1], (0, .25, 1), shape) * s.u(.96, 1.04)
        y = voice(s, f, vowel, s.u(*scale))
        if vowel2:
            m = np.clip((x / x[-1] - .3) / .3, 0, 1); y = y * (1 - m) + voice(s, f, vowel2, s.u(*scale)) * m
        put(out, y * np.minimum(1, x / att) * np.exp(-x * k) * gate(x, .02, .25), t0, s.u(.5, 1))
    return out / np.sqrt(n)


def _mixn(d, *layers):
    """camadas (som, ganho relativo ao pico)"""
    out = np.zeros(int(SR * d))
    for y, g in layers: put(out, y / (np.max(np.abs(y)) + 1e-9), 0, g)
    return out


@sound('cheer')    # estádio: "êêê!" com palmas
def _(s): return reverb(_mixn(2.2, (_crowdv(s, 2.2, 16, 200, 460, 'e', k=.8), 1), (_claps(s, 2.2, 150, 900, 4000), .45), (bp(s.noise(2.2), 500, 3500) * ad(T(2.2), .15, 1.1), .2)), s, .5, .2)
@sound('cheer')    # criançada: "iêêê"
def _(s): return reverb(_mixn(1.7, (_crowdv(s, 1.7, 9, 430, 720, 'i', (.8, 1.2, 1.05), .1, .05, 1.2, (1.15, 1.35), 'e'), 1), (_claps(s, 1.7, 35, 1400, 6000), .3)), s, .25, .15)
@sound('cheer')    # "uhuuu!" com assobios
def _(s):
    d = 1.9; x = T(.55)
    fiu = lambda f: sine(glide(x, f, f * 1.7, .4)) * hump(x, 1.3)
    return reverb(_mixn(d, (_crowdv(s, d, 8, 240, 380, 'u', (.75, 1.35, 1.2), .2, .1, .9), 1), (seq(d, [(.15, fiu(1500), 1), (.6, fiu(1850), .8), (1.05, fiu(1650), .6)]), .4), (_claps(s, d, 40, 1000, 4500), .3)), s, .45, .2)
@sound('cheer')    # "ôôô... aaah" crescendo de gol
def _(s): return reverb(_mixn(2.2, (_crowdv(s, 2.2, 14, 160, 320, 'o', (.8, 1.0, 1.35), .25, .9, .35, vowel2='a'), 1), (bp(s.noise(2.2), 300, 2500) * (T(2.2) / 2.2) ** 1.5 * gate(T(2.2), .1, .3), .35)), s, .7, .28)
@sound('cheer')    # "ê! ê! ê!" ritmado
def _(s):
    one = _crowdv(s, .34, 10, 230, 420, 'e', (1.05, 1.1, .85), .03, .025, 2.5); clap = _claps(s, .12, 14, 900, 4500, lambda u: 1)
    return reverb(seq(1.5, [(i * .42, one, 1) for i in range(3)] + [(i * .42, clap, .5) for i in range(3)]), s, .3, .18)
@sound('cheer')    # festa: corneta + gritaria curta
def _(s):
    x = T(.7); horn = lp(harm(glide(x, 330, 466, .15), n=18) + harm(glide(x, 415, 587, .15), n=18), 3200) * gate(x, .03, .2)
    return reverb(_mixn(1.8, (horn, .45), (_crowdv(s, 1.8, 11, 260, 540, 'a', (.85, 1.2, .9), .2, .08, 1.3), 1), (_claps(s, 1.8, 70, 1100, 5000), .35)), s, .3, .18)
@sound('cheer')    # plateia de auditório: risada comemorativa "ha-ha-êêê"
def _(s):
    ha = _crowdv(s, .2, 8, 220, 430, 'a', (1.1, 1, .8), .025, .015, 6)
    return reverb(seq(1.8, [(0, ha, .8), (.17, ha, .65), (.34, _crowdv(s, 1.3, 11, 250, 480, 'e', spread=.15, k=1.6), 1)]), s, .35, .2)


family('applause', lambda s, d, n, lo, hi, env, size, extra: _mixn(d, (_claps(s, d, n, lo, hi, env, size), 1),
                                                                (_crowdv(s, d, 6, 250, 450, extra, spread=.4, att=.3, k=1.4), .35) if extra else (np.zeros(1), 0)), [
    (2.4, 260, 900, 4000, None, 0, None),                                   # plateia média
    (2.2, 520, 700, 3500, None, .6, None),                                  # teatro cheio, sala grande
    (1.8, 60, 1200, 6000, None, .2, None),                                  # poucas pessoas, palma seca
    (2.0, 190, 500, 1800, None, .35, None),                                 # mão em concha, grave
    (2.3, 330, 1100, 5000, lambda u: u ** 1.5 * (1 - u) * 6, .3, None),     # palmas que crescem
    (2.2, 240, 900, 4500, lambda u: (1 - u) ** .7, .4, 'u'),                # com "uhu" junto
])
@sound('applause')   # palmas ritmadas
def _(s):
    one = _claps(s, .11, 12, 900, 4200, lambda u: 1)
    return reverb(seq(1.9, [(t, one, g) for t, g in ((0, 1), (.27, .8), (.54, 1), (.72, .7), (.9, .9), (1.17, .8), (1.44, 1))]), s, .35, .2)

@sound('crowd')
def _(s):
    x = T(1.8); return _mixn(1.8, (_crowdv(s, 1.8, 14, 110, 300, 'o', (1, 1.05, .95), .5, .5, .2, vowel2='a'), .8), (bp(s.noise(x), 300, 3000) * hump(x, 1.5), .5))
@sound('crowd')    # burburinho "uuuh" de expectativa
def _(s): return reverb(_mixn(1.8, (_crowdv(s, 1.8, 14, 160, 330, 'u', (.85, 1.2, 1.05), .3, .7, .3), 1), (bp(s.noise(1.8), 200, 1500) * hump(T(1.8), 2), .25)), s, .6, .25)
@sound('crowd')    # conversa agitada
def _(s):
    out = np.zeros(int(SR * 1.8))
    for _i in range(34):
        x = T(s.u(.1, .22)); f = s.u(130, 380) * np.linspace(1, s.u(.8, 1.2), len(x))
        t = s.u(0, 1.55); put(out, voice(s, f, 'aeiou'[int(s.u(0, 5))]) * hump(x, 1), t, np.sin(np.pi * (t + .1) / 1.9))
    return reverb(out, s, .3, .2)


# ============================================================ PASSAGENS
def _wind(s, d, f0, f1, width, peak=.5, grain=0, tone=0.0):
    """ar passando: filtro que varre em blocos sobrepostos (sem degraus)"""
    x = T(d); n = s.noise(x); bands = np.geomspace(f0, f1, 7); out = 0
    u = x / d; pos = np.clip(u, 0, 1) * 6
    for i, f in enumerate(bands): out = out + bp(n, f / width, f * width) * np.clip(1 - np.abs(pos - i), 0, 1)
    env = np.where(u < peak, (u / peak) ** 2, (np.clip((1 - u) / (1 - peak), 0, 1)) ** 2)
    if grain: env = env * (.6 + .4 * np.sin(2 * np.pi * grain * x))
    if tone: out = out + sine(glide(x, f0, f1)) * tone
    return out * env * gate(x)


family('whoosh', _wind, [
    (.5, 350, 2400, 1.7),                    # vento largo
    (.5, 2800, 400, 1.6, .4),                # descendo
    (.55, 180, 900, 1.8, .55),               # grave, porta pesada
    (.45, 700, 5000, 1.35, .65),             # assobiado, sobe
    (.5, 900, 1500, 1.4, .5, 13),            # asas/pano tremulando
    (.48, 400, 3200, 1.25, .5, 0, .6),      # com nota junto
])
@sound('whoosh')   # ida e volta
def _(s): return seq(.55, [(0, _wind(s, .3, 400, 2600, 1.5), 1), (.2, _wind(s, .32, 2200, 500, 1.5), .8)])
family('swish', _wind, [
    (.3, 2000, 9000, 1.5, .55),              # lâmina de ar
    (.34, 8000, 1800, 1.4, .35),             # chicote descendo
    (.28, 1200, 4000, 1.3, .7),              # pano
    (.4, 1600, 4200, 1.3, .5, 45),           # leque
    (.26, 900, 6000, 1.15, .5, 0, .12),      # zip com nota
    (.45, 1500, 5000, 2.0, .5),              # brisa macia
])
@sound('swish')    # chicotada com estalo
def _(s): return seq(.36, [(0, _wind(s, .22, 900, 7000, 1.4, .9), .7), (.2, click(s, .03, 2000, 12000, 200), 1)])


# ============================================================ BOING / MOLA
def _boing(s, d, f, depth, rate, k, wave, up=0.0):
    x = T(d); fr = f * (1 + depth * np.sin(2 * np.pi * rate * x) * np.exp(-x * 4) + up * x / d)
    y = (sine(fr) + .35 * sine(fr * 2) + .15 * sine(fr * 3)) if wave == 0 else lp(harm(fr, n=14, power=1.0 if wave == 1 else 1.6, odd=wave == 2), 2600)
    return y * ad(x, .004, k) * gate(x)


family('boing', _boing, [
    (.45, 190, .55, 9, 6, 0),                # elástico clássico
    (.6, 120, .35, 14, 4.5, 1),              # berimbau de boca
    (.4, 300, .25, 22, 7, 2),                # mola fina
    (.5, 220, .12, 11, 5, 2, 1.1),           # sobe quicando
])
@sound('boing')    # corda de borracha
def _(s):
    y = pluck(s, 147, .55, .994, 3000); x = T(.55); return np.interp(x + .006 * np.sin(2 * np.pi * 8 * x) * np.exp(-x * 3), x, y) * gate(x)
@sound('boing')    # quiques cada vez mais rápidos
def _(s):
    b = lambda f: _boing(s, .16, f, .2, 18, 18, 0, .5)
    return seq(.6, [(0, b(240), 1), (.17, b(300), .75), (.3, b(360), .55), (.4, b(420), .4)])
@sound('boing')    # mola de porta
def _(s):
    x = T(.6); am = .5 + .5 * np.sign(np.sin(ph(glide(x, 34, 16))))
    return (modal(.6, 410, ((1, 1, 1), (1.47, .7, 1), (2.09, .5, 1.2), (2.56, .4, 1.4)), 5) * lp(am, 400))

family('spring', _boing, [(.5, 260, .4, 17, 6, 2, .6), (.45, 150, .7, 12, 7, 0, .4), (.55, 340, .3, 26, 5, 1)])

# ============================================================ BAQUES
family('thud', lambda s, f0, f1, k, lo, nk, ng, size: reverb(seq(.45, [(0, body(.4, f0, f1, k, 28), 1), (0, burst(s, .2, 60, lo, nk, .001), ng), (0, click(s, .01, 1000, 5000, 500), .15)]), s, size, .15, 2500), [
    (115, 55, 11, 800, 28, .9, .15),         # soco no chão
    (90, 42, 7, 350, 14, .7, .4),            # piso oco, sala
    (180, 70, 18, 2000, 55, 1.2, .12),       # saco de batata
    (150, 120, 24, 3500, 26, 2.2, .1),       # "plof" mole (saco de areia)
])
@sound('thud')     # caixa de madeira
def _(s): return reverb(seq(.35, [(0, modal(.3, 118, ((1, 1, 1), (2.3, .6, 1.5), (3.9, .35, 2.2)), 17), 1), (0, burst(s, .08, 200, 2500, 70), .6)]), s, .2, .18)
@sound('thud')     # queda em dois tempos (tum-tum)
def _(s): return seq(.45, [(0, body(.3, 140, 60, 14), 1), (.09, body(.3, 100, 48, 14), .6), (.09, burst(s, .12, 80, 900, 40), .4)])
@sound('thud')     # tambor de desenho (pele com nota)
def _(s): return reverb(seq(.4, [(0, body(.38, 240, 95, 10, 18), 1), (0, modal(.3, 165, ((1.6, .4, 1), (2.3, .25, 1.5)), 16), .7), (0, burst(s, .05, 500, 3000, 110), .5)]), s, .25, .12)

# ============================================================ TICK / CLICK
@sound('tick')
def _(s): return seq(.09, [(0, modal(.08, 2200, ((1, 1, 1), (2.7, .3, 2)), 75), 1), (0, click(s), .4)])
@sound('tick')     # bloco de madeira
def _(s): return reverb(modal(.1, 1150, WOOD, 70), s, .12, .16)
@sound('tick')     # relógio: tique-taque metálico
def _(s): return seq(.14, [(0, click(s, .012, 3000, 9000, 420), 1), (0, modal(.06, 3400, GLASS, 110), .5)])
@sound('tick')     # baqueta no aro
def _(s): return reverb(seq(.1, [(0, burst(s, .03, 1500, 4500, 180), .9), (0, modal(.08, 430, ((1, 1, 1), (3.9, .7, 1.6)), 65), 1)]), s, .1, .12)
@sound('tick')     # digital
def _(s):
    x = T(.045); return lp(harm(1760, x, 9, 1, True), 5000) * gate(x, .002, .012)
@sound('tick')     # língua ("tsc")
def _(s): return seq(.08, [(0, sine(glide(T(.03), 1500, 600)) * ad(T(.03), .001, 120), 1), (0, click(s, .02, 2000, 7000, 250), .7)])

@sound('click')
def _(s): return click(s, .03, 2000, 14000, 160)
@sound('click')    # mouse: aperta e solta
def _(s): return seq(.1, [(0, click(s, .012, 1500, 7000, 450), 1), (0, modal(.03, 1900, WOOD, 220), .5), (.065, click(s, .01, 2500, 9000, 600), .55)])
@sound('click')    # interruptor grave
def _(s): return seq(.07, [(0, click(s, .02, 500, 3500, 260), 1), (.002, body(.05, 320, 170, 80), .8)])
@sound('click')    # tecla mecânica
def _(s): return reverb(seq(.08, [(0, click(s, .02, 3000, 10000, 300), .8), (.012, modal(.05, 820, ((1, 1, 1), (2.6, .5, 1.5)), 90), 1)]), s, .08, .15)
@sound('click')    # caneta retrátil
def _(s): return seq(.11, [(0, modal(.03, 4200, GLASS, 180), .8), (0, click(s, .01, 3000, 9000, 500), .6), (.045, modal(.05, 3100, GLASS, 120), 1)])
@sound('click')    # estalo de dedos
def _(s): return reverb(seq(.09, [(0, burst(s, .05, 1400, 3200, 100, .0005), 1), (0, body(.03, 1300, 900, 160), .5)]), s, .25, .2)

# ============================================================ MOEDA / NOTIFICAÇÃO / SINOS
def _sq(f, d, k=9, cut=6000):
    x = T(d); return lp(harm(f, x, 11, 1, True), cut) * ad(x, .002, k) * gate(x, .002, .01)


@sound('coin')     # videogame
def _(s): return seq(.32, [(0, _sq(988, .07, 2), .9), (.07, _sq(1319, .25, 10), 1)])
@sound('coin')     # moeda caindo na mesa e girando
def _(s):
    ping = lambda f, k: modal(.25, f, GLASS, k)
    return reverb(seq(.55, [(t, ping(3100 * m, k), g) for t, m, k, g in ((0, 1, 18, 1), (.11, 1.06, 24, .7), (.18, .98, 30, .5), (.23, 1.04, 36, .38), (.27, 1, 40, .28), (.3, 1.05, 45, .2))]), s, .2, .14)
@sound('coin')     # "tlim" de sino de prata
def _(s): return reverb(seq(.4, [(0, modal(.35, 2637, BAR, 12), 1), (.055, modal(.35, 3951, BAR, 13), .8), (0, click(s, .008, 5000, 14000, 600), .5)]), s, .25, .15)
@sound('coin')     # várias moedinhas no saco
def _(s):
    return reverb(seq(.4, [(s.u(0, .2), modal(.1, s.u(2400, 5200), GLASS, 48), s.u(.4, 1)) for _i in range(11)] + [(0, burst(s, .1, 1500, 5000, 40), .25)]), s, .15, .1)
@sound('coin')     # três notas subindo, doces
def _(s): return seq(.34, [(i * .055, modal(.2, f, ((1, 1, 1), (2, .3, 2)), 17), .7 + .15 * i) for i, f in enumerate((1319, 1661, 2093))])
@sound('coin')     # cofrinho: moeda batendo na cerâmica
def _(s): return reverb(seq(.4, [(0, modal(.2, 1480, WOOD, 30), 1), (0, modal(.2, 3520, GLASS, 22), .5), (.12, modal(.2, 1180, WOOD, 26), .7)]), s, .12, .3, 4000)

family('notif', lambda s, notes, step, par, k, size: reverb(seq(step * len(notes) + .28, [(i * step, modal(.3, f, par, k), 1 - .12 * i) for i, f in enumerate(notes)]), s, size, .14), [
    ((988, 1319), .11, ((1, 1, 1),), 14, .15),                                   # duas notas puras
    ((784, 988, 1175), .075, WOOD, 17, .2),                                      # marimba
    ((1568, 1245), .12, BAR, 12, .3),                                            # "ding-dong" de vidro
    ((880, 880), .1, ((1, 1, 1), (2, .5, 1.4), (3, .2, 2)), 22, .1),             # "tu-tu" encorpado
    ((659, 1319, 988), .065, ((1, 1, 1), (4.0, .2, 3)), 20, .25),                # kalimba
])
@sound('notif')    # bolha de mensagem
def _(s):
    b = lambda f0, f1: sine(glide(T(.09), f0, f1, .6)) * hump(T(.09), 1)
    return reverb(seq(.26, [(0, b(500, 900), .9), (.1, b(800, 1500), 1)]), s, .2, .15)
@sound('notif')    # apito digital macio
def _(s): return seq(.3, [(0, lp(_sq(1175, .08, 5), 3500), .8), (.1, lp(_sq(1760, .18, 9), 4000), .9)])

family('chime', lambda s, notes, step, par, k, size, wet: reverb(seq(1.6, [(i * step, modal(1.4, f, par, k), .9 - .06 * i) for i, f in enumerate(notes)]), s, size, wet), [
    ((523, 659, 784, 1047), 0, ((1, 1, 1),), 2.6, .5, .15),                      # acorde
    ((784, 988, 1175, 1568), .085, BAR, 3, .7, .2),                              # arpejo de sininhos
    ((1047, 880, 698), .16, ((1, 1, 1), (2, .25, 1.5), (3, .1, 2)), 3.2, .6, .18),   # aeroporto
    ((587, 740, 880, 1175), .06, WOOD, 6, .4, .2),                               # marimba
    ((659, 831, 988, 1319), .11, GLASS, 3.4, .9, .28),                           # vidro, sala grande
    ((1319, 1760), .22, ((1, 1, 1), (1.004, 1, 1), (2.41, .2, 2)), 2.8, .6, .2),  # sino de mesa duplo
])
@sound('chime')    # harpa
def _(s): return reverb(seq(1.5, [(i * .055, pluck(s, f, 1.1, .997, 5000), 1) for i, f in enumerate((392, 494, 587, 784, 988, 1175))]), s, .7, .22)


# ============================================================ RISER
def _riser(s, f0, f1, noise_g, tone_g, trem=0, wave=0):
    d = 1.2; x = T(d); u = x / d; f = glide(x, f0, f1, 1.3)
    tone = sine(f) if wave == 0 else lp(harm(f, n=10, odd=wave == 2) + harm(f * 1.007, n=10, odd=wave == 2), 5000) * .5
    y = _wind(s, d, max(200, f0 * 2), min(9000, f1 * 5), 1.6, .97) * noise_g + tone * u ** 2 * tone_g
    if trem: y *= .55 + .45 * np.sin(ph(glide(x, 5, trem)))
    return y * gate(x, .01, .03)


family('riser', _riser, [
    (200, 800, 1, .35),                      # vento + nota
    (110, 880, .25, .8, 0, 1),               # sintetizador
    (300, 1500, .15, 1, 22),                 # tremolo que acelera
    (150, 600, 1.2, .1, 9),                  # ar em pulsos que aceleram
    (260, 1040, .3, .8, 0, 2),               # videogame
])
@sound('riser')    # escada de notas
def _(s): return seq(1.2, [(i * .1, modal(.25, 330 * 2 ** (i / 6), BAR, 13), .2 + i / 14) for i in range(12)])
@sound('riser')    # arco tenso: cordas subindo
def _(s):
    x = T(1.2); y = sum(harm(glide(x, f, f * 2, 1.6) * (1 + .006 * np.sin(2 * np.pi * (5 + i) * x)), n=14) for i, f in enumerate((147, 148.5, 220)))
    return lp(y, 4000) * (x / 1.2) ** 1.6 * gate(x, .01, .03)

# ============================================================ SLIDE WHISTLE / XILOFONE / CÔMICOS
def _slide(s, f0, f1, d, vib, air, wave):
    x = T(d); f = glide(x, f0, f1, .9) * (1 + .018 * np.sin(2 * np.pi * vib * x))
    y = sine(f) + .12 * sine(f * 2) if wave == 0 else (lp(harm(f, n=9, power=1.8, odd=True), 4000) if wave == 1 else sine(f) * (.6 + .4 * np.sin(2 * np.pi * 30 * x)))
    return reverb((y + bp(s.noise(x), 2000, 7000) * air) * gate(x, .03, .07), s, .2, .1)


family('slide_up', _slide, [(380, 1600, .6, 6, .05, 0), (250, 1200, .45, 9, .02, 1), (600, 2200, .5, 5, .03, 2)])
family('slide_down', _slide, [(1600, 320, .7, 6, .05, 0), (1100, 200, .55, 9, .02, 1), (2200, 500, .5, 5, .03, 2)])
family('xylo', lambda s, notes, step, par: reverb(seq(step * len(notes) + .3, [(i * step, modal(.3, f, par, 18), 1) for i, f in enumerate(notes)]), s, .25, .15), [
    ((784, 988, 1175, 1568), .07, WOOD), ((1568, 1319, 1047, 784, 523), .045, BELL), ((1047, 1568), .09, BAR), ((659, 784, 659, 1319), .075, WOOD)])


@sound('bubble')
def _(s):
    b = lambda f: sine(glide(T(.05), f, f * 2.4, 1.5)) * hump(T(.05), 1)
    return reverb(seq(.2, [(0, b(300), .7), (.045, b(520), 1), (.1, b(720), .6)]), s, .2, .2)
@sound('bubble')
def _(s): return reverb(sine(glide(T(.12), 220, 900, 2)) * hump(T(.12), .8), s, .3, .25)
@sound('bubble')
def _(s): return reverb(seq(.2, [(s.u(0, .12), sine(glide(T(.035), f, f * 1.9)) * hump(T(.035), 1), s.u(.5, 1)) for f in (500, 800, 620, 1000, 450, 900)]), s, .15, .15)
@sound('cork')
def _(s): return reverb(seq(.2, [(0, burst(s, .03, 400, 3000, 130), 1), (0, sine(glide(T(.14), 750, 300, .3)) * ad(T(.14), .002, 30), .9)]), s, .25, .2)
@sound('cork')
def _(s): return reverb(seq(.18, [(0, modal(.12, 520, WOOD, 38), 1), (0, click(s, .02, 1000, 5000, 250), .7)]), s, .15, .18)
@sound('cork')     # desentupidor
def _(s): return seq(.2, [(0, sine(glide(T(.09), 160, 620, 2)) * gate(T(.09), .02, .006), 1), (.09, burst(s, .06, 200, 2000, 80), .8)])


def _scratch(s, moves, tone):
    out = []
    for t0, d, f0, f1, g in moves:
        x = T(d); f = glide(x, f0, f1) * (1 + .1 * np.sin(2 * np.pi * 23 * x))
        y = bp(harm(f, n=20) * (1 + .8 * lp(s.noise(x), 300) * 6) + s.noise(x) * tone * .3, 250, 4000) * gate(x, .006, .015)
        out.append((t0, y, g))
    return seq(max(a + b for a, b, *_ in moves) + .02, out)


family('scratch', _scratch, [
    (((0, .1, 180, 900, 1), (.11, .22, 1000, 90, .9)), .6),                    # disco travando
    (((0, .07, 300, 800, .9), (.08, .07, 800, 250, .8), (.16, .12, 250, 1100, 1)), .4),   # wiki-wiki
    (((0, .42, 1200, 60, 1),), 1.2),                                           # parada de vitrola
])
def _snare(s, t=200): return seq(.2, [(0, burst(s, .18, 1200, 8000, 28), 1), (0, body(.1, t * 1.4, t, 35), .7)])


family('rimshot', lambda s, t1, t2, cym: reverb(seq(1.0, [(0, body(.2, *t1), .9), (0, _snare(s), .4), (.16, body(.2, *t2), .9), (.16, _snare(s), .4), (.38, _snare(s, 250), .7),
                                                       (.38, hp(s.noise(.6), cym) * ad(T(.6), .001, 6), .55)]), s, .25, .15), [((190, 110, 18), (150, 85, 18), 6000)])
@sound('rimshot')  # "ba-dum-tss" de brinquedo: blocos de madeira e prato de sino
def _(s): return reverb(seq(1.0, [(0, modal(.2, 330, WOOD, 22), 1), (.17, modal(.2, 247, WOOD, 22), 1), (.4, modal(.55, 2100, BELL, 7), .6), (.4, click(s, .04, 4000, 12000, 90), .7)]), s, .2, .15)
@sound('rimshot')  # bumbo-caixa com cowbell
def _(s):
    bell = bp(harm(562, T(.45), 9, 1, True) + harm(845, T(.45), 9, 1, True), 500, 4000) * ad(T(.45), .001, 9)
    return reverb(seq(.95, [(0, body(.2, 150, 55, 14), 1), (.15, _snare(s, 170), .8), (.34, bell, .7), (.34, body(.2, 150, 55, 14), .8)]), s, .3, .18)


@sound('splash')
def _(s): return reverb(seq(.8, [(0, lp(s.noise(.6), 2500) * ad(T(.6), .006, 7), 1), (0, body(.2, 200, 70, 18), .5)]
                              + [(s.u(.08, .6), sine(glide(T(.04), f := s.u(500, 1800), f * 1.8)) * hump(T(.04), 1), s.u(.1, .35)) for _i in range(16)]), s, .3, .2)
@sound('splash')   # tchibum fundo
def _(s): return seq(.8, [(0, body(.3, 420, 80, 9, 14), .8), (.02, lp(s.noise(.7), 900) * ad(T(.7), .04, 5), 1)] + [(s.u(.15, .65), sine(glide(T(.06), 250, 700)) * hump(T(.06), 1), .25) for _i in range(9)])
@sound('splash')   # pingos e respingo leve
def _(s): return reverb(seq(.55, [(0, hp(lp(s.noise(.35), 7000), 1500) * ad(T(.35), .004, 11), .8)] + [(s.u(0, .4), sine(glide(T(.03), f := s.u(1000, 2800), f * 1.6)) * hump(T(.03), 1), s.u(.2, .6)) for _i in range(20)]), s, .2, .2)


def _squeak(s, f0, f1, d, n, rough):
    x = T(d); f = glide(x, f0, f1, .6) * (1 + rough * lp(s.noise(x), 60) * 8)
    y = bp(harm(f, n=8, power=1.3), 700, 7000) * hump(x, .7)
    return seq(n * (d + .03), [(i * (d + .03), y, 1 - .2 * i) for i in range(n)])


family('squeak', _squeak, [(900, 1800, .14, 2, .02), (1600, 1100, .22, 1, .05), (700, 2400, .09, 3, .01), (420, 640, .34, 1, .2)])


def _oh(s, v1, v2, f0, peak, f1, d, scale, breath):
    x = T(d); f = np.interp(x / d, (0, .45, 1), (f0, peak, f1))
    m = np.clip((x / d - .25) / .4, 0, 1)
    y = voice(s, f, v1, scale, breath) * (1 - m) + voice(s, f, v2, scale, breath) * m
    return reverb(y * gate(x, .04, .12), s, .2, .1)


family('gasp', lambda s, f0, f1, d, sc, v, air, vz: seq(d + .02, [(0, _wind(s, d, 700, 2600, 1.3, .9), air), (0, voice(s, glide(T(d), f0, f1, 2), v, sc, .9) * (T(d) / d) ** 2 * gate(T(d), .02, .015), vz)]), [
    (260, 520, .35, 1.05, 'a', .8, .7), (420, 800, .24, 1.35, 'i', .25, 1.0), (150, 260, .45, .95, 'o', 1.0, .35)])
family('wow', _oh, [('u', 'a', 220, 420, 250, .7, 1.05, .1), ('o', 'u', 330, 620, 360, .55, 1.3, .15), ('a', 'u', 180, 300, 130, .8, .9, .1), ('u', 'i', 250, 260, 700, .5, 1.15, .1)])


def _trombone(s, notes, wob, cut):
    out = []; t = 0
    for i, (f, d) in enumerate(notes):
        x = T(d); last = i == len(notes) - 1
        fr = f * np.ones_like(x) * (1 + (.03 * np.sin(2 * np.pi * wob * x) if last else 0)) * (1 - (.06 * (x / d) ** 2 if last else 0))
        y = harm(fr, n=22); op = .5 + .5 * (np.sin(2 * np.pi * wob * x) if last else np.sin(np.pi * x / d))
        out.append((t, (lp(y, cut * .45) * (1 - op) + lp(y, cut) * op) * gate(x, .03, .06), 1)); t += d
    return reverb(seq(t + .02, out), s, .2, .1)


family('sad_trombone', _trombone, [
    (((233, .22), (220, .22), (208, .22), (196, .6)), 5, 2200),
    (((311, .18), (277, .18), (233, .5)), 7, 3200),
    (((175, .3), (139, .75)), 4, 1500),
])


def _brake(s, f, d, n, grit):
    x = T(d); fr = f * (1 - .12 * x / d) * (1 + .004 * lp(s.noise(x), 200) * 12)
    y = sum(sine(fr * r) * a for r, a in ((1, 1), (1.34, .6), (2.01, .3))[:n]) + bp(s.noise(x), 800, 4000) * grit
    return y * np.minimum(1, x / .04) * gate(x, .01, .12) * np.exp(-x * .8)


family('brake', _brake, [(2100, .7, 3, .25), (1350, .9, 2, .8), (3000, .45, 3, .12)])


def _bike(s, f, times, k):
    one = lambda: modal(.5, f, ((1, 1, 1), (1.01, .9, 1), (2.35, .5, 1.5), (3.6, .25, 2)), k) + click(s, .5, 3000, 9000, 300) * .3
    return reverb(seq(times[-1] + .5, [(t, one(), 1) for t in times]), s, .3, .12)


family('bikebell', _bike, [(2350, (0, .045, .09, .24, .285, .33), 14), (1900, (0, .2), 7), (2900, (0, .035, .07, .105, .14, .175, .21), 18)])


@sound('tada')
def _(s): return reverb(seq(1.0, [(t, lp(harm(f, T(d), 14), 3800) * gate(T(d), .02, .25 if d > .3 else .04), .4) for t, d, fs in ((0, .14, (392, 494, 587)), (.17, .7, (523, 659, 784))) for f in fs]), s, .4, .18)
@sound('tada')
def _(s): return reverb(seq(1.0, [(i * .07, modal(.6, f, BAR, 6), .7) for i, f in enumerate((784, 988, 1175, 1568))] + [(.28, hp(s.noise(.6), 6000) * ad(T(.6), .002, 7), .25)]), s, .5, .2)
@sound('tada')     # videogame
def _(s): return seq(.75, [(i * .09, _sq(f, .12 if i < 3 else .4, 4), .8) for i, f in enumerate((523, 659, 784, 1047))])


def _punch(s, f0, f1, k, lo, hi, sk):
    return reverb(seq(.3, [(0, body(.25, f0, f1, k, 50), 1), (0, burst(s, .12, lo, hi, sk, .0008), .9), (0, click(s, .008, 2000, 10000, 600), .5)]), s, .12, .15)


family('punch', _punch, [(220, 70, 20, 400, 3500, 45), (300, 110, 30, 1500, 8000, 60), (140, 50, 13, 150, 1500, 30)])

# ============================================================ DEMAIS NOMES ANTIGOS
family('thunder', lambda s, cut, k, rate, crack, f: reverb(seq(2.5, [(0, lp(s.noise(2.5), cut) * ad(T(2.5), .02, k) * (1 + .6 * np.sin(2 * np.pi * rate * T(2.5))) * gate(T(2.5), .01, .2), 3),
                                                                (0, body(2.2, f * 1.8, f, 2, 3, .01), .8), (0, burst(s, .25, 800, 7000, 18), crack)]), s, .6, .2, 1500), [
    (300, 1.4, 7, .2, 40), (600, 2.0, 11, 1.1, 48)])
@sound('thunder')  # trovão distante que rola em três ondas
def _(s):
    w = lambda d: lp(s.noise(d), 260) * hump(T(d), 1.5)
    return reverb(seq(2.6, [(0, w(.8), .6), (.55, w(1.0), 1), (1.3, w(1.3), .7), (.55, body(.9, 80, 40, 4, 4, .05), .25)]), s, .8, .25, 900)


def _typing(s, names, n, gap, jit):
    keys = [BANK['click'][i](s) for i in names]
    return seq(n * gap + .1, [(k * gap + s.u(0, jit), keys[int(s.u(0, len(keys)))], s.u(.55, 1)) for k in range(n)])


family('typing', _typing, [((3,), 9, .09, .03), ((0, 1), 12, .068, .03), ((3, 2), 7, .12, .05)])


@sound('cash')     # caixa registradora
def _(s): return reverb(seq(.75, [(0, burst(s, .09, 800, 5000, 35), .7), (.07, modal(.6, 2093, BAR, 7), 1), (.075, modal(.6, 2637, BAR, 7), .9)]), s, .3, .14)
@sound('cash')     # gaveta + moedas
def _(s): return reverb(seq(.7, [(0, body(.1, 260, 120, 35), .7), (0, burst(s, .15, 500, 3000, 20, .02), .6)] + [(.12 + s.u(0, .28), modal(.12, s.u(2500, 5000), GLASS, 40), s.u(.4, .9)) for _i in range(12)]), s, .2, .12)
@sound('cash')     # "ka-ching" de videogame
def _(s): return seq(.6, [(0, _sq(1319, .06, 3), .7), (.06, _sq(1760, .06, 3), .8), (.12, _sq(2637, .45, 8), .7), (.12, modal(.45, 2637, BAR, 9), .6)])
@sound('cash')     # maço de notas
def _(s): return seq(.55, [(i * .045, burst(s, .03, 2000, 9000, 140), .5 + .04 * i) for i in range(8)] + [(.38, modal(.17, 3136, BAR, 18), .9)])

family('buzz', lambda s, f, d, cut, am, odd, det: lp(harm(f, T(d), 30, 1, odd) + harm(f * det, T(d), 30, 1, odd), cut) * (1 - am * (np.sin(2 * np.pi * 31 * T(d)) > 0)) * gate(T(d), .008, .05), [
    (110, .4, 2500, 0, True, 1.0), (95, .45, 1600, .7, False, 1.04), (160, .35, 4000, 0, False, 1.5)])


def _glitch(s, f0, f1, step, d, wave):
    x = T(d); n = int(d / step) + 1
    f = np.repeat(s.r.uniform(f0, f1, n), int(SR * step) + 1)[:len(x)]
    g = np.repeat((s.r.random(n) > .25).astype(float), int(SR * step) + 1)[:len(x)]
    y = harm(f, n=7, odd=True) if wave == 0 else (np.round(sine(f) * 3) / 3 if wave == 1 else np.round(harm(f, n=6) * sine(f * 2.7) * 2) / 4)
    return lp(y * g, 8000) * gate(x)


family('glitch', _glitch, [(400, 1300, .025, .35, 0), (150, 3000, .012, .3, 1), (80, 900, .045, .4, 2)])
family('slam', lambda s, cut, f, k, size, ring: reverb(seq(.6, [(0, burst(s, .3, 50, cut, 16, .001), 1), (0, body(.45, f * 2.4, f, k), .9), (0, click(s, .015, 1500, 7000, 300), .6),
                                                            (0, modal(.5, 310, BELL, 9), ring)]), s, size, .22, 3000), [
    (900, 68, 10, .35, 0), (2500, 90, 15, .25, 0), (600, 55, 7, .5, .25)])
family('cough', lambda s, f, sc, times: reverb(seq(.45, [(t, (bp(s.noise(.13), 300 * sc, 2500 * sc) * .9 + voice(s, glide(T(.13), f, f * .7), 'a', sc, .7)) * ad(T(.13), .006, 24), g) for t, g in times]), s, .15, .1), [
    (170, 1.0, ((0, 1), (.13, .7))), (260, 1.25, ((0, 1), (.15, .8), (.27, .5))), (110, .85, ((0, 1),))])


def _wrong(s, f, d, n, wave, cut):
    x = T(d); y = lp(harm(f, x, 25, 1, wave) + harm(f * 1.059, x, 25, 1, wave), cut) * gate(x, .006, .03)
    return seq(n * (d + .05), [(i * (d + .05), y, 1) for i in range(n)])


family('wrong', _wrong, [(150, .14, 2, True, 2500), (110, .42, 1, False, 1800), (220, .1, 3, True, 1500)])
@sound('wrong')    # "uón-uóon"
def _(s): return _trombone(s, ((220, .16), (156, .3)), 8, 2600)

@sound('kick')
def _(s): return seq(.25, [(0, body(.22, 210, 70, 18), 1), (0, click(s, .02, 1500, 9000, 120), .8)])
@sound('kick')     # bicuda na bola de couro
def _(s): return reverb(seq(.3, [(0, body(.2, 330, 110, 28, 60), 1), (0, burst(s, .1, 300, 2500, 55, .0008), .9)]), s, .35, .18)
@sound('kick')     # chutão
def _(s): return reverb(seq(.4, [(0, body(.35, 160, 48, 11), 1), (0, burst(s, .04, 900, 5000, 110), .7), (.01, _wind(s, .3, 3000, 600, 1.6, .2), .35)]), s, .25, .15)


def _whistle(s, f, parts, trill, depth):
    x = T(.03)
    def blow(d):
        x = T(d); fr = f * (1 + depth * np.sign(lp(np.sin(2 * np.pi * trill * x), 300)))
        return (sine(fr) + .15 * sine(fr * 2) + bp(s.noise(x), f * .8, f * 1.25) * .12) * gate(x, .015, .05)
    return reverb(seq(sum(d + g for d, g in parts), [(sum(a + b for a, b in parts[:i]), blow(d), 1) for i, (d, g) in enumerate(parts)]), s, .3, .1)


family('whistle', _whistle, [(2900, ((.7, .02),), 32, .06), (2750, ((.14, .06), (.45, .02)), 38, .05), (3200, ((.12, .07), (.12, .07), (.5, .02)), 28, .045)])


def _chirp(s, notes):
    """notes: (t0, dur, f0, f1, trinado)"""
    out = []
    for t0, d, f0, f1, tr in notes:
        x = T(d); fr = glide(x, f0, f1) * (1 + tr * np.sin(2 * np.pi * 45 * x))
        out.append((t0, (sine(fr) + .15 * sine(fr * 2)) * hump(x, 1), 1))
    return reverb(seq(.65, out), s, .35, .15)


family('bird', _chirp, [
    (((0, .09, 3200, 4600, 0), (.16, .09, 3200, 4600, 0), (.38, .09, 3400, 4700, 0)),),
    (((0, .28, 4200, 3800, .1), (.34, .12, 2800, 4200, 0)),),
    (((0, .06, 5000, 3200, 0), (.08, .06, 5000, 3200, 0), (.16, .06, 4600, 3000, 0), (.3, .2, 2500, 2900, .06)),),
])


def _bark(s, f, sc, times, v):
    def one(d):
        x = T(d); fr = f * np.interp(x / d, (0, .2, 1), (.8, 1.25, .65))
        return (voice(s, fr, v, sc, .35) + burst(s, d, 400, 2200, 25) * .5) * ad(x, .006, 9) * gate(x, .004, .02)
    return reverb(seq(.6, [(t, one(d), 1) for t, d in times]), s, .2, .12)


family('dog', _bark, [(380, 1.0, ((0, .13), (.24, .13)), 'o'), (650, 1.45, ((0, .08), (.12, .08), (.26, .09)), 'a'), (170, .75, ((0, .22), (.3, .25)), 'u')])


def _hen(s, seq_, sc):
    out = []
    for t0, d, f0, f1 in seq_:
        x = T(d); out.append((t0, voice(s, glide(x, f0, f1, .5), 'o', sc, .15, .8) * (.7 + .3 * np.sin(2 * np.pi * 38 * x)) * gate(x, .008, .02), 1))
    return reverb(seq(.75, out), s, .15, .1)


family('chicken', _hen, [
    (((0, .07, 500, 600), (.13, .07, 520, 620), (.27, .3, 750, 520)), 1.5),
    (((0, .05, 420, 470), (.09, .05, 430, 480), (.18, .05, 420, 470), (.27, .05, 440, 500), (.38, .28, 600, 850)), 1.35),
    (((0, .14, 380, 700), (.18, .45, 900, 600)), 1.7),
])
family('bell', lambda s, f, k, par, hits: reverb(seq(2.2, [(t, modal(2.1, f, par, k), 1) for t in hits] + [(t, click(s, .02, 1500, 6000, 200), .25) for t in hits]), s, .6, .15), [
    (392, 1.6, BELL, (0,)), (784, 2.4, BAR, (0, .28)), (523, 1.8, BELL, (0, .45))])
family('camera', lambda s, a, b, gap, motor: seq(.4, [(0, click(s, .04, a, b, 140), 1), (0, body(.04, 500, 250, 100), .5), (gap, click(s, .03, a * 1.3, b, 180), .8),
                                                   (gap + .02, bp(s.noise(.16), 1800, 4000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 90 * T(.16)))) * gate(T(.16), .01, .03), motor)]), [
    (1800, 12000, .11, 0), (900, 6000, .08, .25), (2500, 14000, .06, .12)])
family('stamp', lambda s, f, k, lo, hi, size, ring: reverb(seq(.45, [(0, body(.35, f * 2, f, k, 30), 1), (0, burst(s, .1, lo, hi, 45), .9), (.004, modal(.3, 610, WOOD, 25), ring)]), s, size, .15), [
    (90, 14, 800, 3000, .15, 0), (130, 20, 1500, 7000, .1, .5), (65, 11, 200, 1500, .35, .15)])


def _baby(s, f, d, rate, v):
    x = T(d); fr = f * (1 + .3 * np.sin(np.pi * x / d))
    return reverb(voice(s, fr, v, 1.6, .1) * hump(x, .6) * (1 + .5 * np.sign(lp(np.sin(2 * np.pi * rate * x), 60))), s, .2, .1)


family('baby', _baby, [(440, 1.1, 2.6, 'a'), (540, .9, 4.2, 'e'), (370, 1.2, 1.8, 'u')])


def _horn(s, fs, times, cut, wave):
    one = lambda d: lp(sum(harm(f, T(d), 30, 1, wave) for f in fs), cut) * gate(T(d), .012, .04)
    return reverb(seq(sum(times[-1]) + .02, [(t, one(d), 1) for t, d in times]), s, .2, .08)


family('horn', _horn, [((370, 466), ((0, .45),), 3500, True), ((330, 415), ((0, .14), (.2, .24)), 4500, False), ((196, 247), ((0, .55),), 1800, False)])
@sound('horn')     # fom-fom de bulbo
def _(s):
    one = lambda: bp(harm(glide(T(.18), 250, 300, .2), n=20), 500, 2500) * gate(T(.18), .02, .05)
    return seq(.45, [(0, one(), 1), (.23, one(), 1)])


family('drumroll', lambda s, rate, lo, hi, tom, end: reverb(seq(1.15, [(i / rate + s.u(0, .006), burst(s, .09, lo, hi, 45, .001) + (body(.09, tom * 1.3, tom, 40) if tom else 0), (.25 + .75 * i / (rate * .9)) * (.7 if i % 2 else 1))
                                                                  for i in range(int(rate * .9))] + ([(.92, hp(s.noise(.22), 4000) * ad(T(.22), .001, 14), end), (.92, body(.2, 160, 60, 20), end)] if end else [])), s, .25, .15), [
    (28, 900, 6000, 0, 0), (17, 220, 2400, 160, 0), (34, 1500, 9000, 210, .9)])

# ---- sons das transições e entradas (motion.py)
family('fx_whip', _wind, [(.36, 500, 6000, 1.5), (.36, 6000, 700, 1.4, .45), (.36, 900, 4000, 1.25, .6, 40)])
family('fx_zoom', _wind, [(.36, 200, 1800, 1.6, .55, 0, .5), (.36, 150, 3500, 1.3, .8, 0, .25), (.36, 1800, 250, 1.5, .4, 0, .6)])
family('fx_band', _wind, [(.36, 1200, 6500, 1.6, .5, 22), (.36, 2000, 5500, 1.3, .5), (.36, 800, 2500, 1.4, .5, 60)])
family('fx_iris', lambda s, f0, f1, wave, air: reverb((sine(glide(T(.36), f0, f1)) if wave == 0 else lp(harm(glide(T(.36), f0, f1), n=9, odd=True), 3500)) * hump(T(.36), 2) * .7
                                                    + _wind(s, .36, 1500, 6000, 1.5) * air, s, .3, .18), [(320, 1250, 0, .5), (900, 300, 1, .3), (440, 880, 0, 1.2)])
family('fx_drop', lambda s, f0, f1, k, wave: (sine(glide(T(.3), f0, f1, .5)) + .3 * sine(glide(T(.3), f0, f1, .5) * 2) + .12 * sine(glide(T(.3), f0, f1, .5) * 3) if wave == 0 else lp(harm(glide(T(.3), f0, f1, .5), n=10, odd=True), 3000)) * ad(T(.3), .01, k) * gate(T(.3)), [
    (900, 240, 11, 0), (1400, 500, 16, 1), (500, 110, 9, 0)])
family('fx_slide', _wind, [(.24, 900, 4000, 1.5, .5, 0, .2), (.24, 3000, 700, 1.3, .35, 0, .6), (.24, 500, 2000, 1.3, .65, 55)])
family('fx_flip', lambda s, lo, hi, gap, k: seq(.16, [(0, burst(s, .07, lo, hi, k), 1), (gap, burst(s, .07, lo * 1.3, hi, k * 1.2), .7)]), [
    (1500, 7000, .07, 45), (500, 3000, .05, 60), (3000, 12000, .09, 80)])
family('fx_spring', _boing, [(.32, 380, .24, 16, 9, 0, 1.1), (.32, 250, .3, 24, 9, 2, .8), (.34, 520, .12, 13, 8, 0, .5)])
family('fx_sparkle', _spark, [((2637, 3136, 3951, 4699), ((1, 1, 1),), .05, 13, .02, .3), ((4699, 3951, 3136, 2637), WOOD, .075, 20, .0, .35, 18), ((3136, 4186, 3520, 5274, 4699), GLASS, .035, 18, .05, .25)])
family('fx_ring', lambda s, f, d, k, hi: reverb(seq(.32, [(0, sine(f + d * np.exp(-T(.3) * 30)) * ad(T(.3), .002, k) * gate(T(.3)), 1), (0, burst(s, .15, hi, hi * 3, 28), .4)]), s, .15, .12), [
    (140, 500, 13, 2500), (330, 900, 18, 4000), (90, 250, 10, 1200)])


# ============================================================ acabamento, rodízio e compatibilidade
PESADOS = ('thud', 'slam', 'stamp', 'kick', 'punch', 'thunder')     # precisam de "toc" médio: celular não toca grave


def _loud(y):
    """pico de RMS em janelas de 50 ms (linear)"""
    w = int(SR * .05)
    if len(y) <= w: return np.sqrt(np.sum(y ** 2) / w)
    c = np.concatenate(([0.0], np.cumsum(y ** 2)))
    return np.sqrt(max(0.0, np.max(c[w:] - c[:-w])) / w)


def _doma_agudos(y, teto=.33):
    """se a faixa acima de 4 kHz domina, baixa só ela até `teto` da energia"""
    Y = np.fft.rfft(y, 2 * len(y)); f = np.fft.rfftfreq(2 * len(y), 1 / SR); p = np.abs(Y) ** 2
    h = p[f >= 4000].sum() / (p.sum() + 1e-12)
    if h <= teto: return y
    g = np.sqrt(teto * (1 - h) / (h * (1 - teto)))
    Y *= 1 - (1 - g) * np.clip((f - 3200) / 1200, 0, 1)
    return np.fft.irfft(Y)[:len(y)]


def _celular(y, name, i):
    """garante que o baque apareça num alto-falante pequeno (no máx. 6 dB de perda abaixo de 200 Hz)"""
    s = S(f'{name}/{i}/toc')
    toc = seq(.14, [(0, modal(.12, 240 + 47 * (i % 6), WOOD, 38), 1), (0, burst(s, .06, 350, 2600, 70, .001), .8)])
    toc = np.pad(toc, (0, max(0, len(y) - len(toc))))
    y = np.pad(y, (0, len(toc) - len(y))) / (np.max(np.abs(y)) + 1e-9)
    g = 0.0
    while g < 1.5 and _loud(hp(y + g * toc, 200, 4)) < .5 * _loud(y + g * toc): g += .1
    return y + g * toc


def _base(name, i):
    if (name, i) not in _cache:
        y = np.asarray(BANK[name][i](S(f'{name}/{i}')), dtype=np.float64)
        y = hp(y, 30)
        if name in PESADOS: y = _celular(y, name, i)
        y = _doma_agudos(y)
        a, r = min(len(y), int(SR * .001)), min(len(y), int(SR * .012))
        y[:a] *= np.linspace(0, 1, a); y[-r:] *= np.linspace(1, 0, r) ** 2
        y /= np.max(np.abs(y)) + 1e-9
        y *= min(1.0, 0.36 / (_loud(y) + 1e-9))      # sons contínuos não ficam mais altos que os secos
        _cache[name, i] = y
    return _cache[name, i]


def render(name, i=0):
    """variação i de `name`: sem DC, sem clique nas pontas, pico <= 1 e volume percebido a ±2 dB da mediana da família"""
    i %= len(BANK[name])
    if (name, i, 'ok') not in _cache:
        med = float(np.median([_loud(_base(name, k)) for k in range(len(BANK[name]))]))
        y = _base(name, i).copy(); lo, hi = med * 10 ** (-2 / 20), med * 10 ** (2 / 20)
        l = _loud(y)
        if l > hi: y *= hi / l
        elif l < lo:                                  # seco/curto demais: satura de leve em vez de clipar
            pk = np.max(np.abs(y)); alvo = y; d = 1.0
            while _loud(alvo) < lo and d < 8:
                d *= 1.25; alvo = np.tanh(y / pk * d) / np.tanh(d) * min(1.0, pk * 1.0 if pk > .99 else .99)
            y = alvo * min(1.0, lo / _loud(alvo)) if d > 1 else y
        y.setflags(write=False)
        _cache[name, i, 'ok'] = y
    return _cache[name, i, 'ok']


# efeito genérico repetido em sequência alterna com um parente da mesma função
PARENTES = {'pop': ('bubble', 'cork'), 'ting': ('xylo', 'bikebell'), 'sparkle': ('fx_sparkle', 'chime'),
            'tick': ('click',), 'swish': ('whoosh',), 'thud': ('punch',), 'boing': ('spring',)}


class Picker:
    def __init__(s, seed):
        s.r = np.random.default_rng(zlib.crc32(str(seed).encode()))
        s.queue = {}; s.last = {}; s.seen = {}; s.prev = (None, -99.0); s.rel = 0; s.log = []

    def _next(s, name):
        q = s.queue.get(name)
        if not q:
            q = list(s.r.permutation(len(BANK[name])))
            if len(q) > 1 and q[0] == s.last.get(name): q.append(q.pop(0))
            s.queue[name] = q
        s.last[name] = q.pop(0)
        return int(s.last[name])

    def pick(s, name, t=0.0):
        """chamar em ordem de tempo. Devolve o som (pico <= 1)"""
        fam = name
        if name in PARENTES and s.prev[0] == name and t - s.prev[1] < 6:
            s.seen[name] = s.seen.get(name, 0) + 1
            if s.seen[name] % 2:
                fam = PARENTES[name][s.rel % len(PARENTES[name])]; s.rel += 1
        s.prev = (name, t)
        i = s._next(fam); y = render(fam, i)
        rate = 2 ** (s.r.uniform(-1.2, 1.2) / 12)          # ±1,2 semitom (muda junto a duração, ±7%)
        gain = 10 ** (s.r.uniform(-2.0, 0.0) / 20)
        s.log.append((round(float(t), 2), name, fam, i))
        return np.interp(np.arange(0, len(y) - 1, rate), np.arange(len(y)), y) * gain


class _Lib(Mapping):
    """dicionário preguiçoso nome -> variação 0 (compatível com o antigo sfx_lib)"""
    def __getitem__(s, k): return render(k, 0)
    def __iter__(s): return iter(BANK)
    def __contains__(s, k): return k in BANK
    def __len__(s): return len(BANK)


def lib(): return _Lib()
