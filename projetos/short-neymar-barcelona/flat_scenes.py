"""Short: E se Neymar nunca tivesse saído do Barcelona? (2D flat, engine/py/futkit.py). Jogadores reais em caricatura, sem escudo nem marca."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import Kit

def J(who, kit, num=None, nome=None, idade='adulto', **k): return dict(who=who, kit=kit, num=num, nome=nome, idade=idade, **k)
def ney(num=11, idade='adulto', kit='barca', **k): return J('neymar', kit, num, 'NEYMAR', idade, **k)
def messi(**k): return J('messi', 'barca', 10, 'MESSI', **k)
def suarez(**k): return J('suarez', 'barca', 9, 'SUÁREZ', **k)
BAR = ('#1f3f94', '#9a1f4a', '#ffd23f', '#9a1f4a')

K = Kit(PROJ); C = K.C; at = K.at
END = K.total - 0.45

# 1 GANCHO
GANCHO = [('E SE NEY', '#fff', 130), ('NUNCA SAÍSSE?', '#ffd23f', 110)]
K.gancho(0, 'em dois mil e dezessete', [ney(idade='jovem', pose='up', face='laugh')], GANCHO, sun=('#ffd23f', '#a5123f'))

# 2 — 2017: não ao Paris, trio MSN
K.cena('em dois mil e dezessete', 'segue no trio', [ney(idade='jovem', pose='wave', face='laugh')], cores=BAR, festa='não')
K.pill('TEMPORADA', '2017', at('em dois mil e dezessete') + 0.1, at('ele diz'), 260, 130, 'bell')
K.stamp('PARIS? NÃO!', at('não ao paris'), at('segue no trio'), 260, 380, '#e8483a', -7, 92)
K.cena('segue no trio', 'e em roma', [messi(quando='messi'), ney(idade='jovem', pose='up', face='laugh'), suarez(quando='suárez')], cores=BAR, passes=('messi', 'suárez'))
K.titulo('O TRIO SEGUE!', at('segue no trio'), at('e em roma'), 260, 112, '#fff', sound='sparkle')
K.cena('e em roma', 'impedindo', [ney(idade='jovem', pose='run', face='happy')], cores=('#8a1f36', '#ffb347', '#1f3f94', '#f4f0e8'), gols=('marca', 'duas vezes'), shake=('duas vezes',))
K.pill('EM ROMA', '2 GOLS', at('duas vezes'), at('impedindo'), 280, 130, 'ting')
K.cena('impedindo', 'em dois mil e dezenove', [messi(pose='cheer', face='laugh'), ney(idade='jovem', pose='up', face='laugh'), suarez(pose='cheer', face='laugh')], cores=BAR, festa='impedindo')
K.stamp('SEM VIRADA!', at('a virada'), at('em dois mil e dezenove'), 230, 320, '#2fa86a', -6, 100)
K.titulo('TRAUMA NUNCA EXISTIU', at('virou'), at('em dois mil e dezenove'), 520, 70, '#fff')

# 3 — 2019: Liverpool e Tottenham
K.cena('em dois mil e dezenove', 'mas neymar', [J('salah', 'liverpool', 11, 'SALAH', quando='salah', pose='run', face='angry'), J('van_dijk', 'liverpool', 4, 'VAN DIJK', quando='van')],
       cores=('#c4182c', '#f4f0e8', '#c4182c', '#ffd23f'), arranca=(0, 'salah'))
K.pill('ANFIELD', '2019', at('em dois mil e dezenove') + 0.1, at('mas neymar'), 280, 130, 'drumroll')
K.cena('mas neymar', 'e o barça bate', [ney(pose='run', face='happy'), J('van_dijk', 'liverpool', 4, 'VAN DIJK', face='surprise', pose='shrug')], cores=BAR, gols=('no ângulo',), shake=('ângulo',), silencio=True, cam='drama')
K.titulo('FALTA NO ÂNGULO!', at('uma falta'), at('e o barça bate'), 280, 100)
K.cena('e o barça bate', 'no ano seguinte', [messi(pose='cheer', face='laugh'), ney(pose='up', face='laugh'), suarez(pose='cheer', face='laugh')], cores=BAR, taca=('champions', 'final'), festa='final')
K.placar('BARÇA', 3, 0, 'TOTTENHAM', at('três a zero'), at('no ano seguinte'), 420)
K.titulo('CAMPEÃO!', at('três a zero') + 0.2, at('no ano seguinte'), 250, 120, sound='applause')

# 4 — 2020: Bayern
K.cena('no ano seguinte', 'não existe goleada', [J('neuer', 'bayern', 1, 'NEUER', face='angry'), ney(face='happy')], cores=('#d8232a', '#f4f0e8', '#1f3f94', '#ffd23f'), trave=True)
K.titulo('AGORA É O BAYERN', at('contra o bayern'), at('não existe goleada'), 280, 90, '#fff', sound='swish')
K.cena('não existe goleada', 'porque ele', [J('neuer', 'bayern', 1, 'NEUER', face='surprise', pose='shrug')], cores=('#d8232a', '#f4f0e8', '#d8232a', '#f4f0e8'), trave=True)
K.stamp('8 × 2 NUNCA!', at('de oito a dois'), at('porque ele'), 210, 380, '#e8483a', -8, 100)
K.cena('porque ele', 'quando messi', [J('de_jong', 'barca', 21, 'DE JONG', quando='de jong'), ney(pose='up', face='laugh'), J('ansu_fati', 'barca', 22, 'ANSU FATI', quando='ansu')],
       cores=BAR, gols=('vencem', 'quatro', 'a três'), festa='vencem', cam='drama')
K.placar('BARÇA', 4, 3, 'BAYERN', at('quatro a três'), at('quando messi'), 420)

# 5 — a camisa 10
K.cena('quando messi', 'neymar herda', [messi(pose='wave', face='happy'), ney(face='worried')], cores=BAR)
K.titulo('ADEUS, MESSI', at('se despede') - 0.3, at('neymar herda'), 280, 110, '#fff', sound='applause')
K.cena('neymar herda', 'joga com pedri', [ney(10, pose='up', face='laugh')], cores=BAR, festa='camisa dez', flash='dez')
K.titulo('A 10 É DELE!', at('camisa dez'), at('joga com pedri'), 280, 120, sound='sparkle')
K.cena('joga com pedri', 'ganha mais', [J('pedri', 'barca', 8, 'PEDRI', quando='pedri'), ney(10), J('lewandowski', 'barca', 9, 'LEWA', quando='lewandowski'), J('yamal', 'barca', 19, 'YAMAL', quando='lamine', pose='up', face='laugh')],
       cores=BAR, passes=('lewandowski', 'lamine'))
K.titulo('NOVA GERAÇÃO!', at('joga com pedri') + 0.1, at('ganha mais'), 270, 104, '#fff')
K.cena('ganha mais', 'e passa', [J('pedri', 'barca', 8, 'PEDRI', pose='cheer'), ney(10, pose='up', face='laugh'), J('yamal', 'barca', 19, 'YAMAL', pose='cheer', face='laugh')], cores=BAR, taca=('champions', 'champions'), festa='champions')
K.titulo('MAIS UMA!', at('champions'), at('e passa'), 260, 120, sound='horn')
K.cena('e passa', 'e você', [ney(10, pose='run', face='happy')], cores=BAR, gols=('passa', 'trezentos', 'gols'), festa='trezentos', shake=('trezentos',))
K.pill('GOLS PELO BARÇA', '300+', at('trezentos'), at('e você'), 290, 160, 'coin')

# 6 PERGUNTA FINAL
K.pergunta('e você', END, 'Ficando, ele ganhava a Bola de Ouro?', [ney(10, pose='point', face='happy')], opcoes=(('GANHAVA', 'teria ganhado'), ('NÃO LEVAVA', 'bola de ouro')))
K.gancho(END, K.total, [ney(idade='jovem', pose='up', face='laugh')], GANCHO, first=False, sun=('#ffd23f', '#a5123f'))

SFX = [('e se', 'whistle', .7), ('neymar', 'cheer', .5), ('saído', 'swish', .5), ('barcelona', 'crowd', .7), ('ele diz', 'click', .5), ('não', 'wrong', .6), ('ao paris', 'stamp', .9), ('segue', 'applause', .5),
       ('suárez', 'kick', .6), ('em roma', 'drumroll', .5), ('marca', 'kick', .9), ('duas vezes', 'horn', .6), ('impedindo', 'applause', .7), ('trauma', 'buzz', .4), ('liverpool', 'drumroll', .6), ('salah', 'swish', .6),
       ('van', 'thud', .6), ('anfield', 'crowd', .8), ('mas neymar', 'riser', .5), ('falta', 'whistle', .8), ('ângulo', 'kick', 1.0), ('barça bate', 'bell', .6), ('tottenham', 'camera', .6), ('três a zero', 'cheer', .8),
       ('no ano', 'bird', .4), ('neuer', 'thud', .5), ('goleada', 'buzz', .5), ('porque', 'whistle', .5), ('de jong', 'click', .5), ('ansu', 'boing', .5), ('quatro a três', 'applause', 1.0),
       ('se despede', 'applause', .7), ('herda', 'riser', .6), ('camisa dez', 'bell', .8), ('pedri', 'kick', .5), ('lewandowski', 'kick', .6), ('lamine', 'sparkle', .7), ('ganha mais', 'drumroll', .5), ('champions', 'camera', .7),
       ('trezentos', 'applause', 1.0), ('pelo clube', 'horn', .6), ('e você', 'swish', .6), ('ficando', 'click', .6), ('ganhado', 'tick', .6), ('de ouro', 'cheer', .7)]
MUSICA = [(0, 'em dois mil e dezessete', 'sport'), ('em dois mil e dezessete', 'em dois mil e dezenove', 'day'), ('em dois mil e dezenove', 'quando messi', 'epic'),
          ('quando messi', 'e passa', 'day'), ('e passa', K.total, 'sport')]
K.fim(['NEYMAR', 'NUNCA', 'BARCELONA', '2017', 'PARIS', 'MESSI', 'SUÁREZ', 'ROMA', '2019', 'LIVERPOOL', 'SALAH', 'ANFIELD', 'TOTTENHAM', 'BAYERN', 'NEUER', '10', 'PEDRI', 'LEWANDOWSKI', 'YAMAL', 'CHAMPIONS', '300', 'BOLA', 'OURO'],
      {'dois mil e dezessete': '2017', 'dois mil e dezenove': '2019', 'três a zero': '3 A 0', 'oito a dois': '8 A 2', 'quatro a três': '4 A 3', 'camisa dez': 'CAMISA 10', 'trezentos': '300'}, SFX, MUSICA)
