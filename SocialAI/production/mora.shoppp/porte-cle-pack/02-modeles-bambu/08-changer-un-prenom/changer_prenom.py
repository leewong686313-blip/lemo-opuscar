"""Porte-clé prénom Mora Shoppp : tu réponds aux questions, le fichier Bambu Studio et les STL sortent dans le dossier « resultats ».
En une ligne :  python changer_prenom.py EMMA --modele 1 --fond noir --lettres blanc --longueur 65"""
import argparse, os, sys, unicodedata
sys.dont_write_bytecode = True; LA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(LA, '..', '_moteur'))
from fabrique import *

# ===== A CHANGER ICI SI TU NE VEUX PAS DES QUESTIONS =====
PRENOM = ""          # exemple : "EMMA"  (vide = le programme pose les questions)
MODELE = 1           # 1 bulle, 2 eclair, 3 coeur, 4 gaming, 5 vintage, 6 vague
FOND, LETTRES = "", ""   # vide = couleurs du modele
LONGUEUR = 0         # en mm, de 60 a 90 (0 = automatique)
# =========================================================
NOMS = ['bulle', 'eclair', 'coeur', 'badge', 'classique', 'vague']
def propre(t):
    t = unicodedata.normalize('NFC', t.strip().replace('’', "'")).upper()
    if not 3 <= len(t) <= 10: raise SystemExit('Le prénom doit avoir de 3 à 10 lettres.')
    x = [c for c in t if c not in CARS]
    if x: raise SystemExit('Signe impossible : '+' '.join(x))
    return t
def couleur(t, defaut):
    t = unicodedata.normalize('NFD', (t or defaut).lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    if t not in COULEURS: raise SystemExit(f"Couleur inconnue : {t}. Choix : {', '.join(COULEURS)}")
    if t in ('violet', 'creme'): print(f'  Attention : {t} à confirmer en stock avant de le promettre à un client.')
    return t
def fabrique_un(prenom, modele, c1='', c2='', longueur=0, dossier=None):
    nom = propre(prenom); n = NOMS[modele-1]; c1, c2 = couleur(c1, STYLES[n][0]), couleur(c2, STYLES[n][1])
    if c1 == c2: raise SystemExit('Il faut deux couleurs différentes.')
    if longueur and not 60 <= longueur <= 90: raise SystemExit('La longueur doit être entre 60 et 90 mm.')
    STYLES[n] = (c1, c2); T = table(n); p = prepare(n, photo=True) if nom == EXEMPLE[n] and not longueur else prepare(n, nom=nom, cible=longueur or None); v = vue(n, T, p, nom); m = mesure(n, p, v)
    d = os.path.join(dossier or os.path.join(LA, 'resultats'), f"{nom}_{FAMILLE[n]}"); os.makedirs(d, exist_ok=True); ecrit_projet(os.path.join(d, f"{nom}_{FAMILLE[n]}.3mf"), n, v, c1, c2, nom); image(os.path.join(d, f"{nom}_{FAMILLE[n]}.png"), n, v); M, C = solides(n, v, p)
    for q, x in [('complet', M)]+list(C.items()): stl(os.path.join(d, f"{nom}_{q}.stl"), *tri(x))
    k = controle(M); ok = m['morceaux_fond'] == 1 and k['morceaux'] == 1 and k['trous_traversants'] == 1 and k['erreur'] == 'No error' and abs(m['trou_mm']-5) < .06
    print(f"  {nom} : {m['longueur']} x {m['hauteur']} x 4 mm, trait le plus fin {m['trait']} mm, trou {m['trou_mm']} mm ouvert, {'contrôle OK' if ok else 'A REGARDER'}")
    if m['trait'] < 1.2: print('  Attention : trait sous 1,2 mm. Choisis une longueur plus grande ou un autre modèle.')
    print('  Fichiers :', d); return m, k, ok, d
if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('prenom', nargs='?', default=PRENOM); A.add_argument('--modele', type=int, default=MODELE, choices=range(1, 7)); A.add_argument('--fond', default=FOND); A.add_argument('--lettres', default=LETTRES); A.add_argument('--longueur', type=float, default=LONGUEUR); a = A.parse_args()
    if not a.prenom:
        a.prenom = input('Prénom (3 à 10 lettres) : '); print('Modèles : 1 bulle, 2 éclair, 3 coeur, 4 gaming, 5 vintage, 6 vague'); a.modele = int(input('Numéro du modèle : ') or 1); print('Couleurs :', ', '.join(COULEURS)); a.fond = input('Couleur du fond (Entrée = celle du modèle) : '); a.lettres = input('Couleur des lettres (Entrée = celle du modèle) : '); a.longueur = float((input('Longueur en mm, 60 à 90 (Entrée = automatique) : ') or '0').replace(',', '.'))
    fabrique_un(a.prenom, a.modele, a.fond, a.lettres, a.longueur)
