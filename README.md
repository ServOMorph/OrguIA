# OrguIA

## Objectif
Assistant d'organisation professionnelle : application web mobile qui centralise le portefeuille de projets (dossiers de D:\ServOMorph et SérénIATech_dev) et organise le travail par une roadmap dynamique.

## Stack
Python 3.13 (bibliothèque standard seule), SQLite, pytest. Serveur local sur 127.0.0.1:4019, exposé au téléphone par la passerelle de Roberto.

## Structure
- `orguia/` : code (base, import, serveur, discussion, roadmap, atlas, séances).
- `DOCUMENTATION/` : agent documentaire (fiches projets, scan en lecture seule).
- `travail/` : timer et écrans plein écran de la commande `/travail`.
- `tests/` : tests pytest.
- `data/` : base et fichiers de travail (hors git).
- `roadmap_mvp.md`, `tests_manuels.md` : planning et contrôles manuels en attente.
- Lancement : `python run.py`.

## État actuel
Portefeuille, discussion avec Claude, roadmap dynamique et préparation des séances de tests manuels en service ; serveur lancé à l'ouverture de session, alerte de séance sur le téléphone. Reste : agenda professionnel (attente de sereniatech_dev). Le canal vocal est abandonné. Commande `/travail` (session chronométrée) ; timer visible et écrans plein écran en place, images à compléter.
