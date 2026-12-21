---
description: Planifie puis lance le travail autonome des sessions pour la journée, l'utilisateur étant sur téléphone — analyse de l'agenda, des urgences et du travail à faire, plan proposé, cadre écrit, lancement
argument-hint: [heure de fin, ex. 21h] [budget en % de la semaine, ex. 25] [sessions exclues]
---

# /lancement_travail_du_jour [heure de fin] [budget en %] [sessions exclues]

## Objectif

Proposer à l'utilisateur le meilleur travail à confier aux sessions pour la journée, le lancer sous un
cadre écrit, puis le suivre pendant que l'utilisateur est sur téléphone (suivi et réponses courtes, pas
de PC). Cette commande reprend les règles et le déroulé de `/lancement_process_fin_de_semaine` (règles
permanentes, chaîne de pilotage, seuils, cadre écrit, clôture) : les lire avant de l'exécuter. Elle en
diffère par son but (un jour de travail utile, non la consommation d'un quota avant sa remise à zéro) et
par son plafond (un budget en points de la semaine Claude choisi par l'utilisateur, jamais une cible de
100 %). Elle est en rodage : corrigée à chaque usage (section « Historique des améliorations »).

## Procédure

### A. Analyse et plan

0. **Préparation des sessions (avant tout le reste).** `ListAgents` : relever les références à jour
   (elles changent à chaque redémarrage du PC). Pour chaque session candidate : présente, joignable
   (test par un message court demandant « prête » en une ligne), pilote ou non. Pour les pilotes qui
   exigent la confirmation de l'utilisateur dans leur fenêtre, donner à l'utilisateur en une seule fois
   les lignes de confirmation à coller, afin qu'elles soient prêtes avant l'heure de début. Signaler
   les sessions absentes, occupées ou sans réponse, et ne les inclure au plan qu'une fois prêtes. Ne
   rien ouvrir ni relancer sans accord.
   **Une seule session ouverte par agent.** Relever les noms en double parmi les sessions en ligne
   (les entrées hors ligne ne comptent pas). En cas de doublon, demander à l'utilisateur laquelle
   garder et de fermer lui-même l'autre ; ne pas lancer l'agent tant que le doublon subsiste.

1. **Cadrage.** Relever l'heure. Lire l'argument ; demander ce qui manque : heure de fin, budget en %,
   sessions exclues, et si l'utilisateur est sur téléphone toute la journée (alors tout ce qui exige un
   écran, un redémarrage d'application ou un jeu à tester est exclu du run). Obtenir de lui, au
   début, la levée du verrou des sessions « dans le cadre validé » pour la journée.

2. **Agenda.** Lire l'export le plus récent du dossier désigné par `ORGUIA_AGENDA` (lecture seule) :
   rendez-vous du jour et des deux à trois jours suivants, plages où l'utilisateur est disponible pour
   répondre, échéances de présentation ou de démonstration.

3. **Urgences.** Lire d'abord les retours de l'interface : `python -m orguia.retours urgents` puis `file` ; chaque
   commentaire est traité, rangé ou marqué (`marquer`) et ceux qui visent les commandes de lancement
   alimentent l'étape 12. Lire ensuite `_contexte/signals.md` (P1, P2), la roadmap dynamique E05 (échéances, créneau
   « maintenant » et « semaine »), `tests_manuels.md`, et pour chaque projet candidat, en lecture
   seule, ses actions P1 et sa « Prochaine étape exacte » dans son `_contexte/signals.md`. Classer
   chaque tâche : faisable sans l'utilisateur (autonome), faisable par un échange court au téléphone
   (question), exige le PC (hors run). Ne pas présumer d'un fait absent des fichiers lus : le
   demander.

4. **Sessions.** `ListAgents` : état des sessions (inactive, occupée, hors ligne). Demander à Tableau de
   Bord l'état du quota (fichier d'état s'il existe) et ses seuils de la journée.

5. **Plan proposé.** Présenter en un seul message, dans l'ordre de priorité : pour chaque session
   retenue, ses 2 à 4 tâches courtes autonomes, l'échéance qui les motive, un budget en points, les
   questions courtes qu'elle posera à l'utilisateur, et ce qui est laissé de côté avec la raison. Un
   seul pilote par chaîne. Annoncer la marge et le coût du pilotage. Faire valider ou ajuster par
   `AskUserQuestion` (variantes serrée, recommandée, large).

