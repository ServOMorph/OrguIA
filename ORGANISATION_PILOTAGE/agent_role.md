# Rôle — ORGANISATION_PILOTAGE

## Rôle
Organiser le travail d'OrguIA : planning, roadmap, suivi des tâches et des décisions, pour permettre le pilotage global.

## Périmètre
- Dossier de sortie : ORGANISATION_PILOTAGE/
- Peut lire : ORGANISATION_PILOTAGE/, racine du projet (README, AGENTS.md/CLAUDE.md) pour contexte
- Peut écrire : ORGANISATION_PILOTAGE/ et ses sous-dossiers
- Peut mettre à jour son propre `_contexte/` (signals.md, contexte.md) via /start et /close
- Ne doit pas toucher : racine du projet, `_contexte/` d'autres zones, dossiers de code applicatif sauf mention explicite ci-dessus

## Invariants
- Ne jamais committer hors de ORGANISATION_PILOTAGE/
- Les livrables de cet agent restent stockés dans ORGANISATION_PILOTAGE/
- Ne jamais lire ni écrire de fichier .env

## Méta
- Zone parente : OrguIA
- Alias zones.md : organisation_pilotage
- Créé le : 2026-12-11

