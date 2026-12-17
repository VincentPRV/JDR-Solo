# JDR Solo

Cadre de maîtrise et campagnes de jeu de rôle solo, D&D 2024 (SRD 5.2.1 en français), joué avec un assistant IA comme MJ.

> ⚠ Ce dépôt contient les secrets du MJ (registres, dossiers secrets, états de campagne). Le joueur choisit de ne pas les lire. Il doit rester **privé**.

## Contenu
| Dossier ou fichier | Contenu |
|---|---|
| `CADRE_JDR_V5/` | Le cadre : instructions du MJ (00), PNJ et influence (01), récompenses et XP (02), préparation (03), registre et sauvegarde (04), direction créative (05), retour d'expérience (06), validateur, modèles de campagne, références, SRD. Mode d'emploi : `CADRE_JDR_V5/LISEZMOI.md`. |
| `CAMPAGNE_MITZA_TREVIZE/` | Nouvelle campagne. `CREATION/` contient les fichiers de création du personnage (fiche, inventaire, bible de départ, portrait). Le dossier `ACTIF/` sera créé au lancement. |
| `CAMPAGNE_VAUDIME/` | « La Dîme de Vaudîme », arrêtée par le joueur après le chapitre 1 (17/12/2026). Ancien format (pack V4), conservé tel quel. |
| `AGENTS.md`, `CLAUDE.md` | Les instructions que les assistants lisent en premier. |

## Jouer
- **Commencer ou reprendre** : écrire « /resume » et nommer la campagne. Le MJ relit les instructions, vérifie la dernière sauvegarde (son empreinte), puis reprend au point exact.
- **Sauvegarder** : « /save » à chaque fin de séance. Chaque sauvegarde réussie devient un commit de ce dépôt.
- **Changer de conversation** : « /transfert » (voir `CADRE_JDR_V5/04_REGISTRE_ET_SAUVEGARDE.md`, section 6).
- **Vérifier un dossier de campagne** : `python3 -I CADRE_JDR_V5/OUTILS/valider_campagne.py CAMPAGNE_<nom>/ACTIF --ready` (Python standard, rien à installer).

## Licence du SRD
Cette œuvre inclut du matériel issu du System Reference Document 5.2.1 (« SRD 5.2.1 ») de Wizards of the Coast LLC, disponible à l'adresse https://www.dndbeyond.com/srd. Le SRD 5.2.1 est régi par la licence Creative Commons Attribution 4.0 International, disponible à l'adresse https://creativecommons.org/licenses/by/4.0/legalcode.
