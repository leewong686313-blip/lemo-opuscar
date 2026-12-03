# Une page par jour #1 : thème rétro tech

- Compte : **mora.shoppp** · Plateforme : tiktok · Créneau : 2026-12-05 18:00
- Série : UNE PAGE PAR JOUR · Épisode : 1/4
- Durée : **66 s** (consigne 62 à 75 s) · Format : vidéo 9:16 1080×1920 **entièrement en 3D** (code three.js), français
- Fichier vidéo : `mora-page-retro-tech.mp4` (copie dans ce dossier) · projet complet : `films/mora-page-retro-tech/`

## 1. Recherche du sujet
Les stickers sont le produit de la série « Une page par jour » (STRATEGIE.md) : remplir une page de journal, thème du jour voté en commentaire.
Idée `mora-03` du backlog. Le backlog prévoyait 22 s, un plan zénithal et des mains seules ; les consignes du propriétaire (02/12) priment :
tout en 3D dans le style de la meilleure vidéo du compte, aucune femme représentée, durée ≥ 62 s, aucun prix à l'écran, rien sur Noël.
Les mains sont donc remplacées par des stickers 3D qui volent et se collent tout seuls. Aucune marque ni logo réel : objets rétro génériques.

## 2. Idée originale
Une page de carnet vide flotte dans le décor rose et lavande du compte. Quinze stickers de « tech d'avant » viennent s'y coller : cinq présentés
un par un avec un souvenir (cassette, disquette, téléphone à cadran, manette, télé cathodique), neuf en rafale (radiocassette, casque, ordinateur,
souris, vinyle, réveil, joystick, pile, bipeur). Virage : silence, il reste une seule case vide au centre, gardée pour le cœur en pixels.
Fin en écho : la page pleine tourne autour de la spirale, une nouvelle page vide apparaît avec la question du prochain thème (snacks ou animaux).

## 3. Hook (0-3 s)
Image : dès la première image, un sticker cassette en gros plan tourne au-dessus de la page vide.
Texte écran : **Une page vide. Que du rétro.** (6 mots). Voix : « Une page vide. Soixante secondes. Et que des stickers rétro. »

## 4. Script complet
| Temps | Image (3D) | Voix (MorAI) | Texte écran (haut) |
|---|---|---|---|
| 0-6 s | Gros plan cassette flottante, la caméra recule et découvre la page vide | Une page vide. Soixante secondes. Et que des stickers rétro. | Une page vide. **Que du rétro.** |
| 6-12 s | MorAI apparaît, salue puis montre la page ; bulle « ? » | Une page par jour, épisode un. Le thème : la tech d'avant. | UNE PAGE **PAR JOUR** · Épisode 1 · thème : **rétro tech** |
| 12-16,5 s | La cassette se colle (case en haut à gauche) | D'abord, la cassette. Celle qu'on rembobinait avec un crayon. | La **cassette** |
| 16,5-21 s | La disquette flotte puis se colle | La disquette. Le bouton enregistrer, en vrai. | La **disquette** |
| 21-25,5 s | Le téléphone à cadran | Le téléphone à cadran. Pour appeler, il fallait de la patience. | Le téléphone **à cadran** |
| 25,5-30 s | La manette (générique), mouvement de grue | La manette. Une croix, deux boutons, et des heures de jeu. | La **manette** |
| 30-33 s | La télé cathodique | La télé cathodique, avec ses antennes. | La télé **cathodique** |
| 33-40,6 s | La caméra passe en plan zénithal ; neuf stickers tombent sur les temps, de plus en plus vite | Et maintenant… on accélère. | On **accélère** ! |
| 40,6-45 s | Musique coupée. Gros plan sur la case vide ; le cœur en pixels descend lentement et se pose | Il reste une place. Pour le cœur en pixels. | Il reste **une place** |
| 45-54 s | Page pleine vue de dessus, orbite lente, reflet | Page terminée. Un petit musée, sur une seule page. | Page **terminée** |
| 54-60,6 s | La page tourne autour de la spirale ; page vide n° 2, stickers fantômes « Snacks ? » et « Animaux ? », MorAI les montre | Prochaine page : snacks, ou animaux ? Écris ton thème en commentaire. | Prochain **thème** ? · Écris-le en **commentaire** |
| 60,6-66 s | Bulle logo Mora Shoppp, MorAI salue | Les stickers sont chez Mora Shoppp. À la prochaine page ! | Prochain **thème** ? · Stickers chez **Mora Shoppp** |

