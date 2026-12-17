# Cadre JdR V5 — mode d'emploi

Cadre de maîtrise pour des campagnes solo D&D 2024 (SRD 5.2.1 en français). Il remplace le pack `MJ_Expert_DND_V4` (gardé en archive) et reprend du kit V4.5 seulement le registre, ses modèles et son validateur, que la V5 complète. Il contient tout ce qu'il faut pour jouer, SRD compris.

## Contenu
| Fichier | Rôle | Quand le lire |
|---|---|---|
| `00_INSTRUCTIONS_MJ.md` | Les 24 règles qui priment sur tout | À chaque /resume, en entier |
| `01_PNJ_ET_INFLUENCE.md` | Fiches PNJ, règle d'Influence, PNJ qui ne disent pas oui à tout | Avant chaque scène sociale |
| `02_REGLES_MAISON_RECOMPENSES_XP.md` | Butin (équipement, richesses, trésors), plancher de progression, XP | Préparation, /lootcheck, passage de niveau |
| `03_PREPARATION.md` | Listes bloquantes : chapitre, lieu, donjon, scène, combat | Avant de préparer |
| `04_REGISTRE_ET_SAUVEGARDE.md` | Les fichiers de campagne, journal de séance, /save, empreinte, contrôles manuels, /resume, /transfert | Au /save et au /resume |
| `05_DIRECTION_CREATIVE.md` | Monde épique et humain, personnage pas au centre, vrais scénarios | Avant de préparer |
| `06_RETEX.md` | Ce qui a marché, ce qui a cassé, corrections et leur statut | Avant de préparer, et à chaque fin de chapitre |
| `OUTILS/valider_campagne.py` | Validateur (Python standard) : structure, liens, citations exactes de la bible, empreinte | Au /save et au /resume |
| `MODELES_CAMPAGNE/` | Modèles vierges : registre, journal, archive, bible, dossier secret, journal de séance, index des sauvegardes | Au lancement d'une campagne |
| `REGLES/FR_SRD_CC_v5.2.1.pdf` | Le SRD 5.2.1 en français (licence CC BY 4.0) | Pour toute règle |
| `REFERENCES/` | Méthodes détaillées et corpus d'inspiration du pack V4 | En préparation seulement |

## Démarrer une nouvelle campagne
1. Copier `MODELES_CAMPAGNE/` vers `CAMPAGNE_<nom>/ACTIF/` (à la racine du dépôt, ou des fichiers du projet sans Git), avec la fiche et l'inventaire du personnage.
2. Remplir le registre et la première ligne du journal à partir de la création du personnage.
3. Préparer le premier chapitre avec `03`, `05` et `06`.
4. `python3 -I CADRE_JDR_V5/OUTILS/valider_campagne.py CAMPAGNE_<nom>/ACTIF --ready` doit répondre OK.
5. Jouer. Après la première séance : /save, puis un test de reprise à froid dans une nouvelle conversation (`04` §6).

## Recommandation
Coller le contenu de `00_INSTRUCTIONS_MJ.md` dans les instructions du projet, à la place des anciennes, pour que chaque nouvelle conversation le reçoive automatiquement.

## Statut (17/12/2026)
- `02` : validé par le joueur le 17/12/2026 (partage de l'XP seulement avec les compagnons qui montent de niveau).
- Validateur : 17 tests synthétiques réussis ; le dossier défectueux TECH-05 est maintenant refusé.
- Tout le reste : écrit, **pas encore testé en jeu**. Le RETEX (`06`) dira ce qui tient.
- Version de référence : le dépôt GitHub privé `VincentPRV/JDR-Solo`, branche `main` (depuis le 17/12/2026).

**Mode hybride validé 17/12/2026** : dialogue et jets ordinaires sans accès distant si sources déjà chargées; tampon local/session, commit groupé à chaque fin de scène importante, faits critiques poussés immédiatement. /save et /resume vérifiés inchangés. Le tampon non synchronisé est vulnérable à une interruption; le MJ signale les erreurs et ne prétend pas avoir sauvegardé sans confirmation (04 §2).
