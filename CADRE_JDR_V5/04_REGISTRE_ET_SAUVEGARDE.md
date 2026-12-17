# 04 — Registre, sauvegarde et contrôles

**Pourquoi** : une très longue conversation finit toujours par être résumée, et un résumé perd des détails. Rien d'important ne doit dépendre de la mémoire de la conversation : tout ce qui compte vit dans ces fichiers, et une nouvelle conversation doit pouvoir reprendre la campagne sans rien perdre.

## 1. Les fichiers de la campagne (dossier `CAMPAGNE_<nom>/ACTIF/`, copié de `MODELES_CAMPAGNE/`)
| Fichier | Contenu | Visible par le joueur ? |
|---|---|---|
| `campagne.json` | Le registre : personnage, PNJ, lieux, objets, lots, comptes, quêtes, conditions de progression, relations, échéances, profils, rencontres, chapitres. Chaque entrée a un identifiant stable. | Non (contient des secrets) |
| `journal.jsonl` | Un événement par ligne, numérotés EV-000001, EV-000002… sans trou. | Non |
| `ARCHIVE_RP.md` | **Le texte réellement raconté** pour les passages importants (révélations, légendes, prix, promesses, descriptions d'objets clés), mot pour mot, sous des titres RP-000001… | Oui |
| `BIBLE_CANONIQUE.md` | Les faits que le personnage connaît. **Chaque renvoi à un passage RP est suivi d'une citation exacte « … » de ce passage**, avant le renvoi RP suivant (le validateur le vérifie). | Oui |
| `DOSSIER_SCENARIO_MJ.md` | La vérité, les fiches PNJ, les cartes, les butins préparés. | Non |
| `SEANCE.md` | Le journal de séance : les faits importants écrits sur le moment, en attente du /save. Rien de secret n'y est écrit. | Oui |
| `SAUVEGARDES.md` | L'index des sauvegardes : numéro, dates, lieu, dernier événement, empreinte, commit. | Oui |

La fiche du personnage et son inventaire sont des fichiers à part, que je peux envoyer au joueur. Je n'envoie jamais `campagne.json`, `journal.jsonl` ni le dossier secret.

## 2. Pendant le jeu : le journal de séance
| Ce qui se passe | Quand l'écrire |
|---|---|
| Dialogue ordinaire, déplacement sans enjeu | Au /save |
| Révélation importante, vrai nom, secret découvert | **Tout de suite**, dans `SEANCE.md` |
| Légende ou récit important | **Tout de suite, mot pour mot** |
| Objet important acquis, vendu, donné ou perdu ; argent gagné ou dépensé | **Tout de suite** |
| Promesse, dette, engagement, prix demandé | **Tout de suite** |
| Condition de progression révélée | **Tout de suite**, et aussi dans le registre avec ses objets |
| Fin de combat | **Tout de suite** : PV, ressources, munitions, XP, butin |
| Fin de scène marquante | Une ligne de résumé |

- Une ligne ou un court bloc, ajouté à la fin du fichier, sans relire ni réécrire les autres fichiers : c'est rapide et ça ne ralentit pas le jeu.
- Avec Git, chaque ajout est aussitôt envoyé sur le dépôt (un petit commit « Séance : … » et un push), pour que rien ne dépende de l'ordinateur où tourne la conversation.
- On n'efface rien : une erreur se corrige par une nouvelle ligne.
- Si la conversation s'arrête avant le /save, rien d'important n'est perdu.
- Je propose un /save à chaque pause naturelle dès que la séance devient longue, et toujours en fin de séance.

## 3. /save : la procédure
1. Lire `SEANCE.md` et la conversation depuis le dernier /save.
2. Journaliser tous les événements (intention, résultat, dés, PV, ressources, XP, argent, objets, informations, décisions).
3. Copier dans l'archive RP, mot pour mot, les passages importants, dont les légendes notées dans `SEANCE.md`.
4. Mettre à jour le registre, la bible (avec ses citations exactes), la fiche et l'inventaire.
5. Lancer le validateur, depuis la racine du dépôt (ou des fichiers du projet, sans Git) : `python3 -I CADRE_JDR_V5/OUTILS/valider_campagne.py CAMPAGNE_<nom>/ACTIF --ready`. S'il répond OK, il affiche l'**empreinte** de la sauvegarde : un code court calculé à partir du registre, du journal, de l'archive et de la bible. Si un seul caractère change, le code change.
6. Faire les **contrôles manuels** (section 4).
7. Ajouter une ligne à `SAUVEGARDES.md` (numéro, date réelle, date en jeu, lieu, dernier événement, empreinte), puis vider `SEANCE.md`. Avec Git : un commit « Sauvegarde N, date en jeu, lieu », poussé sur le dépôt, et son identifiant noté dans la ligne. Sans Git : copier d'abord le dossier `ACTIF` et `SEANCE.md` dans `HISTORIQUE/sauvegarde-<N>/`.
8. Afficher au joueur : le numéro et l'empreinte, le point de reprise, le résultat du validateur, les contrôles manuels, les compteurs du fichier 01, le butin et le plancher du fichier 02.
9. Si une étape échoue, je le dis : la sauvegarde n'est pas annoncée réussie.

## 4. Contrôles manuels (ce que le validateur ne voit pas)
Le validateur vérifie la structure, les liens, et que chaque citation de la bible figure mot pour mot dans son passage RP. Il ne voit pas le reste du sens : un résumé trompeur posé à côté d'une citation exacte passerait. Je vérifie donc moi-même :
- [ ] **Bible = archive** : le résumé de chaque fait dit la même chose que sa citation.
- [ ] **Secrets séparés** : aucun fait du dossier secret n'apparaît dans la bible, l'archive ou `SEANCE.md` tant qu'il n'a pas été découvert en jeu.
- [ ] **Tout ce qui est dit est enregistré** : chaque prix, promesse, dette ou objet mentionné dans l'archive (« il faudra me céder ton tabouret ») a son entrée dans le registre et dans le point de reprise.
- [ ] **Rien n'est resté dans `SEANCE.md`** sans avoir été consolidé.
- [ ] **Pas de restes** : aucune entrée du journal ou du registre ne parle d'autre chose que de cette campagne (copier-coller d'un modèle ou d'un test).
- [ ] **Argent et munitions** : le calcul est refait depuis la dernière sauvegarde, détail affiché.
- [ ] **Conditions de progression** : pour chacune, je sais dire pourquoi elle existe, ce qu'elle ouvre, où sont ses objets et qui les détient.
- [ ] **Fils ouverts** : chaque quête, dette, promesse et PNJ en attente a une prochaine étape.

## 5. /resume
1. Relire `00_INSTRUCTIONS_MJ.md` en entier, puis les fichiers 01 à 04 (05 et 06 avant toute préparation).
2. **Vérifier que j'ai bien la dernière sauvegarde** : lancer le validateur. Son empreinte doit être identique à celle de la dernière ligne de `SAUVEGARDES.md`. Je l'affiche au joueur, qui la compare à celle de son dernier message de sauvegarde. Avec Git, je vérifie aussi que j'ai le dernier commit du dépôt. En cas de différence, on s'arrête et on cherche la bonne version avant de jouer.
3. Si `SEANCE.md` n'est pas vide, la séance précédente n'a pas été sauvegardée : je consolide d'abord (un /save), puis on joue.
4. Lire le point de reprise, la fiche, l'inventaire, le registre et le dossier secret du chapitre en cours.
5. Dans une nouvelle conversation : faire le **test de reprise à froid** (section 6) avant de jouer.
6. Reprendre exactement au point de reprise, sans relancer de dé ni inventer de temps écoulé.

## 6. /transfert : passer dans une autre conversation sans rien perdre
**Ne rien supposer sur la conservation des fichiers.** Dans ce projet Claude, le dossier des fichiers du projet est partagé par toutes les conversations. Dans un autre outil, un fichier créé pendant une conversation peut ne pas devenir une source permanente. Seule la vérification de la section 5 fait foi. Avec Git, chaque sauvegarde est poussée sur le dépôt et ne dépend plus d'aucun outil.

**Avant de partir** (dans l'ancienne conversation) :
1. Faire un /save complet (validateur OK, contrôles manuels faits, numéro et empreinte annoncés).
2. Écrire dans le point de reprise : le lieu, l'heure, ce qui se passait, ce que le joueur venait de dire, et ce qui attend une réponse.
3. Sans Git, si on change d'outil : préparer le paquet (le zip du cadre, qui contient le SRD, et le zip du dossier de la campagne avec la fiche et l'inventaire).

**À l'arrivée** (dans la nouvelle conversation) :
1. Le joueur écrit « /resume » et nomme la campagne. Idéalement, le contenu de `00_INSTRUCTIONS_MJ.md` est collé dans les instructions du projet, pour que chaque nouvelle conversation le reçoive automatiquement.
2. Je suis la procédure /resume (section 5), y compris la vérification de l'empreinte.
3. **Test de reprise à froid**, sans aide du joueur et avant de jouer, je réponds par écrit à :
   - Où, quand, que se passait-il, qu'est-ce qui attend une réponse ?
   - PV, ressources, argent, munitions, états en cours ?
   - Les objets notables, avec leur origine et leur détenteur ?
   - Les quêtes ouvertes, leur prochaine étape et leurs conditions (avec les objets requis et leurs détenteurs) ?
   - Les PNJ importants : ce qu'ils veulent, leur attitude, la dernière interaction ?
   - Les trois derniers faits révélés, avec leur passage RP ?
   - Le dossier secret du chapitre en cours est-il présent et cohérent ? (je confirme sans le révéler)
4. Le joueur compare avec ce dont il se souvient. Toute erreur est corrigée **avant** de jouer et notée dans le RETEX (fichier 06).

**Calendrier** : un premier test à froid **dès la fin de la première séance**, pour vérifier que la méthode tient avant d'avoir beaucoup à perdre, puis à chaque changement de chapitre. On ne découvre pas au niveau 5 que la reprise ne marche pas.