## 5. Storyboard
Images de contrôle rendues avec le vrai code : `films/mora-page-retro-tech/stills/` et planche de la vidéo finale `films/mora-page-retro-tech/final_frames/contact.jpg`.
1. Cassette en gros plan. 2. Page vide + MorAI. 3. Sticker héros flottant au-dessus de la page. 4. Pose (écrasement, rebond). 5. Rafale zénithale (plan signature).
6. Case vide et cœur en pixels. 7. Page pleine. 8. Page qui tourne. 9. Page vide n° 2 avec « Snacks ? » / « Animaux ? », MorAI et bulle logo.

## 6. Découpage en scènes
S1 Accroche (0-6) · S2 Titre et thème (6-12) · S3 Cinq stickers héros (12-33) · S4 Rafale (33-40,6) · S5 Silence et cœur (40,6-45) ·
S6 Page terminée (45-54) · S7 Page tournée et question (54-60,6) · S8 Boutique et au revoir (60,6-66).

## 7. Instructions de montage
- Déjà monté et mixé : 1080×1920, 24 i/s, H.264 + AAC, environ −14 LUFS. Rien à filmer.
- Texte en haut de l'écran (le bas est couvert par le panier TikTok Shop). **Aucun prix à l'écran.**
- Lier le produit « stickers » dans le panier. Cocher l'étiquette **« contenu généré par IA »** (voix et personnage IA ; la mention est aussi à l'écran).
- Avant publication : vérifier que la planche de stickers vendue correspond bien au thème montré (les dessins de la vidéo sont des illustrations 3D génériques).
- Pour reconstruire : `sh films/mora-page-retro-tech/build.sh`.

## 8. Prompts de génération visuelle
Aucun générateur d'images ou de vidéo : toute l'image est dessinée en code (three.js) dans `films/mora-page-retro-tech/index.html`.
Style : objets 3D flottants sur fond pastel flou rose/lavande avec bulles, mascotte MorAI (homme barbu souriant, sweat orange « M »),
pilules blanches avec mot clé orange (STYLE_VISUEL.md). Personnages : MorAI uniquement (aucune femme). Aucune marque, aucun logo de console ou de téléphone.

## 9. Musique (droits vérifiables)
Musique **originale synthétisée en code** (lo-fi 80 bpm : piano électrique FM, basse, batterie douce, craquement vinyle, arpège 8 bits pendant la rafale).
Source : `films/mora-page-retro-tech/mix.py` (script de génération, aucun échantillon ni titre sous droits, aucun lien externe). Licence : original, aucun droit tiers.
Bruitages procéduraux (pose des stickers, page qui tourne, bips). Ne pas ajouter de son TikTok par-dessus.

## 10. Texte à l'écran
Une page vide. Que du rétro. · UNE PAGE PAR JOUR · Épisode 1 · thème : rétro tech · La cassette · La disquette · Le téléphone à cadran · La manette ·
La télé cathodique · On accélère ! · Il reste une place · Page terminée · Prochain thème ? · Snacks ? · Animaux ? · Écris-le en commentaire ·
Stickers chez Mora Shoppp · Voix et personnage générés par IA · produit réel

## 11. Sous-titres
Voix off présente : `fr.srt` = transcription de la voix, minutée sur la vidéo (16 blocs, 42 caractères max par ligne, 2 lignes max).
Les sous-titres sont aussi incrustés dans l'image, en haut.

## 12. Titre
Une page par jour #1 : rétro tech

## 13. Description
Une page vide, et que des stickers rétro 📼 Cassette, disquette, téléphone à cadran, manette… et une dernière place pour le cœur en pixels. Prochaine page : snacks ou animaux ? Écris ton thème en commentaire 👇 Voix et personnage générés par IA · produit réel.

## 14. Hashtags
#stickers #journaling #retro #bulletjournal #tiktokshopfrance

## 15. Appel à l'action
« Snacks ou animaux ? Écris ton thème en commentaire » : le thème le plus demandé devient l'épisode 2. Répondre aux commentaires avec le thème retenu.

## 16. Miniature
`miniature.jpg` : la page pleine vue de dessus avec la pilule « Page terminée » (image de la vidéo vers 51 s).
