# Style visuel — globex.world (« GLOBEX 🌍 », anglais)

Relevé le 04/12/2026 sur la vidéo de référence fournie par le propriétaire : `films/_refs/globex.world/ref.mov`
(20 s, 1080x1920, « Made in the Middle East », marques automobiles) et la planche `films/_refs/globex.world/sheet.jpg`.
Remplace la proposition précédente déduite de la bio.

## Format
- Vertical 1080x1920, 24 i/s, 62–75 s pour la série. Tout en 3D (globe et objets), aucun visage humain, aucune femme représentée.
- Un sujet = un classement (« Top 3 / Top 4 », compte à rebours #4 → #1) ou un mystère en 3 indices. Faits vérifiables uniquement, chiffres arrondis et prudents (« about », « ~ »).

## Image
1. **Ouverture** : globe terrestre 3D réaliste (texture satellite Blue Marble, relief léger), atmosphère bleue lumineuse au bord, fond spatial noir étoilé. Le globe déborde légèrement du cadre en largeur et pivote lentement.
2. **Titre** en haut pendant l'ouverture : 2–3 lignes en capitales très grasses (blanc, contour noir épais), le mot clé en jaune (« THE 4 TALLEST / **WATERFALLS** / ON EARTH »).
3. **Zoom** : la caméra glisse au-dessus du globe et plonge vers la région (vue de dessus, nord en haut, carte en relief, océans bleu vif avec bathymétrie visible), avec un léger recul entre deux lieux éloignés.
4. **Mise en évidence** : le pays (ou l'île, le fleuve, la fosse, le triangle) est rempli d'un voile coloré et cerné d'un contour lumineux à halo. Une couleur par rang, dans l'ordre d'apparition : bleu `#38B6FF`, or `#FFC23A`, vert `#3EE07F`, corail `#FF6A5C`, violet `#B57CFF` pour un bonus ; rouge `#FF4040` pour un lieu « dangereux ».
5. **Objet 3D** posé sur la carte au-dessus du lieu, vu de trois quarts, petite ombre douce, léger balancement ; modèles procéduraux low-poly lisibles (chute d'eau, pyramide, volcan, animal stylisé…). **Étiquette** en capitales blanches contour noir juste dessous.
6. **Carton de classement** en haut : barre de progression segmentée (un segment par entrée, rempli à la couleur du rang), puis pastille ronde colorée « #1 » + NOM en grosses capitales, et en dessous le PAYS en petites capitales.
7. **Pastille de fait** (au-dessus des sous-titres) : pilule sombre bord coloré, rond coloré avec ★ (ou ❄, !), texte court en capitales (« ~948 M · 5 DROPS »).
8. **Sous-titres** mot à mot en bas (≈ 1420 px) : 1 à 3 mots à la fois, capitales blanches très grasses (Inter Black ≈ 106 px) à contour noir épais, petit rebond à chaque groupe ; noms propres en jaune `#FFD21F`, chiffres et mots forts en bleu `#38B6FF`.

## Son
- Voix off masculine, anglais américain, posée et grave, ton documentaire accrocheur : « You know X. But have you seen…? Number 4… And number 1… » ; fin : « Which one would you visit? Follow for more. »
  Voix retenue : edge-tts `en-US-AndrewMultilingualNeural`, débit +4 %, hauteur −3 Hz (comparée à Christopher et Guy, voir LOT_01).
- Musique documentaire synthétisée : pulsation de cordes en croches, nappe, piano clairsemé, kick doux (96 BPM, ré mineur ; 84 BPM, mode plus sombre pour les mystères), atténuée sous la voix.
- Bruitages : whoosh à chaque zoom, impact sourd à l'arrivée, « pop » au changement de rang, tintement léger sur les pastilles.

## Production
- Gabarit unique : `films/globex/` (`index.html` + `episodes/<id>.json`, `sh films/globex/build.sh <id>`).
- Filigrane ajouté après coup par un autre outil (laisser libre le coin habituel).
