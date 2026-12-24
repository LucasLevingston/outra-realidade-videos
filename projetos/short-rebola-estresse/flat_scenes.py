"""Short #130: E se você rebolasse toda vez que se estressasse? (2D flat). Personagens fictícios."""
import os, sys, math, re
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
import futkit as FK
import cenario as CN
from flat2d import char, esc, OL, W, H

K = FK.Kit(PROJ); C = K.C; at = K.at
import motion; M = motion.enable(C)

# ---------- desenho básico
def rect(x, y, w, h, fill, r=0, sw=6): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def path(d, fill='none', col=OL, sw=7): return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def el(cx, cy, rx, ry, fill, sw=6): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def ci(cx, cy, r, fill, sw=6): return el(cx, cy, r, r, fill, sw)
def txt(x, y, s, t, col=OL, a='middle'): return f'<text x="{x}" y="{y}" font-family="Pop" font-size="{s}" text-anchor="{a}" fill="{col}">{t}</text>'
def S_(w, h, s, body): return f'<svg viewBox="0 0 {w} {h}" width="{w*s:.0f}" height="{h*s:.0f}" style="display:block;overflow:visible">{body}</svg>'
def pos(s, x, y, id_='', extra=''): return f'<div {f"""id="{id_}" """ if id_ else ""}style="position:absolute;left:{x}px;top:{y}px;{extra}">{s}</div>'
def vai(sel, a, b, t0, t1, d, ease='sine.inOut'):
    C.tween(sel, a, dict(b, duration=d, repeat=max(1, int((t1 - t0) / d) - 1), yoyo=True, ease=ease), t0)
def liga(sel, t0, a, b=None):
    """elemento invisível até a (e some em b)"""
    C.tween(sel, {'opacity': 0}, {'opacity': 0, 'duration': .01}, t0)
    C.tween(sel, {'opacity': 0}, {'opacity': 1, 'duration': .04}, a)
    if b: C.tween(sel, {'opacity': 1}, {'opacity': 0, 'duration': .04}, b)
def surge(sel, t, d=.32): C.tween(sel, {'scale': 0, 'transformOrigin': '50% 50%'}, {'scale': 1, 'duration': d, 'ease': 'back.out(2.2)'}, t)

# ---------- enfeites do rebolado e do estresse
def nota_svg(c='#ffd23f', s=1.0):
    return S_(90, 120, s, path('M42,92 V14 Q62,34 78,46', col=OL, sw=18) + path('M42,92 V14 Q62,34 78,46', col=c, sw=8) + el(28, 94, 22, 17, c, 7))
def veia(s=1.0):
    b = ''.join(path(d, col=OL, sw=26) for d in ('M20,44 Q50,52 46,20', 'M76,20 Q70,52 102,46', 'M20,80 Q50,70 46,104', 'M76,104 Q70,72 102,78'))
    b += ''.join(path(d, col='#ff3b4e', sw=14) for d in ('M20,44 Q50,52 46,20', 'M76,20 Q70,52 102,46', 'M20,80 Q50,70 46,104', 'M76,104 Q70,72 102,78'))
    return S_(124, 124, s, b)
def notas(p, t0, t1, pontos, cols=('#ffd23f', '#4ae0c0', '#ff7ab8', '#ffffff')):
    out = []
    for k, (x, y, s) in enumerate(pontos):
        out.append(pos(nota_svg(cols[k % len(cols)], s), x, y, f'{p}n{k}'))
        d = 1.1 + .17 * k
        C.tween(f'#{p}n{k}', {'y': 50, 'rotation': -14, 'opacity': 1}, {'y': -110, 'rotation': 16, 'opacity': .9, 'duration': d, 'repeat': max(1, int((t1 - t0) / d)), 'ease': 'sine.inOut'}, t0 + .09 * k)
    return ''.join(out)

def arcos(cid, t0, t1, meio=.27):
    """riscos de movimento dos dois lados do quadril, alternando com o rebolado"""
    for q, lado in ((-1, 'a'), (1, 'b')):
        C.tween(f'#{cid}-arc{lado}', {'opacity': 1 if q < 0 else 0}, {'opacity': 0 if q < 0 else 1, 'duration': meio, 'repeat': max(1, int((t1 - t0) / meio) - 1), 'yoyo': True, 'ease': 'sine.inOut'}, t0)
def dancarino(cid, who, x, y, s, t0, t1, pose='costas', face='safado', ini=None, meio=.27, forca=1.0, fase=0, extra='', cabeca='', riscos=True, talk=()):
    """personagem que rebola de `ini` até o fim da cena"""
    pose = 'costas'                       # todo mundo dança de costas, olhando por cima do ombro: só o bumbum mexe
    if extra == gravata_cracha() or extra == avental: extra = ''   # enfeites da frente não aparecem de costas
    ch = char(cid, who, x, y, s, pose, face)
    if extra: ch = ch.replace(f'</g><g id="{cid}-al">', extra + f'</g><g id="{cid}-al">', 1)
    if cabeca: ch = ch.replace('</g></g></g></svg>', cabeca + '</g></g></g></svg>', 1)
    ini = t0 if ini is None else ini
    if riscos:
        a = ''.join(path(f'M{q*(168+k*34)},{-250+k*14} q{q*34},62 0,{124-k*28}', col='#fff', sw=13) for q in (-1,) for k in range(2))
        b = ''.join(path(f'M{q*(168+k*34)},{-250+k*14} q{q*34},62 0,{124-k*28}', col='#fff', sw=13) for q in (1,) for k in range(2))
        ch = ch.replace('</svg>', f'<g id="{cid}-arca" style="opacity:0">{a}</g><g id="{cid}-arcb" style="opacity:0">{b}</g></svg>', 1)
    C.rebola(cid, ini, t1, meio, forca, fase)
    if riscos and t1 - ini > meio * 2: arcos(cid, ini, t1, meio)
    C.life(cid, t0, t1, bob=5, talk=talk)
    return ch

