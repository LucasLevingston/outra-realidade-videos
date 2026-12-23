"""Short: E se Pelé, Maradona, Messi e Cristiano jogassem na mesma época? (2D flat, engine/py/futkit.py). Jogadores reais em caricatura, sem escudo nem marca."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import Kit, ball

def J(who, kit, num=None, nome=None, idade='adulto', **k): return dict(who=who, kit=kit, num=num, nome=nome, idade=idade, **k)
def pele(kit='santos', **k): return J('pele', kit, 10, 'PELÉ', **k)
def diego(kit='napoli', **k): return J('maradona', kit, 10, 'MARADONA', **k)
def messi(kit='barca', **k): return J('messi', kit, 10, 'MESSI', **k)
def cris(kit='real', **k): return J('cr7', kit, 7, 'CRISTIANO', **k)
SAN = ('#f4f0e8', '#1d1a26', '#f4f0e8', '#ffd23f'); NAP = ('#4ab8ec', '#f4f0e8', '#4ab8ec', '#ffd23f'); BAR = ('#1f3f94', '#9a1f4a', '#ffd23f', '#9a1f4a')
REA = ('#f8f6f0', '#8f6cc9', '#f8f6f0', '#ffd23f'); MIX = ('#ffd23f', '#8ccdf0', '#c4182c', '#f4f0e8')

K = Kit(PROJ); C = K.C; at = K.at
END = K.total - 0.45

def quatro(pose='up', face='laugh'):
    return [pele('brasil', pose=pose, face=face), diego('argentina', pose=pose, face=face), messi('argentina', pose=pose, face=face), cris('portugal', pose=pose, face=face)]

# 1 GANCHO
GANCHO = [('OS 4 JUNTOS', '#fff', 118), ('NA MESMA ÉPOCA?', '#ffd23f', 92)]
K.gancho(0, 'em dois mil e doze', quatro(), GANCHO, sun=('#ffe36a', '#4a9be8'))

# 2 — 2012: cada um no seu auge
K.cena('em dois mil e doze', 'pelé tabela', quatro('wave', 'happy'), cores=MIX)
K.pill('TEMPORADA', '2012', at('em dois mil e doze') + 0.1, at('pelé tabela'), 280, 140, 'bell')
K.titulo('OS 4 NO AUGE!', at('com os quatro'), at('pelé tabela'), 510, 100, sound='sparkle')
K.cena('pelé tabela', 'maradona comanda', [pele(face='laugh'), J('coutinho', 'santos', 9, 'COUTINHO', quando='coutinho')], cores=SAN, passes=('tabela', 'coutinho', 'santos'))
K.titulo('TABELINHA NO SANTOS', at('pelé tabela'), at('maradona comanda'), 280, 86, '#fff', sound='swish')
K.cena('maradona comanda', 'messi joga', [diego(pose='point', face='happy'), J('careca', 'napoli', 9, 'CARECA', quando='careca')], cores=NAP, passes=('napoli', 'careca'))
K.titulo('MANDA NO NAPOLI', at('maradona comanda'), at('messi joga'), 280, 100, '#fff', sound='drumroll')
K.cena('messi joga', 'e cristiano tem', [J('xavi', 'barca', 6, 'XAVI', quando='xavi'), messi(face='happy'), J('iniesta', 'barca', 8, 'INIESTA', quando='iniesta')], cores=BAR, passes=('xavi', 'iniesta'))
K.titulo('MESSI E OS MESTRES', at('messi joga'), at('e cristiano tem'), 280, 92, sound='sparkle')
K.cena('e cristiano tem', 'na champions', [J('marcelo', 'real', 12, 'MARCELO', quando='marcelo'), cris(pose='up', face='laugh'), J('benzema', 'real', 9, 'BENZEMA', quando='benzema')], cores=REA, passes=('marcelo', 'benzema'))
K.titulo('CRIS NO REAL', at('e cristiano tem'), at('na champions'), 280, 112, '#fff', sound='cheer')

# 3 — Champions: Napoli x Real
K.cena('na champions', 'com maradona driblando', [diego(face='happy'), cris(face='angry')], cores=('#4ab8ec', '#f8f6f0', '#4ab8ec', '#ffd23f'), festa='elimina')
K.pill('CHAMPIONS', 'NAPOLI × REAL', at('na champions') + 0.1, at('com maradona driblando'), 280, 96, 'whistle')
K.cena('com maradona driblando', 'no mundial de clubes', [J('marcelo', 'real', 12, 'MARCELO', face='surprise'), J('benzema', 'real', 9, 'BENZEMA', face='surprise', pose='shrug'), diego(pose='run', face='happy')],
       cores=NAP, drible=(0, 'driblando'), arranca=(2, 'driblando'), gols=('campo',), shake=('campo',), cam='drama')
K.titulo('DO PRÓPRIO CAMPO!', at('desde'), at('no mundial de clubes'), 280, 96, sound='horn')

# 4 — Mundial de Clubes: Pelé x Messi
def chapeu():
    p = K.cena('no mundial de clubes', 'e faz três', [pele(pose='run', face='happy'), J('iniesta', 'barca', 8, 'INIESTA', face='surprise', pose='shrug')], cores=SAN)
    a = at('chapéu')
    bid = C.add(ball(110), at('no mundial de clubes'), at('e faz três'), x=330, y=1690, anim='none', sound=None)
    C.tween('#' + bid, {'x': 0, 'rotation': 0}, {'x': 640, 'rotation': 720, 'duration': 0.9, 'ease': 'none'}, a)
    C.tween('#' + bid, {'y': 0}, {'y': -620, 'duration': 0.45, 'repeat': 1, 'yoyo': True, 'ease': 'power2.out'}, a)
    C.sfx(a, 'kick', 0.9); C.sfx(a + 0.45, 'boing', 0.7)
chapeu()
K.titulo('QUE CHAPÉU!', at('um chapéu'), at('e faz três'), 280, 120, sound='applause')
K.cena('e faz três', 'mas messi responde', [pele(pose='up', face='laugh')], cores=SAN, gols=('faz três', 'três no', 'no barcelona'), festa='barcelona')
K.pill('PELÉ', '3 GOLS', at('no barcelona'), at('mas messi responde'), 280, 140, 'ting')
K.cena('mas messi responde', 'e o jogo só', [messi(pose='up', face='laugh')], cores=BAR, gols=('mas messi', 'responde', 'com três'), festa='responde')
K.placar('SANTOS', 3, 3, 'BARÇA', at('com três'), at('e o jogo só'), 420)
K.cena('e o jogo só', 'em dois mil e catorze', [pele(face='worried'), messi(face='worried')], cores=('#f4f0e8', '#1f3f94', '#ffd23f', '#9a1f4a'), trave=True)
K.stamp('PÊNALTIS!', at('nos pênaltis'), at('em dois mil e catorze'), 290, 420, '#e8483a', -7, 100)

# 5 — Copa de 2014
K.cena('em dois mil e catorze', 'com maradona e messi', quatro('wave', 'happy'), cores=MIX, festa='copa')
K.pill('COPA DO MUNDO', '2014', at('em dois mil e catorze') + 0.1, at('com maradona e messi'), 280, 140, 'bell')
K.cena('com maradona e messi', 'cristiano carregando', [diego('argentina', face='laugh'), messi('argentina', face='happy')], cores=('#8ccdf0', '#f4f0e8', '#8ccdf0', '#ffd23f'), passes=('juntos', 'ataque', 'argentino'))
K.titulo('ATAQUE DOS SONHOS', at('juntos'), at('cristiano carregando'), 280, 92, sound='applause')
K.cena('cristiano carregando', 'e a final entre', [cris('portugal', pose='run', face='angry')], cores=('#c4182c', '#1f6a40', '#c4182c', '#ffd23f'), arranca=(0, 'carregando'), cam='panR')
K.titulo('NAS COSTAS!', at('carregando'), at('e a final entre'), 280, 120, '#fff', sound='swish')
K.cena('e a final entre', 'onde pelé bate', [pele('brasil'), diego('argentina'), messi('argentina')], cores=('#ffd23f', '#8ccdf0', '#2fbf71', '#f4f0e8'))
K.pill('FINAL NO MARACANÃ', 'BRA × ARG', at('e a final entre') + 0.1, at('onde pelé bate'), 280, 130, 'drumroll')
K.cena('onde pelé bate', 'e você', [pele('brasil', pose='run', face='happy')], cores=('#ffd23f', '#2fbf71', '#4a9be8', '#f4f0e8'), trave=True, silencio=True, cam='drama')
K.titulo('ÚLTIMO PÊNALTI!', at('o último'), at('e você'), 300, 104, '#fff', sound='riser')

# 6 PERGUNTA FINAL
K.pergunta('e você', END, 'Quem é o camisa 10 do seu time?', quatro('point', 'happy'),
           opcoes=(('PELÉ OU MARADONA', 'quem seria'), ('MESSI OU CRISTIANO', 'camisa dez')))
K.gancho(END, K.total, quatro(), GANCHO, first=False, sun=('#ffe36a', '#4a9be8'))

SFX = [('e se', 'whistle', .7), ('maradona', 'cheer', .4), ('cristiano', 'applause', .4), ('mesma época', 'riser', .6), ('com os quatro', 'crowd', .7), ('auge', 'sparkle', .6), ('tabela', 'kick', .7), ('coutinho', 'click', .5),
       ('comanda', 'drumroll', .5), ('careca', 'thud', .5), ('xavi', 'click', .5), ('iniesta', 'click', .5), ('marcelo', 'swish', .5), ('benzema', 'kick', .5), ('no real', 'horn', .5), ('na champions', 'bell', .7),
       ('elimina', 'wrong', .5), ('driblando', 'swish', .9), ('próprio', 'crowd', .8), ('campo', 'cheer', 1.0), ('mundial', 'whistle', .6), ('chapéu', 'camera', .6), ('zagueiro', 'applause', .7), ('faz três', 'kick', .9),
       ('barcelona', 'horn', .6), ('mas messi', 'drumroll', .5), ('responde', 'kick', .9), ('com três', 'applause', .9), ('acaba', 'tick', .7), ('pênaltis', 'whistle', .8), ('vem a copa', 'crowd', .8),
       ('juntos', 'bird', .4), ('argentino', 'applause', .6), ('carregando', 'thud', .7), ('portugal', 'cheer', .5), ('a final', 'drumroll', .7), ('maracanã', 'crowd', .9), ('bate', 'tick', .7), ('pênalti', 'kick', .8),
       ('e você', 'swish', .6), ('quem', 'click', .6), ('camisa dez', 'bell', .6), ('seu time', 'cheer', .7)]
MUSICA = [(0, 'em dois mil e doze', 'sport'), ('em dois mil e doze', 'na champions', 'day'), ('na champions', 'em dois mil e catorze', 'epic'),
          ('em dois mil e catorze', 'e a final entre', 'sport'), ('e a final entre', 'e você', 'epic'), ('e você', K.total, 'sport')]
K.fim(['PELÉ', 'MARADONA', 'MESSI', 'CRISTIANO', '2012', 'COUTINHO', 'NAPOLI', 'CARECA', 'XAVI', 'INIESTA', 'MARCELO', 'BENZEMA', 'CHAMPIONS', 'CHAPÉU', '3', 'PÊNALTIS', '2014', 'COPA', 'MARACANÃ', 'PÊNALTI', '10'],
      {'dois mil e doze': '2012', 'dois mil e catorze': '2014', 'camisa dez': 'CAMISA 10'}, SFX, MUSICA)