6. **Cadre écrit.** Écrire `data/runs/cadre_AAAA-MM-JJ.md` (hors git) selon l'étape 5 de
   `/lancement_process_fin_de_semaine` : but dans les mots de l'utilisateur, heures de début et de fin,
   budget et seuils en % de la semaine Claude, sessions et pilotes, ce qui est permis sans lui (commit
   local, délégation à OpenCode ou Codex) et ce qui ne l'est pas (push, redémarrage, ouverture ou
   fermeture de fenêtre, tout contrôle à l'écran), règle d'arrêt, consigne de ménage, canal des questions
   à l'utilisateur. Chaque tâche qui exige le PC y figure dans une liste « à contrôler au PC », jamais
   déclarée faite.

7. **Validation dans chaque fenêtre.** Comme à l'étape 6 de `/lancement_process_fin_de_semaine` : un
   relais ne vaut pas accord chez les autres ; donner à l'utilisateur la phrase unique à saisir dans la
   fenêtre de chaque pilote. Sur téléphone, utiliser le mode d'accès qu'il a indiqué.
   Avant le départ de l'utilisateur, chaque pilote liste tout ce qu'il aura à lui demander sur la
   journée (accords, réserve de quota, prompt à valider, autorisations), pour qu'il y réponde dans la
   fenêtre du pilote pendant qu'il est au PC.

### B. Lancement et suivi

8. **Lancement.** Un message par pilote : chemin du cadre, budget, heure de fin. Demander à Tableau de
   Bord ses alertes de seuil (50 %, 75 %, 90 % du budget de la journée, et la limite de la semaine)
   avec relevés horodatés. Attendre une réponse de chaque pilote : prête ou bloquée.
   À chaque ouverture de créneau, le pilote répond « démarré » ou « bloqué » sous 10 minutes ; passé ce
   délai, regarder son état (`ListAgents`) et alerter l'utilisateur.
   Tout retour de session suit le même format : fait, état laissé, gêne, manque, fichiers non commités,
   heures réelles de début et de fin.

9. **Suivi sur téléphone.** Messages à l'utilisateur en une à deux lignes (mode `/telephone`) : début,
   chaque seuil, chaque question d'une session (une à la fois, avec la proposition mise en avant), un
   point à heure fixe toutes les 2 heures au plus. Une question de session reçue pendant que l'utilisateur
   est indisponible attend ; elle ne bloque pas les autres tâches.
   **Une décision, une seule fenêtre :** quand la question est posée dans la fenêtre d'une session, dire
   à l'utilisateur d'aller y répondre, sans la trancher dans celle d'OrguIA.

10. **Ajustements.** Mêmes règles que l'étape 9 de `/lancement_process_fin_de_semaine` : changements dans
    le cadre, « cadre mis à jour » en une ligne, reprise graduée, préavis avant tout arrêt.

### C. Fin

11. **Clôture.** À l'heure de fin : relevé daté du quota, retour en 5 lignes de chaque session (fait, état
    laissé, gêne, manque), bilan à l'utilisateur en 10 lignes (budget consommé, travail avancé, fichiers
    non commités, liste « à contrôler au PC », questions restées sans réponse, coût du pilotage), puis
    écrire le débrief dans l'UI avec `/debrief_du_jour`. Proposer `/close` sans le lancer.

12. **Amélioration de la commande.** Une proposition concrète, posée avec `AskUserQuestion`
    (« Appliquer », « Autre formulation », « Ignorer »), appliquée seulement après accord, avec une
    ligne d'historique.

## Limites connues

- Hérite de celles de `/lancement_process_fin_de_semaine` : pilotage par messages, quota global non
  mesurable par session, relevé de quota différé.
- L'analyse de l'agenda dépend de l'export quotidien de 6 h : s'il est ancien (réauthentification
  Google), le dire à l'utilisateur au lieu de s'y fier.
- Un travail jugé terminé sans contrôle à l'écran reste « à contrôler au PC ».

## Historique des améliorations

- 2026-12-21 : d'après les frictions du jour (VibeObs bloquée une heure, réponses contradictoires, noms en double), une seule session ouverte par agent contrôlée à l'étape 0, questions des pilotes posées avant le départ, « démarré ou bloqué » sous 10 minutes, format de retour unique, une décision dans une seule fenêtre.
- 2026-12-20 : étape 0 de préparation des sessions (présence, joignabilité, lignes de confirmation des pilotes données d'un coup), d'après le retour #8 (temps perdu au lancement).
- 2026-12-20 : lecture des retours de l'interface à l'étape 3, ceux qui visent les commandes de lancement alimentent l'étape 12.
- 2026-12-20 : création, d'après la demande de l'utilisateur (travail autonome des sessions pendant
  qu'il est sur téléphone, budget prudent de 25 % de la semaine, verrou levé dans le cadre validé).
