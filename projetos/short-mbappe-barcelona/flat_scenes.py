"""Short: E se Mbappé tivesse escolhido o Barcelona? (2D flat, engine/py/futkit.py). Jogadores reais em caricatura, sem escudo nem marca."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import futkit
from futkit import Kit

def J(who, kit, num=None, nome=None, idade='adulto', **k): return dict(who=who, kit=kit, num=num, nome=nome, idade=idade, **k)
def mbappe(num=7, idade='jovem', **k): return J('mbappe', 'barca', num, 'MBAPPÉ', idade, **k)
def messi(**k): return J('messi', 'barca', 10, 'MESSI', **k)
BAR = ('#1f3f94', '#9a1f4a', '#ffd23f', '#9a1f4a'); REA = ('#f8f6f0', '#8f6cc9', '#1f3f94', '#9a1f4a')
def bola_de_ouro():
    """troféu: bola dourada sobre base"""
    OL = futkit.OL
    return (f'<svg viewBox="0 0 200 240" width="250" height="300" style="display:block;overflow:visible"><circle cx="100" cy="88" r="78" fill="#ffd23f" stroke="{OL}" stroke-width="8"/>'
            f'<polygon points="100,62 126,80 116,110 84,110 74,80" fill="#d89a20" stroke="{OL}" stroke-width="5"/><path d="M100,62 V12 M126,80 L172,66 M116,110 L144,150 M84,110 L56,150 M74,80 L28,66" stroke="#d89a20" stroke-width="7"/>'
            f'<path d="M56,44 Q36,70 40,104" fill="none" stroke="#fff6c8" stroke-width="10" stroke-linecap="round"/><path d="M76,166 h48 l14,34 h-76Z" fill="#c9a03a" stroke="{OL}" stroke-width="7"/><rect x="44" y="198" width="112" height="34" rx="8" fill="#6a4632" stroke="{OL}" stroke-width="7"/></svg>')
futkit.TACA['bola'] = bola_de_ouro

K = Kit(PROJ); C = K.C; at = K.at
END = K.total - 0.45

# 1 GANCHO
GANCHO = [('MBAPPÉ', '#fff', 140), ('NO BARÇA?', '#ffd23f', 132)]
K.gancho(0, 'em dois mil e dezessete', [mbappe(pose='up', face='laugh')], GANCHO, sun=('#ffd23f', '#1f3f94'))

# 2 — 2017
K.cena('em dois mil e dezessete', 'ele chega', [mbappe(pose='wave', face='happy')], cores=BAR)
K.pill('TEMPORADA', '2017', at('em dois mil e dezessete') + 0.1, at('com dezoito'), 270, 130, 'bell')
K.pill('IDADE', '18 ANOS', at('com dezoito'), at('ele chega'), 270, 130, 'ting')
K.cena('ele chega', 'forma ataque', [J('neymar', 'barca', 11, 'NEYMAR', face='happy', pose='wave'), mbappe(11, face='laugh')], cores=BAR, flash='neymar')
K.titulo('A VAGA DE NEYMAR!', at('pra vaga'), at('forma ataque'), 270, 96, sound='swish')
K.cena('forma ataque', 'e marca duas', [messi(quando='messi'), mbappe(pose='up', face='laugh'), J('suarez', 'barca', 9, 'SUÁREZ', quando='suárez')], cores=BAR, passes=('messi', 'suárez'))
K.titulo('NOVO ATAQUE!', at('forma ataque'), at('e marca duas'), 260, 116, '#fff', sound='sparkle')
K.cena('e marca duas', 'na final da champions', [mbappe(pose='run', face='happy')], cores=BAR, gols=('marca', 'duas vezes'), festa='duas vezes', shake=('estreia',))
K.pill('NA ESTREIA', '2 GOLS', at('duas vezes'), at('na final da champions'), 280, 140, 'ting')

# 3 — final da Champions 2018
K.cena('na final da champions', 'ele passa por', [mbappe(face='happy'), J('cr7', 'real', 7, 'CRISTIANO', face='angry')], cores=REA)
K.pill('FINAL DA CHAMPIONS', '2018', at('na final da champions') + 0.1, at('ele passa por'), 280, 130, 'drumroll')
K.cena('ele passa por', 'faz dois no real', [J('ramos', 'real', 4, 'SERGIO RAMOS', face='surprise'), mbappe(pose='run', face='happy')], cores=BAR, drible=(0, 'sergio ramos'), arranca=(1, 'passa'))
K.titulo('DEIXOU PRA TRÁS!', at('passa por'), at('faz dois no real'), 270, 100, sound='swish')
K.cena('faz dois no real', 'e o barça vence', [J('cr7', 'real', 7, 'CRISTIANO', face='worried', pose='shrug'), mbappe(pose='up', face='laugh')], cores=BAR, gols=('faz dois', 'dois no real'), cam='drama', shake=('dois no real',))
K.titulo('DOIS NO REAL!', at('no real madrid'), at('e o barça vence'), 270, 112, sound='horn')
K.cena('e o barça vence', 'em dois mil e vinte', [messi(pose='cheer', face='laugh'), mbappe(pose='up', face='laugh'), J('suarez', 'barca', 9, 'SUÁREZ', pose='cheer', face='laugh')], cores=BAR, taca=('champions', 'vence'), festa='vence')
K.placar('BARÇA', 3, 1, 'REAL MADRID', at('três a um'), at('em dois mil e vinte'), 420)

# 4 — 2020: Bayern
K.cena('em dois mil e vinte', 'no lugar do', [J('neuer', 'bayern', 1, 'NEUER', face='angry', quando='neuer'), mbappe(face='happy'), J('lewandowski', 'bayern', 9, 'LEWA', face='angry', quando='lewandowski')],
       cores=('#d8232a', '#f4f0e8', '#1f3f94', '#ffd23f'), trave=True)
K.pill('CONTRA O BAYERN', '2020', at('em dois mil e vinte') + 0.1, at('no lugar do'), 280, 130, 'drumroll')
K.cena('no lugar do', 'com três gols', [J('neuer', 'bayern', 1, 'NEUER', face='surprise', pose='shrug'), mbappe(face='laugh', pose='cheer')], cores=BAR, gols=('cinco', 'quatro'), cam='drama')
K.stamp('8 × 2 NUNCA!', at('do oito a dois'), at('vem um'), 210, 330, '#e8483a', -8, 100)
K.placar('BARÇA', 5, 4, 'BAYERN', at('cinco a quatro'), at('com três gols'), 420)
K.cena('com três gols', 'quando messi', [mbappe(pose='up', face='laugh')], cores=BAR, gols=('com três', 'três gols', 'francês'), festa='três gols', shake=('francês',))
K.titulo('HAT-TRICK!', at('três gols do'), at('quando messi'), 280, 130, sound='applause')

# 5 — dono do time
K.cena('quando messi', 'ele vira', [messi(pose='wave'), mbappe(face='worried')], cores=BAR)
K.titulo('ADEUS, MESSI', at('quando messi') + 0.1, at('ele vira'), 280, 110, '#fff', sound='applause')
K.cena('ele vira', 'faz quatro gols', [J('pedri', 'barca', 8, 'PEDRI', quando='pedri'), mbappe(10, 'adulto', pose='up', face='laugh'), J('gavi', 'barca', 6, 'GAVI', quando='gavi'), J('yamal', 'barca', 19, 'YAMAL', quando='lamine')],
       cores=BAR, passes=('gavi', 'lamine'), festa='dono')
K.titulo('O DONO DO TIME!', at('o dono'), at('faz quatro gols'), 270, 106, sound='sparkle')
K.cena('faz quatro gols', 'contra o real de', [mbappe(10, 'adulto', pose='run', face='happy')], cores=BAR, gols=('faz quatro', 'quatro gols', 'clássico'), festa='clássico')
K.pill('NUM CLÁSSICO', '4 GOLS', at('quatro gols'), at('contra o real de'), 280, 140, 'coin')
K.cena('contra o real de', 'e ganha a primeira', [J('vinicius', 'real', 7, 'VINI JR', face='worried', quando='vinícius'), mbappe(10, 'adulto', face='laugh'), J('benzema', 'real', 9, 'BENZEMA', face='worried', quando='benzema')], cores=BAR, shake=('benzema',))
K.placar('BARÇA', 4, 0, 'REAL', at('contra o real') + 0.1, at('e ganha a primeira'), 420, 'tick')
K.cena('e ganha a primeira', 'e você', [mbappe(10, 'adulto', pose='up', face='laugh')], cores=('#ffd23f', '#f4f0e8', '#1f3f94', '#9a1f4a'), taca=('bola', 'primeira'), festa='primeira', flash='bola de ouro',
       fila=dict(sc=0.74, y=1860))
K.titulo('BOLA DE OURO!', at('bola de ouro'), at('e você'), 270, 120, sound='sparkle')

# 6 PERGUNTA FINAL
K.pergunta('e você', END, 'No Barça, ele já era o melhor do mundo?', [mbappe(10, 'adulto', pose='point', face='happy')], opcoes=(('JÁ ERA!', 'seria'), ('AINDA NÃO', 'do mundo')))
K.gancho(END, K.total, [mbappe(pose='up', face='laugh')], GANCHO, first=False, sun=('#ffd23f', '#1f3f94'))

SFX = [('e se', 'whistle', .7), ('mbappé', 'cheer', .5), ('escolhido', 'riser', .5), ('barcelona', 'crowd', .7), ('dezoito', 'bell', .6), ('ele chega', 'swish', .7), ('neymar', 'applause', .6), ('messi', 'kick', .6), ('suárez', 'kick', .6),
       ('marca', 'kick', .9), ('duas vezes', 'horn', .6), ('estreia', 'applause', .8), ('na final', 'drumroll', .7), ('passa', 'swish', .9), ('ramos', 'boing', .7), ('faz dois', 'kick', .9), ('cristiano', 'wrong', .5), ('vence', 'applause', .8), ('três a um', 'camera', .7),
       ('contra o bayern', 'drumroll', .6), ('neuer', 'thud', .5), ('lewandowski', 'click', .5), ('oito a dois', 'buzz', .6), ('cinco a quatro', 'cheer', .9), ('três gols', 'applause', 1.0), ('francês', 'camera', .6),
       ('se despede', 'applause', .7), ('dono', 'riser', .6), ('pedri', 'click', .5), ('gavi', 'click', .5), ('lamine', 'sparkle', .6), ('faz quatro', 'kick', 1.0), ('clássico', 'crowd', .9), ('vinícius', 'thud', .5), ('benzema', 'wrong', .5),
       ('e ganha', 'drumroll', .7), ('primeira', 'bell', .7), ('ouro', 'applause', 1.0), ('e você', 'swish', .6), ('acha', 'click', .6), ('melhor', 'tick', .6), ('do mundo', 'cheer', .7)]
MUSICA = [(0, 'em dois mil e dezessete', 'sport'), ('em dois mil e dezessete', 'na final da champions', 'day'), ('na final da champions', 'quando messi', 'epic'),
          ('quando messi', 'e ganha a primeira', 'sport'), ('e ganha a primeira', 'e você', 'epic'), ('e você', K.total, 'sport')]
K.fim(['MBAPPÉ', 'BARCELONA', '2017', '18', 'NEYMAR', 'MESSI', 'SUÁREZ', '2018', 'RAMOS', 'CRISTIANO', '2020', 'BAYERN', 'NEUER', '4', 'PEDRI', 'GAVI', 'YAMAL', 'VINÍCIUS', 'BENZEMA', 'BOLA', 'OURO', 'MUNDO'],
      {'dois mil e dezessete': '2017', 'dezoito': '18', 'dois mil e dezoito': '2018', 'três a um': '3 A 1', 'dois mil e vinte': '2020', 'oito a dois': '8 A 2', 'cinco a quatro': '5 A 4'}, SFX, MUSICA)
