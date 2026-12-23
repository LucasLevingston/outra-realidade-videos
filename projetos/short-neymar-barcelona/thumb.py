"""Thumb 1080x1920 (mesmo estilo 2D flat)."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import thumb
thumb(PROJ, [('E SE NEYMAR', '#fff', 128), ('NUNCA SAÍSSE', '#ffd23f', 116), ('DO BARÇA?', '#ffd23f', 128)], ('CAMISA', '10 DO BARÇA'),
      [dict(who='neymar', kit='barca', idade='jovem')], sun=('#ffd23f', '#a5123f'), taca='champions')
