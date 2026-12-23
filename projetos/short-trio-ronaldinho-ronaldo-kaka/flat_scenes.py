"""Short: E se Ronaldinho, Ronaldo e Kaká tivessem jogado juntos no auge? (2D flat, engine/py/futkit.py). Jogadores reais em caricatura, sem escudo nem marca."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import Kit

def J(who, kit, num=None, nome=None, **k): return dict(who=who, kit=kit, num=num, nome=nome, **k)
def dinho(kit, **k): return J('ronaldinho', kit, 10 if kit == 'brasil' else 80, 'RONALDINHO', **k)
def feno(kit, **k): return J('ronaldo', kit, 9 if kit == 'brasil' else 99, 'FENÔMENO', **k)
def kaka(kit, **k): return J('kaka', kit, 8 if kit == 'brasil' else 22, 'KAKÁ', **k)
def trio(kit, **k): return [dinho(kit, **k), feno(kit, **k), kaka(kit, **k)]
MILAN = ('#d0342c', '#1d1a26', '#f4f0e8', '#d0342c'); BR = ('#ffd23f', '#2fbf71', '#4a9be8', '#f4f0e8')

K = Kit(PROJ); C = K.C; at = K.at
END = K.total - 0.45

# 1 GANCHO
GANCHO = [('O TRIO JUNTO', '#fff', 112), ('NO AUGE?', '#ffd23f', 132)]
K.gancho(0, 'em dois mil e cinco', trio('brasil', pose='up', face='laugh'), GANCHO)

# 2 — 2005: Milan
K.cena('em dois mil e cinco', 'ao lado de cafu', trio('milan', pose='wave'), cores=MILAN, festa='milan')
K.pill('TEMPORADA', '2005', at('em dois mil e cinco') + 0.15, at('os três vestem'), 260, 130, 'bell')
K.titulo('TRIO NO MILAN!', at('os três vestem'), at('ao lado de cafu'), 260, 100, sound='sparkle')
K.cena('ao lado de cafu', 'e goleiam', [J('cafu', 'milan', 2, 'CAFU', quando='cafu'), J('maldini', 'milan', 3, 'MALDINI', quando='maldini'),
        J('pirlo', 'milan', 21, 'PIRLO', quando='pirlo'), J('shevchenko', 'milan', 7, 'SHEVA', quando='shevchenko')], cores=MILAN)
K.titulo('QUE ELENCO!', at('ao lado de cafu') + 0.1, at('e goleiam'), 260, 108, '#fff')
K.cena('e goleiam', 'na final da champions', trio('milan', pose='up', face='laugh'), cores=MILAN, gols=('goleiam', 'inter', 'por cinco'), festa='por cinco', cam='drama')
K.titulo('CLÁSSICO!', at('e goleiam'), at('por cinco'), 250, 116, '#fff')
K.placar('MILAN', 5, 0, 'INTER', at('cinco a zero'), at('na final da champions'), 420)

# final em Istambul
K.cena('na final da champions', 'mas ronaldinho', [J('gerrard', 'liverpool', 8, 'GERRARD', face='angry', pose='run'), J('maldini', 'milan', 3, 'MALDINI', face='worried')],
       cores=('#c4182c', '#f4f0e8', '#d0342c', '#1d1a26'), arranca=(0, 'tenta puxar'))
K.pill('FINAL DA CHAMPIONS', 'ISTAMBUL', at('na final da champions') + 0.1, at('gerrard'), 270, 110, 'whistle')
K.titulo('GERRARD VAI PRA CIMA!', at('gerrard'), at('mas ronaldinho'), 280, 86, '#ff6a5a', sound='swish')
K.cena('mas ronaldinho', 'o fenômeno marca', [dinho('milan', face='laugh', pose='wave'), feno('milan', face='happy')], cores=MILAN, passes=('dois passes', 'calcanhar'))
K.titulo('DE CALCANHAR!', at('dois passes'), at('o fenômeno marca'), 260, 108, sound='boing')
K.pill('PASSES DO BRUXO', '2', at('passes'), at('o fenômeno marca'), 420, 120, 'ting')
K.cena('o fenômeno marca', 'e kaká fecha', [feno('milan', pose='up', face='laugh')], cores=MILAN, gols=('marca', 'três vezes', 'vezes'), festa='três vezes')
K.titulo('HAT-TRICK!', at('três vezes'), at('e kaká fecha'), 250, 120, sound='horn')
K.placar('MILAN', 3, 1, 'LIVERPOOL', at('vezes'), at('e kaká fecha'), 420, 'tick')
K.cena('e kaká fecha', 'em dois mil e seis', trio('milan', pose='cheer', face='laugh'), cores=MILAN, gols=('fecha',), taca=('champions', 'quatro a um'))
K.placar('MILAN', 4, 1, 'LIVERPOOL', at('quatro a um'), at('em dois mil e seis'), 420)
K.titulo('CAMPEÃO!', at('quatro a um') + 0.2, at('em dois mil e seis'), 250, 120, sound='applause')

# Copa de 2006
K.cena('em dois mil e seis', 'com roberto carlos', trio('brasil', pose='wave'), cores=BR, festa='copa')
K.pill('COPA DO MUNDO', '2006', at('em dois mil e seis') + 0.1, at('com roberto carlos'), 270, 130, 'bell')
K.cena('com roberto carlos', 'derruba a frança', [J('roberto_carlos', 'brasil', 6, 'R. CARLOS', face='laugh', quando='roberto'), J('adriano', 'brasil', 7, 'ADRIANO', pose='up', quando='adriano')], cores=BR)
K.titulo('E AINDA TEM ELES!', at('com roberto carlos') + 0.1, at('derruba a frança'), 270, 90, '#fff')
K.cena('derruba a frança', 'e na final contra', [J('zidane', 'franca', 10, 'ZIDANE', face='surprise', pose='shrug'), dinho('brasil', pose='up', face='laugh')],
       cores=('#ffd23f', '#1f3a7a', '#2fbf71', '#f4f0e8'), gols=('bruxo',), shake=('bruxo',))
K.titulo('FALTA DO BRUXO!', at('uma falta'), at('e na final contra'), 260, 100)
K.placar('BRASIL', 1, 0, 'FRANÇA', at('bruxo') + 0.3, at('e na final contra'), 420, 'tick')
K.cena('e na final contra', 'kaká arranca', [J('buffon', 'goleiro_p', 1, 'BUFFON', face='angry', pose='hang')], cores=('#1f62c8', '#ffd23f', '#f4f0e8', '#2fbf71'), trave=True)
K.pill('FINAL DA COPA', 'BRASIL × ITÁLIA', at('e na final contra') + 0.1, at('kaká arranca'), 270, 96, 'whistle')
K.cena('kaká arranca', 'ronaldo empurra', [kaka('brasil', pose='run', face='happy')], cores=BR, arranca=(0, 'arranca'), cam='panR')
K.titulo('ARRANCADA!', at('arranca'), at('ronaldo empurra'), 250, 118, sound='swish')
K.pill('CORRIDA DE', '70 METROS', at('setenta'), at('ronaldo empurra'), 420, 110, 'ting')
K.cena('ronaldo empurra', 'e o brasil é hexa', [feno('brasil', pose='run', face='happy'), J('buffon', 'goleiro_p', 1, 'BUFFON', face='surprise', pose='shrug')],
       cores=BR, gols=('empurra',), shake=('pra rede',), silencio=True, cam='drama')
K.titulo('PRA REDE!', at('pra rede'), at('e o brasil é hexa'), 270, 128, '#fff', sound='thud')
K.cena('e o brasil é hexa', 'e você', trio('brasil', pose='up', face='laugh'), cores=BR, taca=('mundo', 'hexa'), festa='brasil', flash='hexa')
K.titulo('BRASIL HEXA!', at('hexa'), at('e você'), 270, 128, sound='sparkle')

# 3 PERGUNTA FINAL
K.pergunta('e você', END, 'Quem bate o último pênalti da final?', trio('brasil', pose='point'),
           opcoes=(('RONALDINHO', 'qual'), ('FENÔMENO', 'três escolheria'), ('KAKÁ', 'pênalti')))
K.gancho(END, K.total, trio('brasil', pose='up', face='laugh'), GANCHO, first=False)

SFX = [('e se', 'whistle', .7), ('ronaldo fenômeno', 'cheer', .5), ('kaká', 'ting', .5), ('tivessem', 'riser', .5), ('auge', 'crowd', .6),
       ('os três', 'applause', .5), ('milan', 'sparkle', .7), ('cafu', 'kick', .6), ('maldini', 'click', .5), ('pirlo', 'ting', .5), ('shevchenko', 'horn', .5),
       ('a inter', 'camera', .6), ('zero', 'horn', .6), ('clássico', 'cheer', .7), ('istambul', 'drumroll', .6), ('puxar', 'crowd', .5), ('virada', 'wrong', .5), ('liverpool', 'applause', .5),
       ('ronaldinho dá', 'swish', .6), ('calcanhar', 'kick', .8), ('o fenômeno', 'drumroll', .5), ('três vezes', 'applause', .7), ('quatro', 'bell', .6), ('a um', 'camera', .7),
       ('o trio', 'bird', .4), ('pra copa', 'whistle', .7), ('roberto', 'kick', .6), ('adriano', 'thud', .5), ('derruba', 'thud', .7), ('zidane', 'buzz', .4), ('falta', 'whistle', .8), ('bruxo', 'kick', 1.0),
       ('itália', 'drumroll', .6), ('buffon', 'camera', .5), ('setenta', 'riser', .6), ('metros', 'crowd', .7), ('rede', 'cheer', 1.0), ('hexa', 'applause', 1.0),
       ('e você', 'swish', .6), ('escolheria', 'click', .6), ('último', 'tick', .6), ('pênalti', 'whistle', .7), ('uma final', 'cheer', .7)]
MUSICA = [(0, 'em dois mil e cinco', 'sport'), ('em dois mil e cinco', 'na final da champions', 'day'), ('na final da champions', 'em dois mil e seis', 'epic'),
          ('em dois mil e seis', 'e você', 'sport'), ('e você', K.total, 'sport')]
K.fim(['RONALDINHO', 'FENÔMENO', 'KAKÁ', 'AUGE', '2005', 'MILAN', 'CAFU', 'MALDINI', 'PIRLO', 'SHEVCHENKO', '5', 'CHAMPIONS', 'GERRARD', 'CALCANHAR', '3', '2006', 'COPA', 'ZIDANE', 'BRUXO', 'BUFFON', '70', 'HEXA', 'PÊNALTI'],
      {'dois mil e cinco': '2005', 'dois mil e seis': '2006', 'cinco a zero': '5 A 0', 'quatro a um': '4 A 1', 'setenta': '70'}, SFX, MUSICA)
