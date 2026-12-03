# Ton prénom en 3D #1 : on imprime le premier prénom… en commençant par celui de MorAI

- Compte : **mora.shoppp** · Plateforme : tiktok · Créneau : 2026-12-03 18:00
- Série : TON PRÉNOM EN 3D · Épisode : 1/5
- Durée : **66,5 s** (consigne ≥ 62 s) · Format : vidéo 9:16 1080×1920 **entièrement en 3D** (code three.js), français
- Version 2 (3D) — l'ancienne version filmée de 20 s est conservée dans `package_v1.md` et `fr_v1.srt`.
- Fichier vidéo : `films/mora-ton-prenom-3d-ep1/mora-ton-prenom-3d-ep1.mp4` (projet complet dans ce dossier)

## 1. Recherche du sujet
Le porte-clés prénom (prénom seul, prénom + motif, sur mesure) est le produit le plus récent (30/11, 282 vues) et le seul personnalisé de la boutique.
L'impression couche par couche est très visuelle et décembre en fait une idée cadeau. Consignes du propriétaire (02/12) : tout en 3D dans le style
de la meilleure vidéo du compte, aucune femme représentée, durée ≥ 62 s, aucun prix à l'écran.

## 2. Idée originale
Premier épisode d'une série participative. **Changement par rapport à la v1** : aucun prénom réel n'a encore été recueilli avec accord, donc
l'épisode 1 imprime le prénom de la mascotte **MORAI** (fictif, présenté comme « exemple »). Il lance l'appel : « Écris ton prénom en commentaire »,
avec la promesse de demander l'accord avant d'imprimer. Les épisodes 2 à 5 utiliseront des prénoms de commentaires, avec accord écrit.

## 3. Hook (0-5 s)
Image : macro 3D de la buse qui dépose la toute première ligne orange sur le plateau (son du moteur pas-à-pas).
Texte écran : **Ce prénom n'existe pas encore** (6 mots). Voix : « Ce prénom n'existe pas encore. Regarde-le apparaître, couche après couche. »
(« 40 minutes » de la v1 retiré : durée d'impression non sourcée.)

## 4. Script complet
| Temps | Image (3D) | Voix (MorAI) | Texte écran (haut) |
|---|---|---|---|
| 0-5,4 s | Macro buse, première ligne (jupe) tracée sur le plateau | Ce prénom n'existe pas encore. Regarde-le apparaître, couche après couche. | Ce prénom n'existe **pas encore** |
| 5,4-15,4 s | Recul : imprimante flottante sur fond pastel, MorAI salue, bulle « ? » | Salut, moi c'est MorAI. Bienvenue dans Ton prénom en 3D : à chaque épisode, on imprime un prénom. Et pour le tout premier… on commence par le mien. | TON PRÉNOM EN **3D** · Épisode 1 · exemple : **MorAI** |
| 15,4-22,6 s | Plan rapproché, orbite lente : la plaque orange monte | La buse dépose un fil de plastique fondu, très fin. Une couche, puis une autre, puis encore une autre. | Couche par **couche** |
| 22,6-30,2 s | Accéléré : les lettres MORAI sortent du plateau | En accéléré, les lettres sortent du plateau. Le relief apparaît, et le prénom prend forme. | En **accéléré** |
| 30,2-33,4 s | L'imprimante s'arrête, quasi-silence, MorAI retient son souffle | Et maintenant… on le décolle. | On le **décolle**… |
| 33,4-42 s | « Clac » : la pièce saute du plateau et s'envole ; anneau puis clés | On ajoute l'anneau, on accroche les clés, et ton prénom ne quitte plus ta poche. | **Clac !** · Prêt pour tes **clés** |
| 42-51,6 s | Trois porte-clés flottants : prénom seul, prénom + étoile, rond « ? » | Trois façons de le faire : le prénom seul, le prénom avec un motif, ou une version sur mesure. Une idée cadeau toute trouvée pour décembre. | **3** façons de le faire · Prénom **seul** · Prénom + **motif** · **Sur mesure** |
| 51,6-64,9 s | Plaque fantôme « TON PRÉNOM ? », MorAI pointe vers le bas, bulle logo Mora Shoppp | Maintenant, à toi. Écris ton prénom en commentaire : le prochain épisode, c'est peut-être le tien. On te demandera ton accord avant de l'imprimer. Le porte-clés prénom est dans le panier. À bientôt ! | Écris ton **prénom** · Le prochain, c'est **peut-être toi** · Dispo dans le **panier** |
| 64,9-66,5 s | Retour à la macro de la buse (boucle) | — | Dispo dans le **panier** |

## 5. Storyboard
Images de contrôle rendues avec le vrai code : `films/mora-ton-prenom-3d-ep1/stills/` (planche de contact `contact.jpg`).
1. Macro buse + première ligne. 2. Imprimante + MorAI qui salue. 3. Plaque qui monte. 4. Lettres en accéléré. 5. Silence. 6. Clac et envol (plan signature).
7. Porte-clés héros avec anneau et clés. 8. Trois variantes empilées. 9. Plaque fantôme « TON PRÉNOM ? » + MorAI, puis boucle sur la buse.

## 6. Découpage en scènes
S1 Naissance (0-5,4) · S2 Présentation (5,4-15,4) · S3 Couches (15,4-22,6) · S4 Accéléré (22,6-30,2) · S5 Silence (30,2-33,4) ·
S6 Clac / objet fini (33,4-42) · S7 Trois façons (42-51,6) · S8 Appel + boucle (51,6-66,5).

## 7. Instructions de montage
- Déjà monté et mixé : 1080×1920, 24 i/s, H.264 + AAC, −14 LUFS. Rien à filmer.
- Texte en haut de l'écran (le bas est couvert par le panier TikTok Shop). **Aucun prix à l'écran.**
- Lier le produit « porte-clés prénom » dans le panier. Cocher l'étiquette **« contenu généré par IA »** (voix et personnage IA ; la mention est aussi à l'écran).
- Pour reconstruire : `sh films/mora-ton-prenom-3d-ep1/build.sh`.

