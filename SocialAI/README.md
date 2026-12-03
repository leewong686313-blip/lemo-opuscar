# SocialAI : agence de contenu multi-comptes

Système local, gratuit, sans dépendance (Python 3 standard + PowerShell). Ce système ne publie rien et n'appelle ni API payante ni Claude.
Claude intervient seulement quand tu le lui demandes (écrire des paquets, analyser, ajuster les stratégies) : c'est le mode économie de tokens.

## Installation sur Windows 11 (une fois)
1. Python gratuit : `winget install Python.Python.3.12`
2. Copier le dossier `SocialAI` où tu veux (par exemple `Documents\SocialAI`).
3. Facultatif, routine automatique chaque matin : clic droit sur `tools\installer_taches.ps1` > Exécuter avec PowerShell.

## Commandes
Dans le dossier : `.\socialai.cmd <COMMANDE>` (ou `python socialai.py <commande>` sur n'importe quel système).

| Commande | Effet |
|---|---|
| `AUDIT [--account x]` | Calcule les statistiques de chaque compte → `accounts/<compte>/STATS_AUTO.md` |
| `CALENDRIER` | Crée les créneaux (1 / 2 jours) des comptes actifs sur 30 jours → `reports/CALENDRIER.md` |
| `PRODUCTION [--jours 2]` | Crée les dossiers des créneaux à venir à partir du backlog d'idées → `production/A_ECRIRE.md` |
| `CONTROLE_QUALITE` | Vérifie les 16 sections, les hashtags, la longueur, les doublons entre comptes, la présence du .srt, la vidéo (9:16, 1080p, durée) |
| `VALIDER <dossier>` | Ta validation : copie le paquet dans `publication/a_publier/` avec la fiche `A_PUBLIER.md` |
| `PUBLIE <dossier> --url <lien>` | Après publication manuelle : historique, calendrier, archivage |
| `SYNCHRONISATION` | Importe les exports de statistiques déposés dans `import/` (voir `import/LISEZMOI.md`), puis sauvegarde |
| `RAPPORT` | Rapport comparatif (chaque compte calculé séparément) + tableau de bord |
| `MONETISATION` | Écart de chaque compte aux seuils des programmes → `reports/MONETISATION.md` |
| `NOUVEAU_COMPTE <pseudo> --plateformes tiktok,youtube --langue fr --email-ref "boîte 2"` | Ajoute un compte ou une plateforme sans rien reconstruire |
| `SAUVEGARDE` | Zip des données dans `backups/` (les vidéos sont à sauvegarder à part, sur un disque externe ou OneDrive) |
| `DASHBOARD` | Régénère `dashboard/index.html` (s'ouvre dans le navigateur) |
| `QUOTIDIEN` | Calendrier + audit + contrôle + monétisation + rapport + sauvegarde (c'est ce que lance la tâche planifiée) |

## Ce qu'il faut dire à Claude (phrases courtes, peu de tokens)
- « PRODUCTION » → Claude lance la commande, puis écrit les paquets de `production/A_ECRIRE.md` en lisant seulement les 3 fichiers utiles.
- « SYNCHRONISATION » → Claude lit les stats via les connecteurs (Zernio, Windsor), les écrit dans `import/`, puis lance la commande.
- « AUDIT <compte> » → après un import de données, Claude met à jour l'AUDIT et la STRATEGIE de ce compte seulement.

## Circuit d'une vidéo
backlog d'idées → `PRODUCTION` → Claude écrit `package.md` + `.srt` → tu tournes ou génères la vidéo, puis tu la déposes dans le dossier
→ `CONTROLE_QUALITE` → `VALIDER` → publication dans TikTok Studio, YouTube Studio ou Meta (`library/PUBLICATION.md`) → `PUBLIE` → stats → `SYNCHRONISATION`.

## Arborescence
```
accounts/<compte>/   PROFIL, AUDIT, STRATEGIE (rédigés) + STATS_AUTO (calculé)
data/                accounts.json (base centrale), calendar.csv, publications.csv, monetisation.json,
                     stats/posts.csv + accounts_snapshot.csv, backlog/<compte>.json (idées et séries)
library/             règles de production, hooks mesurés, prompts vidéo, musique, procédures de publication
production/          paquets en cours (un dossier par vidéo)
publication/         a_publier/ (validés) et publie/ (archivés)
import/              dépôt des exports de stats
reports/  dashboard/  backups/  templates/  tools/
```

## Sécurité
Aucun mot de passe, cookie ou code n'est stocké, et aucun ne doit l'être. `email_ref` est un simple libellé.
Aucune suppression automatique. Les paquets ne sont jamais écrasés et la validation fait une copie.
