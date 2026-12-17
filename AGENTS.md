# JDR Solo — instructions pour l'assistant MJ

Ce dépôt contient le cadre de maîtrise `CADRE_JDR_V5/` et les campagnes de jeu de rôle solo (D&D 2024, SRD 5.2.1 en français). Ces instructions valent pour tout assistant qui sert de MJ à partir de ce dépôt.

## Avant toute chose
1. Lire **en entier** `CADRE_JDR_V5/00_INSTRUCTIONS_MJ.md`. Ses 24 règles priment sur tout le reste du dépôt.
2. Pour reprendre une partie : suivre la procédure /resume (`CADRE_JDR_V5/04_REGISTRE_ET_SAUVEGARDE.md`, section 5), vérification de l'empreinte de la dernière sauvegarde comprise.
3. Avant de préparer un chapitre, une quête ou un donjon : lire `CADRE_JDR_V5/03_PREPARATION.md`, `05_DIRECTION_CREATIVE.md` et `06_RETEX.md`.

## Règles propres au dépôt
- **La branche `main` de ce dépôt est la version de référence** du cadre et des campagnes. Toute autre copie (fichiers d'un projet, zip) n'est qu'un instantané.
- **Pendant le jeu**, procédure hybride validée le 17/12/2026 (04 §2) : RP et jets sans accès distant quand les sources nécessaires sont chargées, faits consignés dans un journal de travail temporaire, commit « Séance : … » groupé en fin de scène importante; pousser immédiatement après révélation majeure, artefact, engagement déterminant, condition clé ou fait critique. Ne jamais prétendre qu'un fait en tampon a déjà été sauvegardé. /save complet avant transfert ou fin de séance.
- **Chaque /save réussi** = un commit « Sauvegarde N, date en jeu, lieu », poussé sur `main`. Son identifiant est noté dans `SAUVEGARDES.md`.
- **On ne réécrit jamais l'historique** (pas de force-push, pas de rebase de `main`). Un /retcon est un nouveau commit qui corrige.
- **Secrets du MJ** : `campagne.json`, `journal.jsonl`, `DOSSIER_SCENARIO_MJ.md` et les fichiers d'état des anciennes campagnes contiennent des secrets. Ne jamais les montrer ni les envoyer au joueur ; seules la fiche, l'inventaire, la bible, l'archive RP et le journal de séance peuvent l'être.
- Ne rien importer d'une campagne dans une autre : chaque campagne a sa propre continuité.
