# Changelog

## v0.4 — 2026-12-17

### Ajouté
- `travail/` : timer déplaçable à trois designs, écrans plein écran (début, pause, bilan, fin), ouverture de VS Code sur le projet créatif.

### Modifié
- `/travail` lance le timer et les écrans.

### Corrigé
- Tests sous Windows : UTF-8 forcé (`tests/conftest.py`).

## v0.3 — 2026-12-15

### Ajouté
- Commande `/travail` : session de travail chronométrée avec créatif en fin de session, demande de la prochaine session et amélioration proposée.

### Modifié
- `tests_manuels.md` : séance du 15/12 corrigée de 18:30 en 18:00.

## v0.2 — 2026-12-12

### Ajouté
- Alerte de séance sur le téléphone (pont de Roberto, projet `orguia`) quand la liste est prête.
- Tâche Windows `OrguIA_Serveur` : démarrage du serveur à l'ouverture de session.

## v0.1 — 2026-12-12

### Ajouté
- Agent DOCUMENTATION, base SQLite (schéma v2) et import, UI mobile du portefeuille (E01, E02).
- Discussion avec Claude depuis l'UI (E03) et prise de notes.
- Roadmap dynamique (E05) : insertion par échéance, ordre validé par l'utilisateur, import des notes, lecture d'Atlas.
- Favoris ordonnables par glisser-déposer.
- Préparation automatique des séances de tests manuels 2 h avant chaque créneau (E06, `data/seances/`).

### Modifié
- Relais vocal retiré du démarrage du serveur (vocal abandonné, phase 5).
