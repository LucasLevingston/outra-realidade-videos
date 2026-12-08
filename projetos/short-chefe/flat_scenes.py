"""Short #33: E se você ouvisse os pensamentos do seu chefe? — modo 2D flat (engine/py/flat2d.py).
Rafa ouve os pensamentos do chefe: reunião, almoço e a demissão marcada para amanhã.
Personagens novos no CAST do flat2d.py: 'rafa' (camisa escura, padrão do vídeo de referência) e 'chefe' (terno escuro, grisalho, óculos).
Transcrição (words.json): o Whisper errou algumas palavras; as correções abaixo só trocam o texto
(a voz falou o roteiro — tempos intactos) e o token 122 ('atão') foi inserido pelo Whisper e sai."""
import os, sys, json, re, unicodedata
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
from flat2d import char, esc

WORDS = json.load(open(os.path.join(PROJ, 'audio', 'words.json')))['short']
# Correções de transcrição (texto só; tempos intactos). Índices da transcrição nova (194 tokens, 2026-12-08).
_FIX = {38: 'sorri', 45: 'ótimo,', 163: 'números', 174: 'você,', 190: 'demissão'}
for _i, _t in _FIX.items():
    WORDS[_i][0] = _t
WORDS = [w for _i, w in enumerate(WORDS) if _i not in (90, 191)]  # tokens inseridos pelo Whisper, fora do roteiro: 'o' (todo [o] mundo), 'o' (demissao [o] na hora)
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

def TI(i):
    """início do token i da transcrição (índice após as correções acima)"""
    return WORDS[i][1]

# ---------- legenda (números em algarismos; erros do Whisper mapeados p/ o roteiro)
PATS = [(['segunda', '-feira'], 'SEGUNDA-FEIRA,'), (['assoito'], 'ÀS 8'),
        (['escrital', 'cúbrio'], 'ESCRITÓRIO'), (['praocupria', 'cabea', 'ragaça'], 'PRÓPRIA CABEÇA.'),
        (['cabea', 'a', 'graça'], 'CABEÇA'), (['háitras'], 'HÁ 3'), (['algo', 'há', 'em'], 'ALGUÉM'),
        (['almoar', 'graço'], 'ALMOÇO.'), (['almoar', 'gra'], 'ALMOÇO,'),
        (['relatal', 'a', 'cúbrio'], 'RELATÓRIO'), (['há', 'euros'], 'ÀS'),
        (['manhã', 'no', 'final', 'de', 'manhar'], 'AMANHÃ DE MANHÃ'), (['em', 'tal'], 'ENTÃO,'),
        (['cinco'], '5'), (['para'], 'pra'), (['a', 'atralases'], 'HÁ 3'), (['algo', 'há'], 'ALGUÉM'), (['almohá', 'graço'], 'ALMOÇO.'), (['relatal', 'ao', 'cúbrio'], 'RELATÓRIO'), (['a', 'euros'], 'ÀS'), (['a', 'manhã'], 'AMANHÃ'), (['cabea', 'graça'], 'CABEÇA')]
cap = []; i = 0
while i < len(WORDS):
    for pat, rep in PATS:
        seg = [norm(w) for w, _, _ in WORDS[i:i + len(pat)]]
        if seg == pat:
            cap.append((rep, WORDS[i][1], WORDS[i + len(pat) - 1][2])); i += len(pat); break
    else:
        cap.append((WORDS[i][0].strip(',.'), WORDS[i][1], WORDS[i][2])); i += 1
KEYS = ['CHEFE', 'PENSAMENTOS', 'RAFA', 'PRAZO', 'ESTOUROU', '3', 'ALMOÇO', 'AUMENTO', 'DEMISSÃO', 'DEMISSÃO?',
        'VOCÊ', 'CONTINUAVA', 'NÚMEROS', 'PROJETO', 'DIRETORIA', 'AMANHÃ', 'HORA?', 'PEDIA', 'ÓTIMO', 'RELATÓRIO',
        'OUTRA', 'PESSOA', 'SEGUNDA', '08:00', '17:00', 'ALGUÉM', 'CABEÇA', 'ESCRITÓRIO']

