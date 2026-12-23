"""Thumb 1080x1920 (mesmo estilo 2D flat)."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import thumb
thumb(PROJ, [('E SE OS 4', '#fff', 136), ('JOGASSEM NA', '#ffd23f', 112), ('MESMA ÉPOCA?', '#ffd23f', 108)], ('QUEM É O', 'CAMISA 10?'),
      [dict(who='pele', kit='brasil'), dict(who='maradona', kit='argentina'), dict(who='messi', kit='barca'), dict(who='cr7', kit='portugal')], sun=('#ffe36a', '#4a9be8'), taca='mundo')
