"""Elenco detalhado do modo 2D flat: desenha os personagens usados por flat2d.char().

Todo personagem é um dicionário (flat2d.CAST). Chaves básicas: skin, hair, hc, shirt, pants, shoe, glasses, earrings.
Opcionais (todas com padrão): hs (mechas), rosto, sobr, iris, nariz, barba, bigode, boca, brinco ('ouro'|'argola'|'brilhante'|'perola'),
faixa (cor), tattoo (('e','d','pescoco')), roupa ('camiseta'|'uni'|'terno'|'vestido'|'manga'|'polo'), trim, estampa ('flores'|'listras'|'faixa'),
meia, larg (largura do corpo), alt (altura), rugas, sardas, cilios, bone (cor), lenco (cor), fita (fita métrica), pedra (vira estátua).

Caricaturas prontas: jogador('messi'|'neymar'|'cr7', 'crianca'|'jovem'|'adulto', shirt=..., pants=...). Sem escudo, logo ou marca.
"""
import re, math
import flat2d as F

OL = F.OL

# ------------------------------------------------------------------ cores
def _rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def mix(a, b, t):
    """mistura a cor a com b (t=0 -> a)"""
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(_rgb(a), _rgb(b)))
def dark(c, t=0.28): return mix(c, '#1a1030', t)
def light(c, t=0.3): return mix(c, '#ffffff', t)

def P(d, fill='none', sw=0, stroke=OL, op=None, cap='round', extra=''):
    s = f'<path d="{d}" fill="{fill}"'
    if sw: s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="round"'
    if op is not None: s += f' opacity="{op}"'
    return s + f' {extra}/>'
def C_(x, y, r, fill, sw=0, stroke=OL, op=None):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if sw else '')
            + (f' opacity="{op}"' if op is not None else '') + '/>')
def E_(x, y, rx, ry, fill, sw=0, stroke=OL, op=None, rot=0):
    return (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx}" ry="{ry}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if sw else '')
            + (f' opacity="{op}"' if op is not None else '') + (f' transform="rotate({rot} {x} {y})"' if rot else '') + '/>')

def Y(d, cy):
    """caminho em coordenadas da cabeça (0,0 = centro) -> coordenadas do personagem"""
    out = ''
    for cmd, args in re.findall(r'([A-Za-z])([^A-Za-z]*)', d):
        if cmd in 'MLCQ':  # só os comandos absolutos; os relativos (minúsculos) não mudam
            n = [0]
            def rep(m):
                n[0] += 1
                return m.group(0) if n[0] % 2 else f'{float(m.group(0)) + cy:.1f}'
            args = re.sub(r'-?\d*\.?\d+', rep, args)
        out += cmd + args
    return out

# ------------------------------------------------------------------ caricaturas
def jogador(nome, idade='adulto', **over):
    base = {
        'messi': dict(skin='#eeba93', hc='#6b3f22', hs='#a86c3a', iris='#6a4a2a', sobr='reta', nariz='messi', rosto='messi', larg=0.98, alt=0.95, shoe='#ff7a3a'),
        'neymar': dict(skin='#c48a5f', hc='#1f1712', hs='#e8c15a', iris='#4a2e1c', sobr='fina', nariz='largo', rosto='neymar', larg=0.88, alt=1.0, shoe='#2fd0e0'),
        'cr7': dict(skin='#d29b6e', hc='#17121a', hs='#5a4a6a', iris='#3a2416', sobr='angulada', nariz='reto', rosto='cr7', larg=1.12, alt=1.05, shoe='#ffffff'),
        'ronaldinho': dict(skin='#a8704a', hc='#17100e', hs='#4a3428', iris='#2e1c12', sobr='fina', nariz='largo', rosto='ronaldinho', larg=0.98, alt=1.02, shoe='#ffd23f'),
        'ronaldo': dict(skin='#b87f56', hc='#1c1410', hs='#4a3426', iris='#35210f', sobr='normal', nariz='largo', rosto='ronaldo', larg=1.14, alt=1.01, shoe='#e8e8f0'),
        'kaka': dict(skin='#f0c4a0', hc='#3b2414', hs='#6e4a2a', iris='#4a2e18', sobr='reta', nariz='reto', rosto='kaka', larg=0.96, alt=1.07, shoe='#ffffff'),
        'mbappe': dict(skin='#8a5434', hc='#160f0e', hs='#3a2a22', iris='#2e1c10', sobr='fina', nariz='largo', rosto='mbappe', larg=0.98, alt=1.03, shoe='#ff5fa8'),
        'pele': dict(skin='#70412a', hc='#120c0a', hs='#3a2b25', iris='#24160e', sobr='normal', nariz='largo', rosto='pele', larg=1.04, alt=0.98, shoe='#22213a'),
        'maradona': dict(skin='#d69a72', hc='#1a1210', hs='#5a4034', iris='#2e1c12', sobr='grossa', nariz='normal', rosto='maradona', larg=1.18, alt=0.9, shoe='#1d1a26'),
    }[nome]
    idades = {
        ('ronaldinho', 'adulto'): dict(hair='ronaldinho', boca='dentuco', barba='cavanhaque', bc='#1c130f', faixa='#f7f5ee'),
        ('ronaldo', 'adulto'): dict(hair='ronaldo', boca='janelinha'),
        ('kaka', 'adulto'): dict(hair='kaka', boca='sorrisao'),
        ('messi', 'crianca'): dict(sobr='normal', hair='messi_crianca', rosto='crianca', nariz='botao', larg=0.82, alt=0.95, boca='timida', hc='#7a4a28', hs='#b47a44'),
        ('messi', 'jovem'): dict(hair='messi_jovem', rosto='messi_jovem', larg=0.9, boca='timida'),
        ('messi', 'adulto'): dict(capitao=True, hair='messi', barba='cheia', bc='#8d4f2c', bs='#c07a40', tattoo=('d',), boca='timida'),
        ('neymar', 'crianca'): dict(sobr='normal', hair='ney_crianca', rosto='crianca', nariz='botao', larg=0.78, alt=0.95, boca='sorrisao', brinco='brilhante'),
        ('neymar', 'jovem'): dict(hair='ney_moicano', boca='sorrisao', brinco='brilhante', hs='#f2d060'),
        ('neymar', 'adulto'): dict(hair='ney_adulto', barba='cavanhaque', bc='#2a1c14', boca='sorrisao', brinco='brilhante', faixa='#f7f5ee', tattoo=('e', 'd', 'pescoco'), hs='#d8ac55'),
        ('cr7', 'crianca'): dict(sobr='normal', hair='cr7_crianca', rosto='crianca', nariz='botao', larg=0.85, alt=0.97, boca='sorrisao'),
        ('cr7', 'jovem'): dict(hair='cr7_jovem', rosto='cr7_jovem', larg=1.0, alt=1.02, boca='sorrisao', hs='#d9a441', brinco='brilhante'),
        ('cr7', 'adulto'): dict(hair='cr7', boca='sorrisao', brinco='brilhante'),
        ('mbappe', 'jovem'): dict(hair='mbappe', boca='sorrisao'),
        ('mbappe', 'adulto'): dict(hair='mbappe', boca='sorrisao', barba='rala'),
        ('pele', 'adulto'): dict(hair='pele', boca='sorrisao'),
        ('maradona', 'adulto'): dict(capitao=True, hair='maradona'),
    }[(nome, idade)]
    c = dict(roupa='uni', shirt='#f4f0e8', pants='#2a2a3a', quem=nome)
    c.update(base); c.update(idades); c.update(over)
    return c

# ------------------------------------------------------------------ companheiros e rivais (vídeos de futebol)
# nome: (pele, cor do cabelo, penteado, rosto, nariz, sobrancelha, boca, largura, altura, extras)
_X = {
    'cafu': ('#8a5536', '#140e0c', 'short', 'redondo', 'largo', 'normal', 'sorrisao', 1.0, .96, {}),
    'maldini': ('#e0ac84', '#3a2416', 'liso_longo', 'quadrado', 'reto', 'grossa', 'normal', 1.08, 1.06, dict(iris='#4a7fb0')),
    'pirlo': ('#e8b892', '#4a2e1a', 'liso_longo', 'fino', 'reto', 'reta', 'normal', .96, 1.0, dict(barba='rala')),
    'shevchenko': ('#f0c4a0', '#8a5a30', 'short', 'oval', 'reto', 'angulada', 'timida', 1.02, 1.03, dict(iris='#5a86a8')),
    'gerrard': ('#f2c2a2', '#7a5434', 'short', 'quadrado', 'normal', 'grossa', 'normal', 1.08, 1.03, dict(iris='#4a7a9a')),
    'zidane': ('#d9a478', '#2a1c14', 'entradas', 'oval', 'reto', 'grossa', 'timida', 1.06, 1.06, dict(barba='rala')),
    'adriano': ('#7a4a30', '#120c0a', 'short', 'cheio', 'largo', 'grossa', 'sorrisao', 1.22, 1.08, dict(barba='rala')),
    'buffon': ('#e2ac84', '#2a1a10', 'topete', 'quadrado', 'normal', 'grossa', 'normal', 1.12, 1.09, dict(barba='rala')),
    'roberto_carlos': ('#9a6040', '#201410', 'entradas', 'redondo', 'largo', 'normal', 'sorrisao', 1.14, .9, {}),
    'petkovic': ('#e8b892', '#4a3222', 'short', 'fino', 'reto', 'reta', 'timida', .96, 1.02, dict(rugas=True)),
    'ganso': ('#d59a70', '#2a1a12', 'topete', 'oval', 'reto', 'fina', 'timida', .92, 1.07, {}),
    'xavi': ('#dca27a', '#1c130e', 'franja', 'redondo', 'reto', 'grossa', 'timida', .96, .93, dict(barba='rala')),
    'iniesta': ('#f6d2bc', '#8a6a48', 'entradas', 'oval', 'normal', 'fina', 'timida', .9, .94, dict(iris='#6a5a3a')),
    'thiago_silva': ('#8a5434', '#140e0c', 'short', 'quadrado', 'largo', 'normal', 'sorrisao', 1.1, 1.05, dict(barba='cavanhaque', bc='#1c120e')),
    'julio_cesar': ('#d89a70', '#2a1a10', 'short', 'quadrado', 'normal', 'grossa', 'normal', 1.12, 1.08, dict(barba='rala')),
    'di_maria': ('#e2ac84', '#3a2416', 'franja', 'fino', 'messi', 'normal', 'timida', .84, 1.01, {}),
    'higuain': ('#dca27a', '#24170f', 'short', 'cheio', 'normal', 'grossa', 'normal', 1.14, 1.03, dict(barba='cheia', bc='#24170f')),
    'neuer': ('#f2c8aa', '#d8b060', 'topete', 'quadrado', 'reto', 'reta', 'normal', 1.14, 1.1, dict(iris='#4a80b0')),
    'suarez': ('#d8a076', '#17100c', 'franja', 'redondo', 'normal', 'grossa', 'dentuco', 1.08, 1.0, dict(barba='rala')),
    'salah': ('#c08a62', '#1a120e', 'bigcurly', 'oval', 'normal', 'grossa', 'sorrisao', .98, .97, dict(barba='cheia', bc='#1a120e')),
    'van_dijk': ('#a86e48', '#1a100c', 'bun', 'quadrado', 'largo', 'normal', 'timida', 1.14, 1.11, dict(barba='cavanhaque', bc='#1a100c')),
    'de_jong': ('#f6d4bc', '#d8b46a', 'franja', 'oval', 'botao', 'fina', 'timida', .94, 1.04, dict(iris='#5a86a8')),
    'ansu_fati': ('#4e2c1c', '#0e0908', 'mbappe', 'oval', 'largo', 'fina', 'sorrisao', .9, .99, {}),
    'pedri': ('#f0c4a0', '#2a1a10', 'franja', 'oval', 'reto', 'grossa', 'timida', .86, .97, {}),
    'gavi': ('#eeba93', '#4a3020', 'liso_longo', 'oval', 'botao', 'normal', 'timida', .9, .95, {}),
    'yamal': ('#a8704a', '#1a100c', 'cr7_crianca', 'oval', 'botao', 'fina', 'sorrisao', .86, .97, dict(hs='#e0b44a')),
    'lewandowski': ('#f0c4a0', '#3a2a1c', 'topete', 'quadrado', 'reto', 'reta', 'normal', 1.06, 1.07, dict(iris='#4a7a9a', barba='rala')),
    'ramos': ('#d29b6e', '#2a1a10', 'messi', 'quadrado', 'reto', 'angulada', 'normal', 1.08, 1.04, dict(barba='cheia', bc='#2a1a10', tattoo=('e', 'd', 'pescoco'))),
    'vinicius': ('#5c3420', '#100a08', 'pele', 'fino', 'largo', 'fina', 'sorrisao', .9, 1.0, dict(brinco='brilhante')),
    'benzema': ('#c68c64', '#1a120e', 'short', 'oval', 'reto', 'grossa', 'timida', 1.08, 1.04, dict(barba='cheia', bc='#1a120e')),
    'marcelo': ('#b47a50', '#1c120c', 'bigcurly', 'redondo', 'largo', 'normal', 'sorrisao', 1.0, .95, dict(barba='rala', hs='#7a5030')),
    'coutinho': ('#6a3e28', '#120c0a', 'short', 'redondo', 'largo', 'normal', 'sorrisao', .98, .94, {}),
    'careca': ('#c89068', '#1a120e', 'curly', 'oval', 'normal', 'grossa', 'sorrisao', 1.0, 1.01, dict(bigode=True, bc='#1a120e')),
    'garrincha': ('#a06a46', '#17100c', 'topete', 'oval', 'largo', 'normal', 'sorrisao', .98, .95, {}),
    'zico': ('#e2b088', '#5a3a20', 'curly', 'fino', 'reto', 'grossa', 'sorrisao', .92, .97, {}),
    'cruyff': ('#f2c8aa', '#8a6236', 'liso_longo', 'fino', 'reto', 'reta', 'timida', .9, 1.01, dict(iris='#4a7a9a', capitao=True)),
    'yashin': ('#f0c4a0', '#2a1c14', 'short', 'quadrado', 'reto', 'grossa', 'normal', 1.12, 1.08, dict(iris='#5a6a7a', bone='#3a3648')),
    'zagueiro': ('#f0c4a0', '#b0622e', 'short', 'cheio', 'botao', 'grossa', 'normal', 1.2, 1.08, dict(bigode=True, bc='#b0622e', sardas=True)),  # marcador fictício
}
EXTRAS = {}
for _n, (_pele, _hc, _hair, _rosto, _nariz, _sobr, _boca, _larg, _alt, _ex) in _X.items():
    EXTRAS[_n] = dict(dict(skin=_pele, hc=_hc, hs=light(_hc, .22), iris='#3a2416', hair=_hair, rosto=_rosto, nariz=_nariz, sobr=_sobr, boca=_boca, larg=_larg, alt=_alt, shoe='#ffffff'), **_ex)
