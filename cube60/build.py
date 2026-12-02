# Assemble depuis jeu/src.html : la démo publique (jeu/index.html, 12 salles, se débloque avec le code) et le jeu complet à vendre (KubiPalace-complet.html).
import pathlib
d=pathlib.Path(__file__).parent
s=(d/'jeu/src.html').read_text()
s=s.replace('/*SOLVER*/',(d/'jeu/solver.js').read_text()).replace('/*LEVELS*/',(d/'jeu/levels.json').read_text())
assert '/*FULL*/false' in s
wrap=lambda x:'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>\n'+x+'</body></html>\n'
(d/'jeu/index.html').write_text(s)
(d/'CUBE60-jeu.html').write_text(wrap(s))
(d/'KubiPalace-complet.html').write_text(wrap(s.replace('/*FULL*/false','/*FULL*/true')))
