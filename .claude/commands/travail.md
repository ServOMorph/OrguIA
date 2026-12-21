---
description: Lance une session de travail chronométrée (objectif, points d'étape, bilan, proposition d'amélioration de la commande)
argument-hint: [durée, ex. 1h30] [objectif]
---

# /travail [durée] [objectif]

## Objectif

Cadrer une session de travail à durée fixe : objectif choisi, avancement suivi à l'heure, bilan en fin
de session, puis proposition d'amélioration de cette commande, soumise à l'utilisateur. Cette commande
est en rodage : elle est corrigée à chaque usage (section « Historique des améliorations »).

## Procédure

1. **Cadrage.** Lire l'argument : durée (défaut : demander).
   - Relever l'heure avec `date +%H:%M` (Bash).
   - Toujours demander à l'utilisateur sur quoi il travaille, même si un objectif figure dans
     l'argument (le confirmer). Pour aider, lister en une ligne chacune les actions ouvertes de
     `_contexte/signals.md` (`AskUserQuestion`, la recommandée en premier, 4 options au plus par question :
     l'outil refuse davantage) ; l'utilisateur peut répondre librement. Poser dans le même appel la durée
     ou l'heure de fin et le projet créatif, pour ne pas les redemander ensuite.
   - Demander le projet créatif du dernier cinquième (défaut : le dernier choisi ; ce soir du
     2026-12-15 : la BD).
   - Fixer avec l'utilisateur le livrable attendu en une phrase (« fait quand »).
   - Répartition du temps : créatif = durée / 5, placé en fin de session avant le bilan ; bilan =
     10 minutes ; travail = le reste. Annoncer les trois heures de bascule.
   - Journaliser : `AAAA-MM-JJ HH:MM | action | session de travail <durée> : <objectif> + créatif
     <projet>` dans `_contexte/journal_session.md`.
   - Lancer le timer visible, fin de session comprise (créatif et bilan inclus) :
     `python travail/lancer.py timer --fin HH:MM` (déplaçable, clic droit pour design, taille, opacité ; le design par défaut « tache » est dimensionné
     sur la hauteur de la barre des tâches).
   - Afficher l'écran de début : `python travail/lancer.py overlay debut`.

2. **Découpage.** Proposer 2 à 4 étapes avec une durée estimée chacune, dont la somme reste dans le temps
   de travail (hors créatif et bilan). Si l'utilisateur a déjà donné ses étapes en réponse au cadrage,
   les reprendre telles quelles. Attendre l'accord ou l'ajustement.

3. **Exécution.** Travailler étape par étape, sans sortir de l'objectif fixé.
   - À chaque réponse pendant la session : relever l'heure (`date +%H:%M`) et écrire en tête de réponse
     une ligne « HH:MM, X min avant la bascule créative ». Dès que l'heure de bascule est dépassée,
     passer à l'étape 4 sans attendre.
   - À chaque fin d'étape : relever l'heure, annoncer le temps restant en une ligne, journaliser.
   - Si l'étape dépasse son estimation de plus de 50 % : le dire et demander s'il faut continuer,
     réduire le périmètre ou passer à la suite.
   - Idée hors objectif : la noter dans le journal (`décision`), ne pas la traiter.
   - Demande explicite de l'utilisateur en cours de séance (hors des étapes) : la traiter, la journaliser,
     et noter son temps réel ; ce temps se décompte de l'étape en cours, dont l'heure de fin est
     ré-annoncée si elle glisse.
   - Changement d'objectif demandé par l'utilisateur : le journaliser (`décision`), proposer un nouveau
     découpage dans le temps restant (étape 2) et ne pas continuer l'ancien sans son accord.
   - Message reçu d'une autre session : le noter au journal en une ligne, le signaler à l'utilisateur en
     une ligne, ne pas y répondre pendant la séance sans son accord.
   - Action dans un site avec le navigateur : la session ne voit pas les onglets de l'utilisateur ; ouvrir
     un onglet de session et lui demander de s'y connecter lui-même. Ne saisir aucun mot de passe.

4. **Bascule créative.** À l'heure de bascule (ou dès qu'un relevé d'heure la dépasse) : arrêter le
   travail en cours, le noter dans le journal avec son état précis (ce qui est décidé, ce qui reste ;
   aucune action externe lancée à moitié), afficher l'écran de pause
   (`python travail/lancer.py overlay pause --projet "<projet>"` ; un clic ouvre VS Code sur le projet
   créatif, `D:\ServOMorph\BD_IA_V2` pour la BD), puis passer au projet créatif pour
   durée / 5. Si l'utilisateur continue de travailler sur l'objectif au lieu de passer au créatif, lui
   demander une fois « créatif : garder, reporter après le travail, ou retirer » et journaliser son choix,
   pour ne jamais laisser tomber le créatif en silence. Sur ce temps, rester sur le projet créatif choisi, sans reprendre les actions du projet.
   Aucun suivi d'étapes : seulement un rappel de l'heure de fin du créatif.

5. **Bilan.** À la fin du temps créatif, afficher `python travail/lancer.py overlay bilan`, puis en
   10 lignes au plus :
   - fait / non fait par rapport au « fait quand » ; ce qui a avancé sur le projet créatif ;
   - temps réel par étape, écart avec l'estimation, temps passé hors étapes (demandes de l'utilisateur) ;
   - reste à faire, et ce qui doit aller dans `/close` (`signals.md`, `tests_manuels.md`).
   Ne pas lancer `/close` : le proposer.

