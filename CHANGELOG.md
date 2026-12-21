# Changelog

## v0.7 — 2026-12-21

### Ajouté
- Commande `/maintenance` (modèle VibeObs) et `QUALITE_MAINTENANCE/regles_validation.md`.

### Modifié
- `/lancement_travail_du_jour` : une seule session par agent, questions des pilotes avant le départ, réponse sous 10 minutes, format de retour unique, une décision dans une seule fenêtre.
- `/debrief_du_jour` : rapports et relevé demandés 15 minutes avant l'heure de fin.

## v0.6 — 2026-12-21

### Ajouté
- Onglet « Travail du jour » (E08, route `/travail`) : dernier cadre de `data/runs/`.
- Commandes `/travail_du_jour`, `/lancement_travail_du_jour` (étape 0 de préparation des sessions) et `/debrief_du_jour` (débrief dans l'onglet Débrief, lecture des retours de l'interface).

### Modifié
- `/travail` et `/lancement_process_fin_de_semaine` corrigées d'après les séances du 20/12.
- `travail/` : écrans au premier plan et toujours au-dessus, timer au design « tache ».

## v0.5 — 2026-12-20

### Ajouté
- Bouton « Commenter » avec case Urgent sur chaque écran ; `orguia/retours.py` (stockage JSONL, urgents, file, tri Haïku par lot, surveillant) et route `/api/retour`.
- Onglet Débrief (E07) : parcours en diapositives avec détails dépliables.
- Lecture seule de l'agenda professionnel (`orguia/agenda.py`, inactive sans `ORGUIA_AGENDA`).
- Commandes `/lancement_process_fin_de_semaine` et `/mise_en_veille_pc`.

### Modifié
- En-tête de l'interface sur deux lignes, lisible sur téléphone.
- `data/creneaux_travail.json` : créneau du 2026-12-20 10:00-11:00.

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
