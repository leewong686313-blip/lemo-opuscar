# Gizli Ders (@aaaaaakzk1727) — style visuel relevé

Référence : `films/_refs/aaaaaakzk1727/top.mp4` (72 s, gorille invisible), planche `films/_refs/aaaaaakzk1727/sheet.jpg`.

## Format
- Vertical 1080×1920, 24 i/s, 62–75 s. Langue : turc. Pas de filigrane dans le rendu (ajouté après).
- Structure : accroche choc en 1 phrase (le résultat surprenant) → pastille date/lieu → récit court, phrase par phrase → chute → « Gizli ders şu: … » (la leçon cachée, liée à la bio « "Boşa giden" iş aslında eğitim »).

## Image
- 3D simple, rendu lisse (pas de cel-shading), lumière douce, ombres portées molles, couleurs franches.
- Personnages : grosse tête ronde (sphère ≈ 1/4 de la hauteur), yeux = deux points noirs brillants avec un reflet blanc, sourcils fins, bouche minuscule (trait), pas de nez marqué, petites oreilles ; corps capsule, t-shirt à manches courtes (avant-bras couleur peau), pantalon gris-bleu, chaussures blanches. Cheveux = calotte sombre (variantes bouclée, mèche, chauve, barbe blanche).
- Uniquement des hommes ; enfants = garçons.
- Décors : studio blanc avec bande turquoise horizontale sur le mur du fond ; pièce en briques avec néon ; scènes nocturnes noires avec un projecteur en douche ; extérieurs low-poly (montagnes coniques, pins, buissons icosaèdres) en jour / coucher de soleil.
- Caméra : plans moyens, lents travellings / légers zooms, coupes franches sur la phrase ; personnages dans le tiers central, tête vers 35–45 % de la hauteur.

## Texte à l'écran
- Pastille date/lieu : capitales très espacées (≈ 12 px), blanc sur pavé gris-anthracite translucide, coins arrondis, liseré clair, en haut (≈ y 250 px). Ex. « 1999 · HARVARD ».
- Gros chiffres : jaune #FFD21F, police ronde très grasse, contour brun foncé, ombre portée, en haut du cadre (« 0 sn », « 48× », « 3 »), unité plus petite.
- Sous-titres : mot à mot (groupes de 1–3 mots qui s'accumulent), centre-bas (≈ y 1240 px), blanc gras arrondi avec ombre sombre, mot clé en jaune. Lettres turques ç ğ ı İ ö ş ü vérifiées.

## Son
- Narrateur masculin posé (edge-tts `tr-TR-AhmetNeural`, débit +0 %).
- Musique douce synthétisée (touches feutrées, nappe, basse légère), ~14 dB sous la voix avec ducking ; bruitages discrets (whoosh aux coupes, pop sur les chiffres, effets de l'histoire).

## Production (code)
- Base : `films/gizli-cila/` (copiée de `films/etsitu-kevin-sneeze/`) : `common.js` (rig, looks studio/day/dusk/night/indoor, pastille, chiffres, sous-titres), `tts_tr.py` (voix + timings mot à mot via WordBoundary), `mk_timeline.py`, `mix.py`, `build.sh`, `stills.sh`.
