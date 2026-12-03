# Audit — ghavi.sho

**État : en attente de données.** Rien n'a été analysé : aucune statistique n'est accessible.

## Données manquantes
- Thème réel du compte (lien vers 3 vidéos représentatives)
- Export des statistiques (TikTok Studio > Analyses > Exporter, ou YouTube Studio > Statistiques > Exporter)
- Abonnés, pays et âges de l'audience

## Comment les fournir
1. Déposer l'export dans `import/` sous le nom `ghavi.sho__tiktok__export.csv`
2. Lancer `SYNCHRONISATION` puis `AUDIT`

## Indice disponible
Le dépôt `gavi-sho-live` contient une page de LIVE TikTok « Gavi Sho LIVE » : robot métallique animé, commandes de chat en anglais et en persan, objectif de likes. Le compte fait donc probablement du LIVE interactif, mais cela reste à confirmer. Le LIVE et les cadeaux demandent au moins 18 ans et un seuil d'abonnés selon la région.

## Vérification réelle du 03/12/2026 : audit impossible

Résultat : **compte introuvable dans les sources autorisées.** Aucun chiffre n'est disponible, donc aucun constat, classement de vidéos ni style visuel n'a été rédigé (rien n'est inventé).

| Source (lecture seule) | Résultat |
|---|---|
| Zernio `accounts_list` | 2 comptes connectés seulement : instagram mansurarahimi_, tiktok et.si.tu000. Ce compte n'y est pas. |
| Windsor `get_connectors` | tiktok_organic : « Futéco » et « Mora Shoppp » seulement. Instagram : aucun compte connecté. Ce compte n'y est pas. |
| vidIQ (`vidiq_tiktok_profile`, `vidiq_tiktok_profile_videos`, `vidiq_ig_profile`) | Non utilisé : 5 crédits par appel, solde vidIQ à **0 crédit** (plan 150 crédits, renouvellement le 23/12/2026). Données publiques non accessibles aujourd'hui. |

Abonnés, vues, meilleures/pires vidéos, niche, langue : **non accessibles**.

## Pour débloquer
1. Connecter le compte TikTok à Windsor (tiktok_organic) ou à Zernio (action du propriétaire, non faite ici), **ou**
2. relancer l'audit public vidIQ après le renouvellement des crédits (23/12/2026), **ou**
3. déposer l'export TikTok Studio dans `import/` (voir plus haut).

L'indice du dépôt `gavi-sho-live` (LIVE avec robot animé) reste **non vérifié** : aucune donnée de compte ne le confirme.