def pos(svg, x, y): return f'<div style="position:absolute;left:{x}px;top:{y}px">{svg}</div>'
def centered(): C.els[-1] = C.els[-1].replace('style="', 'style="left:540px;translate:-50% 0;', 1)
def tilt(text, size=74, col='#ffd23f'): return f'<div class="tilt" style="font-size:{size}px;color:{col}">{esc(text)}</div>'
def pillv(label, value, size=96): return f'<div class="pillv" style="position:relative;left:auto;translate:none;font-size:{size}px"><span class="l">{esc(label)}</span>{esc(value)}</div>'
def card(icon, title, sub=''): return f'<div class="card">{F.ICONS[icon]}<div>{esc(title)}</div><div class="s">{esc(sub)}</div></div>'
def bigclock(t, size=150): return f'<div style="background:#22213a;color:#fff;border:8px solid #f4f0e8;border-radius:36px;font-size:{size}px;line-height:1.25;padding:0 50px;box-shadow:0 10px 0 rgba(20,16,28,.3)">{t}</div>'
def bubble(name, text, col='#3a8dde', size=54):
    return (f'<div class="bubble" style="position:relative;left:0;translate:none;font-size:{size}px;max-width:860px"><div class="tag" style="background:{col}">{esc(name)}</div>'
            f'{esc(text)}<div class="tail"></div></div>')

def gancho(t0, t1, first=True):
    cid = 's1' if first else 's99'
    sid = C.scene(t0, t1, F.bg_sunburst(), [char(cid, 'rafa', 540, 1930, 1.15, 'up', 'surprise')],
                  cam='push', amount=0.06, whoosh=not first)
    C.life(cid, t0, t1)
    C.add(tilt('OUVE PENSAMENTOS?', 76), T('ouvisse') if first else t0 + 0.05, t1, x=None, y=560, rot=-8, sound='pop' if first else None)
    centered()  # 104px/x=110 passava da borda direita; 76px centralizado cabe (x=None p/ não duplicar left)
    return sid

# 1 GANCHO
t_primeira = T('primeira') - 0.1
gancho(0, t_primeira)
C.flash(T('chefe') - 0.03); C.sfx(0.0, 'riser', 0.5); C.sfx(T('chefe'), 'chime', 0.6)
C.add(bigclock('08:00'), T('manhã'), t_primeira, x=None, y=150, sound='tick'); centered()
C.add(tilt('SEGUNDA-FEIRA', 66, '#fff'), T('segunda', exact=False), t_primeira, x=80, y=110, rot=-5, sound='pop', vol=0.5)

# 2 ACONTECIMENTOS — reunião: o chefe sorri e diz que o projeto está ótimo
t0, t1 = t_primeira, T('enquanto') - 0.05
C.scene(t0, t1, F.bg_room('office', 'day'), [char('s2a', 'chefe', 770, 1900, 0.95, 'point', 'happy'),
        char('s2b', 'rafa', 330, 1900, 0.95, 'hang', 'neutral')], cam='push', amount=0.08, amb='room',
        beams=F.beams_svg(780, 300, 2, '#fff6c8', -18, 0.18), dust=8)
C.life('s2a', t0, t1); C.life('s2b', t0, t1)
C.add(tilt('REUNIÃO', 72, '#fff'), t0 + 0.05, t1, x=80, y=110, rot=-5, sound='pop', vol=0.5)
C.add(pillv('O CHEFE DIZ', 'PROJETO ÓTIMO', 84), T('projeto'), t1, x=None, y=260, sound='ting'); centered()
C.add(tilt('SORRI…', 76), T('sorri'), t1, x=600, y=620, rot=7, sound='pop', vol=0.5)

# …mas na cabeça dele: prazo estourou há 3 dias
# (o fato 1 termina em "antes do almoço"; o fato 2 começa no token 76, "No")
t0, t1 = T('enquanto') - 0.05, TI(76) - 0.05
C.scene(t0, t1, F.bg_room('office', 'day'), [char('s3', 'rafa', 540, 2260, 1.6, 'temple', 'worried', headonly=True)], cam='drama', rot=3, amount=0.07, amb='room')
C.life('s3', t0, t1, talk=[(T('escuta', after=T('enquanto')), E('escuta', after=T('enquanto')))])
C.add(card('x', 'PRAZO', 'ESTOUROU HÁ 3 DIAS'), T('prazo'), t1, x=110, y=170, rot=-6, sound='buzz', vol=0.5)
C.add(pillv('ALGUÉM VAI PAGAR', 'ANTES DO ALMOÇO', 72), T('pagar'), t1, x=None, y=620, sound='tick'); centered()
C.sfx(T('estourou'), 'thud', 0.6)

# almoço: elogio ao relatório na frente de todo mundo
t0, t1 = TI(76) - 0.05, T('tempo') - 0.05
C.scene(t0, t1, F.bg_room('restaurant', 'day'), [char('s4a', 'chefe', 770, 1900, 0.95, 'hip', 'happy'),
        char('s4b', 'rafa', 330, 1900, 0.95, 'hang', 'happy')], cam='panR', amb='room', dust=6)
