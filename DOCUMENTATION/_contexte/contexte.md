# Contexte — documentation

## Objectif (immuable sauf décision explicite)
Base de connaissance des projets pro de l'utilisateur, une fiche par projet, alimentant OrguIA.

## Stack / contraintes techniques (stable, rarement modifié)
Python 3.13, bibliothèque standard seule. Lecture seule des projets scannés.

## État actuel (réécrit intégralement à chaque /close)
Scanner créé (phase 1 de `roadmap_mvp.md`).

## Décisions structurantes (append only — 10 entrées max, 5 lignes max/entrée, archiver au-delà)
- 2026-12-11 : fiches générées par script déterministe (pas de LLM) ; saisies manuelles isolées dans classement.json.
