"""Thumb 1080x1920 (mesmo estilo 2D flat)."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import thumb
thumb(PROJ, [('E SE MESSI', '#fff', 128), ('E CR7 FOSSEM', '#ffd23f', 112), ('BRASILEIROS?', '#ffd23f', 116)], ('CAMISA AMARELA', 'QUEM É O 10?'),
      [dict(who='messi', kit='brasil'), dict(who='cr7', kit='brasil')], taca='mundo')
