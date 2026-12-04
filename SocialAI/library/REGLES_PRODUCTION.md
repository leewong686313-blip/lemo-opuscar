# Règles de production (lues par Claude avant d'écrire un paquet)

1. Un paquet = un compte. Ne jamais réutiliser une idée, un personnage ou un hook d'un autre compte.
2. Remplir les 16 sections de `package.md`. Plus aucun « À COMPLÉTER » ne doit rester.
3. Hook : l'image impossible ou le geste doit être visible dès la seconde 0. Le texte du hook tient en moins de 8 mots.
4. Script minuté (tableau temps / image / voix / texte écran). La durée totale respecte la cible du backlog.
5. Sous-titres : fichier `<langue>.srt` dans le dossier, phrases de 42 caractères maximum, 2 lignes maximum.
6. Chiffres : sourcés ou marqués « exemple ». Aucun revenu garanti, aucune allégation santé.
7. IA : quand un visuel ou une voix est généré par IA de façon réaliste, cocher l'étiquette « contenu généré par IA » de la plateforme.
8. Musique : uniquement des sources dont la licence est vérifiable (voir `MUSIQUE.md`). Compte Business TikTok : Bibliothèque de musique commerciale obligatoire.
9. Après écriture : lancer `CONTROLE_QUALITE`. Un paquet passe en `ecrit` quand il n'a plus de défaut bloquant.
10. Mode économie : lire seulement le package, la STRATEGIE du compte et ce fichier. Ne pas relire les audits.
11. **Consigne du propriétaire (02/12/2026) : aucune femme représentée dans les prochaines vidéos.** Les personnages féminins existants (Léa chez Futéco, Ava dans THE HOUR, Mila, Lina…) sont à remplacer avant toute production.
12. **Consigne du propriétaire : tout en 3D**, en gardant le style de motion design de la vidéo la plus performante de chaque compte.
13. **Consigne du propriétaire : durée minimale 62 s par vidéo TikTok** (programme de rémunération des créateurs : vidéos de plus d'une minute). Viser 62 à 75 s.

## Filigrane anti-vol (consigne du propriétaire, 04/12/2026)
Toutes les vidéos livrées portent le pseudo du compte (@handle) en filigrane : blanc à 30 % d'opacité, petite ombre, qui se balade lentement dans tout le cadre sans gêner la lecture.
Il est ajouté après le rendu par `sh SocialAI/tools/filigrane.sh <video.mp4> @handle` (ou `filigrane_lot.sh` pour une liste) ; les copies filigranées vont dans `films/_livraison/<handle>/`, les originaux ne sont jamais modifiés.
