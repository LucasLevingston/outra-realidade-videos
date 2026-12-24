"""Short #129: E se todos os maiores jogadores da história fossem da mesma geração? (2D flat, futkit). Jogadores reais em caricatura, sem escudo nem marca."""
import os, re, sys, math
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F, cenario as CN
from flat2d import char, esc, OL, W, H
from futkit import Kit, ball, gol, trofeu, KIT

def J(who, kit='brasil', num=None, nome=None, **k): return dict(who=who, kit=kit, num=num, nome=nome, **k)
K = Kit(PROJ); C = K.C; at = K.at
import motion; M = motion.enable(C, gap=2.0)
END = K.total - 0.45
svg = lambda b, w, h, extra='': f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="display:block;overflow:visible" {extra}>{b}</svg>'
pos = lambda i, x, y, h, st='': f'<div id="{i}" style="position:absolute;left:{x}px;top:{y}px;{st}">{h}</div>'
R = lambda x, y, w, h, f, r=8, sw=6: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{OL}" stroke-width="{sw}"/>'
def T(x, y, t, size, col='#fff', sw=0, anchor='middle'): return f'<text x="{x}" y="{y}" font-family="Pop" font-weight="700" font-size="{size}" text-anchor="{anchor}" fill="{col}" stroke="{OL}" stroke-width="{sw}" paint-order="stroke">{esc(t)}</text>'

