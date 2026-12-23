"""Short: E se Messi e Cristiano Ronaldo fossem brasileiros? (2D flat, engine/py/futkit.py). Jogadores reais em caricatura, sem escudo nem marca."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import Kit

def J(who, kit, num=None, nome=None, idade='adulto', **k): return dict(who=who, kit=kit, num=num, nome=nome, idade=idade, **k)
def messi(kit='brasil', idade='adulto', num=10, **k): return J('messi', kit, num, 'MESSI', idade, **k)
def cris(kit='brasil', idade='adulto', num=7, **k): return J('cr7', kit, num, 'CRIS', idade, **k)
FLA = ('#c8102e', '#1d1a26', '#f4f0e8', '#c8102e'); SAN = ('#f4f0e8', '#1d1a26', '#f4f0e8', '#ffd23f'); BR = ('#ffd23f', '#2fbf71', '#4a9be8', '#f4f0e8')

K = Kit(PROJ); C = K.C; at = K.at
END = K.total - 0.45

# 1 GANCHO
GANCHO = [('BRASILEIROS?', '#ffd23f', 130), ('MESSI E CR7', '#fff', 118)][::-1]
K.gancho(0, 'em dois mil e nove', [messi(pose='up', face='laugh'), cris(pose='up', face='laugh')], GANCHO)

# 2 — 2009: Cris no Flamengo
fla = [J('adriano', 'flamengo', 10, 'ADRIANO', quando='adriano'), cris('flamengo', 'jovem', face='laugh'), J('petkovic', 'flamengo', 43, 'PETKOVIC', quando='petkovic')]
K.cena('em dois mil e nove', 'marca vinte e oito', fla, cores=FLA, festa='flamengo')
K.pill('TEMPORADA', '2009', at('em dois mil e nove') + 0.1, at('o cris joga'), 270, 130, 'bell')
K.titulo('CRIS NO MENGÃO!', at('o cris joga'), at('marca vinte e oito'), 260, 100, sound='cheer')
K.cena('marca vinte e oito', 'e levanta', [cris('flamengo', 'jovem', pose='run', face='happy')], cores=FLA, gols=('marca', 'vinte e oito', 'gols'))
K.pill('ARTILHEIRO', '28 GOLS', at('vinte e oito'), at('e levanta'), 280, 130, 'coin')
K.cena('e levanta', 'dois anos depois', [J('adriano', 'flamengo', 10, 'ADRIANO', pose='cheer'), cris('flamengo', 'jovem', pose='up', face='laugh'), J('petkovic', 'flamengo', 43, 'PETKOVIC', pose='cheer')],
       cores=FLA, taca=('champions', 'levanta'), festa='levanta', flash='brasileirão')
K.titulo('BRASILEIRÃO!', at('brasileirão'), at('dois anos depois'), 260, 120, sound='horn')

# 2011: Messi no Santos
san = [J('neymar', 'santos', 11, 'NEYMAR', 'jovem', quando='neymar'), messi('santos', 'jovem', face='happy'), J('ganso', 'santos', 8, 'GANSO', quando='ganso')]
K.cena('dois anos depois', 'passa por meio', san, cores=SAN)
K.pill('TEMPORADA', '2011', at('dois anos depois') + 0.1, at('messi forma'), 270, 130, 'bell')
K.titulo('NOVO TRIO NO SANTOS!', at('messi forma'), at('passa por meio'), 260, 92, '#fff', sound='sparkle')
K.cena('passa por meio', 'e conquista', [messi('santos', 'jovem', pose='run', face='happy')], cores=('#f4f0e8', '#ffd23f', '#1d1a26', '#f4f0e8'),
       arranca=(0, 'passa'), gols=('peñarol',), cam='panR')
K.titulo('PASSA POR TODOS!', at('passa por meio'), at('do peñarol'), 260, 100, sound='swish')
K.pill('CONTRA O', 'PEÑAROL', at('do peñarol'), at('e conquista'), 280, 120, 'whistle')
K.cena('e conquista', 'no mundial', [J('neymar', 'santos', 11, 'NEYMAR', 'jovem', pose='cheer'), messi('santos', 'jovem', pose='up', face='laugh'), J('ganso', 'santos', 8, 'GANSO', pose='cheer')],
       cores=SAN, taca=('liberta', 'libertadores'), festa='conquista')
K.titulo('LIBERTADORES!', at('libertadores'), at('no mundial'), 260, 110, sound='cheer')

# Mundial de Clubes
mund = [messi('santos', 'jovem'), J('neymar', 'santos', 11, 'NEYMAR', 'jovem'), J('xavi', 'barca', 6, 'XAVI', quando='xavi'), J('iniesta', 'barca', 8, 'INIESTA', quando='iniesta')]
K.cena('no mundial', 'e vence', mund, cores=('#1f3f94', '#f4f0e8', '#9a1f4a', '#f4f0e8'))
K.pill('MUNDIAL DE CLUBES', 'SANTOS × BARÇA', at('no mundial') + 0.1, at('e vence'), 280, 96, 'drumroll')
K.cena('e vence', 'em dois mil e catorze', [messi('santos', 'jovem', pose='up', face='laugh'), J('xavi', 'barca', 6, 'XAVI', face='worried', pose='shrug')],
       cores=SAN, gols=('vence', 'três a dois'), taca=None, festa='vence', cam='drama')
K.placar('SANTOS', 3, 2, 'BARÇA', at('três a dois'), at('em dois mil e catorze'), 420)
K.titulo('DEU SANTOS!', at('três a dois') + 0.2, at('em dois mil e catorze'), 260, 116, sound='applause')

# 2014: a Seleção
K.cena('em dois mil e catorze', 'com thiago', [messi(pose='wave'), cris(pose='wave')], cores=BR, festa='seleção')
K.pill('COPA DO MUNDO', '2014', at('em dois mil e catorze') + 0.1, at('com thiago'), 270, 130, 'bell')
K.titulo('OS DOIS DE AMARELO!', at('se juntam'), at('com thiago'), 480, 90, '#fff', sound='sparkle')
K.cena('com thiago', 'e na semifinal', [J('thiago_silva', 'brasil', 3, 'THIAGO SILVA', quando='thiago'), J('julio_cesar', 'goleiro_v', 12, 'JÚLIO CÉSAR', quando='júlio')], cores=BR, trave=True)
K.titulo('A DEFESA FECHADA!', at('com thiago') + 0.2, at('e na semifinal'), 270, 96)
K.cena('e na semifinal', 'porque messi dá', [J('neuer', 'goleiro_l', 1, 'NEUER', face='worried'), messi(face='happy'), cris(face='happy')], cores=('#ffd23f', '#1d1a26', '#f4f0e8', '#c4182c'))
K.pill('SEMIFINAL', 'BRASIL × ALEMANHA', at('e na semifinal') + 0.1, at('não existe'), 280, 90, 'whistle')
K.stamp('7 × 1 CANCELADO', at('não existe'), at('porque messi dá'), 170, 420, '#e8483a', -7, 82)
K.cena('porque messi dá', 'e cris marca', [messi(face='happy'), cris(face='laugh', pose='cheer')], cores=BR, passes=('messi dá', 'três assistências', 'assistências'))
K.pill('MESSI', '3 ASSISTÊNCIAS', at('três assistências'), at('e cris marca'), 300, 100, 'ting')
K.cena('e cris marca', 'na final no maracanã', [cris(pose='up', face='laugh')], cores=BR, gols=('cris marca', 'marca três', 'três gols'), festa='três gols', shake=('três gols',))
K.titulo('HAT-TRICK DO CRIS!', at('três gols'), at('na final no maracanã'), 270, 96, sound='horn')

# final no Maracanã
fin = [messi(), cris(), J('di_maria', 'argentina', 7, 'DI MARÍA', quando='di maría', face='happy'), J('higuain', 'argentina', 9, 'HIGUAÍN', quando='higuaín', face='happy')]
K.cena('na final no maracanã', 'o placar fica', fin, cores=('#8ccdf0', '#ffd23f', '#f4f0e8', '#2fbf71'))
K.pill('FINAL NO MARACANÃ', 'BRA × ARG', at('na final no maracanã') + 0.1, at('o placar fica'), 280, 120, 'drumroll')
K.cena('o placar fica', 'e o brasil é hexa', [messi(pose='run', face='happy'), J('di_maria', 'argentina', 7, 'DI MARÍA', face='worried', pose='shrug')],
       cores=BR, gols=('fica', 'dois a um'), silencio=True, cam='drama', shake=('dois a um',))
K.placar('BRASIL', 2, 1, 'ARGENTINA', at('dois a um'), at('e o brasil é hexa'), 420)
K.cena('e o brasil é hexa', 'e você daria', [messi(pose='up', face='laugh'), J('thiago_silva', 'brasil', 3, 'THIAGO SILVA', pose='cheer', face='laugh'), cris(pose='up', face='laugh')],
       cores=BR, taca=('mundo', 'hexa'), festa='brasil é', flash='hexa')
K.titulo('BRASIL HEXA!', at('hexa'), at('e você daria'), 270, 128, sound='sparkle')

# 3 PERGUNTA FINAL
K.pergunta('e você daria', END, 'A camisa 10 é de quem?', [messi(pose='point'), cris(pose='point')], opcoes=(('MESSI', 'pro messi'), ('CRISTIANO', 'pro cristiano')))
K.gancho(END, K.total, [messi(pose='up', face='laugh'), cris(pose='up', face='laugh')], GANCHO, first=False)

SFX = [('e se', 'whistle', .7), ('cristiano', 'cheer', .5), ('fossem', 'riser', .5), ('brasileiros', 'crowd', .7), ('o cris', 'kick', .6), ('flamengo', 'applause', .6), ('adriano', 'thud', .5), ('petkovic', 'ting', .5),
       ('marca', 'kick', .8), ('gols', 'horn', .5), ('levanta', 'applause', .8), ('brasileirão', 'camera', .7), ('messi forma', 'sparkle', .5), ('neymar', 'swish', .6), ('ganso', 'bird', .5), ('passa', 'swish', .9),
       ('meio time', 'boing', .6), ('peñarol', 'drumroll', .5), ('conquista', 'crowd', .7), ('libertadores', 'bell', .6), ('daquele', 'whistle', .6), ('encara', 'drumroll', .5), ('xavi', 'click', .5), ('iniesta', 'click', .5),
       ('vence', 'kick', .8), ('três a dois', 'camera', .6), ('se juntam', 'applause', .5), ('thiago', 'thud', .5), ('césar', 'swish', .5), ('alemanha', 'drumroll', .6), ('sete a um', 'wrong', .8), ('porque', 'whistle', .5),
       ('assistências', 'ting', .7), ('cris marca', 'kick', 1.0), ('três gols', 'applause', .9), ('maracanã', 'crowd', .9), ('argentina', 'drumroll', .6), ('di maría', 'click', .5), ('higuaín', 'click', .5), ('placar', 'tick', .6),
       ('um e o', 'cheer', 1.0), ('hexa', 'applause', 1.0), ('e você daria', 'swish', .6), ('camisa dez', 'tick', .6), ('pro messi', 'click', .6), ('pro cristiano', 'whistle', .6)]
MUSICA = [(0, 'em dois mil e nove', 'sport'), ('em dois mil e nove', 'no mundial', 'day'), ('no mundial', 'em dois mil e catorze', 'epic'),
          ('em dois mil e catorze', 'na final no maracanã', 'sport'), ('na final no maracanã', 'e você daria', 'epic'), ('e você daria', K.total, 'sport')]
K.fim(['MESSI', 'CRISTIANO', 'CRIS', 'BRASILEIROS', '2009', 'FLAMENGO', 'ADRIANO', 'PETKOVIC', '28', 'BRASILEIRÃO', 'NEYMAR', 'GANSO', 'SANTOS', 'PEÑAROL', 'LIBERTADORES', 'BARCELONA', 'XAVI', 'INIESTA', '2014', 'HEXA', 'MARACANÃ', '10'],
      {'dois mil e nove': '2009', 'vinte e oito': '28', 'três a dois': '3 A 2', 'dois mil e catorze': '2014', 'sete a um': '7 A 1', 'dois a um': '2 A 1'}, SFX, MUSICA)
