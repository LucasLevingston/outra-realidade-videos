"""Short: E se você fosse totalmente viciada em Duolingo? — modo 2D flat (engine/py/flat2d.py).
O app aparece só como ícone ORIGINAL (balão verde com chama), sem a coruja nem os sons da marca."""
import os, sys, json, re, unicodedata
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
from flat2d import char, esc

WORDS = json.load(open(os.path.join(PROJ, 'audio', 'words.json')))['short']
END = WORDS[-1][2]
TOTAL = round(END + 0.62, 2)
C = F.Comp(PROJ, TOTAL)
norm = lambda w: re.sub(r'[^\wà-ú-]', '', w.lower())
fold = lambda w: ''.join(c for c in unicodedata.normalize('NFD', norm(w)) if unicodedata.category(c) != 'Mn')

def T(word, n=1, exact=True, after=0.0, last=False):
    """início da n-ésima ocorrência da palavra (depois de `after` s); sem acento; cai para prefixo se não achar exato"""
    for ex in ((exact, False) if exact else (False,)):
        hits = [a for w, a, b in WORDS if a >= after and ((fold(w) == fold(word)) if ex else fold(w).startswith(fold(word)))]
        if hits: return hits[-1] if last else hits[min(n, len(hits)) - 1]
    raise KeyError(word)

def E(word, **k):
    """fim da palavra"""
    a = T(word, **k)
    return next(b for w, aa, b in WORDS if aa == a)

# ---------- legenda (números em algarismos)
PATS = [(['1', '200'], '1.200'), (['mil', 'e', 'duzentos'], '1.200'), (['mulã'], 'Mulan'), (['para'], 'pra'), (['três'], '3'), (['quatro'], '4'), (['nove'], '9')]
cap = []; i = 0
while i < len(WORDS):
    for pat, rep in PATS:
        seg = [norm(w) for w, _, _ in WORDS[i:i + len(pat)]]
        if seg == pat:
            cap.append((rep, WORDS[i][1], WORDS[i + len(pat) - 1][2])); i += len(pat); break
    else:
        cap.append((WORDS[i][0].strip(',.'), WORDS[i][1], WORDS[i][2])); i += 1
KEYS = ['VICIADA', 'DUOLINGO', 'SÔNIA', '3', '1.200', 'OFENSIVA', 'PISCA', 'DEMISSÃO', 'INGLÊS', 'LIÇÃO', '9', 'MOSTARDA', 'MASTIGAR', 'PRONÚNCIA',
        '4', 'DORMIR', 'MÃE', 'MILK', 'INTERNET', 'CAIU', 'PIJAMA', 'SANDÁLIA', 'MULAN', 'PADARIA', 'BRITÂNICO', 'NOTIFICAÇÃO', 'VOCÊ', 'HOJE?', 'LIÇÃO?']

def pos(svg, x, y): return f'<div style="position:absolute;left:{x}px;top:{y}px">{svg}</div>'
def centered(): C.els[-1] = C.els[-1].replace('style="', 'style="left:540px;translate:-50% 0;', 1)
def tilt(text, size=74, col='#ffd23f'): return f'<div class="tilt" style="font-size:{size}px;color:{col}">{esc(text)}</div>'
def pillv(label, value, size=96): return f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:{size}px"><span class="l">{esc(label)}</span>{esc(value)}</div>'
def card(icon, title, sub=''): return f'<div class="card">{F.ICONS[icon]}<div>{esc(title)}</div><div class="s">{esc(sub)}</div></div>'
def bigclock(t, size=150): return f'<div style="background:#22213a;color:#fff;border:8px solid #f4f0e8;border-radius:36px;font-size:{size}px;line-height:1.25;padding:0 50px;box-shadow:0 10px 0 rgba(20,16,28,.3)">{t}</div>'
def bubble(name, text, col='#58cc02', size=54):
    return (f'<div class="bubble" style="position:relative;left:0;translate:none;font-size:{size}px;max-width:860px"><div class="tag" style="background:{col}">{esc(name)}</div>'
            f'{esc(text)}<div class="tail"></div></div>')