_jogador_base = jogador
def jogador(nome, idade='adulto', **over):
    if nome in EXTRAS:
        return dict(dict(roupa='uni', shirt='#f4f0e8', pants='#2a2a3a', quem=nome), **dict(EXTRAS[nome], **over))
    return _jogador_base(nome, idade, **over)

# ------------------------------------------------------------------ formato do rosto: (meia-largura, maxilar x, maxilar y, meio queixo, queixo y)
ROSTOS = {
    'redondo': (156, 118, 112, 50, 142), 'oval': (146, 100, 110, 36, 148), 'fino': (140, 92, 106, 28, 148), 'quadrado': (152, 126, 104, 56, 146),
    'crianca': (156, 120, 100, 46, 132), 'cheio': (162, 132, 110, 56, 144),
    'messi': (147, 116, 100, 40, 148), 'messi_jovem': (144, 102, 104, 34, 146), 'neymar': (136, 90, 106, 26, 154),
    'cr7': (150, 134, 104, 58, 154), 'cr7_jovem': (145, 122, 102, 46, 151),
    'ronaldinho': (141, 100, 110, 34, 154), 'ronaldo': (158, 134, 112, 56, 146), 'kaka': (141, 112, 108, 42, 154),
    'mbappe': (141, 102, 108, 38, 149), 'pele': (148, 118, 106, 48, 147), 'maradona': (159, 132, 108, 58, 142),
}
def head_path(rosto):
    s, jx, jy, ch, cy_ = ROSTOS[rosto]
    top = -142
    return (f'M0,{top} C{s * .72:.0f},{top} {s},-78 {s},4 C{s},56 {jx + 16},{jy - 22} {jx},{jy} '
            f'C{jx - 22},{jy + 24} {ch + 24},{cy_} {ch},{cy_} Q0,{cy_ + 6} {-ch},{cy_} '
            f'C{-ch - 24},{cy_} {-jx + 22},{jy + 24} {-jx},{jy} C{-jx - 16},{jy - 22} {-s},56 {-s},4 C{-s},-78 {-s * .72:.0f},{top} 0,{top}Z')

# ------------------------------------------------------------------ cabelo
def _locks(cy, col, ds, sw=7, op=1.0):
    return ''.join(P(Y(d, cy), sw=sw, stroke=col, op=op) for d in ds)
_uid = [0]
def uid(p='u'): _uid[0] += 1; return f'{p}{_uid[0]}'
def _cap(cy, d, hc, sw=7):
    """massa de cabelo com volume: sombra embaixo, faixa de brilho e fios finos recortados no próprio formato"""
    dd = Y(d, cy); i = uid('cap'); esc_, cla = dark(hc, .5), light(hc, .2)
    fios = ''.join(P(f'M{x},{cy - 176 + abs(x) * .28:.0f} q{x * .16 + (n % 3 - 1) * 7:.0f},34 {x * .2 + (n % 2) * 9 - 4:.0f},{58 + (n * 13) % 34}', sw=(3, 2.2, 4)[n % 3], stroke=(cla, esc_, cla)[n % 3], op=(.5, .75, .32)[n % 3])
                   for n, x in enumerate(range(-140, 146, 14)))
    return (P(dd, hc, sw) + f'<clipPath id="{i}"><path d="{dd}"/></clipPath><g clip-path="url(#{i})">' + P(Y('M20,-210 C130,-190 180,-110 170,40 L230,60 L230,-220Z', cy), esc_, op=.35) + fios
            + P(Y('M-104,-112 Q-66,-160 6,-162', cy), sw=13, stroke=light(hc, .42), op=.22) + P(Y('M-92,-104 Q-58,-146 -14,-152', cy), sw=4, stroke='#fff', op=.28) + '</g>' + P(dd, sw=sw))
def _fade(cy, hc, s=148):
    """laterais raspadas: cor translúcida + pontinhos"""
    out = ''
    for k in (-1, 1):
        out += P(Y(f'M{k * s},14 Q{k * (s - 2)},-70 {k * 92},-112 Q{k * 112},-66 {k * 116},-30 Q{k * 134},-22 {k * (s - 16)},26Z', cy), hc, op=0.55)
        out += ''.join(P(f'M{k * (s - 12 - (i % 3) * 10)},{cy - 62 + (i * 17) % 76} l{k * 3},9', sw=3, stroke=hc, op=.7) for i in range(10))
    return out

