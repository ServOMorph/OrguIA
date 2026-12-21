---
description: Lance la séance de travail quotidienne — synthèse de la veille, avancée sur l'urgent, préparation de la session suivante, dans une session chronométrée
argument-hint: [heure de fin, ex. 11h30] [projet créatif]
---

# /travail_du_jour [heure de fin] [projet créatif]

## Objectif

Ouvrir chaque séance de travail par le même enchaînement : comprendre ce qui s'est passé depuis la
dernière séance, faire avancer l'urgent, préparer la séance suivante. Cette commande s'appuie sur
`/travail` pour le chronométrage (timer, écrans, bascule créative, bilan) et ne le remplace pas. Elle est
en rodage : corrigée à chaque usage (section « Historique des améliorations »).

## Procédure

1. **Cadrage.** Relever l'heure (`date +%H:%M`). Lire l'argument : heure de fin (défaut : la demander) et
   projet créatif (défaut : le dernier choisi, sinon le demander). Lancer le cadrage de `/travail`
   (étape 1) avec l'objectif fixe de cette commande : « synthèse de la veille, urgent, préparation de la
   séance suivante ». Ne pas redemander l'objectif, sauf si l'utilisateur veut en changer.
   Répartition : créatif = durée / 5 en fin de séance, bilan = 10 minutes, le reste en travail,
   découpé en trois étapes de durées proches : synthèse, urgent, préparation. Annoncer les heures de
   bascule, journaliser, lancer le timer et l'écran de début, comme dans `/travail`.

2. **Synthèse de la veille.**
   - Retours de l'interface : lire `python -m orguia.retours urgents` puis `python -m orguia.retours file` ; chaque
     commentaire est traité, rangé (roadmap) ou marqué (`python -m orguia.retours marquer <id> <état>`), et la
     liste est montrée à l'utilisateur ; ceux qui visent le débrief ou les commandes de lancement
     alimentent les corrections proposées ci-dessous.
   - Sources : « Dernière session » de `_contexte/signals.md`, `_contexte/journal_session.md`, et le
     document de débrief le plus récent de `data/runs/` s'il existe ; résultats de séances de tests
     récents (`D:\ServOMorph\Roberto\_docs\seances\`) en lecture seule.
   - Donner en 15 lignes au plus : ce qui est fait, ce qui a coincé, ce qui attend l'utilisateur.
   - Proposer les corrections qui en découlent (commandes, cadre, règles) dans un tableau numéroté avec
     un avis par ligne ; les appliquer seulement après l'accord de l'utilisateur, avec une ligne
     d'historique dans la commande modifiée. Toute modification d'un `CLAUDE.md`, `AGENTS.md` ou
     `GEMINI.md` suit la règle des trois validations.

3. **Urgent.**
   - Classer les actions ouvertes de `signals.md` : P1 d'abord, puis échéances de la roadmap dynamique
     (E05), puis tests manuels en attente (`tests_manuels.md`).
   - Proposer à l'utilisateur les 3 plus urgentes avec une durée estimée ; traiter dans l'ordre choisi.
   - Ce qui exige une action de l'utilisateur (mot de passe, validation, contrôle à l'écran) lui est
     donné pas à pas ; le reste est fait directement.
   - Respecter le verrou des sessions s'il est actif : ne pas ouvrir, relancer ni solliciter une session
     sans confirmation de l'utilisateur.

4. **Préparation de la séance suivante.**
   - Lister les tests manuels à passer (favoris, classés par échéance), les résultats à relayer aux
     projets, les relances d'outils nécessaires (tunnel, pont, passerelle) et les décisions que
     l'utilisateur doit avoir prises.
   - Demander la date et la durée de la prochaine séance (réponse libre possible) ; l'ajouter à
     `data/creneaux_travail.json` seulement après accord.
   - Journaliser la préparation ; elle alimente le « Prochaine étape exacte » de `/close`.

5. **Bascule créative, bilan, prochaine session, amélioration.** Appliquer les étapes 4 à 7 de
   `/travail` : écran de pause et projet créatif pour durée / 5, bilan en 10 lignes au plus, proposition
   d'amélioration de cette commande (une seule, via `AskUserQuestion`), écran de fin. Ne pas lancer
   `/close` : le proposer.

## Historique des améliorations

- 2026-12-20 : lecture des retours de l'interface au début de la synthèse (étape 2).
- 2026-12-20 : création, d'après la séance du 20/12 (synthèse du débrief du 19/12, urgent, préparation
  de la séance suivante, fin à 11h30).
