# Assemble jeu/index.html (page publiée) et CUBE60-jeu.html (fichier autonome) depuis jeu/src.html.
import pathlib
d=pathlib.Path(__file__).parent
s=(d/'jeu/src.html').read_text()
s=s.replace('/*SOLVER*/',(d/'jeu/solver.js').read_text()).replace('/*LEVELS*/',(d/'jeu/levels.json').read_text())
(d/'jeu/index.html').write_text(s)
(d/'CUBE60-jeu.html').write_text('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>\n'+s+'</body></html>\n')