def hair(c, cy):
    """(cabelo de trás, cabelo da frente)"""
    k = c['hair']; hc = c['hc']; hs = c.get('hs') or light(hc, .28); back = ''; front = ''
    S = ROSTOS[c.get('rosto', 'redondo')][0] + 2
    if k == 'short':
        front = (_fade(cy, hc, S - 2) +
                 _cap(cy, f'M-{S - 4},-20 C-{S},-120 -80,-166 6,-160 C96,-164 {S},-118 {S - 4},-20 Q124,-46 116,-82 Q70,-98 30,-92 Q-40,-108 -112,-78 Q-126,-48 -{S - 4},-20Z', hc)
                 + _locks(cy, hs, ['M-96,-118 Q-60,-148 -14,-146', 'M-44,-108 Q-6,-138 46,-136', 'M26,-106 Q66,-132 106,-116', 'M-112,-94 Q-96,-112 -78,-118'], 6))
    elif k == 'calvo':
        front = ''.join(P(Y(f'M{q * (S - 2)},34 Q{q * (S + 12)},-60 {q * 96},-110 Q{q * 110},-60 {q * 122},-20 Q{q * 132},12 {q * (S - 2)},34Z', cy), hc, 6) for q in (-1, 1))
        front += E_(-38, cy - 108, 34, 16, '#fff', op=.35, rot=-20) + _locks(cy, hc, ['M-20,-140 Q0,-168 26,-150', 'M8,-142 Q30,-160 48,-142'], 5)
    elif k == 'curly':
        pts = [(-134, -38), (-116, -84), (-76, -122), (-28, -140), (26, -140), (76, -122), (116, -84), (134, -38), (-96, -82), (-48, -106), (6, -112), (58, -104), (100, -76)]
        front = ''.join(C_(x, cy + y, 40, hc, 6) for x, y in pts) + ''.join(C_(x * .96, cy + y + 6, 34, hc) for x, y in pts)
        front += ''.join(P(f'M{x - 15},{cy + y + 2} q4,-20 20,-16 q14,8 0,18', sw=5, stroke=hs) for x, y in pts[1:7] + pts[8:])
    elif k == 'bigcurly':
        pts = [(-178, 44), (-170, -30), (-138, -96), (-84, -142), (-20, -164), (46, -158), (108, -128), (156, -76), (176, -6), (178, 66), (-186, 108), (186, 120), (-160, 156), (158, 162)]
        back = ''.join(C_(x, cy + y, 60, hc, 7) for x, y in pts) + ''.join(C_(x * .93, cy + y * .95, 60, hc) for x, y in pts)
        back += ''.join(P(f'M{x - 24},{cy + y + 4} q4,-30 30,-24 q22,12 2,28 q-14,6 -16,-8', sw=6, stroke=hs) for x, y in pts)
        front = _cap(cy, 'M-152,-16 Q-150,-128 -30,-146 Q90,-156 152,-40 Q120,-70 96,-72 Q92,-96 58,-92 Q40,-112 8,-96 Q-20,-116 -46,-92 Q-78,-102 -96,-72 Q-128,-68 -152,-16Z', hc)
        front += ''.join(C_(x, cy + y, 22, hc, 5) + P(f'M{x - 9},{cy + y} q4,-12 14,-8', sw=4, stroke=hs) for x, y in ((-118, -88), (-66, -120), (-6, -130), (56, -118), (112, -84)))
    elif k == 'bob':
        back = P(Y('M-170,100 Q-190,-70 -108,-132 Q0,-186 108,-132 Q190,-70 170,100 Q150,128 112,118 L-112,118 Q-150,128 -170,100Z', cy), dark(hc, .2), 7)
        front = (_cap(cy, 'M-166,84 Q-184,-90 -80,-144 Q10,-180 100,-138 Q178,-92 166,84 Q146,104 126,88 Q146,10 116,-60 Q40,-50 -18,-112 Q-58,-58 -112,-54 Q-142,10 -126,88 Q-146,104 -166,84Z', hc)
                 + _locks(cy, hs, ['M-6,-146 Q50,-92 112,-80', 'M-36,-140 Q-72,-92 -122,-80', 'M-148,-30 Q-158,24 -148,66', 'M144,-36 Q156,20 144,68', 'M30,-154 Q92,-134 128,-92'], 7))
    elif k == 'bun':
        back = C_(0, cy - 168, 58, hc, 7) + _locks(cy, hs, ['M-34,-176 Q0,-212 36,-182', 'M-36,-158 Q4,-136 38,-164', 'M-16,-190 Q22,-190 18,-168 Q8,-156 -6,-170'], 6)
        front = (_cap(cy, f'M-{S - 2},6 C-{S + 4},-108 -86,-160 0,-156 C86,-160 {S + 4},-108 {S - 2},6 Q120,-58 66,-92 Q24,-108 0,-98 Q-24,-108 -66,-92 Q-120,-58 -{S - 2},6Z', hc)
                 + _locks(cy, hs, ['M-8,-104 Q-70,-134 -134,-40', 'M8,-104 Q70,-134 134,-40', 'M-30,-140 Q-90,-124 -120,-74', 'M30,-140 Q90,-124 120,-74', 'M0,-150 L0,-112'], 5)
                 + _locks(cy, hc, ['M-142,-6 q-10,34 4,56', 'M142,-6 q10,34 -4,56'], 6))
    elif k == 'trancas':
        back = ''.join(''.join(E_(q * (164 + i * 3), cy + 20 + i * 40, 30 - i * 2, 27, hc, 6) for i in range(5)) + C_(q * 176, cy + 222, 16, '#ff5f8f', 5)
                       + P(f'M{q * 176},{cy + 234} q{q * 14},22 {q * 2},38 M{q * 174},{cy + 236} q{-q * 6},20 {-q * 2},34', sw=8, stroke=hc) for q in (-1, 1))
        front = (_cap(cy, f'M-{S},12 C-{S + 4},-110 -84,-162 0,-158 C84,-162 {S + 4},-110 {S},12 Q126,-30 108,-66 Q50,-70 8,-112 Q-30,-66 -108,-66 Q-126,-30 -{S},12Z', hc)
                 + _locks(cy, hs, ['M2,-150 Q-30,-96 -96,-80', 'M14,-148 Q50,-96 112,-78', 'M-60,-142 Q-118,-106 -136,-50', 'M66,-140 Q120,-104 136,-52'], 6)
                 + ''.join(C_(104 + x, cy - 88 + y, 14, '#ffd23f', 4) for x, y in ((0, -16), (16, -4), (10, 15), (-10, 15), (-16, -4))) + C_(104, cy - 88, 12, '#ff7a3a', 4))
    elif k == 'mohawk':
        front = (_fade(cy, hc) + _cap(cy, 'M-52,-98 C-72,-148 -66,-200 -28,-226 Q-8,-212 0,-236 Q18,-214 36,-224 C70,-192 66,-148 52,-98 Q0,-74 -52,-98Z', hc)
                 + _locks(cy, hs, ['M-28,-106 Q-46,-160 -22,-208', 'M0,-104 Q-6,-168 4,-216', 'M28,-106 Q46,-160 30,-204'], 7))
    elif k == 'messi_crianca':
        back = P(Y('M-166,48 Q-182,-104 0,-164 Q182,-104 166,48 Q146,70 128,48 L-128,48 Q-146,70 -166,48Z', cy), dark(hc, .18), 7)
        front = (_cap(cy, 'M-160,42 Q-180,-110 -60,-156 Q40,-190 122,-128 Q172,-84 160,42 Q138,28 136,-18 L120,-52 L100,-28 L86,-58 L58,-32 L44,-62 L12,-34 L-4,-66 L-40,-36 L-54,-66 L-92,-40 L-100,-68 L-132,-30 Q-138,28 -160,42Z', hc)
                 + _locks(cy, hs, ['M20,-152 Q-20,-106 -26,-64', 'M50,-148 Q28,-108 30,-62', 'M80,-136 Q70,-96 78,-64', 'M-14,-152 Q-70,-110 -76,-68', 'M-54,-140 Q-118,-100 -122,-50', 'M108,-112 Q128,-70 140,-30'], 6))
    elif k == 'messi_jovem':
        back = P(Y('M-160,-60 Q-198,30 -176,108 Q-198,128 -168,150 Q-158,176 -128,156 Q-108,172 -100,128 L100,128 Q108,172 128,156 Q158,176 168,150 Q198,128 176,108 Q198,30 160,-60Z', cy), dark(hc, .16), 7)
        back += _locks(cy, hc, ['M-160,40 Q-168,104 -150,146', 'M160,40 Q168,104 150,146'], 10)
        front = (_cap(cy, 'M-158,64 Q-196,-60 -116,-128 Q-44,-192 56,-170 Q150,-146 168,-48 Q178,10 156,68 Q150,96 130,104 Q146,54 132,12 Q142,-30 108,-66 Q104,-30 70,-18 Q84,-46 68,-70 Q40,-30 -14,-28 Q14,-48 14,-72 Q-34,-42 -82,-42 Q-62,-56 -62,-70 Q-96,-64 -116,-34 Q-140,0 -132,44 Q-132,80 -128,104 Q-152,96 -158,64Z', hc)
                 + _locks(cy, hs, ['M-30,-160 Q-100,-136 -140,-40', 'M10,-160 Q-20,-96 -70,-62', 'M42,-158 Q54,-100 14,-44', 'M70,-148 Q112,-116 116,-70', 'M-152,-20 Q-162,30 -148,70', 'M150,-44 Q164,8 148,66', 'M-84,-146 Q-138,-104 -156,-44'], 7)
                 + P(Y('M40,-168 q26,-34 58,-18 q-26,0 -34,22Z', cy), hc, 6))
    elif k == 'messi':
        front = (_fade(cy, hc, 147) +
                 _cap(cy, 'M-134,-44 Q-156,-118 -86,-150 Q-66,-182 -22,-174 Q10,-204 52,-184 Q96,-194 116,-154 Q156,-128 140,-48 Q126,-78 108,-88 Q72,-108 30,-94 Q-22,-80 -60,-100 Q-72,-112 -82,-108 Q-112,-92 -114,-66 Q-126,-64 -134,-44Z', hc)
                 + P(Y('M-72,-104 Q-84,-142 -56,-164', cy), sw=6)
                 + _locks(cy, hs, ['M-52,-108 Q-26,-168 34,-176', 'M-22,-98 Q14,-156 80,-166', 'M14,-96 Q58,-138 118,-134', 'M56,-98 Q94,-116 126,-96', 'M-92,-108 Q-92,-136 -68,-154', 'M-118,-86 Q-128,-112 -112,-130'], 7)
                 + _locks(cy, light(hs, .35), ['M-6,-134 Q20,-164 52,-168', 'M42,-122 Q72,-142 104,-142'], 4))
    elif k == 'ney_crianca':
        front = (_cap(cy, f'M-{S - 4},-22 C-{S},-118 -80,-160 0,-156 C80,-160 {S},-118 {S - 4},-22 Q116,-72 66,-88 Q0,-104 -66,-88 Q-116,-72 -{S - 4},-22Z', hc)
                 + _cap(cy, 'M-44,-100 Q-52,-150 -30,-176 L-14,-160 L-2,-192 L14,-164 L32,-184 Q54,-146 44,-100 Q0,-84 -44,-100Z', hc)
                 + _locks(cy, mix(hs, hc, .35), ['M-24,-118 Q-30,-146 -22,-164', 'M2,-118 Q-2,-154 2,-176', 'M26,-118 Q32,-148 28,-166'], 6)
                 + ''.join(C_(x, cy + y, 2.6, hs, op=.35) for x, y in ((-104, -96), (-82, -112), (-60, -124), (66, -122), (90, -108), (110, -90), (-122, -68), (124, -66))))
    elif k == 'ney_moicano':
        front = (_fade(cy, hc, 137)
                 + _cap(cy, 'M-72,-106 Q-96,-160 -66,-190 L-58,-170 Q-52,-214 -24,-236 L-20,-210 Q-4,-254 20,-258 L16,-226 Q38,-250 56,-236 L48,-212 Q74,-214 80,-190 Q94,-150 70,-108 Q30,-130 -4,-116 Q-40,-104 -72,-106Z', hs)
                 + P(Y('M-72,-106 Q-86,-138 -72,-160 Q-46,-130 -10,-138 Q30,-152 68,-132 L82,-146 Q86,-124 70,-108 Q30,-130 -4,-116 Q-40,-104 -72,-106Z', cy), hc, 6)
                 + _locks(cy, light(hs, .5), ['M-46,-148 Q-48,-190 -28,-214', 'M-8,-148 Q-6,-200 12,-240', 'M30,-150 Q40,-192 46,-214', 'M56,-142 Q66,-166 66,-188'], 6)
                 + _locks(cy, dark(hs, .28), ['M-28,-142 Q-28,-178 -16,-200', 'M14,-152 Q20,-188 26,-208', 'M-58,-136 Q-68,-158 -62,-176'], 5))
    elif k == 'ney_adulto':
        front = (_fade(cy, hc, 137)
                 + _cap(cy, 'M-112,-82 Q-138,-132 -92,-156 Q-84,-208 -26,-200 Q0,-240 56,-222 Q102,-228 106,-190 Q144,-160 118,-82 Q96,-112 64,-110 Q18,-128 -30,-112 Q-80,-116 -112,-82Z', hc)
                 + _locks(cy, hs, ['M-80,-118 Q-76,-176 -18,-190', 'M-46,-122 Q-28,-196 44,-208', 'M-8,-122 Q26,-190 90,-192', 'M32,-122 Q68,-164 112,-154', 'M-100,-116 Q-110,-140 -90,-150'], 9)
                 + _locks(cy, light(hs, .45), ['M-28,-160 Q-4,-198 36,-208', 'M20,-152 Q50,-184 82,-188'], 4))
    elif k == 'cr7':
        front = (_fade(cy, hc, 149)
                 + _cap(cy, 'M-132,-60 Q-142,-132 -84,-156 Q-60,-204 10,-200 Q62,-222 112,-182 Q154,-148 138,-60 Q124,-100 98,-106 Q40,-122 -26,-104 Q-66,-92 -86,-112 Q-112,-108 -132,-60Z', hc)
                 + P(Y('M-82,-108 Q-90,-136 -74,-160', cy), sw=5, stroke=mix(c['skin'], '#ffffff', .15))
                 + _locks(cy, hs, ['M-62,-112 Q-42,-184 40,-190', 'M-32,-112 Q-2,-170 76,-182', 'M2,-116 Q38,-154 112,-162', 'M38,-116 Q80,-134 122,-124', 'M-112,-100 Q-112,-130 -94,-142'], 7)
                 + _locks(cy, '#cfc6e8', ['M-40,-164 Q-6,-188 36,-182', 'M46,-166 Q70,-172 90,-160'], 5, .85))
    elif k == 'cr7_jovem':
        tips = [(-112, -150), (-84, -190), (-46, -206), (-8, -228), (32, -214), (70, -220), (100, -184), (128, -146)]
        d = 'M-136,-52 Q-146,-110 -120,-128 '
        for i, (x, y) in enumerate(tips): d += f'L{x},{y} L{x + 20},{y + 40} '
        front = _fade(cy, hc, 145) + _cap(cy, d + 'Q146,-100 136,-52 Q108,-98 66,-100 Q0,-120 -66,-100 Q-108,-98 -136,-52Z', hc)
        front += ''.join(P(f'M{x},{cy + y} l-8,30 l10,-8 l8,18 l6,-22Z', hs) for x, y in tips)
        front += _locks(cy, light(hs, .35), ['M-78,-118 Q-82,-148 -74,-170', 'M-28,-124 Q-30,-168 -10,-196', 'M22,-124 Q28,-160 44,-190', 'M70,-118 Q84,-146 96,-168'], 5)
    elif k == 'cr7_crianca':
        pts = [(-128, -54), (-104, -98), (-64, -128), (-14, -142), (38, -138), (86, -116), (118, -82), (132, -46), (-74, -90), (-26, -108), (26, -106), (76, -88)]
        front = ''.join(C_(x, cy + y, 34, hc, 6) for x, y in pts) + ''.join(C_(x * .95, cy + y + 5, 30, hc) for x, y in pts)
        front += ''.join(P(f'M{x - 13},{cy + y + 2} q4,-18 18,-14 q12,8 0,16', sw=5, stroke=hs) for x, y in pts)
    elif k == 'ronaldinho':  # cabelo comprido, cacheado e solto até os ombros
        pts = [(-156, -34), (-176, 24), (-184, 86), (-176, 148), (-150, 192), (156, -34), (176, 24), (184, 86), (176, 148), (150, 192), (-120, -90), (120, -90), (-64, -132), (64, -132), (0, -146)]
        back = ''.join(C_(x, cy + y, 42, hc, 6) for x, y in pts) + ''.join(C_(x * .95, cy + y, 37, hc) for x, y in pts)
        back += ''.join(P(f'M{x - 14},{cy + y - 8} q24,6 6,22 q-18,14 4,28', sw=6, stroke=hs) for x, y in pts[1:5] + pts[6:10])
        front = (_cap(cy, 'M-148,-6 Q-156,-132 0,-168 Q156,-132 148,-6 Q128,-70 96,-92 Q40,-122 4,-108 Q-40,-122 -96,-92 Q-128,-70 -148,-6Z', hc)
                 + _locks(cy, hs, ['M-6,-156 Q-80,-146 -132,-60', 'M6,-156 Q80,-146 132,-60', 'M-30,-140 Q-90,-116 -112,-72', 'M30,-140 Q90,-116 112,-72'], 6))
    elif k == 'ronaldo':  # cabeça raspada com o topete meia-lua na frente
        front = (''.join(P(Y(f'M{q * (S - 4)},8 Q{q * (S - 2)},-92 {q * 70},-134 Q0,-156 0,-142 Q{q * 96},-128 {q * (S - 22)},-18Z', cy), hc, op=.22) for q in (-1, 1))
                 + _cap(cy, 'M-70,-118 Q-76,-176 0,-178 Q76,-176 70,-118 Q40,-86 0,-82 Q-40,-86 -70,-118Z', hc)
                 + _locks(cy, hs, ['M-44,-132 q6,-22 20,-30', 'M-8,-112 q4,-34 14,-50', 'M30,-124 q8,-22 16,-32'], 5))
    elif k == 'kaka':  # curto, castanho, penteado de lado
        front = (_fade(cy, hc, S - 2)
                 + _cap(cy, 'M-142,-22 Q-156,-132 -60,-164 Q20,-196 96,-166 Q158,-136 142,-22 Q130,-74 112,-92 Q72,-86 30,-112 Q-10,-78 -70,-86 Q-104,-94 -118,-76 Q-132,-56 -142,-22Z', hc)
                 + _locks(cy, hs, ['M28,-126 Q-20,-108 -86,-112', 'M38,-148 Q-20,-150 -108,-122', 'M50,-164 Q0,-182 -70,-156', 'M48,-124 Q80,-122 116,-106', 'M60,-150 Q104,-148 130,-112'], 7))
    elif k == 'mbappe':  # máquina bem baixa, contorno da testa desenhado a navalha
        front = (_fade(cy, hc, S - 3)
                 + P(Y('M-126,-40 Q-134,-128 -54,-150 Q0,-164 54,-150 Q134,-128 126,-40 L112,-88 Q60,-104 0,-102 Q-60,-104 -112,-88Z', cy), hc, 5, op=.94)
                 + ''.join(C_(x, cy + y, 2.8, hs) for y, xs in ((-138, range(-52, 60, 18)), (-124, range(-86, 94, 18)), (-111, range(-104, 108, 19))) for x in xs))
    elif k == 'pele':  # curto e crespo, arredondado, com risca de lado
        pts = [(-118, -82), (-90, -116), (-54, -134), (-14, -144), (30, -142), (70, -128), (102, -106), (122, -74)]
        front = (_fade(cy, hc, S - 2) + ''.join(C_(x, cy + y, 24, hc, 6) for x, y in pts)
                 + _cap(cy, 'M-138,-40 Q-138,-138 0,-154 Q138,-138 138,-40 Q122,-90 80,-98 Q30,-84 -10,-100 Q-60,-108 -106,-88 Q-130,-70 -138,-40Z', hc)
                 + _locks(cy, hs, ['M-62,-106 Q-74,-132 -66,-152'], 7)
                 + ''.join(P(f'M{x - 8},{cy + y + 4} q8,-14 18,0', sw=4, stroke=hs) for x, y in pts))
    elif k == 'maradona':  # juba preta cacheada, cheia, até a nuca
        pts = [(-160, -30), (-170, 34), (-160, 98), (-132, 138), (160, -30), (170, 34), (160, 98), (132, 138), (-136, -92), (136, -92), (-82, -138), (82, -138), (-22, -162), (32, -160)]
        back = ''.join(C_(x, cy + y, 48, hc, 7) for x, y in pts) + ''.join(C_(x * .95, cy + y, 43, hc) for x, y in pts)
        back += ''.join(P(f'M{x - 18},{cy + y} q4,-24 24,-18 q18,10 0,22', sw=5, stroke=hs) for x, y in pts)
        top = [(-108, -96), (-66, -122), (-18, -132), (32, -130), (80, -116), (116, -88)]
        front = (''.join(C_(x, cy + y, 34, hc, 6) for x, y in top) + ''.join(C_(x * .96, cy + y - 6, 30, hc) for x, y in top)
                 + _cap(cy, 'M-146,-20 Q-150,-130 0,-150 Q150,-130 146,-20 Q124,-78 92,-86 Q60,-74 30,-94 Q0,-74 -34,-94 Q-62,-74 -94,-86 Q-126,-76 -146,-20Z', hc)
                 + ''.join(P(f'M{x - 14},{cy + y + 4} q4,-20 20,-14 q14,8 0,18', sw=5, stroke=hs) for x, y in top))
    elif k == 'liso_longo':  # liso, comprido até o pescoço, repartido ao meio (Maldini, Pirlo)
        back = P(Y(f'M-{S + 8},-60 Q-{S + 34},60 -{S + 6},152 Q-124,166 -96,132 L96,132 Q124,166 {S + 6},152 Q{S + 34},60 {S + 8},-60Z', cy), dark(hc, .16), 7)
        front = (_cap(cy, f'M-{S},40 C-{S + 12},-120 -88,-166 0,-160 C88,-166 {S + 12},-120 {S},40 Q126,-20 108,-64 Q58,-70 6,-116 Q-48,-68 -108,-64 Q-126,-20 -{S},40Z', hc)
                 + _locks(cy, hs, ['M-2,-150 Q-60,-132 -118,-62', 'M8,-150 Q66,-132 120,-62', 'M-132,-40 Q-150,30 -142,104', 'M132,-40 Q150,30 142,104'], 6))
    elif k == 'entradas':  # raspado em volta, calvo no alto (Zidane)
        front = (''.join(P(Y(f'M{q * (S - 2)},30 Q{q * (S + 6)},-70 {q * 88},-118 Q{q * 100},-60 {q * (S - 18)},-26 Q{q * (S - 8)},6 {q * (S - 2)},30Z', cy), hc, 5, op=.92) for q in (-1, 1))
                 + E_(-34, cy - 112, 40, 18, '#fff', op=.3, rot=-20) + ''.join(C_(x, cy + y, 2.6, hc, op=.6) for x, y in ((-30, -138), (-8, -146), (16, -140), (34, -132), (2, -128))))
    elif k == 'franja':  # franja lisa caída na testa (Pedri, Gavi, De Jong)
        front = (_fade(cy, hc, S - 2)
                 + _cap(cy, f'M-{S - 2},-14 Q-{S + 6},-140 0,-166 Q{S + 6},-140 {S - 2},-14 L122,-62 L104,-40 L84,-76 L56,-48 L34,-80 L4,-52 L-20,-84 L-52,-56 L-76,-86 L-104,-52 L-122,-70Z', hc)
                 + _locks(cy, hs, ['M-20,-150 Q-70,-120 -84,-84', 'M20,-152 Q-10,-116 -22,-84', 'M62,-142 Q40,-110 36,-80', 'M100,-116 Q84,-96 84,-74'], 6))
    elif k == 'topete':  # laterais baixas e topete penteado pra cima (Lewandowski, Buffon)
        front = (_fade(cy, hc, S - 2)
                 + _cap(cy, 'M-110,-88 Q-128,-148 -62,-170 Q-10,-214 56,-196 Q128,-182 112,-88 Q70,-116 20,-108 Q-50,-98 -110,-88Z', hc)
                 + _locks(cy, hs, ['M-70,-108 Q-50,-170 24,-184', 'M-26,-112 Q4,-172 72,-176', 'M22,-114 Q56,-154 102,-142'], 7))
    else:  # estilo extra registrado por um projeto via flat2d._hair
        front = F._hair(k, hc, cy)
    return back, front