# ---------- elenco (fictício)
F.CAST['valdir'] = dict(skin='#e8b48c', hair='short', hc='#3a2416', shirt='#a9d8f5', pants='#3d4670', shoe='#6a3f28', glasses=True, oculos='#22213a', bigode=True, sobr='grossa', rosto='oval', roupa='polo', larg=1.02, alt=1.0, trim='#ffffff')
F.CAST['cida'] = dict(skin='#8d5a3b', hair='bun', hc='#b9b4c4', shirt='#ef6fa2', pants='#6a3a5a', shoe='#3a2a4a', glasses=True, oculos='#c8304a', roupa='vestido', estampa='flores', cor2='#ffd23f', cilios=True, rugas=True, brinco='argola', batom='#c8304a', rosto='cheio', larg=1.14, alt=.94)
F.CAST['gerente'] = dict(skin='#f0c4a0', hair='calvo', hc='#5a4632', shirt='#2f3a66', pants='#2a2f50', shoe='#1d1a26', glasses=True, roupa='terno', gravata='#e8483a', rugas=True, larg=1.12, alt=.96)

def gravata_cracha():
    """gravata vermelha, caneta no bolso e crachá do Valdir"""
    g = path('M-14,-428 L14,-428 L9,-402 L24,-290 L0,-262 L-24,-290 L-9,-402Z', '#e8483a', sw=6) + path('M-9,-402 H9', sw=5) + path('M-14,-360 l26,18 M-18,-322 l32,22', col='#ffd23f', sw=7)
    g += rect(-92, -370, 50, 44, '#8cc4e8', 4, 4) + path('M-80,-370 v-30 M-62,-370 v-22', col='#1f62c8', sw=9)
    g += rect(40, -366, 52, 66, '#fff6e0', 6, 5) + ci(66, -346, 11, '#e8b48c', 3) + path('M50,-318 h32 M54,-309 h24', sw=4)
    g += path('M-92,-232 H92', col='#22213a', sw=20) + rect(-18, -246, 36, 28, '#ffd23f', 5, 5)
    return g
def valdir(cid, x, y, s, t0, t1, **kw): return dancarino(cid, 'valdir', x, y, s, t0, t1, extra=gravata_cracha(), **kw)
def parado(cid, who, x, y, s, t0, t1, pose='hang', face='neutral', talk=(), extra=''):
    ch = char(cid, who, x, y, s, pose, face)
    if extra: ch = ch.replace(f'</g><g id="{cid}-al">', extra + f'</g><g id="{cid}-al">', 1)
    C.life(cid, t0, t1, talk=talk); return ch
avental = path('M-52,-362 H52 L84,-124 Q0,-100 -84,-124Z', '#fff6e0', sw=7) + path('M-52,-362 L-34,-436 M52,-362 L34,-436', col='#fff6e0', sw=13) + rect(-42, -260, 84, 62, '#ffd23f', 10, 5) + txt(0, -214, 40, '☕', '#6a3f28')

# ---------- cenários (a legenda fica em y≈830)
def piso(y, c1, c2, passo=150):
    return rect(-10, y, 1100, 1930 - y, c1, 0, 0) + ''.join(path(f'M{x},{y} L{540 + (x - 540) * 1.55:.0f},1930', col=c2, sw=6) for x in range(0, 1081, passo)) + ''.join(path(f'M-10,{yy} H1090', col=c2, sw=5) for yy in (y + 110, y + 260, y + 440)) + path(f'M-10,{y} H1090', sw=10)