def notif(text, sub='agora'):
    return (f'<div style="width:840px;display:flex;align-items:center;gap:26px;background:#fff;border:6px solid #24203a;border-radius:34px;padding:16px 26px;'
            f'box-shadow:0 8px 0 rgba(20,16,28,.3);color:#24203a">{F.streak_icon(96)}<div style="flex:1"><div style="font-size:24px;color:#6b6890;letter-spacing:2px">APP DE IDIOMAS · {esc(sub)}</div>'
            f'<div style="font-size:42px;line-height:1.1">{esc(text)}</div></div></div>')
def phone_mail(scale=0.72):
    inner = ('<div style="padding:36px 34px;color:#24203a;font-size:30px;line-height:1.35">'
             '<div style="color:#6b6890">PARA:</div><div style="font-size:40px;margin-bottom:16px">chefe@empresa.com</div>'
             '<div style="color:#6b6890">ASSUNTO:</div><div style="font-size:64px;color:#e8483a;margin-bottom:16px">I QUIT.</div>'
             '<div>Dear boss, I have a lesson at 9:00.</div><div style="margin-top:10px">Bye forever.</div>'
             '<div style="margin-top:40px;background:#58cc02;color:#fff;border-radius:40px;text-align:center;padding:16px;font-size:44px;border:5px solid #24203a">SEND</div></div>')
    return (f'<div style="width:{620 * scale:.0f}px;height:{1000 * scale:.0f}px"><div class="ph" style="transform:scale({scale});transform-origin:0 0">'
            f'<div class="scr"><div class="hd" style="background:#3a8dde">E-MAIL<small>nova mensagem</small></div>{inner}</div></div></div>')

SON = ('pajama',)

def gancho(t0, t1, first=True):
    cid = 's1' if first else 's99'
    sid = C.scene(t0, t1, F.bg_sunburst('#a6f06a', '#58cc02'), [char(cid, 'sonia', 540, 1930, 1.15, 'up', 'creepy', props=SON + ('messy',))],
                  cam='push', amount=0.06, whoosh=not first)
    C.life(cid, t0, t1, blink=False)
    C.add(F.streak_icon(250, '1200'), t0 if not first else 0.0, t1, x=None, y=150, anim='pop' if first else 'none', sound='sparkle' if first else None); centered()
    return sid

# 1 GANCHO
t_tres = T('três') - 0.12
gancho(0, t_tres)
C.add(tilt('VICIADA?', 110), T('viciada', exact=False), t_tres, x=140, y=560, rot=-8, sound='pop')
C.flash(T('duolingo', exact=False) - 0.03); C.sfx(0.0, 'riser', 0.5); C.sfx(T('duolingo', exact=False), 'chime', 0.6)

# 2 ACONTECIMENTOS — 3h da manhã, batendo na parede
t0, t1 = t_tres, T('1') - 0.1
kn = [T('bate'), T('bate') + 0.32, T('bate') + 0.64]
C.scene(t0, t1, F.bg_room('bedroom', 'night'), [char('s2', 'sonia', 620, 1880, 1.05, 'knock', 'creepy', props=SON + ('messy',))], cam='push', amount=0.08,
        shake=kn, amb='room', dust=10, dust_col='#c9d4ff', beams=F.beams_svg(780, 300, 2, '#c9d4ff', -18, 0.18))
C.life('s2', t0, t1, blink=False)
C.add(bigclock('03:00'), T('três'), t1, x=None, y=150, sound='tick'); centered()
for k in range(5): C.sfx(T('três') + 0.4 * k, 'tick', 0.3)
C.add(tilt('TUM!', 110, '#fff'), kn[0], t1, x=700, y=330, rot=10, sound=None)
C.add(tilt('TUM!', 90, '#fff'), kn[1], t1, x=760, y=480, rot=-6, sound=None)
C.add(tilt('TUM!', 76, '#fff'), kn[2], t1, x=690, y=620, rot=8, sound=None)
C.add(tilt('VIZINHO', 52, '#c9c9e6'), T('vizinho'), t1, x=120, y=420, rot=-4, sound='pop', vol=0.4)