# ------------------------------------------------------------------ rosto
def _brows(c, face, cy, hc):
    st = c.get('sobr', 'normal'); col = c.get('sobr_c') or dark(hc, .2 if st != 'angulada' else .05)
    lift = {'surprise': -14, 'laugh': -6, 'panico': -20, 'extase': -12}.get(face, 0); tilt = {'worried': 12, 'angry': -14, 'furia': -20, 'panico': 18}.get(face, 0)
    out = ''
    for q in (-1, 1):
        y = cy - 32 + lift + ((-22 if q > 0 else 6) if face == 'safado' else 0)
        xi, xo = q * 20, q * 88
        yi, yo = y - tilt, y + tilt * .3
        if st == 'reta':       d = f'M{xi},{yi - 5} Q{q * 52},{y - 14} {xo},{yo} L{q * 86},{yo + 9} Q{q * 52},{y + 3} {xi},{yi + 8}Z'
        elif st == 'fina':     d = f'M{xi},{yi - 2} Q{q * 56},{y - 26} {xo},{yo - 2} Q{q * 56},{y - 15} {xi},{yi + 7}Z'
        elif st == 'angulada': d = f'M{xi},{yi - 2} L{q * 62},{y - 22} L{q * 92},{yo - 6} L{q * 60},{y - 11} L{xi},{yi + 10}Z'
        elif st == 'grossa':   d = f'M{xi},{yi - 8} Q{q * 54},{y - 28} {xo},{yo} Q{q * 54},{y - 4} {xi},{yi + 10}Z'
        else:                  d = f'M{xi},{yi - 3} Q{q * 54},{y - 22} {xo},{yo} Q{q * 54},{y - 11} {xi},{yi + 6}Z'
        out += P(d, col, 3, stroke=col)
        out += ''.join(P(f'M{q * (28 + n * 13)},{y - 2 - (6 if n in (2, 3) else 0) + (tilt * -.4 if n < 2 else 0):.0f} l{q * 9},{-7 if n < 3 else -3}', sw=2.4, stroke=light(col, .3) if n % 2 else dark(col, .5), op=.75) for n in range(5))
    return out

def _eyes(c, cid, face, cy, sk):
    ey = cy + 6; iris = c.get('iris', '#5a3a22'); lash = c.get('cilios'); peq = c.get('quem') == 'messi'
    out = ''
    for q in (-1, 1):
        x = q * 53
        if face in ('laugh', 'sleepy', 'extase') or (face == 'safado' and q < 0):
            d = f'M{x - 25},{ey + 6} Q{x},{ey - 18} {x + 25},{ey + 6}' if face != 'sleepy' else f'M{x - 24},{ey + 2} Q{x},{ey + 14} {x + 24},{ey + 2}'
            out += P(d, sw=9)
            if lash or face == 'safado': out += P(f'M{x + q * 25},{ey + 5} l{q * 10},-6', sw=5)
            continue
        rx, ry = (25, 17) if peq else (27, 20)
        if face in ('surprise', 'creepy', 'panico'): rx, ry = 29, 27
        out += P(f'M{x - rx - 3},{ey - 4} Q{x},{ey - ry - 24} {x + rx + 3},{ey - 4} Q{x},{ey - ry + 2} {x - rx - 3},{ey - 4}Z', dark(sk, .22), op=.55)
        out += E_(x, ey, rx, ry, '#ffffff', 4) + P(f'M{x - rx + 3},{ey - 5} Q{x},{ey - ry - 3} {x + rx - 3},{ey - 5} Q{x},{ey - ry + 11} {x - rx + 3},{ey - 5}Z', '#8a90b8', op=.45)
        r = 8 if face in ('creepy', 'panico', 'furia') else (14 if ry >= 20 else 13)
        out += C_(x - q * 3, ey + 1, r, iris, 3, dark(iris, .4)) + ''.join(P(f'M{x - q * 3 + r * .5 * math.cos(a):.1f},{ey + 1 + r * .5 * math.sin(a):.1f} L{x - q * 3 + r * .86 * math.cos(a):.1f},{ey + 1 + r * .86 * math.sin(a):.1f}', sw=1.8, stroke=light(iris, .45), op=.8) for a in (.5, 1.1, 1.7, 2.3, 2.9, 3.6)) + C_(x - q * 3, ey + 1, r * .5, '#140c14') + C_(x - q * 3 + 5, ey - 5, 4.6, '#fff') + C_(x - q * 3 - 5, ey + 6, 2.2, '#fff')
        if face in ('safado', 'bico'):  # pálpebra meio fechada (olhar de quem se acha)
            out += P(f'M{x - rx - 2},{ey - 2} Q{x},{ey - ry - 9} {x + rx + 2},{ey - 2} L{x + rx + 1},{ey - 6} Q{x},{ey - 4} {x - rx - 1},{ey - 6}Z', dark(sk, .1), 6)
        # pálpebra de cima, linha d'água e (sorrindo) bochecha empurrando o olho
        out += P(f'M{x - rx - 2},{ey - 2} Q{x},{ey - ry - 9} {x + rx + 2},{ey - 2}', sw=8 if not lash else 10)
        out += P(f'M{x - rx + 4},{ey - ry - 10} Q{x},{ey - ry - 20} {x + rx - 4},{ey - ry - 10}', sw=4, stroke=dark(sk, .3), op=.7)
        if face == 'happy':
            out += P(f'M{x - rx - 2},{ey + ry + 2} Q{x},{ey + ry - 16} {x + rx + 2},{ey + ry + 2} Q{x},{ey + ry + 6} {x - rx - 2},{ey + ry + 2}Z', sk)
            out += P(f'M{x - rx + 2},{ey + ry - 3} Q{x},{ey + ry - 16} {x + rx - 2},{ey + ry - 3}', sw=4)
        else:
            out += P(f'M{x - rx + 5},{ey + ry - 1} Q{x},{ey + ry + 5} {x + rx - 5},{ey + ry - 1}', sw=3, stroke=dark(sk, .35), op=.8)
        if lash:
            out += P(f'M{x + q * rx},{ey - 4} l{q * 13},-8 M{x + q * (rx - 7)},{ey - 13} l{q * 9},-11', sw=5)
    return f'<g id="{cid}-eyes">{out}</g>'