def janela_cidade(x, y, w, h, c1='#8fd8f5'):
    b = rect(x, y, w, h, c1, 10, 12)
    b += ''.join(rect(x + 20 + k * (w - 40) // 5, y + h - 90 - (k * 67) % 150, (w - 60) // 5, 90 + (k * 67) % 150, ('#8a93c8', '#a8b0dc', '#7a80b8')[k % 3], 0, 4) for k in range(5))
    b += ''.join(rect(x + 34 + k * (w - 40) // 5 + j * 30, y + h - 70 - i * 36, 16, 20, '#ffe9a0', 2, 0) for k in range(5) for j in range(2) for i in range(1 + (k % 2)))
    return b + path(f'M{x + w // 2},{y} V{y + h} M{x},{y + h // 2} H{x + w}', col='#f4f0e8', sw=10) + rect(x - 16, y + h, w + 32, 24, '#a26b45', 5, 7)
def relogio_parede(x, y, hh, mm, r=78):
    a, b = math.radians(hh * 30 + mm * .5 - 90), math.radians(mm * 6 - 90)
    return (ci(x, y, r, '#fff', 10) + ''.join(ci(round(x + (r - 16) * math.cos(k * math.pi / 6)), round(y + (r - 16) * math.sin(k * math.pi / 6)), 4, OL, 0) for k in range(12))
            + path(f'M{x},{y} L{x + .45 * r * math.cos(a):.0f},{y + .45 * r * math.sin(a):.0f}', sw=10) + path(f'M{x},{y} L{x + .68 * r * math.cos(b):.0f},{y + .68 * r * math.sin(b):.0f}', col='#e8483a', sw=7) + ci(x, y, 9, OL, 0))
def bg_escritorio():
    b = f'<rect width="{W}" height="{H}" fill="#f2dcb0"/>' + ''.join(path(f'M{x},0 V1500', col='#e8cd96', sw=20) for x in range(40, W, 130))
    b += janela_cidade(60, 420, 380, 400) + relogio_parede(575, 500, 8, 2)
    b += rect(690, 420, 330, 400, '#a26b45', 8, 10) + ''.join(rect(690, 540 + k * 136, 330, 20, '#8a5a3c', 2, 5) for k in range(2))
    b += ''.join(rect(708 + k * 50, 540 + r * 136 - (96 + (k * 17) % 20), 40, 96 + (k * 17) % 20, ('#e8483a', '#4a9be8', '#ffd23f', '#2fbf71', '#8f6cc9', '#ef6fa2')[(k + r * 2) % 6], 4, 5) + ci(728 + k * 50, 540 + r * 136 - 30, 8, '#fff', 3) for r in range(2) for k in range(6))
    b += rect(500, 620, 150, 180, '#fff', 6, 8) + rect(500, 620, 150, 50, '#e8483a', 6, 8) + txt(575, 660, 34, 'SEG', '#fff') + txt(575, 765, 76, '12')
    b += piso(1500, '#b98563', '#a2704f')
    # bebedouro e planta
    b += rect(950, 1150, 120, 420, '#e9eef8', 18, 9) + path('M966,1150 V1010 Q1010,968 1054,1010 V1150Z', '#9fd8ff', sw=9) + path('M986,1020 v100', col='#fff', sw=10) + rect(975, 1240, 30, 40, '#4a9be8', 5, 5) + rect(1015, 1240, 30, 40, '#e8483a', 5, 5)
    b += path('M40,1500 h150 l-22,150 h-106Z', '#c96a3a', sw=9) + ''.join(path(f'M115,1500 Q{x},{y} {x2},{y2}', col=c, sw=30) for x, y, x2, y2, c in ((20, 1360, 10, 1270, '#2f8f5a'), (210, 1350, 220, 1250, '#3fae66'), (100, 1300, 130, 1180, '#3fae66'), (30, 1430, 0, 1400, '#2f8f5a')))
    return F.svg(b + CN.tag('interior'))
def impressora(p):
    """impressora grande: bandeja, painel, luz vermelha e a boca que engole o relatório"""
    b = el(210, 520, 220, 26, '#8a6a4a', 0) + rect(40, 340, 340, 180, '#8a5a3c', 10, 9) + path('M40,420 H380 M210,340 V520', col='#6a4632', sw=8) + ci(180, 380, 10, '#ffd23f', 4) + ci(240, 380, 10, '#ffd23f', 4)
    b += f'<g id="{p}corpo">' + rect(20, 150, 380, 196, '#c9cfe0', 30, 10) + rect(44, 122, 332, 44, '#9aa3bd', 12, 9) + rect(70, 224, 280, 36, '#22213a', 12, 7)
    b += f'<g id="{p}folha">' + path('M110,40 H310 L306,236 H114Z', '#fff', sw=7) + txt(210, 92, 30, 'RELATÓRIO', '#22213a') + path('M140,120 h140 M140,148 h120 M140,176 h136 M140,204 h80', col='#8a93a8', sw=8) + '</g>'
    b += rect(70, 244, 280, 92, '#b4bcd2', 12, 8) + rect(96, 270, 110, 44, '#123a34', 8, 6) + txt(151, 302, 26, 'ERRO', '#5ff0a0') + f'<g id="{p}led">' + ci(262, 292, 18, '#ff3b4e', 6) + '</g>' + ci(312, 292, 18, '#3ee08a', 6) + '</g>'
    return S_(420, 540, 1.0, b)
def carro(cor, s=1.0):
    """conversível de lado: a parte de baixo cobre os pés de quem está em cima do banco"""
    b = el(350, 262, 340, 22, '#000', 0).replace('fill="#000"', 'fill="#000" opacity=".18"')
    b += path('M14,190 Q20,96 120,92 L214,86 Q230,80 236,66 L252,70 L246,110 L540,112 Q560,86 600,92 Q690,104 690,196 Q690,236 650,236 H54 Q14,236 14,190Z', cor, sw=10)
    b += path('M40,150 H668', col='#fff', sw=8) + path('M300,118 V222 M470,118 V222', sw=6) + rect(420, 160, 34, 12, '#f4f0e8', 5, 4) + el(668, 152, 16, 24, '#fff3b0', 6) + el(30, 156, 12, 22, '#ff5a5a', 6)
    for x in (150, 550): b += ci(x, 232, 62, '#22213a', 9) + ci(x, 232, 30, '#c9c9d6', 7) + ci(x, 232, 9, '#8a93a8', 4)
    return S_(700, 300, s, b)
def bg_transito():
    b = f'<defs>{F.grad("ceut", "#ff9a6a", "#ffe0a0")}</defs><rect width="{W}" height="{H}" fill="url(#ceut)"/>' + ci(850, 520, 100, '#fff0b0', 0)
    b += ''.join(rect(x, 1180 - h, w, h, c, 6, 8) + ''.join(rect(x + 24 + j * 56, 1180 - h + 30 + i * 70, 30, 38, '#ffe9a0', 3, 4) for i in range(int(h // 80)) for j in range(int((w - 30) // 56))) for x, w, h, c in ((-20, 210, 560, '#8a5a8a'), (200, 170, 390, '#c96a6a'), (380, 230, 480, '#6a6aa8'), (620, 180, 330, '#a85a7a'), (810, 290, 520, '#7a5a9a')))
    b += rect(-10, 1180, 1100, 80, '#c9b8a8', 0, 7) + rect(-10, 1260, 1100, 670, '#55506e', 0, 8) + ''.join(rect(x, y, 130, 20, '#ffd23f', 6, 4) for y in (1470, 1730) for x in range(20, 1100, 240))
    b += rect(70, 640, 34, 560, '#5a5878', 6, 8) + rect(40, 430, 96, 240, '#2a2840', 24, 9) + ci(88, 478, 30, '#ff3b4e', 6) + ci(88, 550, 30, '#5a4a20', 6) + ci(88, 622, 30, '#204a30', 6)
    return F.svg(b + CN.tag('rua'))
def bg_reuniao():
    b = f'<rect width="{W}" height="{H}" fill="#8ab8c8"/>' + ''.join(path(f'M{x},0 V1500', col='#7aa8ba', sw=18) for x in range(60, W, 150))
    b += rect(70, 380, 650, 370, '#fff', 14, 12) + txt(395, 468, 54, 'PRAZO:', '#22213a') + txt(395, 590, 118, 'ONTEM', '#e8483a') + path('M170,622 H620', col='#e8483a', sw=12) + path('M110,710 l90,-40 70,20 80,-60', col='#4a9be8', sw=10) + rect(90, 750, 610, 24, '#9aa3bd', 6, 6)
    b += janela_cidade(770, 390, 260, 360) + relogio_parede(900, 290, 5, 59, 64) + piso(1500, '#6a6488', '#57526a')
    return F.svg(b + CN.tag('interior'))
def mesa_reuniao():
    b = rect(0, 40, 1120, 60, '#a8683c', 18, 10) + path('M80,100 L40,330 M1040,100 L1080,330', sw=44) + path('M80,100 L40,330 M1040,100 L1080,330', col='#8a5a3c', sw=28)
    for x, c in ((120, '#fff6e0'), (400, '#fff6e0'), (860, '#fff6e0')): b += path(f'M{x},44 l120,-6 14,22 -130,8Z', c, sw=5)
    b += ''.join(rect(x, -6, 52, 56, '#fff', 8, 6) + path(f'M{x+52},6 q28,4 0,30', sw=8) for x in (290, 700)) + path('M560,40 l20,-60 h90 l20,60Z', '#22213a', sw=7)
    return S_(1120, 340, 1.0, b)
def bg_banco():
    b = f'<rect width="{W}" height="{H}" fill="#dfe8f5"/>' + rect(-10, 330, 1100, 110, '#1f4f8a', 0, 8) + txt(540, 410, 76, 'BANCO DA PRAÇA', '#ffd23f')
    for k, x in enumerate((30, 290, 550)):
        b += rect(x, 560, 240, 420, '#9fd0f0', 12, 10) + rect(x + 40, 470, 160, 70, '#22213a', 12, 7) + txt(x + 120, 522, 40, f'CAIXA {k+1}', '#5ff0a0') + path(f'M{x+30},600 l90,150 M{x+60},580 l60,100', col='#fff', sw=14) + ci(x + 120, 880, 30, 'none', 8)
    b += rect(830, 600, 220, 600, '#4a7ac0', 20, 10) + rect(860, 650, 160, 120, '#123a34', 10, 7) + txt(940, 728, 34, 'SACAR', '#5ff0a0') + rect(870, 800, 140, 110, '#c9cfe0', 8, 6) + ''.join(ci(895 + (k % 3) * 45, 828 + (k // 3) * 30, 9, '#22213a', 0) for k in range(9))
    b += rect(-10, 980, 820, 220, '#a8683c', 8, 10) + rect(-10, 960, 830, 40, '#d8905a', 8, 8) + ''.join(rect(x, 1040, 200, 120, '#8a5a3c', 10, 7) for x in (30, 290, 550))
    b += rect(-10, 1200, 1100, 730, '#c9c2d8', 0, 0) + ''.join(rect(i * 135, 1200 + j * 120, 135, 120, '#b4acc8', 0, 0) for i in range(8) for j in range(7) if (i + j) % 2) + path('M-10,1200 H1090', sw=10)
    return F.svg(b + CN.tag('interior'))
def balcao():
    return S_(760, 420, 1.0, rect(10, 60, 740, 350, '#a8683c', 14, 10) + rect(0, 30, 760, 56, '#d8905a', 14, 10) + ''.join(rect(x, 130, 200, 230, '#8a5a3c', 14, 8) for x in (50, 280, 510)) + txt(380, 122, 40, 'GERÊNCIA', '#ffd23f'))
def tela_fora():
    return S_(420, 230, 1.0, rect(8, 8, 404, 196, '#c8303e', 22, 12) + txt(210, 88, 54, 'SISTEMA', '#fff') + txt(210, 160, 54, 'FORA DO AR', '#ffd23f') + rect(180, 204, 60, 22, '#4a4870', 4, 6))
def estadio_bg(): return FK.estadio('night', ('#2fbf71', '#ffd23f', '#e8483a', '#f4f0e8'), 21)
def sismografo():
    """medidor de terremoto: rolo de papel, traço que cresce e agulha"""
    b = rect(10, 10, 700, 370, '#2a2840', 34, 12) + rect(40, 76, 640, 250, '#fff6e0', 10, 8) + txt(360, 60, 40, 'MEDIDOR DE TERREMOTO', '#ffd23f')
    b += ''.join(path(f'M40,{y} H680', col='#c9b8a0', sw=3) for y in range(120, 320, 42)) + ''.join(path(f'M{x},76 V326', col='#c9b8a0', sw=3) for x in range(104, 680, 64))
    pts = 'M50,200'
    for k in range(1, 78):
        x = 50 + k * 8; amp = 4 if k < 24 else min(108, 8 + (k - 24) * 5); pts += f' L{x},{200 + (amp if k % 2 else -amp) * (0.55 + .45 * abs(math.sin(k * 1.7))):.0f}'
    b += f'<defs><clipPath id="sclip"><rect id="scort" x="40" y="70" width="640" height="262"/></clipPath></defs><g clip-path="url(#sclip)">' + path(pts, col='#e8483a', sw=7) + '</g>' + ci(62, 352, 13, '#ff3b4e', 5) + ci(104, 352, 13, '#3ee08a', 5)
    return S_(720, 390, 1.0, b)
def relatorio_preso(p):
    return impressora(p)
def bg_casa_fama():
    b = F.bg_sunburst('#8f4fc0', '#5a2a8a')
    return b + F.svg(rect(-10, 1560, 1100, 370, '#c8303e', 0, 8) + el(540, 1880, 520, 190, '#e8483a') + ''.join(rect(x, 1330, 26, 300, '#ffd23f', 8, 6) + ci(x + 13, 1320, 30, '#ffd23f') for x in (40, 1014)) + path('M66,1350 q120,110 190,20 M1014,1350 q-120,110 -190,20', col='#c8303e', sw=26))
def ondas(p, t0, t1, cx, cy, rx=360, ry=85, col='#ffffff'):
    """ondinhas de ritmo no chão, no tempo do rebolado (ficam atrás do personagem)"""
    out = ''
    for k in range(2):
        a = t0 + .54 * k; n = int((t1 - a) / 1.08)
        out += f'<div id="{p}o{k}" style="position:absolute;left:{cx - rx}px;top:{cy - ry}px;width:{2 * rx}px;height:{2 * ry}px;border:14px solid {col};border-radius:50%;box-sizing:border-box;opacity:0"></div>'
        if n: C.tween(f'#{p}o{k}', {'scale': .45, 'opacity': .9}, {'scale': 1.4, 'opacity': 0, 'duration': 1.08, 'repeat': n - 1, 'ease': 'sine.out', 'immediateRender': False}, a)
    return out
def tranco(t, f=1.05):
    """soco de câmera na piada (a cena inteira dá um pulo; legenda e rótulos ficam parados)"""
    i = next(i for a, b, i in reversed(C.scenes) if a <= t + .01 < b)
    C.tween(f'#{i}k', {'scale': 1}, {'scale': f, 'duration': .11, 'repeat': 1, 'yoyo': True, 'ease': 'power2.out', 'immediateRender': False}, t)
def pula(sel, t, y=70): C.tween(sel, {'y': y, 'scaleY': .93, 'transformOrigin': '540px 1900px'}, {'y': 0, 'scaleY': 1, 'duration': .38, 'ease': 'back.out(3)', 'immediateRender': False}, t)
def flash_cam(s=1.0): return S_(160, 160, s, path('M80,4 L96,60 L156,80 L96,98 L80,156 L64,98 L4,80 L64,60Z', '#fff', sw=6))

# ====================================================================== cenas
def gancho(t0, t1, first=True):
    p = 'a' if first else 'z'
    ch = valdir(p + 'v', 520, 1870, 1.13, t0, t1, face='safado' if first else 'bico', forca=1.2)
    C.scene(t0, t1, F.bg_sunburst('#ff7ab8', '#8f4fc0'), [notas(p, t0, t1, ((70, 1150, 1.3), (880, 1100, 1.1), (100, 1520, .9), (890, 1500, 1.25))),
        pos(veia(1.25), 180, 960, p + 'v1'), pos(veia(.95), 800, 940, p + 'v2'), ondas(p, t0, t1, 540, 1880), ch], cam='push', amount=0.08, amb='room', whoosh=not first, dust=10)
    for i, v in enumerate((p + 'v1', p + 'v2')): vai('#' + v, {'scale': .8}, {'scale': 1.2}, t0, t1, .22 + .03 * i)
    K.titulo('E SE VOCÊ REBOLASSE', t0, t1, 250, 92, '#fff', rot=-4, sound='pop' if first else None)
    K.titulo('QUANDO SE ESTRESSASSE?', t0 + .06, t1, 420, 98, rot=4, sound='stamp' if first else None)

# 1 GANCHO
t1 = at('numa'); gancho(0, t1); C.sfx(at('rebolasse'), 'boing', .8); tranco(at('rebolasse'))

# 2 escritório: a impressora engole o relatório
t0, t1 = t1, at('no trânsito'); ge, gr = at('engoliu'), at('a cintura')
normal = parado('e1', 'valdir', 750, 1915, 1.02, t0, gr, 'hang', 'panico', extra=gravata_cracha())
raiva = parado('e2', 'valdir', 750, 1915, 1.02, t0, gr, 'temple', 'furia', extra=gravata_cracha())
danca = valdir('e3', 750, 1915, 1.02, gr, t1, forca=1.15, face='bico')
grito = at('em vez')
C.scene(t0, t1, bg_escritorio(), [pos(impressora('im'), 110, 1290), pos(normal, 0, 0, 'e1w'), pos(raiva, 0, 0, 'e2w'), ondas('eo', gr, t1, 750, 1885, 300, 75), pos(danca, 0, 0, 'e3w'),
    pos(veia(1.2), 800, 1010, 'ev'), notas('es', gr, t1, ((480, 1080, 1.0), (940, 1080, 1.15), (590, 1560, .85)))], cam='push', amount=0.08, amb='room', dust=10)
pula('#e2w', grito); pula('#e3w', gr); tranco(ge, 1.07); tranco(gr)
liga('#e1w', t0, t0, grito); liga('#e2w', t0, grito, gr); liga('#e3w', t0, gr); liga('#ev', t0, grito); vai('#ev', {'scale': .8}, {'scale': 1.25}, grito, t1, .2)
for k in range(3): liga(f'#esn{k}', t0, gr)
C.tween('#imfolha', {'y': -60}, {'y': -30, 'duration': max(.2, ge - t0), 'ease': 'none'}, t0)
C.tween('#imfolha', {'y': -30}, {'y': 190, 'duration': .9, 'ease': 'power2.in'}, ge)
vai('#imcorpo', {'x': -7, 'y': 0}, {'x': 7, 'y': -5}, ge, t1, .09, 'none'); vai('#imled', {'opacity': .25}, {'opacity': 1}, ge, t1, .18)
K.pill('SEGUNDA-FEIRA', '08:00', t0 + .05, ge, 300, 120, sound='bell')
K.titulo('NHAC!', ge, at('e em'), 300, 190, '#ff6a5a', rot=-6, sound='slam')
K.pill('VALDIR, CONTADOR', 'EM VEZ DE GRITAR...', at('e em'), gr, 290, 84, sound='notif')
K.titulo('A CINTURA REBOLOU!', gr, t1, 310, 100, rot=4, sound='cheer')

# 3 trânsito
t0, t1 = t1, at('na reunião'); lado = at('e o motorista')
mot = dancarino('t2', 'beto', 330, 1350, .68, t0, t1, ini=at('acompanhava'), fase=0, riscos=False, face='bico')
mot0 = mot
v = valdir('t1', 610, 1690, .96, t0, t1, forca=1.15)
C.scene(t0, t1, bg_transito(), [pos(mot0 + pos(carro('#4a9be8', .72), 85, 1270, 'tc2'), 0, 0, 'tg2'), pos(v + pos(carro('#e8483a', 1.02), 250, 1590, 'tc1'), 0, 0, 'tg1'),
    notas('tn', t0, t1, ((170, 1520, .9), (900, 1250, 1.1), (90, 1180, .8)))], cam='panL', amount=0.06, amb='street', dust=8, dust_col='#ffd9a0')
C.tween('#tg1', {'x': 1000}, {'x': 0, 'duration': .6, 'ease': 'back.out(1.1)'}, t0); C.tween('#tg2', {'x': -700}, {'x': 0, 'duration': .7, 'ease': 'power3.out'}, t0 + .1)
tranco(at('em cima'))
vai('#tc1', {'rotation': -1.4, 'y': 0}, {'rotation': 1.4, 'y': -8}, t0, t1, .27); vai('#tc2', {'rotation': 1.2}, {'rotation': -1.2}, at('acompanhava'), t1, .27)
C.sfx(t0 + .15, 'horn', .6); C.sfx(at('atrasado'), 'horn', .5); C.sfx(at('acompanhava'), 'boing', .7); C.sfx(at('mesmo ritmo'), 'applause', .4)
K.pill('TRÂNSITO', '07:00', t0 + .05, lado, 290, 130, sound='tick')
K.titulo('EM CIMA DO BANCO!', at('em cima'), lado, 560, 82, '#fff', rot=-3, sound='boing')
K.titulo('MESMO RITMO!', at('mesmo ritmo'), t1, 330, 120, rot=4, sound='ting')

# 4 reunião
t0, t1 = t1, at('no banco'); tres = at('em três'); sala = at('a sala'); dc = at('com a dona')
antes_ = [parado('r1', 'rafa', 180, 1700, .72, t0, sala, 'hang', 'panico'), parado('r2', 'prof', 900, 1700, .72, t0, sala, 'hang', 'panico'), parado('r3', 'caixa', 390, 1650, .66, t0, sala, 'hang', 'surprise')]
chefe = parado('r0', 'chefe', 610, 1680, .8, t0, sala, 'point', 'furia', talk=[(at('que o prazo'), at('ontem') + .5)])
depois = [dancarino('d1', 'rafa', 180, 1575, .72, sala, t1, fase=1, face='extase'), dancarino('d2', 'prof', 900, 1575, .72, sala, t1, face='bico'), dancarino('d3', 'caixa', 390, 1540, .66, sala, t1, fase=1),
          dancarino('d0', 'chefe', 640, 1560, .8, sala, t1, face='extase')]
cida = dancarino('d4', 'cida', 540, 1925, .98, dc, t1, face='safado', forca=1.25, extra=avental)
C.scene(t0, t1, bg_reuniao(), [K.confete('rf', dc, t1, 20), pos(''.join(antes_) + chefe, 0, 0, 'ra'), pos(''.join(depois), 0, 0, 'rd'), pos(mesa_reuniao(), -20, 1500), pos(cida, 0, 0, 'rc'),
    notas('rn', sala, t1, ((40, 1090, 1.0), (940, 1100, 1.1), (500, 1050, .8)))], cam='push', amount=0.08, amb='room', dust=8)
liga('#ra', t0, t0, sala); liga('#rd', t0, sala); liga('#rc', t0, dc)
for k in range(3): liga(f'#rnn{k}', t0, sala)
pula('#rd', sala); tranco(dc)
C.tween('#rc', {'y': 500}, {'y': 0, 'duration': .4, 'ease': 'back.out(1.6)'}, dc)
K.pill('REUNIÃO', 'CHEFE AVISOU', t0 + .05, at('que o prazo'), 210, 90, sound='notif')
for k, (n, sm) in enumerate((('1...', 'tick'), ('2...', 'tick'), ('3!', 'bell'))):
    K.titulo(n, tres + .33 * k, tres + .33 * (k + 1) if k < 2 else sala + .5, 230, 170, '#fff', rot=(-6, 6, -3)[k], sound=sm)
K.titulo('TODO MUNDO DE PÉ!', sala + .5, dc, 240, 96, rot=-4, sound='cheer')
K.titulo('DONA CIDA PUXANDO!', dc, t1, 240, 90, rot=4, sound='whistle')

# 5 banco
t0, t1 = t1, at('na final'); bloco = at('virou'); ger = at('e o gerente'); caiu = at('o sistema')
fila_specs = [('p1', 100, 1430, .5), ('tia', 260, 1500, .56), ('irmao', 420, 1570, .6), ('p2', 590, 1660, .66), ('sonia', 770, 1760, .72), ('valdir', 930, 1900, .8)]
fila = []
for k, (who, x, y, s) in enumerate(fila_specs):
    fila.append(dancarino(f'f{k}', who, x, y, s, t0, ger, face=('bico', 'safado', 'extase', 'safado', 'bico', 'safado')[k], fase=k % 2, riscos=k > 3, extra=gravata_cracha() if who == 'valdir' else ''))
pedestal = lambda x, y: pos(S_(60, 200, 1.0, path('M30,20 V180', sw=20) + path('M30,20 V180', col='#ffd23f', sw=10) + ci(30, 16, 16, '#ffd23f') + el(30, 184, 28, 12, '#8a6a20')), x, y)
C.scene(t0, ger, bg_banco(), [CN.figurantes('bfig', 1240, 8, 40, 5), K.confete('bf', bloco, ger, 26)] + fila + [pedestal(20, 1680), pedestal(330, 1760),
    notas('bn', bloco, ger, ((60, 1040, 1.1), (900, 1050, 1.2), (420, 1020, .8)))], cam='panR', amount=0.08, amb='room', dust=10)
vai('#bfig', {'x': -22}, {'x': 22}, t0, ger, .27)
for k in range(3): liga(f'#bnn{k}', t0, bloco)
K.pill('FILA DO BANCO', '40 PESSOAS', t0 + .05, bloco, 220, 110, sound='coin')
K.titulo('BLOCO DE CARNAVAL!', bloco, ger, 250, 92, rot=-4, sound='drumroll')
g = dancarino('gg', 'gerente', 480, 1500, .86, ger, t1, face='extase', forca=1.25)
C.scene(ger, t1, bg_banco(), [CN.figurantes('bfig2', 1700, 7, 66, 9), pos(g, 0, 0, 'gw'), pos(balcao(), 100, 1470), CN.figurantes('bfig3', 1880, 6, 80, 13), pos(tela_fora(), 620, 1000, 'tfora'),
    notas('gn', ger, t1, ((60, 1150, 1.1), (80, 1450, .9)))], cam='push', amount=0.1, amb='stadium', dust=10, shake=[caiu + .9] if caiu + .9 < t1 - .3 else [], trans='cut')
vai('#bfig2', {'x': -26, 'y': 0}, {'x': 26, 'y': -20}, ger, t1, .27); vai('#bfig3', {'x': 26}, {'x': -26}, ger, t1, .27)
liga('#tfora', ger, caiu); surge('#tfora svg', caiu); vai('#tfora', {'rotation': -4}, {'rotation': 4}, caiu, t1, .2)
C.tween('#gw', {'y': 420}, {'y': 0, 'duration': .45, 'ease': 'back.out(1.5)'}, at('subiu'))
tranco(bloco); tranco(caiu, 1.07); tranco(at('subiu') + .3)
C.sfx(caiu, 'buzz', .9); C.sfx(at('subiu'), 'boing', .8); C.sfx(at('balcão'), 'thud', .8); C.sfx(at('balcão') + .25, 'cheer', .5)
K.titulo('O SISTEMA CAIU...', caiu, at('subiu'), 270, 100, '#ff8a7a', rot=-4, sound=None)
K.titulo('O GERENTE SUBIU!', at('subiu'), t1, 270, 98, rot=4, sound='whistle')

# 6 estádio
t0, t1 = t1, at('hoje'); pen = at('com um'); junt = at('oitenta'); med = at('e o estádio')
torc = []
for k, (who, x, y, s) in enumerate((('caio', 130, 1620, .6), ('leo', 360, 1590, .56), ('p3', 720, 1590, .56), ('dez', 950, 1620, .6), ('rafa', 190, 1870, .76), ('valdir', 540, 1905, .9), ('tia', 900, 1870, .76))):
    torc.append(dancarino(f's{k}', who, x, y, s, t0, t1, ini=junt, fase=0, forca=1.1, riscos=k == 5, face=('bico', 'extase', 'safado', 'bico', 'extase', 'safado', 'bico')[k], extra=gravata_cracha() if who == 'valdir' else ''))
C.scene(t0, t1, estadio_bg(), [FK.bandeiroes(('#2fbf71', '#ffd23f', '#e8483a', '#f4f0e8')), CN.figurantes('sfa', 1230, 11, 34, 21), CN.figurantes('sfb', 1350, 9, 44, 23), K.confete('sf', junt, t1, 26)] + torc + [
    pos(sismografo(), 180, 1010, 'sis')], cam='drama', amount=0.06, rot=2.4, amb='stadium', beams=FK.fachos(), dust=12, shake=[med + .5, med + 1.2] if med + 1.4 < t1 else [med])
vai('#sfa', {'x': -18}, {'x': 18}, junt, t1, .27); vai('#sfb', {'x': 20}, {'x': -20}, junt, t1, .27)
liga('#sis', t0, med); surge('#sis svg', med)
C.tween('#scort', {'attr': {'width': 0}}, {'attr': {'width': 640}, 'duration': max(.8, t1 - med - .2), 'ease': 'none'}, med)
tranco(junt, 1.08); tranco(med)
C.silence(junt - .35, .35)
C.sfx(t0 + .15, 'whistle', .7); C.sfx(at('pênalti'), 'drumroll', .7); C.sfx(at('último'), 'tick', .7); C.sfx(junt, 'crowd', .9); C.sfx(at('rebolaram'), 'cheer', .7); C.sfx(med + .4, 'typing', .8); C.sfx(med + 1.0, 'thunder', .7)
K.placar('CASA', 0, 0, 'FORA', t0 + .05, junt, 300)
K.pill('ÚLTIMO MINUTO', 'PÊNALTI!', pen, junt, 500, 110, sound='bell')
K.titulo('80.000 REBOLANDO!', junt, med, 300, 98, rot=-4, sound=None)
K.titulo('TREMEU TUDO!', med, t1, 320, 130, '#ff8a7a', rot=5, sound='slam')

# 7 hoje
t0, t1 = t1, at('e você o'); rel = at('e o relatório')
faixa = path('M-102,-404 L104,-238 L80,-206 L-112,-366Z', '#ffd23f', sw=7) + txt(0, -292, 34, 'CINTURA Nº 1').replace('<text ', '<text transform="rotate(38 0 -300)" ')
vh = dancarino('h1', 'valdir', 540, 1870, 1.12, t0, rel, face='safado', forca=1.25, extra=faixa)
C.scene(t0, rel, bg_casa_fama(), [K.confete('hf', t0, rel, 24), ondas('ho', t0, rel, 540, 1885, col='#ffd23f'), vh, pos(flash_cam(1.1), 90, 1120, 'fl1'), pos(flash_cam(.85), 860, 1060, 'fl2'), pos(flash_cam(.7), 880, 1520, 'fl3'), pos(flash_cam(.8), 60, 1500, 'fl4'),
    notas('hn', t0, rel, ((190, 1220, 1.0), (810, 1300, 1.0)))], cam='push', amount=0.1, amb='stadium', dust=12)
for k in range(4):
    C.tween(f'#fl{k+1}', {'scale': 0, 'opacity': 0}, {'scale': 1.15, 'opacity': 1, 'duration': .14, 'yoyo': True, 'repeat': max(1, int((rel - t0) / .5)), 'repeatDelay': .36, 'ease': 'power2.out'}, t0 + .17 * k)
C.sfx(t0 + .2, 'camera', .8); C.sfx(t0 + .9, 'camera', .6); C.sfx(at('famosa'), 'applause', .7)
K.pill('HOJE O VALDIR TEM', 'CINTURA FAMOSA', t0 + .05, rel, 280, 92, sound='sparkle')
vz = parado('h2', 'valdir', 860, 1920, .8, rel, t1, 'shrug', 'panico', extra=gravata_cracha())
C.scene(rel, t1, bg_escritorio(), [pos(impressora('ik'), 90, 1090, 'ikw', 'transform:scale(1.4);transform-origin:0 0'), vz], cam='push', amount=0.12, amb='room', dust=8, trans='cut')
C.tween('#ikfolha', {'y': 110}, {'y': 90, 'duration': .25, 'repeat': max(1, int((t1 - rel) / .25)), 'yoyo': True, 'ease': 'sine.inOut'}, rel)
vai('#ikled', {'opacity': .2}, {'opacity': 1}, rel, t1, .2); vai('#ikcorpo', {'x': -3}, {'x': 3}, rel, t1, .1, 'none')
tranco(at('dentro'), 1.06)
C.sfx(rel + .3, 'wrong', .8); C.sfx(at('dentro'), 'buzz', .6)
K.stamp('AINDA PRESO', at('dentro'), t1, 210, 340, '#e8483a', -7, 84)

# 8 PERGUNTA FINAL
t0, t1 = t1, K.total; pri = at('primeiro')
q = valdir('q1', 520, 1870, 1.13, t0, t1, face='safado', talk=[(t0 + .1, t1 - .5)], forca=.9)
C.scene(t0, t1, F.bg_sunburst('#ffe36a', '#4a9be8'), [ondas('qo_', t0, t1, 540, 1885), q, notas('qn', t0, t1, ((80, 1200, 1.0), (890, 1180, 1.1)))], cam='push', amount=0.08, amb='room', dust=8)
C.add('<div class="bubble" style="position:relative;left:0;translate:none;font-size:56px;width:860px"><div class="tag" style="background:#8f6cc9">VALDIR</div>E você, o que ia te fazer rebolar primeiro?<div class="tail"></div></div>', t0 + .1, t1, x=110, y=230, anim='up', sound='notif')
for k, (rot_, x, y, quando) in enumerate((('BOLETO?', 60, 560, t0 + .5), ('TRÂNSITO?', 590, 590, t0 + 1.0), ('O CHEFE?', 340, 690, pri))):
    C.add(f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:60px">{rot_}</div>', min(quando, t1 - .5), t1, x=x, y=y, anim='pop', sound=('coin', 'horn', 'wrong')[k], vol=.6)

# ---------------------------------------------------------------- acabamento: rótulos pulsando, efeitos enxutos
def respira():
    """leve pulso no texto de títulos, placas e carimbos que ficam mais de ~1 s (numa camada interna, sem tocar na entrada)"""
    for k, e in enumerate(C.els):
        m = re.match(r'<div id="(\w+)" class="clip ov [^>]*data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*>', e)
        if not m or float(m[3]) < 1.1: continue
        i, a, b = 'v' + m[1], float(m[2]) + .6, float(m[2]) + float(m[3]); corpo = e[m.end():-6]; ib = 'display:inline-block'
        if corpo.startswith('<div class="tilt"'): novo = re.sub(r'^(<div [^>]*>)(.*)(</div>)$', rf'\1<span id="{i}" style="{ib}">\2</span>\3', corpo); f, t = {'scale': 1}, {'scale': 1.045}
        elif corpo.startswith('<div class="pillv"'): novo = re.sub(r'^(<div [^>]*>(?:<span class="l">.*?</span>)?)(.*)(</div>)$', rf'\1<span id="{i}" style="{ib}">\2</span>\3', corpo); f, t = {'scale': 1}, {'scale': 1.06}
        elif corpo.startswith('<div class="stamp"'): novo = f'<div id="{i}">{corpo}</div>'; f, t = {'rotation': -1.5}, {'rotation': 1.5}
        else: continue
        C.els[k] = e[:m.end()] + novo + '</div>'; vai('#' + i, f, t, a, b, .27)      # no tempo do rebolado
respira()

PIADAS = [at('rebolasse'), at('engoliu'), at('a cintura'), at('em cima'), at('mesmo ritmo'), at('em três'), at('em três') + .33, at('em três') + .66, at('com a dona'),
          at('virou'), at('o sistema'), at('subiu'), at('oitenta'), at('e o estádio'), at('dentro'), at('primeiro')]
limpo = []
def enxuga_sfx(gap=.42):
    """~1 efeito por segundo. Prioridade: piadas, transições, sons fortes, enfeites. Roda uma vez, depois da camada de motion."""
    if limpo: return
    limpo.append(1); M.apply()
    fora = re.compile(r'<div id="(mfxw\w+?_[3-9])"[^>]*></div>')      # riscos do whip só no topo: os de baixo passavam sobre a legenda e os rostos
    ids = {i for e in C.els for i in fora.findall(e)}
    C.els[:] = [fora.sub('', e) for e in C.els]; C.tl[:] = [l for l in C.tl if not any(f'"#{i}"' in l for i in ids)]
    forte = ('slam', 'boing', 'buzz', 'wrong', 'cheer', 'whistle', 'drumroll', 'horn', 'tick', 'bell', 'stamp')
    def prio(x):
        t, n, v = x
        if any(abs(t - u) < .06 for u in PIADAS) and n in forte: return 0
        if n in ('fx_whip', 'fx_zoom', 'fx_iris', 'fx_band'): return 1
        if n in forte: return 2
        return 4 if n in ('pop', 'thud', 'fx_drop', 'fx_slide', 'fx_spring', 'fx_flip') else 3
    fica = []
    for x in sorted(C.sfx_list, key=lambda x: (prio(x), x[0])):
        if all(abs(x[0] - y[0]) >= (.25 if prio(x) == prio(y) == 0 else gap) for y in fica): fica.append(x)
    C.sfx_list[:] = sorted(fica)
def antes(f):
    def g(*a, **k): enxuga_sfx(); return f(*a, **k)
    return g
C.build, C.mix = antes(C.build), antes(C.mix)                      # K.fim() chama F.main, que usa estes dois

K.fim(['REBOLASSE', 'ESTRESSASSE', 'VALDIR', 'IMPRESSORA', 'CINTURA', 'REBOLAR', 'REBOLAVA', 'REBOLARAM', 'TRÂNSITO', 'CHEFE', 'ONTEM', 'CIDA', 'CARNAVAL', 'GERENTE', 'BALCÃO', 'PÊNALTI', '80', 'MIL', 'TERREMOTO', 'RELATÓRIO', 'PRIMEIRO'],
      {'oitenta mil': '80 MIL'}, [], [(0, at('na final'), 'comedy'), (at('na final'), at('hoje'), 'sport'), (at('hoje'), K.total, 'comedy')])