## 8. Prompts de génération visuelle
Aucun générateur d'images ou de vidéo : toute l'image est dessinée en code (three.js) dans `films/mora-ton-prenom-3d-ep1/index.html`.
Style : produit 3D flottant sur fond pastel flou rose/lavande avec bulles, mascotte MorAI (homme barbu souriant, sweat orange « M »),
pilules blanches avec mot clé orange (STYLE_VISUEL.md). Personnages : MorAI uniquement (aucune femme).

## 9. Musique (droits vérifiables)
Musique **originale synthétisée en code** (lo-fi cosy 84 bpm : piano électrique FM, basse, batterie douce, craquement vinyle) — aucun
échantillon ni titre sous droits (`mix.py`). Bruitages procéduraux (moteur pas-à-pas, ventilateur, clac, cliquetis des clés). Ne pas ajouter de son TikTok par-dessus.

## 10. Texte à l'écran
Ce prénom n'existe pas encore · TON PRÉNOM EN 3D · Épisode 1 · exemple : MorAI · Couche par couche · En accéléré · On le décolle… · Clac ! ·
Prêt pour tes clés · 3 façons de le faire · Prénom seul · Prénom + motif · Sur mesure · Écris ton prénom · Le prochain, c'est peut-être toi ·
Dispo dans le panier · Voix et personnage générés par IA · produit réel

## 11. Sous-titres
Voix off présente : `fr.srt` = transcription de la voix, minutée sur la vidéo (20 blocs, 42 caractères max par ligne, 2 lignes max).
Les sous-titres sont aussi incrustés dans l'image, en haut.

## 12. Titre
Ton prénom en 3D #1

## 13. Description
On a lancé l'imprimante 3D 🔑 Premier épisode : MorAI imprime son prénom, couche par couche. Écris ton prénom en commentaire : le prochain épisode, c'est peut-être le tien 👇 (on te demande ton accord avant). Dispo dans le panier. Voix et personnage générés par IA · produit réel.

## 14. Hashtags
#impression3d #porteclef #prenom #ideecadeau #tiktokshopfrance

## 15. Appel à l'action
« Écris ton prénom en commentaire » : on récolte les prénoms des épisodes 2 à 5 et on répond à chaque commentaire pour obtenir l'accord
avant d'imprimer (garder la trace de l'accord). Pas de prénom de mineur sans accord d'un parent.

## 16. Miniature
Image du porte-clés MORAI avec anneau et clés (vers 39-41 s) + texte « TON PRÉNOM ? ». Fichier : `films/mora-ton-prenom-3d-ep1/poster.jpg`
(à recadrer en `miniature.jpg` si besoin).