def _nose(c, cy, sk):
    n = c.get('nariz', 'normal'); col = dark(sk, .42); sh = dark(sk, .16); hi = light(sk, .3)
    if n == 'messi':
        return (P(Y('M8,6 Q14,34 24,48 Q34,60 20,66 Q0,70 -16,64 Q-6,56 4,50Z', cy), sh, op=.55) + P(Y('M6,4 Q10,30 20,46 Q34,62 16,66 Q4,72 -8,64', cy), sw=6, stroke=col)
                + P(Y('M-10,62 Q-26,62 -22,48 M20,64 Q30,60 28,50', cy), sw=5, stroke=col) + E_(4, cy + 52, 6, 9, hi, op=.8))
    if n == 'reto':
        return (P(Y('M7,-2 L16,48 Q26,62 6,64 L18,46Z', cy), sh, op=.6) + P(Y('M9,-4 Q13,26 17,44', cy), sw=5, stroke=col)
                + P(Y('M-22,52 Q-28,66 -10,64 Q0,72 12,64 Q28,66 22,52', cy), sw=6, stroke=col) + P(Y('M-3,8 L1,44', cy), sw=5, stroke=hi, op=.7))
    if n == 'largo':
        return (E_(10, cy + 52, 22, 13, sh, op=.45) + P(Y('M7,22 Q10,40 18,48', cy), sw=5, stroke=col) + P(Y('M-24,46 Q-38,66 -14,64 Q0,74 16,64 Q40,66 26,46', cy), sw=6, stroke=col)
                + E_(-13, cy + 62, 5, 3, col) + E_(14, cy + 62, 5, 3, col) + E_(-2, cy + 48, 7, 6, hi, op=.7))
    if n == 'botao':
        return (E_(3, cy + 46, 19, 14, sh, op=.4) + P(Y('M-16,48 Q-6,64 8,60 Q22,58 18,44', cy), sw=6, stroke=col) + E_(-2, cy + 44, 6, 5, hi, op=.8))
    return (P(Y('M6,18 Q14,42 22,50 Q28,64 6,62 Q-8,66 -16,56', cy), sw=6, stroke=col) + E_(4, cy + 50, 6, 7, hi, op=.6))

def _beard(c, cy, sk):
    b = c.get('barba'); g = c.get('bigode') or (b in ('cheia', 'cavanhaque'))
    col = c.get('bc') or dark(c['hc'], .05); hs = c.get('bs') or light(col, .25)
    s, jx, jy, ch, qy = ROSTOS[c.get('rosto', 'redondo')]
    out = ''
    if b == 'cheia':
        d = (f'M{-s + 2},6 C{-s},56 {-jx - 16},{jy - 16} {-jx},{jy + 4} C{-jx + 22},{jy + 34} {-ch - 24},{qy + 10} {-ch},{qy + 12} Q0,{qy + 24} {ch},{qy + 12} '
             f'C{ch + 24},{qy + 10} {jx - 22},{jy + 34} {jx},{jy + 4} C{jx + 16},{jy - 16} {s},56 {s - 2},6 '
             f'L{s - 22},16 Q{s - 34},62 84,70 Q62,52 30,56 Q0,48 -30,56 Q-62,52 -84,70 Q{-s + 34},62 {-s + 22},16Z')
        out += P(Y(d, cy), col, 6)
        out += E_(0, cy + 90, 46, 27, sk)
        pts = [(-118, 66), (-104, 92), (-86, 112), (-66, 126), (-40, 136), (-14, 142), (14, 142), (40, 136), (66, 126), (86, 112), (104, 92), (118, 66), (-90, 82), (-62, 102), (62, 102), (90, 82), (-32, 120), (0, 126), (32, 120), (-130, 36), (130, 36)]
        out += ''.join(P(f'M{x},{cy + y - 8} q{3 if x > 0 else -3},7 {1 if x > 0 else -1},15', sw=4, stroke=hs) for x, y in pts)
    elif b == 'cavanhaque':
        out += P(Y(f'M-36,108 Q0,96 36,108 Q42,134 22,{qy + 4} Q0,{qy + 18} -22,{qy + 4} Q-42,134 -36,108Z', cy), col, 4, op=.95)
        out += P(Y(f'M{-jx},{jy - 6} Q{-ch - 30},{qy - 4} {-ch},{qy - 4} Q0,{qy + 2} {ch},{qy - 4} Q{ch + 30},{qy - 4} {jx},{jy - 6}', cy), sw=7, stroke=col, op=.5)
        out += ''.join(P(f'M{x},{cy + y} l0,9', sw=3, stroke=hs, op=.7) for x, y in ((-18, 118), (0, 124), (18, 118), (-8, 134), (10, 134)))
    elif b == 'rala':
        out += P(Y(f'M{-jx + 4},50 Q{-jx + 16},{jy} {-ch},{qy - 4} Q0,{qy + 4} {ch},{qy - 4} Q{jx - 16},{jy} {jx - 4},50 Q{jx - 34},92 40,104 Q0,96 -40,104 Q{-jx + 34},92 {-jx + 4},50Z', cy), col, op=.2)
        out += ''.join(P(f'M{x + (y * 7 + x * 3) % 11 - 5},{cy + y + (x * 5 + y) % 9 - 4} l{1 if x > 0 else -1},5', sw=2.6, stroke=col, op=.7) for y in range(64, int(qy) - 4, 11) for x in range(-int(jx) + 18, int(jx) - 8, 13) if (abs(x) > 50 or y > 108) and abs(x) < jx - (y - 60) * .55)
    if g:
        w = 62 if b == 'cheia' else 44; t = 14 if (b == 'cheia' or c.get('bigode') is True) else 7
        out += P(Y(f'M0,61 Q22,52 {w - 14},66 Q{w},76 {w},84 Q{w - 24},{68 + t} 0,{66 + t / 2} Q{-w + 24},{68 + t} {-w},84 Q{-w},76 {-w + 14},66 Q-22,52 0,61Z', cy), col, 4 if t > 8 else 2)
    return out

def _mouth(c, cid, face, cy, sk):
    my = cy + 86; boca = c.get('boca', 'normal'); lip = mix(sk, '#b23a4a', .5)
    if c.get('batom'): lip = c['batom']
    teeth = lambda w, y, h: P(f'M{-w},{y} Q0,{y + 5} {w},{y} L{w - 7},{y + h} Q0,{y + h + 9} {-w + 7},{y + h}Z', '#fffdf6', 3, stroke=dark(sk, .3))
    def aberta(w, depth, y):
        return (P(f'M{-w},{y} Q0,{y + 8} {w},{y} Q{w * .72},{y + depth} 0,{y + depth} Q{-w * .72},{y + depth} {-w},{y}Z', '#6e2233', 6)
                + teeth(w - 9, y + 3, 11) + P(f'M{-w * .46},{y + depth - 9} Q0,{y + depth - 27} {w * .46},{y + depth - 9} Q0,{y + depth - 1} {-w * .46},{y + depth - 9}Z', '#ea6f82'))
    lower = lambda w, y: P(f'M{-w},{y} Q0,{y + 12} {w},{y}', sw=6, stroke=lip)
    smile = P(f'M-36,{my - 4} Q0,{my + 20} 36,{my - 4}', sw=7) + lower(18, my + 16) + P(f'M-42,{my - 10} q4,6 9,8 M42,{my - 10} q-4,6 -9,8', sw=4)
    timida = P(f'M-34,{my - 2} Q-4,{my + 16} 34,{my - 7}', sw=7) + lower(16, my + 15) + P(f'M36,{my - 14} q5,6 1,14', sw=4)
    biq = (P(f'M-4,{my - 12} C14,{my - 24} 34,{my - 8} 20,{my + 3} C36,{my + 14} 16,{my + 30} -4,{my + 18} C-20,{my + 14} -20,{my - 8} -4,{my - 12}Z', mix(lip, '#e8304a', .55), 6)
           + P(f'M-8,{my + 3} Q6,{my + 6} 20,{my + 3}', sw=4) + P(f'M-6,{my - 6} q8,-5 14,0', sw=4, stroke='#fff', op=.8))
    mordida = (P(f'M-40,{my - 2} Q4,{my + 30} 46,{my - 16} Q10,{my + 2} -40,{my - 2}Z', '#6e2233', 6) + P(f'M-18,{my + 3} Q8,{my + 8} 30,{my - 5} L24,{my + 7} Q6,{my + 16} -12,{my + 12}Z', '#fffdf6', 3)
               + P(f'M-14,{my + 15} Q8,{my + 26} 30,{my + 6}', sw=10, stroke=mix(lip, '#e8304a', .4)) + P(f'M46,{my - 24} q8,8 2,18', sw=4))
    dentes = (f'<rect x="-46" y="{my - 14}" width="92" height="38" rx="15" fill="#fffdf6" stroke="{OL}" stroke-width="7"/>' + P(f'M-44,{my + 5} H44 M-22,{my - 12} V{my + 22} M0,{my - 12} V{my + 22} M22,{my - 12} V{my + 22}', sw=3))
    lingua = aberta(54, 46, my - 14) + P(f'M-20,{my + 20} Q-24,{my + 62} 4,{my + 60} Q30,{my + 58} 24,{my + 18} Q0,{my + 30} -20,{my + 20}Z', '#ea6f82', 6) + P(f'M2,{my + 28} v20', sw=4, stroke='#c4485e')
    tremida = P(f'M-38,{my + 6} q10,-22 20,-4 q9,16 18,-2 q9,-18 19,0 q9,18 19,0 q-4,30 -38,28 q-32,0 -38,-22Z', '#6e2233', 6)
    closed = {
        'bico': biq, 'safado': mordida, 'furia': dentes, 'extase': lingua, 'panico': tremida,
        'happy': aberta(50, 36, my - 10) if boca == 'sorrisao' else (timida if boca == 'timida' else aberta(40, 30, my - 8)),
        'laugh': aberta(56, 50, my - 14),
        'surprise': E_(0, my + 6, 23, 29, '#6e2233', 6) + E_(0, my + 22, 13, 8, '#ea6f82'),
        'worried': P(f'M-32,{my + 8} Q-16,{my - 7} 0,{my + 5} Q16,{my + 17} 32,{my + 1}', sw=7) + lower(14, my + 17),
        'sleepy': P(f'M-22,{my + 4} Q0,{my + 8} 22,{my + 4}', sw=7),
        'angry': P(f'M-32,{my + 14} Q0,{my - 8} 32,{my + 14}', sw=7),
        'creepy': aberta(62, 36, my - 12),
    }.get(face, timida if boca == 'timida' else (smile if boca != 'sorrisao' else aberta(42, 24, my - 6)))
    opn = aberta(36, 34, my - 8)
    if boca == 'dentuco' and face != 'surprise':  # dentes da frente grandes (Ronaldinho)
        inc = ''.join(f'<rect x="{x}" y="{my - 4}" width="21" height="27" rx="6" fill="#fffdf6" stroke="{OL}" stroke-width="4"/>' for x in (-21, 0))
        closed += inc; opn += inc
    if boca == 'janelinha' and face != 'surprise':  # sorriso aberto com o vão entre os dentes (Ronaldo)
        if face in ('happy', 'laugh'): closed = aberta(52, 40 if face == 'happy' else 50, my - 12)
        vao = P(f'M0,{my - 9} v18', sw=7, stroke='#6e2233')
        if face in ('happy', 'laugh'): closed += vao
        opn += vao
    return f'<g id="{cid}-mc">{closed}</g><g id="{cid}-mo" style="opacity:0">{opn}</g>'

def _planos(c, expr, cy, sk):
    """volume do rosto em dois tons: sombra da franja, órbita, maçã, lado do nariz, sulco e queixo"""
    s, jx, jy, ch, qy = ROSTOS[c.get('rosto', 'redondo')]; d1, d2, hi = dark(sk, .3), dark(sk, .42), light(sk, .42); crianca = c.get('rosto') == 'crianca'
    o = P(Y(f'M{-s + 6},-40 Q-90,-84 0,-84 Q90,-84 {s - 6},-40 Q92,-62 0,-60 Q-92,-62 {-s + 6},-40Z', cy), d1, op=.3)                              # sombra do cabelo na testa
    o += P(Y(f'M{s - 4},-30 Q{s - 34},20 {s - 46},58 Q{jx - 26},{jy} {ch - 6},{qy - 2} L{jx},{jy + 6} L{s + 6},30Z', cy), d1, op=.34)                 # lateral em sombra
    o += P(Y(f'M{-s + 14},-26 Q{-s + 10},34 {-jx + 12},{jy - 12}', cy), sw=8, stroke=hi, op=.55) + P(Y(f'M{-s + 26},-46 q6,-16 18,-24', cy), sw=6, stroke=hi, op=.5)
    o += P(Y('M20,6 Q32,34 40,60 Q30,72 14,72 Q26,44 20,6Z', cy), d1, op=.28)                                                                       # sombra do nariz
    if not crianca:
        o += P(Y('M-42,60 Q-58,74 -60,94 M42,60 Q58,74 60,94', cy), sw=4, stroke=d2, op=.5)
        o += P(Y(f'M{-jx + 6},62 q14,14 30,16 M{jx - 6},62 q-14,14 -30,16', cy), sw=4, stroke=d2, op=.3)
        o += P(Y(f'M-15,{qy - 16} q15,-9 30,0', cy), sw=4, stroke=d2, op=.6) + E_(-4, cy + qy - 6, 15, 5, hi, op=.45)
        o += P(Y('M-26,-58 q26,-7 52,0', cy), sw=3, stroke=d2, op=.32)
    o += P(Y('M-80,38 q-12,2 -20,-5 M80,38 q12,2 20,-5', cy), sw=3, stroke=d2, op=.4) + E_(-88, cy + 30, 20, 7, hi, op=.38, rot=-14) + E_(82, cy + 30, 15, 5, hi, op=.25, rot=14)
    return o

