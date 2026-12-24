"""Thumb 1080x1920 (mesmo estilo 2D flat)."""
import os, sys
PROJ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PROJ, '..', '..', 'engine', 'py'))
import flat2d as F
from futkit import thumb, estadio, bandeiroes, fachos
C = ('#3a4fb8', '#e8483a', '#8f6cc9', '#f4f0e8')
fundo = estadio('night', C, 7) + bandeiroes(C) + fachos() + F.vignette(.55)
thumb(PROJ, [('E SE OS MAIORES', '#fff', 112), ('FOSSEM DA MESMA', '#ffd23f', 104), ('GERAÇÃO?', '#ffd23f', 112)], ('PLACAR FINAL', 'BRASIL 9 × 9 MUNDO'),
      [dict(who='pele', kit='brasil'), dict(who='maradona', kit='argentina'), dict(who='cruyff', kit='holanda'), dict(who='messi', kit='argentina')], sun=('#ffe36a', '#ff8a3a'), taca='ouro', fundo=fundo)