C.life('s4a', t0, t1); C.life('s4b', t0, t1)
C.add(tilt('ALMOÇO', 72, '#fff'), t0 + 0.05, t1, x=80, y=110, rot=-5, sound='pop', vol=0.5)
C.add(pillv('O CHEFE ELOGIA', 'RELATÓRIO DO RAFA', 76), T('elogia'), t1, x=None, y=260, sound='ting'); centered()
C.add(tilt('NA FRENTE DE TODO MUNDO', 52, '#fff'), T('frente'), t1, x=120, y=620, rot=-4, sound='pop', vol=0.4)

# …mas o aumento já foi decidido para outra pessoa
t0, t1 = T('tempo') - 0.05, T('cinco') - 0.05
C.scene(t0, t1, F.bg_room('restaurant', 'day'), [char('s5', 'rafa', 540, 2260, 1.6, 'hang', 'worried', headonly=True)], cam='push', amount=0.1, amb='room')
C.life('s5', t0, t1, talk=[(T('escuta', after=T('tempo')), E('escuta', after=T('tempo')))])
C.add(card('x', 'AUMENTO', 'OUTRA PESSOA'), T('aumento'), t1, x=110, y=170, rot=-6, sound='buzz', vol=0.5)
C.add(pillv('NOME NEM DISCUTIDO', 'NA DIRETORIA', 76), T('nome'), t1, x=None, y=620, sound='tick'); centered()
C.sfx(T('decidido'), 'thud', 0.5)

# 3 FATO MAIS FORTE — 17h: amanhã de manhã ele vai ser demitido
t_amanha = T('manhã', after=T('cinco'))
t0, t1 = T('cinco') - 0.05, T('entrega') - 0.05
C.silence(T('demitido'), 0.7); C.sfx(t_amanha - 1.2, 'riser', 0.5)
C.scene(t0, t1, F.bg_room('office', 'sunset'), [char('s6', 'chefe', 540, 2260, 1.6, 'temple', 'surprise', headonly=True)],
        cam='drama', rot=3, amount=0.07, shake=(T('demitido'),), amb='room', trans='cut')
C.life('s6', t0, t1, bob=10)
C.add(bigclock('17:00'), t0 + 0.05, t1, x=None, y=150, sound='tick'); centered()
C.add(bubble('CHEFE', 'AMANHÃ, DEMITIDO.', '#e8483a', 60), t_amanha, t1, x=110, y=360, anim='up', sound='pop')
C.flash(T('demitido') - 0.02); C.sfx(T('demitido'), 'thud', 0.8)

# …então o Rafa entrega o projeto pronto, com todos os números
t0, t1 = T('entrega') - 0.05, T('você', last=True) - 0.25
C.scene(t0, t1, F.bg_room('office', 'sunset'), [char('s7a', 'rafa', 400, 1900, 1.05, 'up', 'happy'),
        char('s7b', 'chefe', 830, 1900, 0.9, 'shrug', 'worried')], cam='push', amount=0.08, amb='room',
        beams=F.beams_svg(780, 300, 2, '#ffd9a0', -18, 0.2), dust=8, dust_col='#ffd9a0')
C.life('s7a', t0, t1); C.life('s7b', t0, t1)
C.add(card('check', 'PROJETO', 'PRONTO'), T('projeto', after=T('entrega')), t1, x=90, y=170, rot=-6, sound='ting')
C.add(pillv('COM TODOS', 'OS NÚMEROS', 84), T('números'), t1, x=None, y=620, sound='sparkle'); centered()
C.add(tilt('SEM SABER O QUE DIZER', 56, '#fff'), T('dizer'), t1, x=140, y=1000, rot=-4, sound='pop', vol=0.5)
C.sfx(T('pronto'), 'chime', 0.6)

# 4 PERGUNTA FINAL
t0, t1 = T('você', last=True) - 0.25, END + 0.08
C.scene(t0, t1, F.bg_sunburst(), [char('s8', 'rafa', 540, 2330, 1.75, 'point', 'surprise')], cam='push', amount=0.05)
C.life('s8', t0, t1, talk=[(T('você', last=True), END)])
C.sfx(t0 + 0.05, 'notif', 0.8)
C.add(tilt('E VOCÊ?', 120), T('você', last=True), t1, x=280, y=140, rot=-7, sound='sparkle')
C.add(bubble('RAFA', 'CONTINUAVA OU PEDIA DEMISSÃO?', '#3a8dde', 58), T('continuava'), t1, x=100, y=360, anim='up', sound='pop')
# loop: volta ao enquadramento do gancho
gancho(t1, TOTAL, first=False)

C.caption(cap, KEYS, y=830)
t_cinco = T('cinco') - 0.05
t_você = T('você', last=True) - 0.25
MUSIC = [(0, t_cinco, 'comedy'), (t_cinco, t_você, 'tension'), (t_você, TOTAL, 'comedy')]
F.main(C, MUSIC)
