# Contexte — OrguIA

## Objectif (immuable sauf décision explicite)
Assistant d'organisation professionnelle

## Stack / contraintes techniques (stable, rarement modifié)
Python 3.13, bibliothèque standard seule, SQLite (`data/orguia.db`, schéma v2), pytest (à lancer sous PowerShell). Serveur `ThreadingHTTPServer` sur 127.0.0.1:4019 (`python run.py`), exposé au téléphone par la passerelle de Roberto (route `/orguia`). Lecture seule chez les autres projets.

## État actuel (réécrit intégralement à chaque /close)
Phases 1, 2, 3, 3 bis et 4 bis faites ; phase 4 faite sauf l'agenda (attente de sereniatech_dev) ; phase 5 (vocal) abandonnée. Écrans : E01 liste des favoris ordonnables, E02 fiche, E03 discussion, E05 roadmap dynamique, E06 séances de tests. 73 tests réussis, serveur en marche (PID 52540). Première séance de tests faite le 12/12 ; prochaine le 15/12 à 18:30.

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-11 : Initialisation du protocole vibecoding.
- 2026-12-11 : OrguIA lit les dépôts en lecture seule ; Atlas garde les sessions, OrguIA les lit sans les dupliquer.
- 2026-12-11 : Roadmap dynamique : créneaux maintenant / aujourd'hui / semaine / plus tard, insertion par échéance puis bloquant, l'utilisateur valide l'ordre.
- 2026-12-11 : Tests manuels partagés : OrguIA prépare la liste des favoris par échéance 2 h avant chaque séance ; Roberto guide au PC (`/tests`) ; seul le projet propriétaire retire un test validé.
- 2026-12-12 : Vocal abandonné ; synthèses de séance adressées à OrguIA seul.
