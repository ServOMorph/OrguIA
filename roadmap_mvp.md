# Roadmap — MVP OrguIA

Objectif : application web mobile (pilotée depuis le téléphone) qui centralise le portefeuille de projets pro (~100 dossiers de D:\ServOMorph + SérénIATech_dev) et organise le travail par une roadmap dynamique.

Décisions de cadrage (2026-12-11) :
- OrguIA lit les dépôts en lecture seule, jamais d'écriture chez eux.
- Atlas garde les sessions ; OrguIA gère portefeuille et planning long terme, lit Atlas sans dupliquer.
- Modèle : projet > phases > tâches, plus une roadmap dynamique (insertion par échéance, l'utilisateur valide l'ordre ; réf. `D:\ServOMorph\VibeObs\_archives\local\roadmap_dynamique.md`).
- Stockage SQLite, migrable plus tard.
- Base alimentée et tenue à jour par un agent DOCUMENTATION (modèle VibeObs `DOCUMENTATION/agent_role.md`).
- Potentiel commercial de chaque projet suivi.
- Voix (pont Roberto) en V1, pas dans le MVP.
- Point de départ : `_docs/inventaire_servomorph.md`.

## Phase 1 — Agent DOCUMENTATION [FAIT]
- Créer la zone `DOCUMENTATION/` (agent_role.md, `_contexte/`, INDEX.md) et l'ajouter à `zones.md`.
- Périmètre : lecture seule de D:\ServOMorph et SérénIATech_dev (README, contexte.md, signals.md, roadmaps) ; écriture dans `DOCUMENTATION/` seulement ; exclure `notes_privees/` et tout dossier sensible.
- Produire une fiche par projet : objectif, statut, dernière activité, potentiel commercial (à confirmer par l'utilisateur).
- Procédure de mise à jour (rescan incrémental par date de modification).
- Tests : contrôle sur un échantillon de 5 projets.

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.

## Phase 2 — Modèle SQLite et import [FAIT]
- Schéma : projet, phase, tâche, échéance, statut, catégorie, potentiel commercial, source.
- Import depuis les fiches DOCUMENTATION (idempotent, sans perte des saisies manuelles).
- Tests unitaires de l'import et du schéma.

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.

## Phase 3 — UI mobile : portefeuille [FAIT]
- Application web locale (`run.py`), lisible sur téléphone.
- Liste filtrable (catégorie, statut, potentiel commercial), fiche projet avec phases et tâches.
- Accès depuis le téléphone : mode d'accès et sécurité à décider.
- Tests : routes et affichage mobile.

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.

## Phase 3 bis — Discussion avec Claude depuis l'UI [FAIT]
Demande utilisateur du 2026-12-11 : discuter avec Claude depuis l'UI et développer tout OrguIA depuis l'interface.
- Code d'écran affiché sur chaque écran (E01 liste, E02 fiche projet, E03 discussion), envoyé avec chaque message (code, adresse de la page, projet affiché).
- Panneau de discussion : message envoyé, réponse de Claude affichée au fil de l'eau, historique conservé.
- Le serveur lance Claude en headless (`claude -p`, conversation reprise par `--resume`), dans le dossier OrguIA, un seul échange à la fois.
- Droits validés : lecture et modification des fichiers d'OrguIA (`acceptEdits`) et `python -m pytest` ; toute autre commande refusée.
- Écritures HTTP protégées : Origin égale à X-Forwarded-Host ou à l'hôte local, sinon 403 ; taille du message bornée.
- Usage actuel (demande du 2026-12-11) : prise de notes. Claude aide à organiser chaque note et à aller au bout de la pensée ; une note validée dans la conversation est ajoutée à `data/notes_validees.md`.
- Inspiration : retours utilisateur de VertIA (`_retours_user/`, codes d'écran).
- Tests : routes, contrôle d'Origin, lancement de Claude simulé.

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.

## Phase 4 — Roadmap dynamique [EN COURS]
- Vue « maintenant / aujourd'hui / semaine / plus tard », insertion par échéance, validation de l'ordre par l'utilisateur.
- Ajout et changement de statut depuis le téléphone.
- Intégration des notes validées (`data/notes_validees.md`, phase 3 bis) dans la roadmap dynamique.
- Lecture des informations de sessions d'Atlas (sans duplication) : faite ; Atlas sorti de la boucle le 2026-12-19, bloc Atlas d'E05 à retirer sur décision.
- Agenda professionnel (demande du 2026-12-11) : récupéré auprès de la session sereniatech_dev quand elle sera prête, puis travaillé dans OrguIA. Toute nouvelle récupération exige l'autorisation de sereniatech_dev. Demande quotidienne à sereniatech_dev chaque matin à partir de 6 h.
- Lecture de l'agenda professionnel (`orguia/agenda.py`, lecture seule, inactive sans `ORGUIA_AGENDA`) : faite le 2026-12-19.
- Tests de la règle d'insertion.

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.

## Phase 4 bis — Préparation des séances de tests manuels [FAIT]
Demande utilisateur du 2026-12-11 (canal vocal), partage validé avec Roberto le 2026-12-11.
- Créneaux de séance PC (`data/creneaux_travail.json`) ; préparation déclenchée automatiquement 2 h avant chaque créneau.
- OrguIA lit en lecture seule les `tests_manuels.md` des projets favoris et propose la liste à passer, classée par échéance.
- Roberto guide la séance au PC (`/tests`) et écrit les résultats ; seul le projet propriétaire retire une section validée.
- Tests : lecture des fichiers de tests, classement, déclenchement.

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.

## Phase 5 — V1 voix (pont Roberto) [ABANDONNÉE]
- Consultation et capture vocale via VibeObs / pont Roberto.
- Abandonnée le 2026-12-12 sur décision de l'utilisateur (plus de vocal).

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.

## Phase 6 — Retours utilisateur à l'endroit courant [TODO]
Demande utilisateur du 2026-12-20 : commenter par écrit à l'endroit où il se trouve dans l'interface, avec un bouton Urgent ; système unifié avec Studio Jeux, VertIA et un plugin VibeObs, latence minimale, économie de tokens.
- Fait le 2026-12-20 : bouton « Commenter » et case Urgent sur chaque écran, `orguia/retours.py` (stockage JSONL, urgents, file, tri Haïku par lot, surveillant), route `/api/retour`, 92 tests.
- Reste : essai réel du tri Haïku, lecture régulière de la file et classement dans la roadmap, accusé visible quand un retour change d'état, plugin VibeObs (validation de l'utilisateur), session cible des urgents par appli.
- Tests : unitaires faits ; contrôle du bouton sur téléphone en `tests_manuels.md`.

**⏸ Checkpoint** — Demander à l'utilisateur de faire `/compact` avant de continuer.
Attendre sa réponse écrite. Ne pas commencer la phase suivante sans confirmation.
