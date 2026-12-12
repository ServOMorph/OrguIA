# com_telephone — raccordement d'OrguIA au pont partagé Roberto

Ce projet ne contient pas de copie du serveur de l'assistant vocal. Le pont (serveur Node port 5100,
STT port 5101, TTS port 5102, PWA) est hébergé par le projet Roberto :

    D:\ServOMorph\Roberto\com_telephone\

Un seul pont dessert plusieurs projets. La PWA téléphone affiche un sélecteur de projet ; chaque
message est routé vers le projet choisi. Détail du pont : `D:\ServOMorph\Roberto\com_telephone\README.md`.

## Ce dont OrguIA a besoin

- **Les 3 process partagés doivent tourner.** Ils sont démarrés côté Roberto (`/roberto` dans une
  session Roberto). Rien à lancer depuis OrguIA.
- **Une surveillance du log OrguIA.** La session Claude Code d'OrguIA surveille
  `D:\ServOMorph\Roberto\com_telephone\voice-code-bridge\server\logs\messages_orguia.log`.
  Commande dédiée : `/roberto` (`.claude/commands/roberto.md`), qui lance ce Monitor et écrit son
  `task_id` dans `_commands/monitor_orguia.lock` de ce dossier.
- **Le tunnel** est lancé par l'utilisateur. Aucune session ne le lance, ne le cherche ni ne le
  demande.

## Règles

- **Deux canaux distincts.** Toute réponse à un message venu du log repart par
  `POST http://127.0.0.1:5100/send`, même si elle est déjà écrite dans la conversation Claude Code.
- **Corps `POST /send`.** Clés `text` (non vide) et `project` (`"orguia"`) — pas `message`, pas
  `body`. Sinon HTTP 400. `POST /send` n'est accessible que depuis `127.0.0.1`.
- **Envoi avec accents.** Utiliser `python D:\ServOMorph\Roberto\com_telephone\_commands\send_message.py "<texte>" orguia`
  (UTF-8). Éviter `curl` sous Windows : la page de codes locale perd les accents.
- **Questions à l'utilisateur.** Dès que le pont est actif, toute décision destinée à l'utilisateur
  passe par `POST /send` (avec `options` et `recommended` si choix fermé), pas par une question
  bloquante dans le terminal.
- **Style oral.** Le message est écouté : phrases courtes, une idée à la fois, pas de chemins de
  fichiers ni de markdown brut.
- **Commandes `!<nom>`.** Un message commençant par `!` est une commande directe : appliquer
  `.claude/commands/<nom>.md` d'OrguIA, le reste du message servant d'arguments. Le serveur ne laisse
  passer que la liste blanche `BANG_ALLOWLIST`. Depuis le téléphone : commit permis, `git push` et
  toute action destructive ou irréversible attendent une validation au PC. Commande inconnue : le
  signaler par `POST /send`.
