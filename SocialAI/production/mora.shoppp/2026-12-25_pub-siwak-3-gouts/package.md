# Siwak : nature, citron ou menthe ?

- Compte : **mora.shoppp** · Plateforme : tiktok · Créneau : 2026-12-25 18:00
- Type : **publicité produit** (contenu commercial à déclarer)
- Durée cible : 64 s · Format : 9:16, 1080×1920, **entièrement en 3D Blender**, français
- État : script écrit, image clé à valider par le propriétaire avant l'animation

## 1. Recherche du sujet
Produit : siwak d'environ 15 cm, emballé individuellement, en trois goûts : nature, citron, menthe ; lots de 1, 5, 10 ou 20 (source : fiche de la boutique MoRA Shoppp du 11/12).
Ce qui marche sur le compte : « Tu vois ce petit bâton ? » (12/11, 2 218 vues). Ce qui marche le moins : les listes de prix et les vidéos à trois produits. D'où **un seul produit**, une première image en très gros plan et aucun prix à l'écran.

## 2. Idée originale
Le vrai sachet est transparent et sans étiquette : trois sachets se ressemblent. La pub en fait un jeu. Chaque bâton appelle son décor (feuilles, citron, menthe) et l'écran change de couleur à chaque goût. Fin sur un choix à faire en commentaire.

## 3. Hook (0-3 s)
Texte écran : **Ce bâton a 3 goûts** · Voix : « Ce petit bâton existe en trois goûts. »
Image : très gros plan sur les fibres du bâton, qui tourne ; recul rapide.

## 4. Script complet
| Temps | Image (3D) | Voix (MorAI) | Texte écran (haut) |
|---|---|---|---|
| 0-4 s | Très gros plan sur les fibres du bâton, qui tourne ; recul rapide | Ce petit bâton existe en trois goûts. | Ce bâton a **3 goûts** |
| 4-10 s | Le bâton nu flotte au centre, bulles, MorAI passe la tête et le montre | C'est un siwak. Un bâton de bois naturel, pour se frotter les dents. | Un **siwak** · bois naturel |
| 10-16 s | Le film transparent se referme sur le bâton, l'air part, le film se plaque | Quinze centimètres, et chacun dans son propre sachet. | **15 cm** · sachet individuel |
| 16-24 s | Le décor passe au vert ; des feuilles poussent autour du sachet | Premier goût : nature. Le classique, celui du bois. | 1 · **Nature** |
| 24-32 s | Un citron traverse l'écran, tranché net ; les rondelles tournent autour du sachet, décor jaune | Deuxième goût : citron. Pour ceux qui aiment quand ça réveille. | 2 · **Citron** |
| 32-40 s | Des brins de menthe s'ouvrent en spirale, décor vert d'eau | Troisième goût : menthe. Celui que tu connais déjà, mais sur un bâton. | 3 · **Menthe** |
| 40-43 s | Tout disparaît, le bâton reste seul ; musique coupée | Et pour s'en servir ? | On s'en sert **comment** ? |
| 43-53 s | Macro : un centimètre d'écorce s'enlève en copeau, puis le bout s'ouvre en petite brosse | Tu retires l'écorce au bout, sur un centimètre. Tu mâchonnes, et les fibres forment une petite brosse. | Retire l'**écorce** · Mâchonne le **bout** |
| 53-57 s | Le bâton se pose dans un verre, à côté d'une brosse à dents | Il s'utilise en complément de ta brosse à dents. | **En plus** de ta brosse à dents |
| 57-64 s | **Image clé** : les trois sachets avec leur décor ; puis plongée dans les fibres (boucle) | Alors : nature, citron ou menthe ? Dis-le en commentaire. Il est dans le panier. | **Nature**, **citron** ou **menthe** ? |

## 5. Storyboard
1. Fibres en macro. 2. Bâton nu et MorAI. 3. Mise sous vide. 4. Nature, feuilles. 5. Citron tranché. 6. Menthe en spirale. 7. Vide et silence. 8. Copeau d'écorce puis petite brosse. 9. Verre et brosse à dents. 10. Les trois ensemble (`image_cle.png`).

## 6. Découpage en scènes
S1 (0-4 s) · S2 (4-10 s) · S3 (10-16 s) · S4 (16-24 s) · S5 (24-32 s) · S6 (32-40 s) · S7 (40-43 s) · S8 (43-53 s) · S9 (53-57 s) · S10 (57-64 s).

## 7. Instructions de montage
- Un goût = une couleur de décor. Chaque arrivée tombe sur un temps de la musique.
- Plan signature : le citron tranché (24 s).
- La couleur du bois ne change **pas** selon le goût : rien ne prouve que ce soit le cas sur le vrai produit.
- Pilules blanches, mot clé en orange, en haut de l'écran : le bas est couvert par le panier. **Aucun prix à l'écran.**
- Mention discrète pendant toute la vidéo : « Image 3D · voix et personnage générés par IA ».
- Aucune promesse de santé (ni « antibactérien », ni « dents blanches ») : ces phrases sont interdites dans cette vidéo et dans les réponses aux commentaires.
- Filigrane @mora.shoppp après le rendu.

## 8. Prompts de génération visuelle
Aucune image générée par IA : tout est modélisé dans Blender d'après les photos de la boutique. Scène : `scene_cle.py` (éléments communs : `blender/mora.py`).
**Avant le rendu final** : comparer le sachet 3D avec un vrai sachet de chaque goût. Si les sachets citron et menthe portent une marque ou une étiquette, l'ajouter.

## 9. Musique (droits vérifiables)
Publicité : **Bibliothèque de musique commerciale TikTok** uniquement. Recherche « playful », « bubbly » ou « pop ». Titre retenu : ______

## 10. Texte à l'écran
Ce bâton a 3 goûts · Un siwak · bois naturel · 15 cm · sachet individuel · 1 · Nature · 2 · Citron · 3 · Menthe · On s'en sert comment ? · Retire l'écorce · Mâchonne le bout · En plus de ta brosse à dents · Nature, citron ou menthe ? · Image 3D

## 11. Sous-titres
`fr.srt` : texte de la voix, deux lignes de 42 caractères au plus. À recaler sur la voix enregistrée.

## 12. Titre
Siwak : nature, citron ou menthe ?

## 13. Description
Nature, citron ou menthe : lequel tu prends ? Siwak d'environ 15 cm, chacun dans son sachet. Il s'utilise en complément de la brosse à dents. Dispo dans le panier.

## 14. Hashtags
#siwak #miswak #boisnaturel #tiktokshopfrance #morashoppp

## 15. Appel à l'action
« Nature, citron ou menthe ? » : réponse en un mot, facile à commenter. Panier : siwak, avec le choix du goût.

## 16. Miniature
`image_cle.png` + « 3 GOÛTS » en haut. Fichier attendu : `miniature.jpg`.