def face(c, cid, expr, cy, sk):
    out = _planos(c, expr, cy, sk) + _beard(c, cy, sk)
    out += E_(-93, cy + 46, 27, 16, '#ff6a7a', op=.28) + E_(93, cy + 46, 27, 16, '#ff6a7a', op=.28)
    if c.get('sardas'): out += ''.join(C_(q * x, cy + y, 3, dark(sk, .35), op=.8) for q in (-1, 1) for x, y in ((72, 38), (90, 34), (104, 46), (84, 52), (64, 48)))
    if c.get('rugas'):
        w = dark(sk, .3)
        out += ''.join(P(f'M{q * 88},{cy - 2} l{q * 17},-7 M{q * 88},{cy + 12} l{q * 17},4 M{q * 30},{cy + 40} Q{q * 58},{cy + 58} {q * 56},{cy + 92} M{q * 28},{cy + 36} q{q * 24},10 {q * 46},0', sw=4, stroke=w, op=.75) for q in (-1, 1))
        out += P(f'M-44,{cy - 70} q44,-10 88,0 M-34,{cy - 54} q34,-8 68,0', sw=4, stroke=w, op=.7)
    out += _eyes(c, cid, expr, cy, sk) + _brows(c, expr, cy, c.get('sobr_h') or c['hc'])
    out += _nose(c, cy, sk) + _mouth(c, cid, expr, cy, sk)
    if c.get('rosto') == 'cr7': out += P(Y('M0,138 q-2,8 0,13', cy), sw=4, stroke=dark(sk, .35))
    if c.get('glasses'):
        ey = cy + 6
        out += ''.join(f'<rect x="{q * 53 - 39}" y="{ey - 32}" width="78" height="66" rx="28" fill="#ffffff" fill-opacity=".14" stroke="{c.get("oculos", "#5a2a5a")}" stroke-width="8"/>'
                       + P(f'M{q * 53 - 24},{ey - 18} l16,-8', sw=5, stroke='#fff', op=.85) for q in (-1, 1))
        out += P(f'M-14,{ey - 6} Q0,{ey - 16} 14,{ey - 6} M-92,{ey - 4} L-150,{ey - 8} M92,{ey - 4} L150,{ey - 8}', sw=7, stroke=c.get('oculos', '#5a2a5a'))
    return out

def ears(c, cy, sk):
    s = ROSTOS[c.get('rosto', 'redondo')][0]
    abano = 8 if c.get('quem') in ('messi', 'neymar') or c.get('rosto') == 'crianca' else 2
    out = ''
    for q in (-1, 1):
        x = q * (s - 6 + abano)
        out += E_(x, cy + 24, 26, 33, sk, 7, rot=q * 10) + P(f'M{x + q * 2},{cy + 6} q{q * 18},12 {q * 4},32 q{-q * 8},8 {-q * 10},-2', sw=5, stroke=dark(sk, .35))
        b = c.get('brinco') or ('ouro' if c.get('earrings') else None)
        if b:
            bx, byy = x + q * 4, cy + 56
            if b == 'brilhante': out += P(f'M{bx},{byy - 13} L{bx + 12},{byy} L{bx},{byy + 13} L{bx - 12},{byy}Z', '#eafcff', 4) + P(f'M{bx + q * 16},{byy - 15} v14 M{bx + q * 9},{byy - 8} h14', sw=3, stroke='#fff')
            elif b == 'argola': out += f'<circle cx="{bx}" cy="{byy + 16}" r="24" fill="none" stroke="{OL}" stroke-width="12"/><circle cx="{bx}" cy="{byy + 16}" r="24" fill="none" stroke="#ffd23f" stroke-width="6"/>'
            elif b == 'perola': out += C_(bx, byy + 4, 13, '#fbf7ee', 4) + C_(bx - 4, byy, 4, '#fff')
            else: out += C_(bx, byy + 4, 13, '#ffd23f', 4) + C_(bx - 4, byy, 4, '#fff6c8')
    return out

# ------------------------------------------------------------------ corpo
def _limb(pts, col, w):
    d = 'M' + ' L'.join(f'{x:.0f},{y:.0f}' for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{w + 12}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def taper(pts, ws, col, sw=8, fim=True):
    """membro com largura variável (músculo e afinamento)"""
    L, Rr = [], []; n = len(pts)
    for i, ((x, y), w) in enumerate(zip(pts, ws)):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; t = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / t, (b[0] - a[0]) / t; L.append((x + nx * w / 2, y + ny * w / 2)); Rr.append((x - nx * w / 2, y - ny * w / 2))
    f = lambda q: ' '.join(f'Q{q[i][0]:.1f},{q[i][1]:.1f} {(q[i][0] + q[i + 1][0]) / 2:.1f},{(q[i][1] + q[i + 1][1]) / 2:.1f}' for i in range(1, n - 1)) + f' L{q[-1][0]:.1f},{q[-1][1]:.1f}'
    r0, r1 = ws[0] / 2, ws[-1] / 2; B = Rr[::-1]
    d = f'M{L[0][0]:.1f},{L[0][1]:.1f} {f(L)} A{r1:.1f},{r1:.1f} 0 0 0 {B[0][0]:.1f},{B[0][1]:.1f} {f(B)} A{r0:.1f},{r0:.1f} 0 0 0 {L[0][0]:.1f},{L[0][1]:.1f}Z'
    return P(d, col, sw), d

def _hand(p0, p1, sk, aberta=False):
    x, y = p1; a = math.degrees(math.atan2(y - p0[1], x - p0[0])) - 90
    q = 1 if x > 0 else -1; so, hi = dark(sk, .3), light(sk, .35)
    if aberta:
        g = ''.join(f'<g transform="rotate({r} {dx} 14)">{P(f"M{dx - 7},10 V{l} q7,11 14,0 V10Z", sk, 6)}{P(f"M{dx - 3},{l - 3} h6", sw=2.4, stroke=so)}</g>' for dx, l, r in ((-18, 40, 15), (-6, 49, 5), (6, 49, -5), (18, 41, -15)))
        g += f'<g transform="rotate({q * 58} {-q * 18} 2)">' + P(f'M{-q * 18 - 8},2 v28 q8,10 16,0 v-28Z', sk, 6) + '</g>'
        g += P('M-25,-10 Q-29,18 -19,26 Q0,31 19,26 Q29,18 25,-10 Q0,-23 -25,-10Z', sk, 6) + P('M-22,18 Q0,26 22,18 L20,8 Q0,16 -20,8Z', sk) + P('M-13,2 q12,10 26,3 M-10,12 q10,6 20,1', sw=3, stroke=so, op=.8)
    else:
        g = E_(-q * 23, 2, 10, 18, sk, 6, rot=q * 34) + P('M-23,-12 C-29,14 -23,30 -20,34 Q-14,43 -8,36 Q-2,45 4,37 Q11,44 16,34 Q28,20 23,-12 Q0,-24 -23,-12Z', sk, 6)
        g += P('M-9,34 L-8,15 M3,36 L3,15 M14,32 L12,16', sw=3.4) + P('M-15,10 q4,-5 8,0 M-3,9 q4,-5 8,0 M8,11 q4,-4 7,0', sw=2.6, stroke=so) + P(f'M{-q * 20},-6 q{-q * 5},6 {-q * 4},14', sw=3, stroke=hi, op=.7)
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f})">{g}</g>'

ABERTAS = ('up', 'wave', 'cheer', 'shrug', 'run', 'point')
def arm(c, side, x0, pts, sk, shirt, aberta=False):
    """braço: manga com barra e dobras, bíceps, cotovelo, antebraço que afina no pulso, mão com dedos"""
    roupa = c.get('roupa', 'camiseta'); p0 = (x0, -392); p1, p2 = pts
    k = x0 / (92 if x0 > 0 else -92); p1 = (p1[0] + (x0 - (92 if x0 > 0 else -92)) * .7, p1[1])
    longa = roupa in ('terno', 'manga')
    lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    w = 38 if c.get('larg', 1) >= 1.05 else (31 if c.get('larg', 1) < .9 else 35); base = shirt if longa else sk
    pt = [p0, lerp(p0, p1, .5), p1, lerp(p1, p2, .3), lerp(p1, p2, .7), p2]
    out, d = taper(pt, [w, w + 4, w - 2, w + 2, w - 5, w - 11] if not longa else [w + 6, w + 7, w + 4, w + 3, w, w - 2], base); i = uid('br')
    med = lambda q: ' L'.join(f'{x:.0f},{y:.0f}' for x, y in q)
    out += (f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})"><g transform="translate(9 6)">' + P('M' + med(pt), sw=w * .42, stroke=dark(base, .45), op=.3) + '</g><g transform="translate(-9 -7)">'
            + P('M' + med(pt), sw=5, stroke=light(base, .45), op=.55) + '</g>' + P(f'M{p1[0] - 9:.0f},{p1[1] - 5:.0f} q9,9 18,1', sw=3.6, stroke=dark(base, .42), op=.75) + '</g>')
    lado = 'd' if x0 < 0 else 'e'  # o braço direito do personagem fica à esquerda da tela
    if lado in c.get('tattoo', ()) and not longa:
        t = []
        for n, u in enumerate((.04, .16, .28, .4, .52, .64, .76)):
            x, y = lerp(p1, p2, u); t.append(P(f'M{x - 12:.0f},{y - 3:.0f} q9,-11 21,-1 q-3,13 -14,8 M{x - 6:.0f},{y + 6:.0f} q8,5 14,-2', sw=3.4, stroke='#2f5560') + C_(x + (8 if n % 2 else -8), y + 8, 3, '#2f5560'))
        a, b = lerp(p1, p2, 0), lerp(p1, p2, .78)
        out += f'<g clip-path="url(#{i})">' + P(f'M{a[0]:.0f},{a[1]:.0f} L{b[0]:.0f},{b[1]:.0f}', sw=w, stroke='#3a6a78', op=.3) + ''.join(t) + '</g>'
    if not longa:
        fim = lerp(p0, p1, .84); ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])); comp = math.hypot(fim[0] - p0[0], fim[1] - p0[1]); m0, m1 = w / 2 + 5, w / 2 + 9; trim = c.get('trim') or light(shirt, .4)
        so = dark(shirt, .34) if shirt not in ('#1d1a26', '#2a2a3a', '#22202e') else '#565072'
        g = P(f'M-4,{-m0} Q{comp * .5:.0f},{-m0 - 5} {comp:.0f},{-m1} Q{comp + 7:.0f},0 {comp:.0f},{m1} Q{comp * .5:.0f},{m0 + 3} -4,{m0} Q-{m0 + 4},0 -4,{-m0}Z', shirt, 8)
        g += P(f'M{comp - 15:.0f},{-m1 + 2} Q{comp - 8:.0f},0 {comp - 15:.0f},{m1 - 2} L{comp - 3:.0f},{m1 - 2} Q{comp + 4:.0f},0 {comp - 3:.0f},{-m1 + 2}Z', trim) + P(f'M{comp - 20:.0f},{-m1 + 5} Q{comp - 13:.0f},0 {comp - 20:.0f},{m1 - 5}', sw=2.6, stroke=so, op=.9, extra='stroke-dasharray="6 5"')
        g += P(f'M6,{-m0 + 6} q14,8 26,4 M{comp * .34:.0f},{m0 - 5} q14,-12 26,-10 M{comp * .22:.0f},{m0 - 12} q10,-6 18,-5', sw=4, stroke=so, op=.75)
        out += f'<g transform="translate({p0[0]:.0f} {p0[1]}) rotate({ang:.0f})">{g}</g>'
        if c.get('capitao') and lado == 'e':                                     # braçadeira de capitão
            z = lerp(p0, p1, .5); out += f'<g transform="translate({z[0]:.0f} {z[1]:.0f}) rotate({ang:.0f})">' + P(f'M-11,{-m1 - 1} Q-6,0 -11,{m1 + 1} L11,{m1 + 1} Q16,0 11,{-m1 - 1}Z', '#fff4d6' if shirt != '#f4f0e8' else '#e8483a', 6) + P('M2,-7 q-7,7 0,14', sw=4, stroke='#c4182c') + '</g>'
    else:
        a, b = lerp(p1, p2, .78), lerp(p1, p2, .9)
        out += f'<path d="M{a[0]:.0f},{a[1]:.0f} L{b[0]:.0f},{b[1]:.0f}" stroke="#f4f0e8" stroke-width="{w}" fill="none"/>'
    return out + _hand(p1, p2, sk, aberta)