def vai(sel, frm, to, d, a, b, ease='sine.inOut'):
    """vaivém contínuo de a até b (sempre termina no ponto de partida); trecho curto demais é ignorado"""
    if b - a > 2 * d: C.tween(sel, frm, dict(to, duration=d, repeat=int((b - a) / d) // 2 * 2 - 1, yoyo=True, ease=ease), a)
def vivo(i, h, st=''): return f'<div id="{i}" style="{st}">{h}</div>'          # camada interna: o micro-movimento não briga com a entrada
def acento(kind, t, x0, y0, x1, y1): M.manual.append((t, kind, (x0, y0, x1, y1)))   # M.accent com caixa retangular
# transição que combina com cada troca de cena
for frase_, estilo_ in (('na copa', 'zoom'), ('no mesmo vestiário', 'band'), ('passa a noite', 'iris'), ('na estreia', 'whip'), ('e a torcida', 'zoom'), ('do outro lado', 'whip'), ('zidane joga', 'band'), ('e yashin', 'iris'),
                        ('defende até', 'zoom'), ('no recreio', 'band'), ('no fim do ano', 'iris'), ('com maradona', 'whip'), ('e o jogo termina', 'zoom'), ('porque nenhum', 'band'), ('na hora da', 'iris'), ('e o troféu', 'zoom'), ('e você', 'whip')):
    M.transition(at(frase_), estilo_)

# ---------------------------------------------------------------- cenários próprios
def camisa(num=10, c='#ffd23f', s=1.0):
    return svg(f'<path d="M50,20 L10,50 L30,92 L48,80 L48,190 L152,190 L152,80 L170,92 L190,50 L150,20 Q100,52 50,20Z" fill="{c}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
               f'<path d="M50,20 Q100,52 150,20 L138,16 Q100,38 62,16Z" fill="#1f7a45" stroke="{OL}" stroke-width="5"/><path d="M126,60 L150,80 V188 H132Z" fill="#14101c" opacity=".14"/>' + T(100, 148, num, 78, '#1f7a45'), 200, 200, f'data-c="1"').replace('width="200" height="200"', f'width="{200 * s:.0f}" height="{200 * s:.0f}"')
def bg_vestiario(noite=False):
    p, f, a = ('#2f3560', '#232747', '#434b86') if noite else ('#bfe3e0', '#8fb7b8', '#4a7fb0')
    b = f'<rect width="{W}" height="{H}" fill="{p}"/>'
    b += ''.join(f'<path d="M0,{y} H{W}" stroke="#fff" stroke-width="4" opacity=".16"/>' for y in range(60, 1380, 90)) + ''.join(f'<path d="M{x},0 V1380" stroke="#fff" stroke-width="4" opacity=".1"/>' for x in range(45, W, 90))
    b += R(330, 330, 420, 210, '#14123a' if noite else '#7fd0f5', 14, 9) + f'<path d="M540,330 v210 M330,435 h420" stroke="{OL}" stroke-width="7"/>'
    if noite: b += f'<circle cx="660" cy="385" r="34" fill="#fff3c4" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff"/>' for x, y in ((380, 370), (450, 400), (500, 360), (580, 480), (400, 500), (700, 500)))
    for k in range(6):                                             # armários com toalha, chuteira e garrafa
        x = 20 + k * 175
        b += R(x, 640, 165, 640, a, 10, 7) + R(x + 14, 660, 137, 420, F_dark(a), 6, 5) + R(x + 14, 1096, 137, 168, a, 6, 5)
        b += f'<path d="M{x + 30},700 h105" stroke="{OL}" stroke-width="8"/>'
        cor = ('#ffd23f', '#f4f0e8', '#2fbf71', '#ffd23f', '#e8483a', '#f4f0e8')[k]
        b += f'<path d="M{x + 44},704 h78 v{170 + 24 * (k % 3)} q-39,20 -78,0Z" fill="{cor}" stroke="{OL}" stroke-width="5"/><path d="M{x + 50},{800 + 10 * k} h66" stroke="#1f7a45" stroke-width="9"/>'
        b += f'<path d="M{x + 36},1066 q6,-30 34,-26 l18,14 q28,2 32,16 v8 h-84Z" fill="{("#e8483a", "#1d1a26", "#ff7a3a")[k % 3]}" stroke="{OL}" stroke-width="5"/>' + ''.join(f'<path d="M{x + 60},{1130 + j * 18} h46" stroke="{OL}" stroke-width="5"/>' for j in range(4))
    b += f'<rect y="1370" width="{W}" height="550" fill="{f}"/><rect y="1360" width="{W}" height="22" fill="#fff" opacity=".4"/>' + ''.join(f'<path d="M{x},1380 L{540 + (x - 540) * 1.9},1920" stroke="{OL}" stroke-width="3" opacity=".2"/>' for x in range(-60, 1200, 120))
    b += ''.join(f'<path d="M0,{y} H{W}" stroke="{OL}" stroke-width="3" opacity=".2"/>' for y in (1450, 1560, 1720))
    b += R(30, 1330, 1020, 46, '#c98f5e', 12, 7) + ''.join(R(x, 1374, 30, 90, '#8a5a3c', 4, 6) for x in (90, 525, 960))
    b += R(70, 1270, 60, 66, '#4a9be8', 10, 5) + R(88, 1252, 24, 20, '#fff', 4, 4) + f'<g transform="translate(900 1236)">{ball(96)}</g>'
    # quadro tático, relógio, ventilador, cartaz e bagunça no chão
    b += R(50, 360, 240, 170, '#2f7d4f', 10, 9) + f'<path d="M170,366 v158 M56,445 h228" stroke="#fff" stroke-width="4" opacity=".7"/><circle cx="170" cy="445" r="26" fill="none" stroke="#fff" stroke-width="4" opacity=".7"/>' + ''.join(f'<path d="M{x - 9},{y - 9} l18,18 M{x + 9},{y - 9} l-18,18" stroke="#ffd23f" stroke-width="6" stroke-linecap="round"/>' for x, y in ((95, 400), (110, 490), (215, 410))) + f'<path d="M110,480 q50,-60 100,-66 l-16,-8 m16,8 l-10,14" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="238" cy="490" r="10" fill="none" stroke="#ff8a7a" stroke-width="6"/>'
    b += f'<circle cx="900" cy="440" r="82" fill="#fff" stroke="{OL}" stroke-width="11"/>' + ''.join(f'<path d="M{900 + 62 * math.cos(k * math.pi / 6):.0f},{440 + 62 * math.sin(k * math.pi / 6):.0f} L{900 + 72 * math.cos(k * math.pi / 6):.0f},{440 + 72 * math.sin(k * math.pi / 6):.0f}" stroke="{OL}" stroke-width="6"/>' for k in range(12)) + f'<path d="M900,440 h46 M900,440 v-58" stroke="{OL}" stroke-width="9" stroke-linecap="round"/><circle cx="900" cy="440" r="9" fill="#e8483a"/>'
    b += ''.join(f'<path d="M{x},{y} q14,-10 30,-2 l22,10 q26,2 30,14 v10 h-82Z" fill="{c}" stroke="{OL}" stroke-width="6"/><path d="M{x + 34},{y + 4} l10,8 M{x + 44},{y} l10,9" stroke="#fff" stroke-width="4"/>' for x, y, c in ((60, 1560, '#e8483a'), (930, 1640, '#22213a'), (30, 1800, '#ff7a3a')))
    b += f'<path d="M760,1500 q40,-24 90,-8 q44,18 20,44 q-60,24 -120,4 q-14,-26 10,-40Z" fill="#fff" stroke="{OL}" stroke-width="6"/><path d="M780,1512 q30,14 70,4" stroke="#4a9be8" stroke-width="6" fill="none"/>'
    b += ''.join(f'<path d="M{x},1384 q{w / 2},-9 {w},0" stroke="#fff" stroke-width="6" opacity=".4" fill="none"/>' for x, w in ((140, 120), (420, 90), (740, 140))) + ''.join(f'<path d="M{x + 60},{1290} q-4,-22 10,-30" stroke="#fff" stroke-width="4" opacity=".35" fill="none"/>' for x in range(20, 1000, 175))
    return F.svg(b)
def F_dark(c):
    r, g, b_ = (int(c[i:i + 2], 16) for i in (1, 3, 5)); return '#%02x%02x%02x' % tuple(int(v * .68) for v in (r, g, b_))
def maquina():
    """máquina de costura na mesa, com camisa passando"""
    b = R(0, 300, 620, 40, '#a26b45', 10, 8) + R(40, 338, 34, 200, '#7a4a30', 4, 7) + R(546, 338, 34, 200, '#7a4a30', 4, 7)
    b += f'<path d="M20,300 q80,-46 200,-20 t240,-6 l40,26Z" fill="#ffd23f" stroke="{OL}" stroke-width="7"/><path d="M110,284 q60,-20 120,-2" stroke="#1f7a45" stroke-width="12" fill="none"/>'
    b += f'<path d="M240,300 V262 H500 V90 q0,-40 -40,-40 H236 q-34,0 -34,40 v78 h56 v-34 h150 v118Z" fill="#2fa39a" stroke="{OL}" stroke-width="11" stroke-linejoin="round"/><path d="M222,96 q2,-26 24,-28 h210" fill="none" stroke="#fff" stroke-width="7" opacity=".5" stroke-linecap="round"/><path d="M470,120 V262 H498 V100Z" fill="#14101c" opacity=".25"/><path d="M280,112 q20,-16 40,0 t40,0 t40,0" fill="none" stroke="#ffd23f" stroke-width="5"/><circle cx="450" cy="200" r="15" fill="#f4f0e8" stroke="{OL}" stroke-width="5"/><path d="M450,200 l7,-8" stroke="{OL}" stroke-width="4"/><path d="M352,12 Q250,-30 236,84" fill="none" stroke="#2fbf71" stroke-width="4"/>' + f'<path d="M260,84 h170" stroke="#ffd23f" stroke-width="9"/>'
    b += f'<g id="agulha"><path d="M230,160 v116" stroke="#e6e9f2" stroke-width="12"/><path d="M230,160 v116" stroke="{OL}" stroke-width="3"/></g>'
    b += f'<g id="roda"><circle cx="524" cy="140" r="54" fill="#e8483a" stroke="{OL}" stroke-width="9"/><path d="M524,92 v96 M476,140 h96" stroke="{OL}" stroke-width="8"/></g>' + R(330, 10, 44, 42, '#2fbf71', 6, 6)
    return svg(b, 620, 540)
def bg_patio():
    b = F.bg_city('day', 5).replace('<!--cen:cidade-->', '')
    m = f'<rect y="1080" width="{W}" height="380" fill="#f0a35e" stroke="{OL}" stroke-width="7"/>' + ''.join(f'<path d="M{(y // 54 % 2) * 60 + x},{y} h120" stroke="{OL}" stroke-width="3" opacity=".25"/><path d="M{(y // 54 % 2) * 60 + x},{y} v54" stroke="{OL}" stroke-width="3" opacity=".25"/>' for y in range(1100, 1450, 54) for x in range(-60, W, 120))
    m += R(0, 1056, W, 34, '#f4f0e8', 0, 6) + f'<rect y="1450" width="{W}" height="470" fill="#d9d2c0"/><path d="M0,1450 H{W}" stroke="{OL}" stroke-width="7"/>'
    m += f'<path d="M130,1920 L420,1450 M950,1920 L660,1450 M230,1760 H850 M330,1600 H750" stroke="#fff" stroke-width="12"/><path d="M130,1920 L420,1450" stroke="#fff" stroke-width="12"/>' + T(540, 1700, '1', 90, '#e8483a', 6) + T(540, 1570, '2', 70, '#4a9be8', 6)
    m += CN.arvore(60, 1470, 1.2, '#ffb347') + CN.vaso(1000, 1470, 1.4, '#ef6fa2') + CN.bandeirinhas(1100, sag=36)
    rng = __import__('numpy').random.default_rng(5)
    m += CN.nuvem(230, 250, .9) + CN.nuvem(930, 640, .8) + CN.nuvem(120, 690, .7)
    m += f'<path d="M880,1452 V1090" stroke="{OL}" stroke-width="22"/><path d="M880,1452 V1090" stroke="#e8483a" stroke-width="11"/>' + R(790, 1010, 180, 120, '#fff', 8, 8) + f'<path d="M850,1050 h60 v50 h-60Z" fill="none" stroke="#e8483a" stroke-width="7"/><ellipse cx="880" cy="1132" rx="40" ry="11" fill="none" stroke="#ff7a1a" stroke-width="9"/>' + ''.join(f'<path d="M{846 + k * 17},1136 l{8 - k * 4},52" stroke="#fff" stroke-width="4"/>' for k in range(5))
    m += ''.join(CN.pessoa(x, y, 40, rng, c) for x, y, c in ((452, 1356, '#8f6cc9'), (560, 1372, '#2fbf71'), (650, 1350, '#ffb347'))) + CN.vaso(330, 1470, 1.2, '#ffd23f')
    m += R(20, 1700, 120, 130, '#8f6cc9', 34, 8) + R(38, 1762, 84, 56, '#7552b0', 14, 6) + f'<path d="M52,1704 q0,-40 28,-40 t28,40" fill="none" stroke="{OL}" stroke-width="10"/><circle cx="80" cy="1790" r="8" fill="#ffd23f"/>'
    m += ''.join(f'<path d="M{x},{y} l{w},{h}" stroke="{OL}" stroke-width="3" opacity=".22" stroke-linecap="round"/>' for x, y, w, h in ((200, 1500, 60, 22), (258, 1522, 20, 40), (800, 1560, 70, -20), (640, 1800, 80, 30), (380, 1860, 60, -26)))
    return b + F.svg(m)
def figurinha(s=1.0):
    F.CAST['fig_m'] = F.jogador('maradona', 'adulto', **KIT['argentina'])
    return (f'<div style="position:relative;width:{330 * s:.0f}px;height:{440 * s:.0f}px;background:linear-gradient(135deg,#fff3b0,#ffd23f 45%,#ff9f5a 60%,#ffe98a);border:8px solid {OL};border-radius:26px;overflow:hidden;box-shadow:0 12px 0 rgba(20,16,28,.3)">'
            f'<div style="position:absolute;left:18px;right:18px;top:18px;bottom:{84 * s:.0f}px;background:#4a9be8;border:6px solid {OL};border-radius:16px;overflow:hidden">{char("figm", "fig_m", 143 * s, 640 * s, .80 * s, "hip", "happy")}</div>'
            f'<div style="position:absolute;left:0;right:0;bottom:16px;text-align:center;font-family:Pop;font-size:{42 * s:.0f}px;color:{OL}">MARADONA</div></div>')
def bg_palco():
    b = f'<defs>{F.grad("plc", "#2a1550", "#7a2a6a")}</defs><rect width="{W}" height="{H}" fill="url(#plc)"/>' + ''.join(f'<circle cx="{(k * 211 + 60) % W}" cy="{(k * 137) % 900 + 60}" r="{3 + k % 4 * 2}" fill="#ffd23f" opacity=".7"/>' for k in range(60))
    for q in (0, 1):
        b += ''.join(f'<path d="M{(W - x if q else x)},-10 q{(-1 if q else 1) * 26},700 {(1 if q else -1) * 10},1430 h{(1 if q else -1) * 60} V-10Z" fill="{c}" stroke="{OL}" stroke-width="6"/>' for x, c in ((180, '#8a1f36'), (120, '#b8323a'), (60, '#8a1f36')))
    b += f'<path d="M-10,-10 H1090 V150 ' + ' '.join(f'q-68,110 -137,0' for _ in range(8)) + f'Z" fill="#b8323a" stroke="{OL}" stroke-width="8"/><path d="M-10,96 H1090" stroke="#ffd23f" stroke-width="12"/>'
    b += f'<path d="M0,1450 H{W} V1920 H0Z" fill="#c98f5e" stroke="{OL}" stroke-width="8"/>' + ''.join(f'<path d="M{x},1450 L{540 + (x - 540) * 1.6},1920" stroke="{OL}" stroke-width="3" opacity=".3"/>' for x in range(0, W, 108))
    b += f'<ellipse cx="540" cy="1660" rx="420" ry="90" fill="#fff2b0" opacity=".4"/>'
    b += f'<path d="M420,1450 L250,1930 H830 L660,1450Z" fill="#c4182c" stroke="{OL}" stroke-width="7"/><path d="M440,1450 L290,1930 M640,1450 L790,1930" stroke="#ffd23f" stroke-width="8"/>'
    b += ''.join(f'<circle cx="{x}" cy="96" r="9" fill="#fff6c8" stroke="{OL}" stroke-width="3"/>' for x in range(20, 1080, 52))
    for x, y in ((330, 330), (750, 330)):                              # lustres
        b += f'<path d="M{x},0 V{y - 60}" stroke="#d89a20" stroke-width="8"/><path d="M{x - 90},{y - 40} Q{x},{y + 50} {x + 90},{y - 40} Q{x},{y - 6} {x - 90},{y - 40}Z" fill="#ffd23f" stroke="{OL}" stroke-width="7"/>' + ''.join(f'<path d="M{x + q},{y - 36 + (40 - abs(q) * .4):.0f} l-7,20 7,14 7,-14Z" fill="#dff6ff" stroke="{OL}" stroke-width="4"/><rect x="{x + q - 6}" y="{y - 74}" width="12" height="30" fill="#fff" stroke="{OL}" stroke-width="4"/><path d="M{x + q},{y - 98} q12,14 0,24 q-12,-10 0,-24Z" fill="#ff9f1c" stroke="{OL}" stroke-width="3"/>' for q in (-78, -40, 0, 40, 78))
    for q, x in ((1, 250), (-1, 830)):                                 # colunas
        b += R(x - 34, 560, 68, 860, '#5a2560', 4, 7) + ''.join(f'<path d="M{x + k},580 V1400" stroke="#8a4a90" stroke-width="7" opacity=".7"/>' for k in (-16, 0, 16)) + R(x - 50, 520, 100, 48, '#ffd23f', 8, 7) + R(x - 50, 1404, 100, 48, '#ffd23f', 8, 7)
    return F.svg(b)
def fatia(k, n=6, r=250):
    """fatia de pizza dourada com a cara do troféu"""
    a0, a1 = 2 * math.pi * k / n - math.pi / 2, 2 * math.pi * (k + 1) / n - math.pi / 2; am = (a0 + a1) / 2
    p = lambda a, q: (300 + q * math.cos(a), 300 + q * math.sin(a))
    (x0, y0), (x1, y1) = p(a0, r), p(a1, r); (u0, v0), (u1, v1) = p(a0, r - 34), p(a1, r - 34)
    b = f'<path d="M300,300 L{x0:.0f},{y0:.0f} A{r},{r} 0 0 1 {x1:.0f},{y1:.0f}Z" fill="#d89a20" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/><path d="M300,300 L{u0:.0f},{v0:.0f} A{r - 34},{r - 34} 0 0 1 {u1:.0f},{v1:.0f}Z" fill="#ffd23f"/>'
    for q, d in ((.42, 0), (.7, -.2), (.7, .22)):
        x, y = p(am + d, r * q); b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="25" fill="#fff3b0" stroke="{OL}" stroke-width="5"/><path d="M{x:.0f},{y - 13:.0f} l12,9 -5,14 h-14 l-5,-14Z" fill="{OL}"/>'
    return b, (math.cos(am), math.sin(am))

# ---------------------------------------------------------------- 1 GANCHO
TOPO = lambda pose='up', face='laugh': [J('pele', 'brasil', 10, 'PELÉ', pose=pose, face=face, s=1.14), J('maradona', 'argentina', 10, 'MARADONA', pose=pose, face=face, s=1.14), J('cruyff', 'holanda', 14, 'CRUYFF', pose=pose, face='happy', s=1.14), J('messi', 'argentina', 10, 'MESSI', pose=pose, face=face, s=1.14)]
LINHAS = [('TODOS OS CRAQUES', '#fff', 104), ('NA MESMA GERAÇÃO?', '#ffd23f', 100)]
t2 = at('na copa')
K.gancho(0, t2, TOPO(), LINHAS, sun=('#ffe36a', '#ff8a3a'))
def anima_gancho():
    k = next(k for k, e in enumerate(C.els) if 'left:470px;top:620px' in e); m = C.els[k].index('<svg')      # a bola gira e quica entre o título e a legenda
    C.els[k] = C.els[k][:m] + vivo('gbola', vivo('gbolr', C.els[k][m:-6])) + '</div>'
    vai('#gbola', {'y': 0}, {'y': -34}, .3, 0, t2, 'power2.out'); C.tween('#gbolr', {'rotation': 0}, {'rotation': 360, 'duration': t2, 'ease': 'none'}, 0)
    for k in range(4): C.tween(f'#g1j{k}', {'y': 0}, {'y': -46, 'duration': .17, 'repeat': 1, 'yoyo': True, 'ease': 'power2.out'}, at('maiores') + .1 * k)
anima_gancho()

# ---------------------------------------------------------------- 2 a Seleção, o vestiário e o Seu Dito
K.cena('na copa', 'no mesmo vestiário', [J('pele', num=10, nome='PELÉ', face='laugh', quando='pelé'), J('garrincha', num=7, nome='GARRINCHA', quando='garrincha', pose='wave'), J('zico', num=10, nome='ZICO', quando='zico', pose='hip'), J('ronaldo', num=9, nome='RONALDO', face='laugh', quando='ronaldo', pose='up')], light='sunset', festa='ronaldo')
K.pill('COPA DO MUNDO', '2026', at('na copa') + 0.1, at('no mesmo vestiário'), 280, 150, 'bell')
def tacao():
    t0, t1 = at('na copa'), at('pelé')
    i = C.add(trofeu(520, '#ffd23f', '#d89a20', False), t0 + .25, t1, x=280, y=1130, anim='up', sound='sparkle'); C.sfx(t0 + .4, 'crowd', .8)
    C.tl.append(f'tl.to("#{i}",{{rotation:5,duration:.35,yoyo:true,repeat:{max(1, int((t1 - t0 - .8) / .35))},ease:"sine.inOut"}},{t0 + .7:.3f});')
    C.tl.append(f'tl.to("#{i}",{{scale:.2,opacity:0,duration:.18,overwrite:"auto"}},{t1 - .18:.3f});')
    acento('sparkle', at('dois mil'), 300, 1140, 780, 1480)
    K.titulo('A SELEÇÃO VEM ASSIM...', at('a seleção'), t1, 540, 78, '#fff', sound='riser')
tacao()
K.titulo('QUE SELEÇÃO!', at('ronaldo'), at('no mesmo vestiário'), 520, 104, sound='cheer')
F.CAST['dito'] = dict(skin='#8a5a3c', hair='calvo', hc='#d8d4e0', shirt='#4a9be8', pants='#3c3c5a', shoe='#1d1a26', bigode=True, bc='#d8d4e0', rugas=True, glasses=True, roupa='polo', larg=1.08, fita=True, avental='#f4f0e8')
def vestiario():
    t0, tm, t1 = at('no mesmo vestiário'), at('passa a noite'), at('na estreia')
    js = K._fila('ve', [J('pele', num=10, pose='shrug', face='surprise'), J('zico', num=10, pose='shrug', face='surprise'), J('garrincha', num=10, pose='shrug', face='laugh'), J('ronaldo', num=10, pose='shrug', face='surprise')], t0, tm, y=1560, nomes=False)
    js.append(char('dit1', 'dito', 540, 1890, .92, 'temple', 'worried')); C.life('dit1', t0, tm)
    for k in range(4): C.tween(f'#vej{k}', {'y': 0}, {'y': -30, 'duration': .15, 'repeat': 1, 'yoyo': True, 'ease': 'power2.out'}, t0 + .25 + .12 * k)
    C.tween('#dit1', {'y': 900}, {'y': 0, 'duration': .35, 'ease': 'back.out(1.4)'}, at('roupeiro')); K.nome('SEU DITO', 540, 1822, at('roupeiro'), tm, 46); C.sfx(at('roupeiro'), 'boing', .7)
    C.scene(t0, tm, bg_vestiario(), js, cam='push', amount=.1, amb='room', beams=F.beams_svg(540, 300, 2, '#fff6d8', -16, .28), dust=8)
    K.titulo('TODOS QUEREM A 10', t0 + .1, tm, 170, 92, sound='wrong')
    # noite de costura
    ch = [f'<svg class="bg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><path d="M-20,560 Q540,700 1100,560" fill="none" stroke="{OL}" stroke-width="10"/></svg>']
    n = 5; d = (t1 - .5 - tm) / n
    for k in range(n):
        x = 30 + k * 205; y = 575 + int(62 * (1 - ((x + 100 - 540) / 540) ** 2)); ch.append(pos(f'cam{k}', x, y, camisa(10, s=1.0)))
        ta = tm + .15 + k * d
        C.tween(f'#cam{k}', {'y': 620, 'scale': .3, 'opacity': 0}, {'y': 0, 'scale': 1, 'opacity': 1, 'duration': .4, 'ease': 'back.out(1.5)'}, ta); C.sfx(ta, 'pop' if k % 2 else 'swish', .6)
        C.tween(f'#cam{k} svg', {'rotation': -5}, {'rotation': 5, 'transformOrigin': '50% 0%', 'duration': .5 + .05 * k, 'repeat': 9, 'yoyo': True, 'ease': 'sine.inOut'}, tm)
    ch += [char('dit2', 'dito', 330, 1800, 1.02, 'phone2', 'sleepy', props=('eyebags',)), pos('maq', 380, 1330, maquina())]; C.life('dit2', tm, t1)
    C.tween('#agulha', {'y': -14}, {'y': 26, 'duration': .07, 'repeat': int((t1 - tm) / .07), 'yoyo': True, 'ease': 'none'}, tm)
    C.tween('#roda', {'rotation': 0}, {'rotation': 360 * 6, 'svgOrigin': '524 140', 'duration': t1 - tm, 'ease': 'none'}, tm); C.tween('#maq', {'x': -2}, {'x': 3, 'duration': .06, 'repeat': int((t1 - tm) / .06), 'yoyo': True}, tm)
    C.scene(tm, t1, bg_vestiario(True), ch, cam='pull', amount=.09, amb='room', beams=F.beams_svg(560, 420, 2, '#fff3c4', -10, .22), dust=10)
    for k in range(3): C.sfx(tm + .3 + k * .8, 'typing', .55)
    K.pill('3 DA MANHÃ', 'CAMISA 10 PRA TODOS', at('camisa dez'), t1, 290, 80, 'ting')
vestiario()

# ---------------------------------------------------------------- 3 Garrincha e o mesmo zagueiro
def dribles():
    t0, tq, t1 = at('na estreia'), at('e a torcida'), at('do outro lado')
    p = K.cena(t0, tq, [J('garrincha', num=7, nome=None, pose='run', face='laugh'), J('zagueiro', 'verde', 3, nome=None, pose='shrug', face='surprise')], light='day', cam='push', fila=dict(xs=[250, 700], sc=.9))
    K.nome('GARRINCHA', 250, 1822, t0 + .1, at('dribla'), 44); K.nome('O MESMO ZAGUEIRO', 760, 1822, at('o mesmo zagueiro'), tq, 40)
    a = at('dribla'); n = 4; d = (tq - .1 - a) / n
    bid = C.add(ball(100), t0, tq, x=330, y=1700, anim='none', sound=None, z=2)
    C.tl.append(f'tl.set("#{p}j0",{{zIndex:1}},{max(0, t0 - .2):.3f});')          # Garrincha passa na frente do zagueiro
    for sel in (f'#{p}j0', '#' + bid): C.tl.append(f'tl.set("{sel}",{{x:0}},{t0 - .2:.3f});')          # começam à esquerda, sem ficar atrás do zagueiro
    vai('#' + bid, {'y': 0}, {'y': -58}, .16, t0 + .2, a, 'power2.out')          # embaixadinhas antes do primeiro drible
    for k in range(n):
        ta = a + k * d; x0, x1 = (0, 540) if k % 2 == 0 else (540, 0)
        incl = 6 if k % 2 == 0 else -6                              # inclina pro lado da corrida (sem espelhar: o número 7 ficaria ao contrário)
        C.tween(f'#{p}j0', {'x': x0, 'rotation': 0}, {'x': x1, 'rotation': 0, 'duration': d * .8, 'ease': 'power2.inOut'}, ta)
        C.tween(f'#{p}j0', {'skewX': 0}, {'skewX': -incl, 'duration': d * .4, 'yoyo': True, 'repeat': 1, 'ease': 'sine.inOut'}, ta)
        C.tween('#' + bid, {'x': x0 * 1.0 - (180 if k % 2 else 0), 'rotation': 0}, {'x': x1 - (0 if k % 2 == 0 else 60), 'rotation': 540 * (1 if k % 2 == 0 else -1), 'duration': d * .8, 'ease': 'power2.inOut'}, ta)
        C.tween(f'#{p}j1', {'rotation': 0}, {'rotation': (22, -24, 30, -34)[k], 'transformOrigin': '50% 96%', 'duration': d * .42, 'yoyo': True, 'repeat': 1, 'ease': 'power2.out'}, ta + d * .2)
        C.sfx(ta, 'swish', .8); C.sfx(ta + d * .45, 'boing', .6)
        K.pill('DRIBLES', f'{k + 1}', ta + d * .4, (ta + d * 1.4) if k < 3 else tq, 280, 170, 'ting' if k == 3 else 'tick')
    acento('ring', a + 3.4 * d, 400, 270, 680, 500)
    # torcida pede a quinta
    ch = [CN.figurantes('tq1', 1290, 7, 74, 3), CN.figurantes('tq2', 1500, 6, 92, 8), CN.figurantes('tq3', 1770, 5, 122, 15)]
    for k, (s_, x, y, r) in enumerate((('MAIS UMA!', 60, 1080, -6), ('A 5ª!', 640, 1050, 7), ('DE NOVO!', 330, 1240, 3))):
        ch.insert(k, pos(f'crt{k}', x, y, svg(R(170, 110, 24, 330, '#a26b45', 4, 5) + R(0, 0, 370, 130, ('#ffd23f', '#fff', '#2fbf71')[k], 14, 8) + T(185, 90, s_, 64, OL), 370, 440), f'rotate:{r}deg'))
        C.tween(f'#crt{k}', {'y': 20}, {'y': -34, 'duration': .24, 'repeat': 14, 'yoyo': True, 'ease': 'sine.inOut'}, tq + .03 * k)
    for k in (1, 2, 3): C.tween(f'#tq{k}', {'y': 0}, {'y': -26, 'duration': .22 + .03 * k, 'repeat': 14, 'yoyo': True, 'ease': 'sine.inOut'}, tq)
    C.scene(tq, t1, F.bg_sunburst('#ffe36a', '#2fbf71'), ch, cam='push', amount=.12, amb='stadium')
    K.titulo('QUERO A QUINTA!', at('pede'), t1, 300, 112, '#fff', sound='cheer')
dribles()

# ---------------------------------------------------------------- 4 Cruyff, Zidane e Yashin
K.cena('do outro lado', 'zidane joga', [J('cruyff', 'holanda', 14, 'CRUYFF', pose='point', face='happy')], cores=('#ff7a1a', '#f4f0e8', '#ff7a1a', '#3a6fd0'), light='sunset', cam='panR')
K.titulo('O MAESTRO DA HOLANDA', at('cruyff'), at('zidane joga'), 290, 84, sound='horn')
K.cena('zidane joga', 'e yashin', [J('zidane', 'franca', 10, 'ZIDANE', pose='hip', face='happy')], cores=('#1f3a7a', '#f4f0e8', '#e8483a', '#f4f0e8'), cam='panL')
def dominio():
    t0, t1 = at('zidane joga'), at('e yashin'); bid = C.add(ball(130), t0, t1, x=475, y=890, anim='none', sound=None)
    C.tween('#' + bid, {'y': 0}, {'y': -280, 'duration': .36, 'repeat': max(1, int((t1 - t0) / .36)), 'yoyo': True, 'ease': 'power2.out'}, t0); C.sfx(t0 + .1, 'kick', .7); C.sfx(t0 + .74, 'kick', .6)
dominio()
K.titulo('A MAGIA DA FRANÇA', t0 := at('zidane joga') + .1, at('e yashin'), 290, 92, '#fff', sound='sparkle')
K.cena('e yashin', 'defende até', [J('yashin', 'yashin', 1, 'YASHIN', pose='hip', face='happy', s=.86)], trave=True, taca=('ouro', 'bola de ouro'), light='night', cores=('#ffd23f', '#f4f0e8', '#ffd23f', '#e8483a'))
def taca_yashin():                                                # a taça sai da frente do rosto dele e pulsa ao lado
    k = next(k for k, e in enumerate(C.els) if 'left:420px;top:990px' in e); m = C.els[k].index('<svg')
    C.els[k] = C.els[k][:m].replace('left:420px;top:990px', 'left:780px;top:1070px') + vivo('tyas', C.els[k][m:-6]) + '</div>'
    vai('#tyas', {'scale': 1, 'rotation': -3}, {'scale': 1.08, 'rotation': 3}, .32, at('bola de ouro') + .3, at('defende até'))
taca_yashin()
K.pill('BOLA DE OURO · 1963', 'ÚNICO GOLEIRO', at('o único goleiro'), at('defende até'), 290, 88, 'drumroll')
LUVA = (560, 1040, 1000, 1420)
def defesa():
    t0, t1 = at('defende até'), at('no recreio'); a = at('chute')
    p = K.cena(t0, t1, [J('yashin', 'yashin', 1, None, pose='up', face='laugh')], trave=True, light='night', cam='drama', shake=('ninguém',), fila=dict(sc=.82, xs=[430]))
    C.tween(f'#{p}j0', {'x': 0, 'y': 0, 'rotation': 0}, {'x': 40, 'y': -110, 'rotation': 52, 'transformOrigin': '50% 60%', 'duration': .4, 'ease': 'power2.out'}, a); C.sfx(a, 'swish', .8)
    acento('ring', a + .3, *LUVA)
    for k in range(5):                                             # chutes imaginários: bolas tracejadas
        fant = svg(f'<circle cx="60" cy="60" r="50" fill="#fff" opacity=".28"/><circle cx="60" cy="60" r="50" fill="none" stroke="#fff" stroke-width="8" stroke-dasharray="18 14"/>' + T(60, 84, '?', 66, '#fff', 8), 120, 120)
        ta = t0 + .15 + .22 * k; vai(f'#fan{k}', {'y': 0, 'rotation': -8}, {'y': -22, 'rotation': 8}, .34 + .03 * k, ta + .32, t1)
        C.add(vivo(f'fan{k}', fant), ta, t1, x=(70, 860, 230, 900, 120)[k], y=(1060, 1100, 1240, 1500, 1460)[k], sound='pop', vol=.4)
    K.titulo('CADÊ A BOLA?', at('ninguém'), t1, 300, 116, sound='whistle')
defesa()

# ---------------------------------------------------------------- 5 recreio: figurinha
def recreio():
    t0, t1 = at('no recreio'), at('no fim do ano'); tb, ti = at('uma bicicleta'), at('um irmão')
    ch = [char('cai', 'caio', 250, 1760, .86, 'point', 'laugh'), char('lui', 'p3', 830, 1760, .86, 'shrug', 'surprise')]
    C.life('cai', t0, t1, bob=10); C.life('lui', t0, t1, bob=14)
    bike = CN.bicicleta(170, 270, 1.5, '#e8483a')
    for q, x in enumerate((71, 269)):                              # raios de cada roda num grupo que gira e vai parando
        bike = re.sub(rf'((?:<path d="M{x},201 l[^>]*/>)+)', rf'<g id="raio{q}">\1</g>', bike); C.tween(f'#raio{q}', {'rotation': 1300, 'svgOrigin': f'{x} 201'}, {'rotation': 0, 'svgOrigin': f'{x} 201', 'duration': max(.5, t1 - tb), 'ease': 'power2.out'}, tb)
    ch.append(pos('bik', 560, 1560, svg(bike, 340, 290))); C.tween('#bik', {'x': 900}, {'x': 0, 'duration': .45, 'ease': 'back.out(1.2)'}, tb); C.sfx(tb, 'bell', .8)
    ch.append(char('irm', 'irmao', 480, 1880, .58, 'shrug', 'worried')); C.life('irm', t0, t1)
    C.tween('#irm', {'y': 700}, {'y': 0, 'duration': .4, 'ease': 'back.out(1.6)'}, ti); C.sfx(ti, 'boing', .8)
    C.scene(t0, t1, bg_patio(), ch, cam='push', amount=.08, amb='street', dust=6)
    C.sfx(t0 + .1, 'bell', .7); C.sfx(t0 + .5, 'crowd', .3)
    tg = at('uma figurinha'); brilho = '<div id="figs" style="position:absolute;left:-150px;top:-60px;width:80px;height:580px;background:#fff;opacity:.45;rotate:20deg"></div>'
    C.tween('#figs', {'x': 0}, {'x': 640, 'duration': .5, 'ease': 'power1.inOut', 'repeat': max(0, int((t1 - tg - .4) / 1.6) - 1), 'repeatDelay': 1.1}, tg + .4)
    vai('#figw', {'rotation': -2.5}, {'rotation': 3.5}, .55, tg + .22, t1); acento('sparkle', tg + .2, 375, 290, 705, 730)
    C.add(vivo('figw', figurinha(1.0)[:-6] + brilho + '</div>'), tg, t1, x=375, y=290, anim='stamp', rot=-5, sound='sparkle', origin='50% 50%')
    K.stamp('RARÍSSIMA', at('maradona'), t1, 640, 240, '#e8483a', 8, 52)
    lab = lambda txt, col: f'<div style="background:{col};color:#14101c;border:6px solid {OL};border-radius:20px;padding:4px 24px;font-size:46px;white-space:nowrap">{txt}</div>'
    for q, ta in enumerate((tb, ti)): vai(f'#lab{q}', {'rotation': -2, 'scale': 1}, {'rotation': 2, 'scale': 1.05}, .4, ta + .32, t1)
    C.add(vivo('lab0', lab('+ 1 BICICLETA', '#ffd23f')), tb, t1, x=650, y=1040, rot=4, sound='coin')
    C.add(vivo('lab1', lab('+ 1 IRMÃO', '#7fe0c0')), ti, t1, x=375, y=1330, rot=-4, sound='cash')
recreio()

# ---------------------------------------------------------------- 6 Brasil x Resto do Mundo
RM = [J('maradona', 'mundo', 10, 'MARADONA', pose='up', face='laugh', quando='maradona messi'), J('messi', 'mundo', 10, 'MESSI', quando='messi e', pose='wave'), J('cr7', 'mundo', 7, 'CRISTIANO', quando='cristiano', pose='hip')]
MIX = ('#ffd23f', '#3a4fb8', '#2fbf71', '#f4f0e8')
K.cena('no fim do ano', 'com maradona', [J('ronaldo', num=9, pose='hip', face='happy'), J('pele', num=10, pose='up', face='laugh'), J('zico', num=10, pose='hip')], cores=MIX, light='night')
K.placar('BRASIL', 0, 0, 'MUNDO', at('o brasil enfrenta'), at('com maradona'), 300, sound='whistle')
K.cena('com maradona', 'e o jogo termina', RM, cores=('#3a4fb8', '#ffd23f', '#3a4fb8', '#f4f0e8'), light='night', cam='pull')
K.titulo('QUE ATAQUE!', at('no ataque'), at('e o jogo termina'), 300, 124, sound='horn')
def nove():
    t0, t1 = at('e o jogo termina'), at('porque nenhum')
    p = K.cena(t0, t1, [J('ronaldo', num=9, pose='run', face='laugh'), J('messi', 'mundo', 10, pose='run', face='laugh')], trave=True, cores=MIX, festa='nove a nove')
    n = 9; d = (t1 - .35 - t0) / n
    for k in range(n):
        a = t0 + .1 + k * d; bid = C.add(ball(84), a, min(t1, a + .4), x=500, y=1600, anim='none', sound=None)
        C.tween('#' + bid, {'x': 0, 'y': 0}, {'x': (k % 3 - 1) * 45, 'y': -480 - (k % 3) * 40, 'rotation': 500, 'duration': .3, 'ease': 'power2.out'}, a)
        C.sfx(a, 'kick', .6)
        K.placar('BRASIL', k + 1, k + (1 if k > 5 else 0) if k < 8 else 9, 'MUNDO', a, (a + d) if k < n - 1 else t1, 300, sound='tick' if k < 8 else 'cheer')
    acento('ring', t0 + .1 + (n - 1) * d + .1, 115, 300, 965, 420)
nove()
def substitui():
    t0, t1 = at('porque nenhum'), at('na hora da'); a = at('substituído')
    js = [J('zidane', 'mundo', 10, pose='shrug', face='angry'), J('garrincha', num=7, pose='shrug', face='laugh')]
    p = K.cena(t0, t1, js, cores=MIX, light='night', fila=dict(xs=[170, 910], sc=.74, y=1730, nomes=False), cam='push')
    F.CAST['juiz4'] = dict(skin='c', hair='short', hc='#1d1a26', shirt='#1d1a26', pants='#1d1a26', shoe='#1d1a26', roupa='uni', trim='#ffd23f', sobr='grossa', rosto='quadrado')
    placa = svg(R(0, 0, 420, 210, '#14101c', 22, 10) + T(110, 146, '10', 128, '#ff5a4a') + T(310, 146, '10', 128, '#3ee08a') + f'<path d="M210,40 v130" stroke="#5a5872" stroke-width="8"/>', 420, 210)
    C.add(f'<div style="position:relative;width:560px;height:830px">{char("ju4", "juiz4", 280, 830, .9, "up", "worried")}<div id="placa" style="position:absolute;left:70px;top:20px">{placa}</div></div>', t0 + .1, t1, x=250, y=1030, anim='up', sound='whistle')
    for i, sel in enumerate((f'#{p}j0', f'#{p}j1')): C.tween(sel, {'x': 0}, {'x': (-26, 26)[i], 'duration': .12, 'repeat': 7, 'yoyo': True}, at('aceita'))
    C.life('ju4', t0 + .1, t1, bob=0); vai('#placa', {'y': 0}, {'y': -10}, .3, t0 + .4, t1); vai('#placa', {'rotation': -1.8}, {'rotation': 1.8}, .06, at('aceita'), t1, 'none')
    acento('ring', at('aceita') + .2, 210, 300, 870, 470)
    K.stamp('NÃO SAIO!', at('aceita'), t1, 210, 300, '#e8483a', -6, 104, 'wrong')
substitui()

# ---------------------------------------------------------------- 7 Bola de Ouro em fatias
GER = [('pele', 'brasil'), ('maradona', 'argentina'), ('cruyff', 'holanda'), ('messi', 'argentina'), ('zidane', 'franca'), ('garrincha', 'brasil'), ('cr7', 'portugal'), ('zico', 'brasil'), ('ronaldo', 'brasil'), ('yashin', 'yashin'), ('ronaldinho', 'brasil')]
def premio():
    t0, tc, t1 = at('na hora da'), at('e o troféu'), at('e você')
    ch = []
    for k in range(22):
        w, kt = GER[k % 11]; key = f'bo_{w}_{kt}'; F.CAST[key] = F.jogador(w, 'adulto', **KIT[kt]); lin = k // 11
        x = 60 + (k % 11) * 96 + (0 if lin else 0); cid = f'bo{k}'
        ch.append(char(cid, key, x, 1690 + 150 * lin, .34, ('up', 'wave', 'cheer')[k % 3], ('laugh', 'happy')[k % 2]))
        C.tween('#' + cid, {'y': 500, 'opacity': 0}, {'y': 0, 'opacity': 1, 'duration': .3, 'ease': 'back.out(1.4)'}, t0 + .15 + k * .055)
        C.tween(f'#{cid}-b', {'y': 0}, {'y': -14, 'duration': .26 + (k % 4) * .03, 'repeat': 20, 'yoyo': True, 'ease': 'sine.inOut'}, t0 + .6)
        if k % 3 == 0: C.sfx(t0 + .15 + k * .055, 'pop', .5)
    fachos = F.beams_svg(250, 0, 2, '#ffe9a0', -16, .3) + F.beams_svg(850, 0, 2, '#ffe9a0', 16, .3)
    C.scene(t0, tc, bg_palco(), ch, cam='push', amount=.09, amb='stadium', beams=fachos, dust=10)
    vai('#tpal', {'scale': 1, 'rotation': -3}, {'scale': 1.1, 'rotation': 3}, .36, at('bola de ouro', 2) + .3, tc)
    C.add(vivo('tpal', trofeu(250, '#ffd23f', '#d89a20')), at('bola de ouro', 2), tc, x=415, y=1010, anim='up', sound='sparkle')
    K.pill('EMPATE', '22 VENCEDORES', at('dá empate'), tc, 290, 110, 'drumroll')
    # pizza
    ch2 = [K.confete('pz', tc, t1, 24, ('#ffd23f', '#fff', '#e8483a', '#4a9be8'))]
    tf = at('em fatias'); parts = ''
    for k in range(6):
        b, (dx, dy) = fatia(k); parts += f'<g id="fat{k}">{b}</g>'
        C.tween(f'#fat{k}', {'x': 0, 'y': 0}, {'x': dx * 62, 'y': dy * 62, 'duration': .4, 'ease': 'back.out(2)'}, tf + .03 * k)
    ch2.append(pos('pizza', 150, 1000, svg(f'<ellipse cx="300" cy="590" rx="280" ry="34" fill="#14101c" opacity=".25"/><circle cx="300" cy="300" r="325" fill="#e6e9f2" stroke="{OL}" stroke-width="9"/><circle cx="300" cy="300" r="295" fill="#c9cede"/>' + parts, 600, 600), 'scale:1.3;transform-origin:50% 0'))
    C.tween('#pizza', {'rotation': 0}, {'rotation': 14, 'duration': t1 - tc, 'ease': 'none', 'transformOrigin': '50% 50%'}, tc)
    C.scene(tc, t1, bg_palco(), ch2, cam='push', amount=.12, amb='stadium', beams=fachos, dust=10, shake=[tf])
    corte = svg(f'<g transform="rotate(-24 150 150)">{R(130, 170, 40, 190, "#8a5a3c", 16, 8)}<circle cx="150" cy="110" r="96" fill="#e6e9f2" stroke="{OL}" stroke-width="9"/><circle cx="150" cy="110" r="66" fill="none" stroke="#aab0c4" stroke-width="6"/><circle cx="150" cy="110" r="16" fill="{OL}"/></g>', 300, 380)
    cid = C.add(corte, tc + .1, t1, x=60, y=1010, anim='none', sound=None)
    C.tween('#' + cid, {'x': -300, 'y': 0}, {'x': 620, 'y': 330, 'duration': max(.4, tf - tc - .1), 'ease': 'power1.inOut'}, tc + .1); C.sfx(tc + .15, 'swish', .8)
    K.titulo('OURO SABOR EMPATE', at('igual pizza'), t1, 300, 92, sound='applause'); C.sfx(tf, 'stamp', .8); acento('sparkle', tf + .08, 280, 1130, 800, 1650)
premio()

# ---------------------------------------------------------------- 8 PERGUNTA FINAL
K.pergunta('e você', END, 'Quem ia deixar no banco?', [J('maradona', 'argentina', 10, 'MARADONA', pose='point', face='happy', s=1.1), J('pele', 'brasil', 10, 'PELÉ', pose='point', face='happy', s=1.1), J('cruyff', 'holanda', 14, 'CRUYFF', pose='point', face='happy', s=1.1), J('messi', 'argentina', 10, 'MESSI', pose='point', face='happy', s=1.1)],
           opcoes=(('SÓ CABEM 11!', 'quem ia'),), sun=('#ffe36a', '#4a9be8'))
def banco():
    b = f'<path d="M20,330 V70 q0,-50 50,-50 H850 q50,0 50,50 V330" fill="#bfe3f7" fill-opacity=".75" stroke="{OL}" stroke-width="14"/>' + R(20, 20, 880, 62, '#e8483a', 24, 9) + T(460, 68, 'BANCO DE RESERVAS', 42)
    for k in range(5):
        x = 60 + k * 164; b += R(x, 170, 144, 130, '#22213a', 26, 8) + R(x - 4, 284, 152, 40, '#3a3a5a', 12, 7) + T(x + 72, 262, '?', 84, '#ffd23f')
    i = C.add(svg(b, 920, 340), at('quem ia'), END, x=80, y=985, anim='up', sound='thud', z=0); k = next(k for k, e in enumerate(C.els) if e.startswith(f'<div id="{i}"'))
    sc = C.scenes[-1][2]; el = C.els.pop(k); a = at('quem ia')
    n = next(n for n, e in enumerate(C.els) if e.startswith(f'<div id="{sc}"'))   # atrás dos jogadores
    m = C.els[n].index('<svg id="q'); C.els[n] = C.els[n][:m] + pos('bnc', 80, 985, svg(b, 920, 340)) + C.els[n][m:]
    C.tl[:] = [l for l in C.tl if f'"#{i}"' not in l]; C.tween('#bnc', {'y': 200, 'opacity': 0}, {'y': 0, 'opacity': 1, 'duration': .35, 'ease': 'back.out(1.5)'}, a)
banco()
K.gancho(END, K.total, TOPO(), LINHAS, first=False, sun=('#ffe36a', '#ff8a3a'))

SFX = [('e se', 'whistle', .7), ('maiores', 'cheer', .5), ('história', 'crowd', .6), ('mesma geração', 'riser', .5), ('a seleção', 'applause', .5), ('todo mundo', 'cough', .5), ('mesmo zagueiro', 'pop', .4), ('pede', 'crowd', .9),
       ('holanda', 'applause', .5), ('frança', 'cheer', .4), ('jogador', 'pop', .3), ('mais novo', 'baby', .5), ('resto do mundo', 'drumroll', .6), ('dois jogadores', 'camera', .6), ('e você', 'notif', .5), ('banco', 'cheer', .7)]
SFX = [x for x in SFX if x[0] not in ('jogador',)]
MUSICA = [(0, 'na copa', 'sport'), ('na copa', 'passa a noite', 'day'), ('passa a noite', 'na estreia', 'night'), ('na estreia', 'do outro lado', 'comedy'), ('do outro lado', 'no recreio', 'epic'), ('no recreio', 'no fim do ano', 'comedy'),
          ('no fim do ano', 'na hora da', 'sport'), ('na hora da', 'e você', 'epic'), ('e você', K.total, 'sport')]
# ---------------------------------------------------------------- acabamento: nada parado, efeitos enxutos
def respira():
    """leve pulso no texto de títulos, placas e carimbos que ficam mais de ~1 s (numa camada interna, sem tocar na entrada)"""
    for k, e in enumerate(C.els):
        m = re.match(r'<div id="(qo\d+)" class="clip ov [^>]*data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*>', e)
        if not m or float(m[3]) < 1.1: continue
        i, a, b = 'v' + m[1], float(m[2]) + .6, float(m[2]) + float(m[3]); corpo = e[m.end():-6]; ib = 'display:inline-block'
        if corpo.startswith('<div class="tilt"'): novo = re.sub(r'^(<div [^>]*>)(.*)(</div>)$', rf'\1<span id="{i}" style="{ib}">\2</span>\3', corpo); f, t, d = {'scale': 1}, {'scale': 1.04}, .42
        elif corpo.startswith('<div class="pillv"'): novo = re.sub(r'^(<div [^>]*>(?:<span class="l">.*?</span>)?)(.*)(</div>)$', rf'\1<span id="{i}" style="{ib}">\2</span>\3', corpo); f, t, d = {'scale': 1}, {'scale': 1.05}, .4
        elif corpo.startswith('<div class="stamp"'): novo = vivo(i, corpo); f, t, d = {'rotation': -1.5}, {'rotation': 1.5}, .3
        elif corpo.startswith('<div class="bubble"'): novo = corpo; i = m[1] + '>*:first-child'; f, t, d = {'rotation': -.7}, {'rotation': .7}, .6
        elif '\u00d7' in corpo: novo = corpo.replace('<span style="background:#ffd23f', f'<span id="{i}" style="display:inline-block;background:#ffd23f'); f, t, d = {'scale': 1}, {'scale': 1.08}, .35
        else: continue
        C.els[k] = e[:m.end()] + novo + '</div>'; vai('#' + i, f, t, d, a, b)
respira()
def confete_atras():
    """o confete cai atrás dos jogadores, sem passar na frente dos rostos"""
    for k, e in enumerate(C.els):
        cf = re.findall(r'<div id="c\d+cf\d+"[^>]*></div>', e); j = [m.start() for m in re.finditer(r'<svg [^>]*class="ch"', e)]
        if not cf or not j: continue
        a, b = e[:j[0]], e[j[0]:]
        for x in cf: b = b.replace(x, '')
        C.els[k] = a + ''.join(cf) + b
confete_atras()

limpo = []
def enxuga_sfx(gap=.5):
    """~1 efeito por segundo. Prioridade: transições, sons das piadas, rótulos, enfeites. Roda uma vez, depois da camada de motion."""
    if limpo: return
    limpo.append(1); M.apply()
    fora = re.compile(r'<div id="(mfxw\w+?_[3-9])"[^>]*></div>')      # riscos do whip só no topo: os de baixo passavam sobre a legenda e os rostos
    ids = {i for e in C.els for i in fora.findall(e)}
    C.els[:] = [fora.sub('', e) for e in C.els]; C.tl[:] = [l for l in C.tl if not any(f'"#{i}"' in l for i in ids)]
    def prio(n):
        if n in ('fx_whip', 'fx_zoom', 'fx_iris', 'fx_band'): return 0
        if n in ('wrong', 'cheer', 'horn', 'stamp', 'buzz', 'coin', 'cash', 'whistle', 'kick', 'baby', 'cough'): return 1
        if n in ('boing', 'notif', 'ting', 'bell', 'applause', 'drumroll', 'camera', 'riser', 'typing', 'sparkle', 'swish', 'fx_ring', 'fx_sparkle'): return 2
        return 3
    folga = lambda n: .25 if prio(n) == 0 else .3 if n == 'kick' else .42 if n == 'pop' else gap
    fica = []
    for t, n, v in sorted(C.sfx_list, key=lambda x: (prio(x[1]), x[0])):
        if all(abs(t - u) >= min(folga(n), folga(m)) for u, m, _ in fica): fica.append((t, n, v))
    C.sfx_list[:] = sorted(fica)
def antes(f):
    def g(*a, **k): enxuga_sfx(); return f(*a, **k)
    return g
C.build, C.mix = antes(C.build), antes(C.mix)                      # K.fim() chama F.main, que usa estes dois

K.fim(['2026', 'SELEÇÃO', 'PELÉ', 'GARRINCHA', 'ZICO', 'RONALDO', 'FENÔMENO', 'DITO', '10', 'QUATRO', 'QUINTA', 'CRUYFF', 'ZIDANE', 'YASHIN', 'OURO', 'GOLEIRO', 'MARADONA', 'BICICLETA', 'IRMÃO', 'MUNDO', 'MESSI', 'CRISTIANO', '9 A 9', '22', 'FATIAS', 'PIZZA', 'BANCO', 'GERAÇÃO', 'CAMISA 10'],
      {'dois mil e vinte e seis': '2026', 'camisa dez': 'CAMISA 10', 'nove a nove': '9 A 9', 'vinte e dois': '22'}, SFX, MUSICA)
