"""Refait tout le dossier : polices, projets Bambu Studio, STL, aperçus, plateau test et contrôles. Usage : python fabriquer_tout.py [style ...]"""
import sys, shutil; sys.dont_write_bytecode = True
from fabrique import *
from multiprocessing import Pool
RAC = os.path.dirname(ICI); POL = os.path.join(RAC, '00-polices-a-installer'); DOS = dict(bulle='01-bulle', eclair='02-eclair', coeur='03-coeur', badge='04-gaming', classique='05-vintage', vague='06-vague')
EXN = {3: 'LÉA', 4: 'EMMA', 5: 'LUCAS', 6: 'LOUISE', 7: 'CAMILLE', 8: 'NATHALIE', 9: 'FRANÇOISE', 10: 'CHRISTELLE'}; PLUS = 'GAËL ZOÉ CHLOÉ'.split()
def lecteur(n): T = table(n); a = police(n, T, False, POL)[1]; b = police(n, T, True, POL)[1] if n in TEXTE2 else None; return n
def fait(a):
    n, k = a; T = table(n); G = Lecture(os.path.join(POL, f"Mora{FAMILLE[n]}.ttf"), os.path.join(POL, f"Mora{FAMILLE[n]}Fond.ttf") if n in TEXTE2 else None); d = os.path.join(RAC, DOS[n]); c1, c2 = STYLES[n]; R = []; os.makedirs(os.path.join(d, 'stl'), exist_ok=True)
    if k == 0:
        nom = EXEMPLE[n]; p = prepare(n, photo=True); v = vue(n, T, p, nom, G); m = mesure(n, p, v); ecrit_projet(os.path.join(d, f"{nom}_modele-photo.3mf"), n, v, c1, c2, nom); image(os.path.join(d, f"apercu_{nom}_face.png"), n, v); M, C = solides(n, v, p)
        for q, x in [('complet', M)]+list(C.items()): stl(os.path.join(d, 'stl', f"{nom}_{q}.stl"), *tri(x)); m['maillage_'+q] = controle(x)
        m.update(style=n, prenom=nom, fichier=f"{nom}_modele-photo.3mf", photo=True); return [m]
    p = prepare(n, longueur=k); ex = EXEMPLE[n] if len(EXEMPLE[n]) == k else EXN[k]; ch = f"{FAMILLE[n].upper()}_{k:02d}-lettres.3mf"
    for nom in dict.fromkeys([ex]+noms_palier(k, k)+[x for x in PLUS if len(x) == k]):
        v = vue(n, T, p, nom, G); m = mesure(n, p, v); w = vue(n, T, p, nom); m.update(style=n, prenom=nom, fichier=ch, ecart_police=round(v[0].symmetric_difference(w[0]).area+v[1].symmetric_difference(w[1]).area, 2)); R.append(m)
        if nom == ex: ecrit_projet(os.path.join(d, ch), n, v, c1, c2, nom)
        if nom in ('ZOÉ', 'CHLOÉ', 'CHRISTELLE', 'FRANÇOISE'): image(os.path.join(os.environ.get('MORA_TESTS', '/tmp'), f"{n}_{nom}.png"), n, v)
    return R
def plateau():
    """Les six modèles photo sur trois plateaux P2S, groupés par couleurs (4 bobines au plus par plateau)."""
    cols = ['noir', 'blanc', 'bleu', 'rouge', 'jaune', 'vert', 'creme', 'violet']; G = {1: ['bulle', 'eclair', 'coeur'], 2: ['classique', 'vague'], 3: ['badge']}; O = []; E = {1: (0, 0), 2: (307.2, 0), 3: (0, -307.2)}
    for no, L in G.items():
        y = 128+38*(len(L)-1)/2
        for n in L:
            T = table(n); p = prepare(n, photo=True); v = vue(n, T, p, EXEMPLE[n], Lecture(os.path.join(POL, f"Mora{FAMILLE[n]}.ttf"), os.path.join(POL, f"Mora{FAMILLE[n]}Fond.ttf") if n in TEXTE2 else None)); a = ANGLE.get(n, 0); cx, cy = centre(af.rotate(v[0], a, origin=(0, 0))); c1, c2 = STYLES[n]; O.append((f"{TITRE[n]} {EXEMPLE[n]}", v[4], {1: c1, 2: c2}, E[no][0]+128-cx, E[no][1]+y-cy, a, no)); y -= 42
    os.makedirs(os.path.join(RAC, '07-plateau-test'), exist_ok=True); projet(os.path.join(RAC, '07-plateau-test', 'PLATEAU_6-modeles_P2S.3mf'), 'Mora Shoppp - 6 porte-cles', O, cols, 3)
def defauts(m):
    f = dict(longueur=not 50 <= m['longueur'] <= 90.05, morceaux=m['morceaux_fond'] != 1, trou=abs(m['trou_mm']-5) > .06, trous=m['trous'] != 1, paroi=m['paroi_trou'] < 2.5, hors_fond=m['relief_hors_fond'] > .05, trait=m['trait'] < 1.2, lettres=m['ecart_lettres'] < .25, contact=m['lettre_motif'] < .25, relief_trou=m['relief_trou'] < 1, police=m.get('ecart_police', 0) > 6); return [k for k, v in f.items() if v]
if __name__ == '__main__':
    S = sys.argv[1:] or list(EXEMPLE)
    with Pool(4) as P:
        P.map(lecteur, S); J = [(n, k) for n in S for k in (0, *range(3, 11))]; r2 = P.apply_async(plateau) if len(S) == 6 else None; R = sum(P.map(fait, J, chunksize=1), []); r2 and r2.get()
    b = 0
    for m in R:
        q = defauts(m); m['a_regarder'] = q
        if q: b += 1; print(m['style'], m['prenom'], q, 'L', m['longueur'], 'H', m['hauteur'], 'trait', m['trait'], 'lettres', m['ecart_lettres'], 'contact', m['lettre_motif'], 'trou', m['trous'], 'police', m.get('ecart_police'))
        if m.get('photo'): print('  PHOTO', m['style'], {k[9:]: v for k, v in m.items() if k.startswith('maillage')})
    if len(S) == 6: json.dump(R, open(os.path.join(ICI, 'mesures.json'), 'w'), indent=0, ensure_ascii=False)
    print(len(R), 'mesures,', b, 'à regarder')
