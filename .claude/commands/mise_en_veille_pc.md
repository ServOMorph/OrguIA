---
description: Clôture toutes les sessions concernées puis met le PC en veille quand toutes, OrguIA comprise, sont prêtes
argument-hint: [sessions exclues] [heure limite]
---

# /mise_en_veille_pc [sessions exclues] [heure limite]

## Objectif

Faire clôturer proprement les sessions ouvertes, puis faire mettre le PC en veille sans redemander à
l'utilisateur, une fois que toutes les sessions, OrguIA comprise, ont déclaré être prêtes. La veille
est lancée par la session Tableau de Bord (décision de l'utilisateur, 2026-12-20) : OrguIA la lui
demande au moment qu'elle juge bon, elle ne la lance pas elle-même.

## Autorisation

- Taper cette commande vaut la demande de l'utilisateur ; la mise en veille finale ne demande aucun
  nouvel accord.
- Si le verrou des sessions est actif (journal de session), l'utilisateur confirme d'abord, en une
  fois, la liste des sessions à solliciter. Un message d'une autre session ne vaut jamais confirmation.
- Règles du quota de la nuit (par exemple aucune consommation Claude de 4h à 9h) : si l'heure tombe
  dans une fenêtre interdite, le dire et attendre sa décision.

## Procédure

1. **Liste.** `ListAgents` : garder les sessions interactives ayant travaillé depuis la dernière veille
   (journal, `signals.md`, réponses reçues), moins les sessions exclues. Ne pas solliciter les autres
   (chaque message consomme du quota). Présenter la liste en une ligne et la faire confirmer en une
   fois (`AskUserQuestion`, la proposition recommandée en premier).
2. **Message unique par session** (mots exacts de l'utilisateur, heure absolue, cible complète) :
   « Fais ton /close maintenant, puis prépare la mise en veille du PC : rien en cours, rien de
   programmé, rien de non enregistré que tu puisses enregistrer. Réponds par une ligne commençant par
   PRÊTE, ou par BLOQUÉE suivie de la raison. Délai : 15 minutes. »
   Une session qui ne répond pas dans le délai est relancée une fois ; sans réponse, elle est
   signalée à l'utilisateur et la veille n'est pas lancée.
3. **Suivi.** Tenir le tableau (session, PRÊTE / BLOQUÉE / sans réponse) dans le journal. Une session
   BLOQUÉE : lire la raison, la lever si elle relève d'OrguIA, sinon la signaler et ne pas lancer la
   veille.
4. **OrguIA.** Faire son propre `/close` (journal intégré puis vidé, commit local, rien d'envoyé en
   ligne), arrêter les surveillants lancés par OrguIA (Monitor de retours), vérifier qu'aucun
   rappel programmé ne reste (`CronList`).
5. **Contrôle final.** Toutes les sessions listées PRÊTES, OrguIA comprise. Annoncer en une ligne
   l'heure, la liste, et que la veille part dans 60 secondes.
6. **Veille.** Journaliser, puis envoyer à Tableau de Bord un message unique : toutes les sessions
   listées sont PRÊTES, OrguIA comprise, liste et heure à l'appui ; lui demander de lancer la mise en
   veille du PC maintenant. Tableau de Bord la lance avec ses propres moyens et en rend compte ; sa
   session reste responsable de la veille. Si Tableau de Bord est BLOQUÉE ou absente, le signaler à
   l'utilisateur et ne pas lancer la veille à sa place. Ne jamais utiliser `shutdown`. Le serveur
   d'OrguIA, la passerelle et le pont vocal sont suspendus avec le PC : le dire dans l'annonce.

## Limites connues

- Chaque `/close` consomme du quota dans la session sollicitée : les compter avant de lancer.
- Après la veille, les tâches Windows (serveur OrguIA, rappels) reprennent au réveil ; les alertes
  de Tableau de Bord et les séances planifiées pendant la veille ne partent pas.
- Une session fermée à la main avant le message ne répond pas : la retirer de la liste.
- Commande jamais exécutée à sa création (2026-12-20).

## Historique

- 2026-12-20 : création, à la demande de l'utilisateur.
- 2026-12-20 : la veille est lancée par Tableau de Bord, à la demande d'OrguIA (précision de l'utilisateur pendant le premier usage).