def legs(c, sk):
    w = c.get('larg', 1); roupa = c.get('roupa', 'camiseta'); pants = c['pants']; shoe = c['shoe']; out = ''
    sola = dark(shoe, .45) if shoe != '#ffffff' else '#9aa0b8'
    todas = []
    for q in (-1, 1):
        if out: todas.append(out); out = ''
        x = q * 43 * min(1.04, max(.9, w))
        if roupa == 'uni' and c.get('descalco'):
            out += _limb([(x, -190), (x, -14)], sk, 34) + P(f'M{x - 9},-112 q9,6 18,0', sw=4, stroke=dark(sk, .35))
        elif roupa == 'uni':
            meia = c.get('meia') or c['shirt']
            tr = c.get('trim') or dark(pants, .1); mi = dark(meia, .3) if meia not in ('#1d1a26', '#22202e') else '#565072'
            out += taper([(x, -204), (x, -165), (x + q, -126), (x + q, -92)], [48, 45, 37, 38], sk)[0]
            out += P(f'M{x + 9},-196 q7,30 3,66', sw=9, stroke=dark(sk, .4), op=.3) + P(f'M{x - 14},-190 q-4,26 -1,48', sw=5, stroke=light(sk, .4), op=.55)
            out += P(f'M{x - 11},-130 q11,9 22,0 M{x - 9},-114 q9,-6 18,0', sw=3.6, stroke=dark(sk, .42), op=.85)
            out += f'<path d="M{x - 22},-106 Q{x - 29},-74 {x - 18},-22 L{x + 18},-22 Q{x + 29},-74 {x + 22},-106 Q{x},-98 {x - 22},-106Z" fill="{meia}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
            out += P(f'M{x - 21},-89 Q{x},-82 {x + 21},-89', sw=9, stroke=tr, cap='butt') + P(f'M{x - 20},-74 Q{x},-67 {x + 20},-74', sw=4, stroke=tr, cap='butt')
            out += ''.join(P(f'M{x + z},-62 Q{x + z * 1.05},-44 {x + z * .8},-27', sw=2.4, stroke=mi, op=.7) for z in (-15, -5, 5, 15)) + P(f'M{x + 14},-68 Q{x + 17},-44 {x + 12},-26', sw=9, stroke='#14101c', op=.14)
            out += P(f'M{x - 20},-101 Q{x},-93 {x + 20},-101', sw=3, stroke=mi, op=.8)
        elif roupa == 'vestido':
            out += _limb([(x, -190), (x, -24)], c.get('meiacalca') or sk, 28)
        else:
            out += (f'<path d="M{x - 27},-212 L{x + 27},-212 L{x + 22},-20 L{x - 22},-20Z" fill="{pants}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
                    + P(f'M{x - 2},-190 L{x},-44 M{x - 20},-112 q14,9 30,3 M{x - 21},-36 q20,9 42,0', sw=4, stroke=dark(pants, .4) if pants != '#1d1a26' else '#4a4668'))
        # calçado / chuteira
        if c.get('descalco'):
            out += E_(x + q * 8, -10, 34, 17, sk, 6) + P(''.join(f'M{x + q * (20 + i * 8)},{-18 + i * 3} l{q * 2},9 ' for i in range(3)), sw=4)
            continue
        out += P(f'M{x - q * 24},-36 Q{x + q * 6},-40 {x + q * 22},-26 Q{x + q * 46},-20 {x + q * 46},-4 Q{x + q * 46},6 {x + q * 30},6 L{x - q * 22},6 Q{x - q * 32},-12 {x - q * 24},-36Z', shoe, 6)
        out += P(f'M{x - q * 25},-4 L{x + q * 44},-4', sw=7, stroke=sola)
        out += P(f'M{x - q * 4},-32 l{q * 14},7 M{x + q * 4},-24 l{q * 14},7', sw=4, stroke=OL if shoe == '#ffffff' else '#fff')
        if roupa == 'uni':
            out += ''.join(f'<rect x="{x + q * d - 5}" y="5" width="10" height="9" rx="2" fill="{OL}"/>' for d in (-14, 8, 32))
            out += P(f'M{x - q * 14},-14 Q{x + q * 10},-8 {x + q * 34},-16', sw=6, stroke=light(shoe, .5) if shoe != '#ffffff' else '#4a9be8')
            out += P(f'M{x + q * 26},-20 Q{x + q * 22},-10 {x + q * 28},-2 M{x - q * 18},-30 q{-q * 5},12 0,22', sw=2.6, stroke=dark(shoe, .45) if shoe not in ('#1d1a26', '#22213a') else '#7a7698', op=.9) + P(f'M{x + q * 10},-29 q{q * 9},2 {q * 13},8', sw=4, stroke='#fff', op=.75)
    todas.append(out)
    return todas[0], ''.join(todas[1:])

def torso(c, cid, shirt, sk):
    w = c.get('larg', 1); roupa = c.get('roupa', 'camiseta'); pants = c['pants']; out = ''
    sh, wa = 114 * w, 92 * w
    trim = c.get('trim') or (light(shirt, .45) if shirt != '#f4f0e8' else '#3a3a5a')
    fold = dark(shirt, .3) if shirt not in ('#1d1a26', '#2a2a3a') else '#565072'
    corpo = f'M-34,-440 Q-{sh - 6:.0f},-436 -{sh:.0f},-386 L-{wa:.0f},-300 L-{wa + 4:.0f},-206 Q0,-192 {wa + 4:.0f},-206 L{wa:.0f},-300 L{sh:.0f},-386 Q{sh - 6:.0f},-436 34,-440 Z'
    if roupa == 'vestido':
        corpo = f'M-34,-440 Q-{sh - 14:.0f},-436 -{sh - 8:.0f},-380 L-{wa - 8:.0f},-300 L-{wa + 46:.0f},-108 Q0,-82 {wa + 46:.0f},-108 L{wa - 8:.0f},-300 L{sh - 8:.0f},-380 Q{sh - 14:.0f},-436 34,-440 Z'
    else:  # calção / cintura
        bot = -122 if roupa == 'uni' else -172
        out += f'<path d="M-{wa + 2:.0f},-232 L{wa + 2:.0f},-232 L{wa + (12 if roupa == "uni" else 2):.0f},{bot} L14,{bot} L0,-168 L-14,{bot} L-{wa + (12 if roupa == "uni" else 2):.0f},{bot}Z" fill="{pants}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
        if roupa == 'uni':
            out += ''.join(P(f'M{q * (wa - 4):.0f},-206 L{q * (wa + 4):.0f},{bot + 4}', sw=9, stroke=c.get('trim') or light(pants, .4)) + P(f'M{q * 30},-180 q{q * 16},10 {q * 34},2', sw=4, stroke='#8a86a8') for q in (-1, 1))
    out += P(corpo, shirt, 8)
    cl = f'ct{cid}'
    deco = ''
    est = c.get('estampa')
    if est == 'listras':
        deco += ''.join(f'<rect x="{x}" y="-445" width="24" height="260" fill="{c.get("cor2", "#f4f0e8")}"/>' for x in (-90, -42, 6, 54, 102))
    elif est == 'faixa':
        deco += f'<path d="M-{sh:.0f},-430 L-{sh - 58:.0f},-444 L{wa + 20:.0f},-214 L{wa - 46:.0f},-196Z" fill="{c.get("cor2", "#f4f0e8")}"/>'
    elif est == 'flores':
        cor = c.get('cor2', '#fff4a8')
        for i, (x, y) in enumerate(((-72, -372), (-20, -404), (52, -368), (-48, -300), (18, -318), (74, -292), (-78, -228), (-8, -240), (56, -214), (-40, -158), (38, -150), (92, -130), (-94, -128))):
            deco += ''.join(C_(x + dx, y + dy, 7, cor) for dx, dy in ((0, -9), (9, -2), (5, 8), (-5, 8), (-9, -2))) + C_(x, y, 5, '#ff7a3a')
    # sombra, luz e dobras
    deco += (f'<path d="M36,-446 L{sh + 20:.0f},-446 L{wa + 40:.0f},-90 L48,-90 Q{wa - 6:.0f},-280 36,-446Z" fill="#14101c" opacity=".15"/>'
             + P(f'M-{wa - 8:.0f},-300 q26,4 44,22 M{wa - 8:.0f},-306 q-24,8 -40,28 M-{wa - 12:.0f},-226 q30,-10 62,-2 M{wa - 14:.0f},-224 q-22,-14 -46,-8 M-{sh - 30:.0f},-384 q14,24 6,48 M{sh - 30:.0f},-384 q-14,24 -6,48', sw=5, stroke=fold, op=.8))
    if roupa in ('uni', 'camiseta', 'polo'):
        malha = ''.join(P(f'M{x},-446 L{x - 60},-190', sw=1.6, stroke=fold, op=.28) for x in range(-90, 190, 14)) + ''.join(P(f'M{x},-446 L{x + 60},-190', sw=1.6, stroke='#fff', op=.16) for x in range(-190, 110, 14))
        deco = deco + malha if roupa == 'uni' else deco
        deco += P(f'M-{wa - 16:.0f},-268 q34,16 70,4 M{wa - 14:.0f},-262 q-30,18 -62,10 M-20,-214 q22,-18 60,-14 M-{sh - 44:.0f},-352 q22,10 34,2 M{sh - 40:.0f},-346 q-20,12 -34,4', sw=4, stroke=fold, op=.6)
        deco += P(f'M-{wa - 10:.0f},-286 q30,10 52,30 M{wa - 20:.0f},-290 q-18,8 -32,26', sw=4, stroke='#fff', op=.4)
        deco += P(f'M-{wa + 2:.0f},-216 Q0,-202 {wa + 2:.0f},-216', sw=2.6, stroke=fold, op=.9, extra='stroke-dasharray="7 5"') + P(f'M-52,-438 Q-76,-420 -{sh - 22:.0f},-372 M52,-438 Q76,-420 {sh - 22:.0f},-372', sw=3, stroke=fold, op=.7, extra='stroke-dasharray="7 5"')
        deco += P('M-60,-444 Q0,-372 60,-444 Q0,-398 -60,-444Z', '#14101c', op=.2)
        if roupa == 'uni': deco += ''.join(P(f'M{q * (wa + 3):.0f},-306 Q{q * (wa - 13):.0f},-262 {q * (wa - 5):.0f},-196 L{q * (wa + 12):.0f},-196 L{q * (wa + 12):.0f},-306Z', trim, op=.85) for q in (-1, 1))
    out += f'<clipPath id="{cl}"><path d="{corpo}"/></clipPath><g clip-path="url(#{cl})">{deco}</g>' + P(corpo, sw=8)
    out += P(f'M-{sh - 11:.0f},-384 Q-{sh - 16:.0f},-418 -44,-430', sw=7, stroke=c.get('rim', '#fff4d6'), op=.7)
    # gola / acabamento
    if roupa == 'terno':
        out += (P('M-40,-438 L40,-438 L0,-322Z', '#f4f0e8', 6) + P('M-9,-418 L9,-418 L15,-340 L0,-312 L-15,-340Z', c.get('gravata', '#c8303a'), 5)
                + P('M-40,-438 L-72,-396 L-44,-386 L-58,-356 L0,-300', sw=7) + P('M40,-438 L72,-396 L44,-386 L58,-356 L0,-300', sw=7)
                + C_(0, -272, 7, OL) + C_(0, -240, 7, OL) + P(f'M{wa - 54:.0f},-352 l30,-4 l2,14Z', '#f4f0e8', 4))
    elif roupa == 'uni':
        out += P('M-46,-440 L0,-392 L46,-440 L30,-442 L0,-412 L-30,-442Z', trim, 6) + P(f'M-{wa + 1:.0f},-222 Q0,-208 {wa + 1:.0f},-222', sw=6, stroke=trim)
    elif roupa == 'polo' or roupa == 'manga':
        out += P('M-4,-412 L-48,-444 L-58,-410 L-22,-394Z', light(shirt, .25), 5) + P('M4,-412 L48,-444 L58,-410 L22,-394Z', light(shirt, .25), 5) + ''.join(C_(0, y, 6, '#f4f0e8', 3) for y in (-390, -354, -318))
    elif roupa == 'vestido':
        out += P('M-44,-440 Q0,-398 44,-440', sw=12, stroke=trim) + P(f'M-{wa - 8:.0f},-300 Q0,-284 {wa - 8:.0f},-300', sw=12, stroke=trim)
    else:
        out += P('M-42,-440 Q0,-404 42,-440', sw=13) + P('M-42,-440 Q0,-404 42,-440', sw=6, stroke=trim)
    if c.get('avental'):
        a = c['avental']
        out += P('M-52,-372 L52,-372 L58,-296 L84,-150 Q0,-130 -84,-150 L-58,-296Z', a, 6) + P('M-52,-372 L-34,-440 M52,-372 L34,-440 M-58,-296 L-92,-300 M58,-296 L92,-300', sw=6) + P('M-42,-262 h84 v52 q-42,14 -84,0Z', sw=5)
    return out