# 1200 dias de ofensiva, sorriso que não pisca (close)
t0, t1 = T('1') - 0.1, T('segunda', exact=False) - 0.05
C.scene(t0, t1, F.bg_room('bedroom', 'night'), [char('s3', 'sonia', 540, 2250, 1.6, 'hang', 'creepy', props=SON + ('messy',), headonly=True)], cam='push', amount=0.12, amb='room')
C.life('s3', t0, t1, blink=False, bob=3)
C.add(pillv('OFENSIVA', '🔥 1.200 DIAS', 96), T('1'), t1, x=None, y=170, sound='sparkle'); centered()
C.add(F.streak_icon(170), T('ofensiva'), t1, x=70, y=460, rot=-10, sound='ting')
C.add('<div class="ring" style="width:430px;height:240px"></div>', T('sorriso'), t1, x=325, y=1390, anim='pop', sound='ting', vol=0.6)
C.add(tilt('NÃO PISCA', 76), T('pisca'), t1, x=560, y=620, rot=7, sound='pop', vol=0.5)

# segunda-feira: demissão por e-mail em inglês
t0, t1 = T('segunda', exact=False) - 0.05, T('porque') - 0.05
C.scene(t0, t1, F.bg_room('living', 'day'), [char('s4', 'sonia', 300, 1900, 1.0, 'phone', 'creepy', props=SON + ('phone',))], cam='panR', amb='room')
C.life('s4', t0, t1, blink=False)
C.add(tilt('SEGUNDA-FEIRA', 66, '#fff'), t0 + 0.05, t1, x=80, y=110, rot=-5, sound='pop', vol=0.5)
C.add(phone_mail(0.78), T('demissão', exact=False), t1, x=560, y=250, anim='up', rot=4, sound='click')
C.sfx(T('demissão', exact=False) + 0.3, 'typing', 0.5)
C.add('<div class="stamp" style="font-size:96px">ENGLISH</div>', T('inglês', after=T('segunda', exact=False)), t1, x=520, y=1080, anim='stamp', rot=-10, sound='thud', vol=0.6)
C.sfx(T('inglês', after=T('segunda', exact=False)) + 0.2, 'ting', 0.6)

# reunião × lição das 9
t0, t1 = T('porque') - 0.05, T('quarta') - 0.05
C.scene(t0, t1, F.bg_navy(), [], cam='push', amount=0.08)
C.add(bigclock('09:00', 170), T('chefe'), t1, x=None, y=200, sound='tick'); centered()
C.add(card('x', 'REUNIÃO', 'COM O CHEFE'), T('reunião', exact=False), t1, x=130, y=700, rot=-6, sound='buzz', vol=0.4)
C.add(f'<div class="card">{F.streak_icon(110)}<div>LIÇÃO</div><div class="s" style="color:#2fa86a">PRIORIDADE</div></div>', T('lição', exact=False), t1, x=680, y=700, rot=6, sound='ting')
C.add(tilt('VENCEU A LIÇÃO', 70), T('nove') + 0.05, t1, x=None, y=1150, rot=-4, sound='sparkle'); centered()

# quarta: geladeira só com mostarda
t0, t1 = T('quarta') - 0.05, T('porque', n=2) - 0.05
C.scene(t0, t1, F.bg_room('kitchen', 'night') + pos(F.fridge_svg(1.05), 570, 860), [char('s5', 'sonia', 300, 1900, 1.0, 'phone', 'creepy', props=SON + ('phone',))],
        cam='push', amount=0.08, amb='room', fg=F.fg_blur(f'<rect x="-40" y="1780" width="1160" height="200" fill="#5a3a2a"/>', 5))
C.life('s5', t0, t1, blink=False)
C.add(tilt('QUARTA', 72, '#fff'), t0 + 0.05, t1, x=80, y=110, rot=-5, sound='pop', vol=0.5)
C.add('<div class="ring" style="width:220px;height:220px"></div>', T('mostarda'), t1, x=757, y=1155, anim='pop', sound='ting', vol=0.7)
C.add(pillv('NA GELADEIRA', '1 MOSTARDA', 80), T('geladeira'), t1, x=None, y=260, sound='pop'); centered()
C.add(card('x', 'COMIDA', 'NEM ABRIU'), T('abriu'), t1, x=90, y=600, rot=-6, sound='buzz', vol=0.4)

