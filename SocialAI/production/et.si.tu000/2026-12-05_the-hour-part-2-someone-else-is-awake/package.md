# The Hour 2: Leo isn't the only one awake

- Compte : **et.si.tu000** · Plateforme : tiktok · Créneau : 2026-12-05 18:00
- Série : THE HOUR · Épisode : 1/5 (suite de « the whole world froze », 1 149 vues, meilleure vidéo du compte)
- Durée : 65,0 s (cible 63-70 s, minimum 62 s) · Format : vidéo 9:16, 1080×1920, 24 i/s, anglais
- Remplace le paquet du 03/12 avec Ava (consigne du propriétaire : aucune femme représentée). Héros : **Leo** (jeune homme, sweat rouge, casquette jaune). Tous les personnages sont masculins (passants, inconnu) ou animaux (chien, pigeons).
- Vidéo finale : `the-hour-p2.mp4` (source : `films/etsitu-the-hour-p2/`, reconstruction : `sh films/etsitu-the-hour-p2/build.sh`).

## 1. Recherche du sujet
La vidéo du 19/11 a eu le meilleur visionnage du compte (20,4 s regardées en moyenne, 1 149 vues) et se termine sur un mystère jamais résolu : « Until HE blinked ». C'est la demande de suite la plus nette visible dans nos propres données (AUDIT.md), pas une tendance externe. Le format en épisodes donne une raison de s'abonner.

## 2. Idée originale
Jour 42 de l'Heure figée (chaque jour à 15 h, le monde s'arrête une heure, sauf pour Leo). Une tasse de café, pourtant figée en plein vol, continue de tomber très lentement : quelqu'un l'a touchée. Des empreintes mouillées partent de la fontaine figée. Leo les suit jusqu'à un toit : une silhouette d'homme assise au bord disparaît et laisse une deuxième tasse encore fumante. Derrière Leo, une voix d'homme : « You're late. »

## 3. Hook (0-3 s)
Image : gros plan d'une tasse suspendue en l'air, le café figé en ruban… puis elle descend d'un cran (tic d'horloge).
Texte écran : **The world froze. This cup didn't.** (6 mots)

## 4. Script complet
| Temps | Image | Voix off (Leo, en-US-GuyNeural ; inconnu en-GB-RyanNeural) | Texte écran |
|---|---|---|---|
| 0-4,4 s | Tasse figée devant le café, ruban de café ; elle glisse d'un cran | "The whole world froze. This cup didn't." | The world froze. This cup didn't. |
| 4,4-12 s | Plan large : rue ensoleillée figée, bus, voiture, passants, chien en plein saut, horloge 3:00 ; Leo marche seul au milieu de la route | "Day 42. Every day at 3 PM, the whole world stops for one hour. Except for me." | DAY 42 |
| 12-19,2 s | Pigeons suspendus en vol, puis jets de la fontaine figés | "Nothing moves in the Hour. Not the birds. Not the fountain. Nothing." | |
| 19,2-26 s | Leo glisse la main sous la tasse : elle tombe encore, lentement, et se pose dans sa main | "So why is this cup still falling? … Someone touched it. Seconds ago." | |
| 26-32 s | Plongée : empreintes mouillées bleues qui partent de la fontaine et traversent la rue | "Wet footprints. Fresh ones. Leading away from the fountain." | Fresh footprints |
| 32-38 s | Travelling latéral : Leo suit les traces entre les passants figés et le bus | "I've walked this city alone for 41 days. I know every frozen face." | |
| 38-42,4 s | Escalier de secours, montée jusqu'au toit | "Up the fire escape. Onto the roof." | |
| 42,4-47,6 s | Toit : silhouette d'homme assise de dos au bord, la tour de l'horloge au loin | "There. Someone on the edge. Moving." | |
| 47,6-54,4 s | La silhouette a disparu ; tasse posée sur le muret, encore fumante | "Gone. But he left me a second cup. Still warm." | |
| 54,4-59,2 s | Silence. Silhouette en contre-jour derrière Leo ; Leo se retourne | Inconnu : "You're late." | You're late. |
| 59,2-61,2 s | Gros plan horloge : l'aiguille des secondes avance d'un cran | "Send this video to the friend who'd survive the Hour with you." | |
| 61,2-65 s | Retour à la tasse figée du début (boucle) | (fin de la phrase) | PART 3 → FOLLOW |

