# Contexte — OrguIA

## Objectif (immuable sauf décision explicite)
Assistant d'organisation professionnelle

## Stack / contraintes techniques (stable, rarement modifié)
Python 3.13, bibliothèque standard seule, SQLite (`data/orguia.db`, schéma v2), pytest (à lancer sous PowerShell). Serveur `ThreadingHTTPServer` sur 127.0.0.1:4019 (`python run.py`), exposé au téléphone par la passerelle de Roberto (route `/orguia`). Lecture seule chez les autres projets.

## État actuel (réécrit intégralement à chaque /close)
Phases 1, 2, 3, 3 bis, 4 bis faites ; phase 4 faite sauf agenda et décisions sur E05 ; phase 6 (retours « Commenter ») en cours ; phase 5 (vocal) abandonnée.
Écrans E01, E02, E03, E05, E06, E07 (débrief), E08 (Travail du jour, `/travail`) ; serveur lancé par la tâche `OrguIA_Serveur` ; 94 tests passants (21/12).
Travail autonome des sessions piloté par OrguIA le 20/12 (cadre écrit, débrief dans l'UI) ; commandes `/travail_du_jour`, `/lancement_travail_du_jour`, `/debrief_du_jour` créées.
Plan Fable du 21/12 validé, lancements sur accord de l'utilisateur le jour même ; séance lundi 21/12 10:00-11:00.

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-11 : Tests manuels partagés : OrguIA prépare la liste des favoris par échéance 2 h avant chaque séance ; Roberto guide au PC (`/tests`) ; seul le projet propriétaire retire un test validé.
- 2026-12-12 : Vocal abandonné ; synthèses de séance adressées à OrguIA seul.
- 2026-12-12 : Serveur démarré par tâche Windows ; alerte de séance par le pont de Roberto (jeton lu hors git) ; maintenance VibeObs limitée aux 7 favoris.
- 2026-12-15 : Commande `/travail` : objectif toujours demandé, cinquième du temps en créatif, amélioration proposée en fin de session.
- 2026-12-15 : Génération d'images par le portail VertIA sous la session `orguia` ; le portail prend le jeton lui-même.
- 2026-12-19 : Atlas hors de la boucle ; OrguIA pilote Studio Jeux, VibeObs, DcNo et Tableau de Bord (rythme selon les quotas), un relais d'OrguIA ne vaut jamais accord de l'utilisateur.
- 2026-12-20 : Retours utilisateur à l'endroit courant : un format unique (`retours.jsonl`, `traites.jsonl`), urgent sans modèle, reste trié par lot par Haïku ; plugin unifié demandé à VibeObs ; la veille du PC est lancée par Tableau de Bord.
- 2026-12-20 : Travail autonome du jour : cadre écrit validé par l'utilisateur, plafond de quota fixé par lui, verrou des sessions levé dans ce cadre, confirmation des pilotes dans leur fenêtre ; débrief dans l'UI après chaque journée (`/debrief_du_jour`).
- 2026-12-20 : Fable : boost arrêté sur ordre de l'utilisateur, plan du 21/12 validé (une session Fable à la fois, hors 4h-9h, accord le jour même avant chaque lancement, quota +14 points).
- 2026-12-20 : Retours de l'UI lus en début de séance et de lancement ; le redémarrage du PC relève de Tableau de Bord (décision de l'utilisateur).