6. **Prochaine session.** Après le bilan, demander à l'utilisateur la date et la durée de la prochaine
   session de travail (`AskUserQuestion` : 2 à 3 propositions de créneaux tirées de l'agenda connu,
   réponse libre possible). Journaliser la réponse et la reporter dans le « Prochaine étape exacte » du
   `/close` ; ne pas inscrire le créneau ailleurs sans accord.

7. **Amélioration de la commande.** Toujours terminer par une proposition concrète d'amélioration de
   `/travail`, tirée de ce qui a gêné ou manqué pendant la session (une seule, la plus utile).
   La poser avec `AskUserQuestion` : « Appliquer », « Autre formulation », « Ignorer ».
   - Accord : modifier ce fichier, ajouter une ligne à l'historique ci-dessous, relire le résultat.
   - Refus : ajouter la ligne à l'historique avec la mention « refusée ».
   Ne jamais modifier ce fichier sans l'accord de l'utilisateur.
   Terminer par `python travail/lancer.py overlay fin`.

## Historique des améliorations

- 2026-12-15 : création (première utilisation : session de 1 h 30 du 15/12).
- 2026-12-15 : l'objectif est toujours demandé à l'utilisateur ; ajout d'un cinquième du temps en fin de session, avant le bilan, pour un projet créatif (BD ce soir).
- 2026-12-15 : rappel d'heure en tête de chaque réponse pendant la session (la bascule créative et le bilan étaient passés sans alerte lors du premier usage).
- 2026-12-15 : en fin de session, demande à l'utilisateur de la date et de la durée de la prochaine session.
- 2026-12-16 : timer visible et écrans plein écran (début, pause, bilan, fin) via `travail/lancer.py` ; clic sur la pause ouvre VS Code sur le projet créatif.
- 2026-12-20 : d'après la séance de 1 h 25 du 20/12 (10 h 05 - 11 h 30, créatif BD) : 4 options au plus
  par question ; heure de fin et créatif posés avec l'objectif ; étapes de l'utilisateur reprises telles
  quelles ; règles pour une demande explicite hors étapes, un changement d'objectif, un message d'une
  autre session et une action dans un site ; état précis noté à la bascule créative ; temps hors étapes
  au bilan ; timer au design « tache » (barre des tâches). La commande `/travail_du_jour` enchaîne ce
  cadrage avec une synthèse de la veille, l'urgent et la préparation de la séance suivante.
- 2026-12-20 : à la bascule créative, question unique « garder, reporter ou retirer » si l'utilisateur
  continue de travailler sur l'objectif (le créatif BD du 20/12 n'a pas eu lieu, sans décision explicite).
