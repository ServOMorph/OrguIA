# OrguIA

## Objectif
Assistant d'organisation professionnelle : application web mobile qui centralise le portefeuille de projets (dossiers de D:\ServOMorph et SérénIATech_dev) et organise le travail par une roadmap dynamique.

## Stack
Python 3.13 (bibliothèque standard seule), SQLite, pytest. Serveur local sur 127.0.0.1:4019, exposé au téléphone par la passerelle de Roberto.

## Structure
- `orguia/` : code (base, import, serveur, discussion, roadmap, atlas, séances, agenda, retours).
- `DOCUMENTATION/` : agent documentaire (fiches projets, scan en lecture seule).
- `travail/` : timer et écrans plein écran de la commande `/travail`.
- `tests/` : tests pytest.
- `data/` : base et fichiers de travail (hors git).
- `roadmap_mvp.md`, `tests_manuels.md` : planning et contrôles manuels en attente.
- Lancement : `python run.py`.

## État actuel
Portefeuille, discussion avec Claude, roadmap dynamique, préparation des séances de tests manuels, onglets Débrief et Travail du jour en service ; bouton « Commenter » (avec Urgent) sur chaque écran, retours stockés dans `data/retours/`. Serveur lancé à l'ouverture de session. Commandes `/travail`, `/travail_du_jour`, `/lancement_travail_du_jour`, `/debrief_du_jour`, `/lancement_process_fin_de_semaine`, `/mise_en_veille_pc` et `/maintenance` (réglages à compléter). Reste : décisions sur l'agenda et le bloc Atlas, plugin de retours avec VibeObs. Le canal vocal est abandonné.