t0, t1 = T('porque', n=2) - 0.05, T('sábado') - 0.05
C.scene(t0, t1, F.bg_room('kitchen', 'night'), [char('s6', 'sonia', 540, 2260, 1.6, 'hang', 'creepy', props=SON, headonly=True)], cam='push', amount=0.1, amb='room')
C.life('s6', t0, t1, blink=False, talk=[(T('mastigar', exact=False), E('mastigar', exact=False))])
C.add(card('x', 'MASTIGAR', 'ATRAPALHA'), T('mastigar', exact=False), t1, x=110, y=170, rot=-6, sound='buzz', vol=0.4)
C.add(f'<div class="card">{F.ICONS["check"]}<div>"TH"</div><div class="s" style="color:#2fa86a">PRONÚNCIA</div></div>', T('pronúncia', exact=False), t1, x=700, y=170, rot=6, sound='ting')

# sábado: 4 noites sem dormir, mãe liga
t0, t1 = T('sábado') - 0.05, T('respondeu') - 0.05
C.scene(t0, t1, F.bg_room('living', 'night'), [char('s7', 'sonia', 540, 1900, 1.05, 'phone', 'creepy', props=SON + ('phone', 'eyebags', 'messy'))], cam='push', amount=0.08, amb='room',
        dust=8, dust_col='#c9d4ff')
C.life('s7', t0, t1, blink=False)
C.add(tilt('SÁBADO', 72, '#fff'), t0 + 0.05, t1, x=80, y=330, rot=-5, sound='pop', vol=0.5)
C.add(pillv('SEM DORMIR', '4 NOITES', 96), T('quatro'), t1, x=None, y=460, sound='tick'); centered()
for k in range(4): C.add(tilt('Z', 70, '#c9c9e6'), T('noites', exact=False) + 0.12 * k, t1, x=150 + 220 * k, y=640, rot=-8 + 5 * k, sound='pop' if k == 0 else None, vol=0.4)
C.add(bubble('MÃE', 'FILHA, TÁ TUDO BEM?', '#8f6cc9', 52), T('mãe'), t1, x=110, y=110, anim='up', sound='notif')
C.sfx(T('ligou'), 'notif', 0.6); C.sfx(T('ligou') + 0.5, 'notif', 0.5)

# resposta: "The bear drinks milk."
t0, t1 = T('respondeu') - 0.05, T('domingo') - 0.05
t_fala = E('piscar', exact=False) + 0.05
C.scene(t0, t1, F.bg_room('living', 'night'), [char('s8', 'sonia', 540, 2260, 1.6, 'phone', 'creepy', props=SON + ('eyebags', 'messy'), headonly=True)], cam='drama', rot=3, amount=0.07, amb='room')
C.life('s8', t0, t1, blink=False, talk=[(t_fala, t1 - 0.35)])
C.add(tilt('SEM PISCAR', 70), T('piscar', exact=False), t1, x=600, y=640, rot=7, sound='pop', vol=0.5)
C.add(bubble('SÔNIA', 'THE BEAR DRINKS MILK.', '#58cc02', 60), t_fala, t1, x=110, y=110, anim='up', sound='pop')
C.sfx(t_fala + 0.9, 'ting', 0.7); C.sfx(t1 - 0.5, 'buzz', 0.35)

# 3 FATO MAIS FORTE — domingo: internet caiu
t0, t1 = T('domingo') - 0.05, T('saiu') - 0.05
C.scene(t0, t1, F.bg_room('bedroom', 'night'), [char('s9', 'sonia', 540, 1900, 1.05, 'temple', 'surprise', props=SON + ('eyebags', 'messy'))], cam='push', amount=0.1, amb='room')
C.life('s9', t0, t1)
C.add(tilt('DOMINGO', 72, '#fff'), t0 + 0.05, t1, x=80, y=110, rot=-5, sound='pop', vol=0.5)
C.add(F.wifi_x(300), T('caiu'), t1, x=None, y=260, anim='stamp', sound='glitch', vol=0.7); centered()
C.flash(T('caiu') - 0.02); C.sfx(T('caiu'), 'thud', 0.8)
C.add(pillv('SEM INTERNET', '−4 MIN', 96), T('quatro', n=2), t1, x=None, y=630, sound='tick'); centered()

