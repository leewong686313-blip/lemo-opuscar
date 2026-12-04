# Style visuel — pawmiie
- Le vrai pseudo est `pawmiie` en lettres latines. Nom affiché : « Pawmie ». Bio en azéri, anglais et persan : « Tiny animals, big surprises! ».
- Relevé le 04/12/2026 sur les 4 premières vidéos du propriétaire (`films/_refs/pawmiie/gun1.mp4` … `gun4.mp4` : GÜN 1 chiot, GÜN 2 chaton, GÜN 3 panda, GÜN 4 lapin). Remplace la proposition précédente (« sans voix, texte trilingue ») : les vraies vidéos ont une voix off et un texte en azéri seulement.

## Série « Hər gün 1 sevimli heyvan » (1 bébé animal par jour)
- Format : TikTok vertical 1080x1920, environ 62 s (rester entre 62 et 75 s), tout en 3D.
- Déroulé : 1) titre « GÜN n » + « Hər gün 1 sevimli heyvan » + nom de l'animal en rose ; 2) 5 à 7 étapes de la vie du bébé (naissance, yeux, sommeil, oreilles, premiers pas, dents, nourriture, jeu…), chacune avec un gros titre court (souvent un chiffre : « 10–16 GÜN », « 2–4 HƏFTƏ ») et une phrase dite ; 3) fin : « SABAH: HANSI HEYVAN? » + « Şərhlərdə yaz ».
- Faits vrais et prudents (« təxminən » ; pas de chiffre douteux).

## Personnage
- Un seul bébé animal 3D kawaii, pâte douce et mate (aspect pâte à modeler / vinyle mat), formes rondes, grosse tête, assis comme un jouet.
- Grands yeux noirs brillants avec deux reflets blancs, joues roses, petite bouche en « w », langue rose parfois sortie, ventre et museau crème, pattes avant en boudins, pieds blancs arrondis.
- Petites animations mignonnes : il respire, cligne des yeux, bâille, dort en boule (yeux fermés, « Z z z »), remue la queue, trébuche et se relève, sautille, fait coucou à la fin.

## Décor et couleurs
- Fond pastel uni en dégradé doux, qui change de couleur à chaque chapitre : jaune (intro), lavande, nuit bleu marine étoilée avec lune et étoile filante (sommeil), menthe, pêche, bleu ciel, rose (fin) ; vert ou aqua selon le sujet.
- Rayons doux qui tournent lentement (intro, fin), halo clair derrière l'animal, ombre douce au sol.
- Petits éléments flottants : cœurs, bulles, nuages blancs, étoiles scintillantes, cercles d'ondes (chapitre « oreilles ») ; accessoires ronds (coussin rose en anneau, pelote, bambou, carotte…).

## Texte
- Pastille « GÜN n » en haut à gauche (violet foncé translucide, texte blanc), absente sur l'écran titre.
- Gros titre en haut, police ronde et grasse (Fredoka Bold ou équivalent couvrant ə ğ ı ö ş ü ç), blanc avec épais contour violet foncé ; chiffre ou mot clé en jaune, nom de l'animal en rose à contour blanc.
- Sous-titre de titre : violet foncé à contour blanc.
- Sous-titre de la voix : en bas au centre (≈ 78 % de la hauteur), blanc à contour sombre, mot clé en jaune.
- Listes : pilules blanches arrondies, texte violet foncé, qui apparaissent une par une.

## Son
- Voix off douce, chaleureuse et assez aiguë, phrases courtes (« Birinci gün. Günün ən sevimli heyvanı… küçük. »), petites exclamations (« Salam dünya! », « Sus! », « Haf, haf! »).
- Règle du propriétaire : aucune femme, ni à l'image ni en voix → voix masculine `az-AZ-BabekNeural` (edge-tts), pitch +15 Hz, débit +0 %.
- Musique douce boîte à musique / ukulélé, baissée sous la voix ; berceuse pour le sommeil ; bruitages mignons (pop, boing, tintement, craquement d'œuf).

## Production
- Gabarit unique : `films/pawmiie/` (index.html + `episodes/<id>.json` + `sh films/pawmiie/build.sh <id>`).
