# Registre actif de campagne — mode d'emploi MJ

Copier ce dossier entier dans un espace d'écriture propre à la campagne, par exemple `CAMPAGNE_<id>/ACTIF/`. Ne pas jouer dans ce modèle vierge. Remplir `campagne.json` et créer la première entrée de `journal.jsonl` ; remplir la bible et le dossier privé aux moments appropriés. L'archive RP conserve le texte réellement raconté. Utiliser le validateur dans `OUTILS/` (Python standard, pas d'installation) :

```sh
python OUTILS/valider_campagne.py MODELES_CAMPAGNE
python OUTILS/valider_campagne.py CAMPAGNE_<id>/ACTIF --ready
```

Le premier test vérifie la structure d'un modèle vierge, le second vérifie qu'un registre est prêt/actif. Exécuter `--ready` avant le départ, à chaque /save et à chaque /resume. Tenir le journal au /save (cadre V5, fichier 00, règle 20). Une absence de données peut être explicite (« inconnu », « non évalué ») mais ne pas la confondre avec l'oubli du MJ. Les objets et PNJ au statut consommé, mort, parti, vendu ou détruit restent référencés dans le registre ; on ne les supprime pas. Les secrets dans le dossier de préparation sont réservés au MJ, la bible publique ne reprend que les faits découverts et témoignages. Garder les volumes de RP antérieurs dans le dossier actif (nom `ARCHIVE_RP*.md`) si le journal complet y fait référence ; les archives de l'ancienne campagne se conservent séparément.

## Champs du registre structuré

Tous les objets des tableaux ont `id` unique et `source_event` (ID EV réel) sauf une préparation non révélée, explicitement `statut: prepare` avec `source` non vide ; les fiches publiques ne doivent pas apparaître sans fait source. Employer des noms explicites, par ex. `NPC-042`, `OBJ-007`, `Q-003`, `CAN-009`, `DEP-001`. Les IDs stables ne sont pas forcément des noms connus du PJ ; on ne les renomme pas pour modifier l'histoire.

| Tableau | Champs complémentaires minimaux vérifiés |
|---|---|
| `pj` | `nom`, `histoire`, `fiche` (CA/PV, caractéristiques, compétences, ressources), `statut` |
| `pnj` | `nom`, `role`, `histoire`, `motivation`, `connaissances`, `statut` |
| `factions` | `nom`, `motivation`, `moyens`, `statut` |
| `lieux` | `nom`, `description`, `statut` |
| `connexions` | `origine_id`, `destination_id`, `conditions`, `distance`, `statut` |
| `objets` | `nom`, `description`, `quantite` (nombre ou `inconnue`), `unite`, `provenance`, `proprietaire`, `statut`, `lieu_id` (ou null si inconnu), `porteur_id` (ou null), `valeur` (`inconnue` si non estimée) |
| `lots` | `nom`, `provenance`, `acces`, `proprietaire`, `objet_ids` (tous les objets/monnaies du lot), `statut` |
| `comptes` | `nom`, `solde_pc` (entier en cuivre ou `non_consolide`), `statut` |
| `canon` | `nom`, `type`, `description`, `statut`, `visibilite` (`public` ou `prive`), `rp_id` si ce fait provient d'une narration jouée, sinon null et source explicite |
| `quetes` | `titre`, `objectif`, `statut`, `prochaine_etape`, `canon_ids`, `dependance_ids` |
| `dependances` | `nom`, `condition`, `cible`, `mode` (`objets_exacts` ou `autre`), `requis_objets` (= nombre si mode objets_exacts, sinon null), `objet_ids`, `quete_ids`, `canon_ids`, `statut`, `prochaine_etape` |
| `relations` | `acteur_a`, `acteur_b` (PJ/PNJ/faction), `etat`, `raison`, `preuves`, `conditions`, `statut` |
| `echeances` | `titre`, `responsable`, `date_prevue`, `statut` |
| `profils` | `acteur_id`, `source_bloc`, `fiche` (CA, PV max/actuels, caractéristiques, JS, attaques, actions, réactions, capacités, ressources, vitesse, sens, XP), `statut` |
| `rencontres` | `objectif`, `terrain`, `participant_ids`, `profil_ids`, `lot_ids`, `statut` (`prepare`, `prete` ou `active`, puis termine) |
| `chapitres` | `numero`, `nom`, `statut`, `canon_reutilise`, `audit_canon` (`statut: valide/non_applicable/en_cours`, `justification`, `conflits`: liste de `description` et `statut: resolu/ouvert`) |

Une ligne du `journal.jsonl` est un objet JSON complet (encodage UTF-8), ID `EV-000001` monotone, `date`, `heure`, `type`, `intention`, `resultat`, `lieu_id` (ou null hors jeu), `rp_id` (ou null si sans passage narratif significatif), `refs` (liste d'IDs des fiches et objets liés). Enregistrer également dés, PV, ressources, XP, mouvements comptables, informations, décisions du PJ et échéances, selon la scène. Actualiser `etat.dernier_evenement` à la dernière ligne et `etat.dernier_rp` au dernier RP joué. Les faits révélés ont une fiche source qui renvoie à l'événement. Les entrées au statut `prepare` peuvent avoir `source_event: null` et une `source` privée explicite ; les garder hors des résumés publics.

Pour une condition avec six objets exacts, créer six IDs individuels même si plusieurs noms sont inconnus, sans les attribuer au joueur. Mettre `requis_objets: 6`, les six IDs dans `objet_ids`, le lieu/événement dans `cible`, les QIDs et CANON-IDs liés. Les `dependance_ids` des quêtes correspondantes renvoient à cette dépendance. Chaque transfert ultérieur conserve les mêmes IDs.

Deux fichiers s'ajoutent en V5 : `SEANCE.md` (journal de séance, écrit tout de suite pendant le jeu pour les faits importants, vidé après chaque /save) et `SAUVEGARDES.md` (index des sauvegardes avec leur empreinte). Dans `BIBLE_CANONIQUE.md`, chaque mention d'un RP-ID doit être suivie, avant la mention RP suivante, d'au moins une citation exacte « … » de ce passage (trois mots au moins ; « […] » permet de couper) : le validateur le vérifie. S'il répond OK, il affiche l'empreinte de la sauvegarde.

Le script vérifie la présence des champs et la cohérence structurelle des références ; il ne sait pas si un MJ a omis de journaliser un fait, si son histoire est bien écrite, si une CA est réglementaire, si le butin est proportionné ou si ses personnages sont crédibles. La lecture des règles et les checklists restent obligatoires. Préserver les données détaillées et les textes même après fin d'un arc. Si le support d'écriture ne permet pas de faire ces opérations, ne pas annoncer une sauvegarde réussie ; demander comment conserver l'état avant de lancer une grande aventure.