# corrida de pijama e sandália
t0, t1 = T('saiu') - 0.05, T('implorou', exact=False) - 0.05
C.scene(t0, t1, F.bg_city('night', 7) + F.haze_svg('#c9d4ff', 0.15, 900), [char('s10', 'sonia', 540, 1880, 1.05, 'run', 'creepy', props=SON + ('eyebags', 'messy'))], cam='panR', amb='street',
        dust=6, dust_col='#fff4c8')
C.life('s10', t0, t1, blink=False, bob=22)
C.tween('#s10', {'x': -260}, {'x': 260, 'duration': round(t1 - t0, 3), 'ease': 'none'}, t0)
for k in range(int((t1 - t0) / 0.28)): C.sfx(t0 + 0.28 * k, 'thud', 0.18)
C.add(tilt('DE PIJAMA', 76), T('pijama'), t1, x=90, y=170, rot=-6, sound='pop', vol=0.5)
C.add(f'<div style="background:#fff;border:7px solid #24203a;border-radius:30px;padding:24px 30px;box-shadow:0 10px 0 rgba(20,16,28,.3)">{F.sandal_svg(1.1)}</div>',
      T('sandália', exact=False), t1, x=560, y=300, rot=8, sound='sparkle')
C.add(pillv('CORRIDA', '3 QUARTEIRÕES', 84), T('três', n=2), t1, x=None, y=620, sound='whoosh', vol=0.5); centered()

# padaria: senha em inglês britânico + notificações sem parar
t0 = T('implorou', exact=False) - 0.05
t1 = T('você', last=True) - 0.25
C.silence(t0, 0.6); C.sfx(t0 - 1.2, 'riser', 0.5)
C.scene(t0, t1, F.bg_navy('#1c1e44') + pos(F.bakery_svg(1.0), 0, 520), [char('s11', 'sonia', 400, 1900, 1.1, 'shrug', 'creepy', props=SON + ('eyebags', 'messy'))],
        cam='drama', rot=4, amount=0.07, shake=(T('britânico', exact=False),), amb='street', trans='cut')
C.life('s11', t0, t1, blink=False, bob=10)
C.add(tilt('PLEASE!', 110), T('implorou', exact=False) + 0.2, t1, x=120, y=110, rot=-8, sound='pop')
C.add(pillv('SENHA DO WI-FI', 'EM INGLÊS BRITÂNICO 🇬🇧', 64), T('senha'), T('aplicativo', exact=False), x=None, y=300, sound='ting'); centered()
tn = T('aplicativo', exact=False)
msgs = ['Hora da lição! 🔥', 'Sua ofensiva está em risco!', 'Só 5 minutinhos?', 'Volta, Sônia…', 'SÔNIA.']
gap = max(0.22, (t1 - tn - 0.3) / len(msgs))
for k, m in enumerate(msgs):
    C.add(notif(m), tn + gap * k, t1, x=None, y=470 + 34 * k, anim='right', rot=(-2 if k % 2 else 2), sound='notif', vol=0.55 + 0.06 * k); centered()

# 4 PERGUNTA FINAL
t0, t1 = T('você', last=True) - 0.25, END + 0.08
C.scene(t0, t1, F.bg_sunburst('#a6f06a', '#58cc02'), [char('s12', 'sonia', 540, 2330, 1.75, 'point', 'creepy', props=SON + ('eyebags', 'messy'))], cam='push', amount=0.05)
C.life('s12', t0, t1, blink=False, talk=[(T('você', last=True), END)])
C.sfx(t0 + 0.05, 'notif', 0.8)
C.add(tilt('E VOCÊ?', 120), T('você', last=True), t1, x=280, y=140, rot=-7, sound='sparkle')
C.add(bubble('SÔNIA', 'JÁ FEZ SUA LIÇÃO HOJE?', '#58cc02', 58), T('fez'), t1, x=100, y=360, anim='up', sound='pop')
# loop: volta ao enquadramento do gancho
gancho(t1, TOTAL, first=False)

C.caption(cap, KEYS, y=830)
t_dom = T('domingo') - 0.05
MUSIC = [(0, t_dom, 'comedy'), (t_dom, T('você', last=True) - 0.25, 'tension'), (T('você', last=True) - 0.25, TOTAL, 'comedy')]
F.main(C, MUSIC)