def neck(c, sk, cy):
    out = P(f'M-34,{cy + 90} L-34,-424 Q0,-404 34,-424 L34,{cy + 90}Z', sk, 7) + P(Y('M-32,146 Q0,172 32,146 L32,134 L-32,134Z', cy), '#14101c', op=.18)
    if 'pescoco' in c.get('tattoo', ()):
        out += P('M18,-436 q14,6 8,18 q-8,8 -14,0 M16,-430 l-8,10', sw=4, stroke='#2f5560')
    return out

def costas(c, cid, shirt, sk):
    """tronco de costas + bumbum em grupo próprio (só ele rebola). Devolve (tronco, bumbum)."""
    w = c.get('larg', 1); vest = c.get('roupa') == 'vestido'; pants = c['pants']; baixo = shirt if vest else pants
    sh, wa = 114 * w, 84 * w
    corpo = f'M-34,-440 Q-{sh - 6:.0f},-436 -{sh:.0f},-386 L-{wa:.0f},-292 L-{wa - 4:.0f},-226 Q0,-212 {wa - 4:.0f},-226 L{wa:.0f},-292 L{sh:.0f},-386 Q{sh - 6:.0f},-436 34,-440 Z'
    fold = dark(shirt, .3); t = P(corpo, shirt, 8)
    t += P('M0,-430 Q6,-340 0,-228', sw=5, stroke=fold, op=.55) + P(f'M-{sh - 34:.0f},-392 q34,30 10,62 M{sh - 34:.0f},-392 q-34,30 -10,62', sw=5, stroke=fold, op=.6)
    t += P(f'M-{wa - 14:.0f},-262 q30,14 58,4 M{wa - 14:.0f},-262 q-30,14 -58,4', sw=4, stroke=fold, op=.6) + P('M-42,-436 Q0,-420 42,-436', sw=11, stroke=light(shirt, .3))
    if c.get('avental'):
        a = c['avental']; t += P(f'M-44,-438 L{wa - 6:.0f},-268 M44,-438 L-{wa - 6:.0f},-268', sw=16, stroke=a) + P(f'M-{wa:.0f},-262 H{wa:.0f}', sw=18, stroke=a)
        t += P('M0,-262 q-52,-40 -54,-2 q4,30 54,2 q52,-40 54,-2 q-4,30 -54,2 M-4,-258 l-18,50 M4,-258 l20,52', a, 6)
    def banda(q, nome):
        R = 94 * w
        d = f'M0,-240 C{q * R * .55:.0f},-264 {q * R * 1.22:.0f},-236 {q * R * 1.24:.0f},-176 C{q * R * 1.26:.0f},-112 {q * R * .72:.0f},-92 {q * R * .34:.0f},-98 C{q * 12},-102 0,-120 0,-136Z'
        o = P(d, OL, 20) + P(d, baixo, 8)
        o += E_(q * R * .68, -192, R * .3, 27, '#fff', op=.2, rot=q * 24) + P(f'M{q * 12},-116 Q{q * R * .55:.0f},-88 {q * R * 1.12:.0f},-134', sw=15, stroke=dark(baixo, .45), op=.4)
        if vest: o += ''.join(C_(q * x, y, 8, c.get('cor2', '#fff4a8')) + C_(q * x, y, 3.5, '#ff7a3a') for x, y in ((R * .42, -208), (R * .88, -172), (R * .46, -132), (R * .9, -124)))
        else: o += P(f'M{q * R * .3:.0f},-206 L{q * R * .8:.0f},-200 L{q * R * .74:.0f},-156 L{q * R * .53:.0f},-144 L{q * R * .34:.0f},-160Z', sw=5, stroke=light(baixo, .3))
        return f'<g id="{cid}-{nome}">{o}</g>'
    b = banda(-1, 'bl') + banda(1, 'br') + P('M0,-236 Q-5,-180 0,-126', sw=7)
    b += P(f'M-{wa - 2:.0f},-236 Q0,-222 {wa - 2:.0f},-236', sw=22, stroke=OL) + P(f'M-{wa - 4:.0f},-236 Q0,-222 {wa - 4:.0f},-236', sw=11, stroke=trim_(c, shirt) if vest else '#22213a')
    return t, f'<g id="{cid}-bum">{b}</g>'
def trim_(c, shirt): return c.get('trim') or light(shirt, .45)

# ------------------------------------------------------------------ montagem
def contorno(frag, mais=10):
    """silhueta escura por trás das formas principais: linha de fora grossa, linhas de dentro finas"""
    out = ''
    for m in re.finditer(r'<(path|circle|ellipse) [^>]*?/>', re.sub(r'<clipPath.*?</clipPath>', '', frag)):
        t = m.group(0); f = re.search(r'fill="([^"]+)"', t); w = re.search(r'stroke-width="([\d.]+)"', t)
        if not f or f[1] == 'none' or not w or float(w[1]) < 6 or f'stroke="{OL}"' not in t: continue
        out += re.sub(r'stroke-width="[\d.]+"', f'stroke-width="{float(w[1]) + mais:g}"', t.replace(f'fill="{f[1]}"', f'fill="{OL}"'))
    return out
POSE = {}   # pose de cada personagem desenhado, para o Comp.life animar braços e pernas de acordo
def draw(c, cid, x, y, scale=1.0, pose='hang', face_='neutral', flip=False, props=(), headonly=False):
    sk = F.SKIN.get(c['skin'], c['skin']); cy = -588
    w = c.get('larg', 1); shirt = '#e8483a' if 'jacket' in props else c['shirt']
    de_costas = pose == 'costas'
    al, ar = F.ARMS['hip' if de_costas else pose]
    POSE[cid] = pose; ab = pose in ABERTAS
    a_l, a_r = arm(c, 'l', -92 * w, al, sk, shirt, ab and pose != 'point'), arm(c, 'r', 92 * w, ar, sk, shirt, ab)
    if 'phone' in props:
        hx, hy = ar[-1]; hx += (w - 1) * 64
        a_r += f'<rect x="{hx - 30}" y="{hy - 70}" width="62" height="105" rx="12" fill="#2a2840" stroke="{OL}" stroke-width="6"/><rect x="{hx - 21}" y="{hy - 60}" width="44" height="78" rx="6" fill="#7fe0c0"/>'
    back, front = hair(c, cy)
    s = ROSTOS[c.get('rosto', 'redondo')][0]
    hp = Y(head_path(c.get('rosto', 'redondo')), cy)
    head = ears(c, cy, sk) + P(hp, sk, 8)
    if not c.get('flat'):
        cl = f'hd{cid}'
        head += (f'<clipPath id="{cl}"><path d="{hp}"/></clipPath><g clip-path="url(#{cl})">'
                 + P(Y(f'M70,-150 C{s + 40},-90 {s + 40},90 0,190 L{s + 40},190 L{s + 40},-160Z', cy), dark(sk, .5), op=.22)
                 + E_(-66, cy - 74, 46, 30, '#fff', op=.13, rot=-25) + '</g>' + P(hp, sk, 0).replace(f'fill="{sk}"', 'fill="none"') + P(hp, sw=8))
    extras = ''
    if c.get('faixa'):
        fx = c['faixa']
        extras += P(Y(f'M{-s + 4},-52 Q0,-100 {s - 4},-52 L{s - 2},-28 Q0,-74 {-s + 2},-28Z', cy), fx, 6) + P(Y(f'M{-s + 12},-42 Q0,-86 {s - 12},-42', cy), sw=3, stroke=dark(fx, .2))
    if c.get('lenco'):
        lc = c['lenco']
        front += (P(Y('M-158,-20 Q-166,-176 0,-182 Q166,-176 158,-20 Q90,-110 0,-112 Q-90,-110 -158,-20Z', cy), lc, 7)
                  + P(Y('M86,-158 q50,-46 70,-12 q4,28 -46,30 q56,8 40,34 q-30,12 -58,-34Z', cy), lc, 6)
                  + ''.join(C_(x, cy + y, 9, '#fff4d6', op=.9) for x, y in ((-104, -118), (-48, -150), (20, -148), (82, -124), (-6, -126))))
    if c.get('bone'):
        bc = c['bone']
        front += (P(Y('M-154,-42 Q-160,-188 0,-190 Q160,-188 154,-42 Q0,-104 -154,-42Z', cy), bc, 7) + P(Y('M-148,-52 Q0,-116 148,-52 Q150,-30 130,-32 Q0,-92 -130,-32 Q-150,-30 -148,-52Z', cy), dark(bc, .25), 7)
                  + P(Y('M0,-188 L0,-96 M-78,-172 Q-96,-132 -94,-84 M78,-172 Q96,-132 94,-84', cy), sw=4, stroke=dark(bc, .35)) + C_(0, cy - 190, 12, dark(bc, .2), 5))
    if 'sunglasses' in props:
        extras += f'<rect x="-104" y="{cy - 22}" width="208" height="54" rx="22" fill="{OL}"/><rect x="-82" y="{cy - 14}" width="60" height="8" rx="4" fill="#fff" opacity=".5"/>'
    if 'eyebags' in props:
        extras += P(Y('M-82,34 Q-52,56 -20,34 M20,34 Q52,56 82,34', cy), sw=7, stroke='#7a5aa0', op=.8)
    if 'messy' in props:
        extras += ''.join(P(f'M{x},{cy - 140} q{d},-60 {d * 2},-20', sw=12, stroke=c['hc']) for x, d in ((-60, -18), (-10, 14), (40, 20), (90, 16)))
    if 'pimple' in props:
        extras += C_(38, cy - 70, 17, '#e8483a', 5) + C_(33, cy - 75, 5, '#fff', op=.7)
    if 'helmet' in props:
        front = P(Y('M-170,40 Q-175,-175 0,-172 Q175,-175 170,40Z', cy), '#e8483a', 8) + f'<rect x="-120" y="{cy - 35}" width="240" height="60" rx="26" fill="#3a3a5a" stroke="{OL}" stroke-width="6"/>'
        back = ''
    body = ''
    if not headonly:
        acc = ''
        if c.get('fita'):
            acc += P('M-40,-436 Q-70,-350 -58,-232 M40,-436 Q76,-360 62,-262', sw=20) + P('M-40,-436 Q-70,-350 -58,-232 M40,-436 Q76,-360 62,-262', sw=11, stroke='#ffd23f')
            acc += ''.join(P(f'M{x},{y} h10', sw=3) for x, y in ((-59, -396), (-64, -360), (-66, -320), (-64, -280), (58, -392), (68, -350), (66, -300)))
        if 'jacket' in props: acc += f'<rect x="-108" y="-330" width="216" height="26" fill="#f4f0e8"/>'
        if 'pajama' in props: acc += ''.join(C_(px, py, 11, '#fff', op=.85) for px, py in ((-60, -380), (10, -400), (70, -360), (-40, -300), (40, -280), (-70, -240), (60, -230)))
        p_e, p_d = legs(c, sk); tr_ = torso(c, cid, shirt, sk)
        if de_costas:
            tc, bum = costas(c, cid, shirt, sk); p_e, p_d = legs(dict(c, roupa='vestido' if c.get('roupa') == 'vestido' else c.get('roupa', 'camiseta')), sk)
        body = (E_(0, 8, 140 * w, 22, '#000', op=.17) + neck(c, sk, cy) + f'<g id="{cid}-ll">{contorno(p_e, 7)}{p_e}</g><g id="{cid}-lr">{contorno(p_d, 7)}{p_d}</g>' + f'<g id="{cid}-tr">' + ((contorno(tc) + tc + bum) if de_costas else (contorno(tr_) + tr_ + acc)) + '</g>'
                + f'<g id="{cid}-al">{a_l}</g><g id="{cid}-ar">{a_r}</g>')
    vira = ('<g transform="translate(34 4) rotate(12 0 -440)">', '</g>') if de_costas else ('', '')   # olhando por cima do ombro
    svg = f'<g id="{cid}-w"><g id="{cid}-b">{body}{vira[0]}<g id="{cid}-h">{contorno(back + head + front)}<g id="{cid}-hb">{back}</g>{head}<g id="{cid}-f">{face(c, cid, face_, cy, sk)}</g>{front}{extras}</g>{vira[1]}</g></g>'
    if c.get('pedra'):
        def stone(m):
            h = m.group(0)
            if h == OL: return h
            r, g, b = _rgb(h)
            return mix('#6f685c', '#ddd6c6', (0.3 * r + 0.6 * g + 0.1 * b) / 255)
        svg = re.sub(r'#[0-9a-fA-F]{6}\b', stone, svg)
        svg = re.sub(r'#fff\b', '#e6e0d2', svg)
    alt = c.get('alt', 1.0)
    bw = 560 * scale; bh = 830 * scale
    return (f'<svg id="{cid}" class="ch" viewBox="-280 -800 560 830" width="{bw:.0f}" height="{bh:.0f}" '
            f'style="left:{x - bw / 2:.0f}px;top:{y - bh + 30 * scale:.0f}px;transform:{"scaleX(-1)" if flip else "none"}"><g transform="scale({alt})">{svg}</g></svg>')
