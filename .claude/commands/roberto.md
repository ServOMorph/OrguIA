---
description: (Re)lance la surveillance du log ROBERTO pour la session OrguIA (assistant vocal téléphone partagé)
argument-hint: (aucun)
model: haiku
---

# /roberto

## Objectif

Le pont `com_telephone` (assistant vocal téléphone) est partagé et hébergé par le projet Roberto
(`D:\ServOMorph\Roberto\com_telephone\`). Cette commande ne démarre aucun process serveur : elle met
(ou remet) la session OrguIA en écoute du log de messages propre à OrguIA.

Le tunnel est lancé par l'utilisateur. Ne pas le démarrer, ne pas proposer de le démarrer.

Contexte : `ROBERTO/com_telephone/README.md` (racine de ce projet).

## Constantes

- Log surveillé :
  `D:\ServOMorph\Roberto\com_telephone\voice-code-bridge\server\logs\messages_orguia.log`
- Fichier de verrou :
  `D:\ServOMorph\OrguIA\ROBERTO\com_telephone\_commands\monitor_orguia.lock`

## Procédure

1. Vérifier que les 3 process partagés tournent :
   ```
   py -3.11 "D:\ServOMorph\Roberto\com_telephone\_commands\com_manager.py" status
   ```
   Si un process est `[KO]`, le dire à l'utilisateur (démarrage côté Roberto) et s'arrêter. Ne rien
   démarrer ni arrêter depuis OrguIA.

2. Se fier au fichier de verrou, jamais à la mémoire de la conversation :
   1. Si `monitor_orguia.lock` existe, lire le `task_id` et appeler `TaskStop` dessus (échec
      silencieux accepté). Ne pas sauter cette étape : deux Monitor = notifications en double.
   2. Lancer un nouveau Monitor :
      ```
      command: tail -f --retry -n 0 "D:/ServOMorph/Roberto/com_telephone/voice-code-bridge/server/logs/messages_orguia.log"
      timeout_ms: 1800000
      ```
   3. Écrire le `task_id` retourné dans `monitor_orguia.lock` (écrasant tout contenu précédent).
   4. Déclarer la session connectée au pont (la PWA n'affiche que les sessions connectées ; la
      déclaration expire après 35 minutes sans nouvel appel) :
      ```
      python "D:\ServOMorph\Roberto\com_telephone\_commands\connecter.py" orguia
      ```
      À l'arrêt de l'écoute : `... connecter.py orguia off`.

   Relance automatique : un Monitor expire au plus tard après 30 minutes. À chaque avis « Monitor
   expired » concernant `messages_orguia.log`, relancer aussitôt les étapes 2.1 à 2.4, puis lire les
   lignes du log datées des 2 dernières minutes et ne répondre qu'à celles pas encore traitées. Si le
   pont est arrêté, ne pas relancer l'écoute et le dire à l'utilisateur.

3. Confirmer à l'utilisateur qu'OrguIA est en écoute (préciser : sélectionner `OrguIA` dans l'appli
   téléphone).

## Répondre aux messages reçus

Tout message dans `messages_orguia.log` (ligne sans `[DEBUG]`) reçoit une réponse via
`POST http://127.0.0.1:5100/send`, corps JSON avec les clés `text` (non vide) et `project`
(`"orguia"`), envoyé de préférence par
`python D:\ServOMorph\Roberto\com_telephone\_commands\send_message.py "<texte>" orguia` (UTF-8, accents
conservés). Détails : `ROBERTO/com_telephone/README.md`. Un message commençant par `!` est une
commande directe : appliquer `.claude/commands/<nom>.md` de ce projet. Depuis le téléphone : commit
permis, `git push` et toute action destructive ou irréversible attendent une validation au PC.