## 5. Storyboard
1. Gros plan tasse en l'air, ruban de café, café et passant figés en fond.
2. Plan large en plongée de la rue ensoleillée, tour de l'horloge au bout.
3. Pigeons suspendus devant les façades jaunes.
4. Fontaine aux jets figés.
5. Plan 3/4 de Leo, main sous la tasse qui descend.
6. Plongée sur les empreintes mouillées.
7. Travelling latéral Leo / passant barbu / bus.
8. Contre-plongée sur l'escalier de secours.
9. Toit : silhouette de dos, horloge à gauche, épaule de Leo à droite.
10. Tasse fumante au premier plan, Leo approche.
11. Contrechamp : silhouette à gauche, Leo à droite, « You're late. »
12. Horloge plein cadre, puis tasse du début.

## 6. Découpage en scènes
S1 Révélation (0-12 s) · S2 Anomalie (12-26 s) · S3 Poursuite (26-42,4 s) · S4 Indice (42,4-54,4 s) · S5 Rencontre (54,4-59,2 s) · S6 Boucle et appel (59,2-65 s).

## 7. Instructions de montage
Déjà monté dans `the-hour-p2.mp4` (rendu 3D en code, three.js). Règles appliquées :
- Changement de plan toutes les 2 à 7 s ; caméra toujours en mouvement lent.
- Son : la ville figée est muette ; seuls Leo (pas, pas métalliques dans l'escalier), les tasses, la vapeur, le vent du toit et l'horloge font du bruit.
- Coupure totale de la musique à 54,4 s, battements de cœur, puis impact sourd sur « You're late. »
- Sous-titres incrustés mot à mot au centre, blanc gras avec ombre (style du compte). Textes clés au tiers supérieur.
- Dernière image = même cadre que la première (tasse figée) pour boucler. Volume normalisé à -14 LUFS.

## 8. Prompts de génération visuelle
Non utilisés : tout est modélisé et animé en 3D par code (low-poly façon jouet). Pour une variante générée, base `library/PROMPTS_VIDEO.md` + :
1. `toy-like low-poly 3D, a white coffee cup frozen mid-air in front of a sunny café, coffee suspended as a ribbon, bright blue sky`
2. `toy-like low-poly 3D sunny city street frozen in time, men mid-step, a dog mid-jump, pigeons suspended mid-flight, yellow bus, clock tower at 3:00`
3. `young man 'Leo', red hoodie, yellow cap, puts his hand under a slowly falling cup, everything else frozen`
4. `glossy wet footprints leading from a frozen fountain across a sunny street`
5. `backlit male silhouette with a cap sitting on a rooftop edge, clock tower in the distance, blue sky`
6. `steaming coffee cup on a rooftop ledge, steam is the only thing moving`
Aucune femme dans les prompts ni à l'écran.

## 9. Musique (droits vérifiables)
Musique originale composée et synthétisée en code pour cette vidéo (`films/etsitu-the-hour-p2/mix.py`) : nappe la mineur → fa majeur, boîte à musique, tic-tac d'horloge à 60 bpm, pulsation de basse pendant la poursuite. Aucun échantillon, aucune musique tierce : droits détenus par le compte. Ne pas ajouter de son TikTok par-dessus.

## 10. Texte à l'écran
The world froze. This cup didn't. · DAY 42 · Fresh footprints · You're late. · PART 3 → FOLLOW

## 11. Sous-titres
Fichier `en.srt` dans ce dossier (18 répliques, 42 caractères maximum par ligne). Sous-titres déjà incrustés mot à mot dans la vidéo.

## 12. Titre
The Hour 2: Leo isn't the only one awake

## 13. Description
The world freezes for 1 hour every day… but today, someone else is moving ⏳ Part 2 of The Hour. Who is he? 👀 Send this to the friend who'd survive the Hour with you 👇

## 14. Hashtags
#imagineif #whatif #3danimation #storytime #thehour

## 15. Appel à l'action
Écran final : « PART 3 → FOLLOW ». Voix : « Send this video to the friend who'd survive the Hour with you » (pousse au partage, notre point faible : 0 partage sur 8 vidéos). Légende : même phrase.

## 16. Miniature
`miniature.jpg` (image à 44 s : silhouette assise au bord du toit devant la tour de l'horloge, Leo de dos). Texte à ajouter si besoin : « SOMEONE ELSE IS AWAKE ». Voix de synthèse : cocher l'étiquette « contenu généré par IA » à la publication.

## Programmation
- Programmé via Zernio le 2026-12-03 : publication le 2026-12-05 à 18:00 (heure de Paris), post ID 6b117f1ebab38ed6370eebcb. Validé par le propriétaire.
