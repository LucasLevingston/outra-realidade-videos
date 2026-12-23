"""Thumb 1080x1920 (mesmo estilo 2D flat)."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import thumb
thumb(PROJ, [('E SE MBAPPÉ', '#fff', 128), ('ESCOLHESSE', '#ffd23f', 130), ('O BARÇA?', '#ffd23f', 136)], ('PRIMEIRA', 'BOLA DE OURO'),
      [dict(who='mbappe', kit='barca', idade='jovem')], sun=('#ffd23f', '#1f3f94'), taca='ouro')
