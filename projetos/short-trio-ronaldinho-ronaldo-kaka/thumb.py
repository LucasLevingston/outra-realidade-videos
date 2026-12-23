"""Thumb 1080x1920 (mesmo estilo 2D flat)."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
from futkit import thumb
thumb(PROJ, [('E SE O TRIO', '#fff', 128), ('JOGASSE', '#ffd23f', 140), ('JUNTO?', '#ffd23f', 140)], ('NO AUGE', 'R10 · R9 · KAKÁ'),
      [dict(who='ronaldinho', kit='brasil'), dict(who='ronaldo', kit='brasil'), dict(who='kaka', kit='brasil')], taca='mundo')
