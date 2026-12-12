# Signals — OrguIA   (MAJ 2026-12-12)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Séance de tests manuels du mardi 15/12 à 18:30 : la liste s'écrit seule à 16:30, le serveur OrguIA (`python run.py`) doit tourner à ce moment
  - fait quand: `data/seances/seance_2026-12-15_1830.md` présent et la séance passée avec Roberto (`/tests`), qui reprend les tests non vus (n° 38 à 109 du 12/12).
  - réf: `orguia/seances.py`, `data/creneaux_travail.json`.
- [P1|ouvert] Roadmap dynamique (E05) : valider l'ordre ; l'élément « créneau de travail SérénIATech » (échéance 18/12) demande à l'utilisateur de poser le créneau dans son agenda (OrguIA ne peut pas y écrire)
  - fait quand: élément marqué fait sur E05, ordre validé.
  - réf: `orguia/roadmap.py`, écran E05 `/roadmap`.
- [P2|attente] Bilan de la session VertIA_v3 sur l'automatisation de ses tests manuels (demandé le 2026-12-12 : trop de tests VertIA dans la liste)
  - fait quand: bilan reçu (nombre de tests automatisés, nombre restant manuel et pourquoi).
  - réf: `D:\ServOMorph\VertIA_v3\tests_manuels.md`.
- [P2|ouvert] Suites de la séance du 12/12 (36 tests sur 109 traités) : les synthèses de séance vont désormais à OrguIA seul ; n° 3 devis SérénIATech_dev à refaire (commentaire perdu par Roberto) ; décision de l'utilisateur en attente sur l'export PDF des devis
  - fait quand: n° 3 repassé en séance et décision sur l'export PDF actée.
  - réf: `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-12.jsonl`.
- [P2|attente] Agenda professionnel via sereniatech_dev : activer la tâche Windows `OrguIA_DemandeAgenda` (désactivée, 6 h chaque matin) quand sereniatech_dev est prête ; toute nouvelle récupération exige son autorisation
  - fait quand: agenda récupéré et travaillé dans OrguIA (reste de la phase 4).
  - réf: `orguia/demande_agenda.py`, `roadmap_mvp.md` phase 4.
- [P2|ouvert] Tests manuels d'OrguIA à passer : classement des projets, discussion depuis le téléphone, écran E05 roadmap, écran E06 séances
  - fait quand: sections validées et retirées de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- Backlog : 2 entrées (dette 1, piste 1) — `_contexte/backlog.md`

## Dernière session (2026-12-12)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-12

## Décisions prises
- Phase 4 faite (roadmap dynamique E05, notes importées, Atlas en lecture seule) ; échéance modifiable par élément.
- Favoris ordonnables par glisser-déposer (E01), ordre = priorité, 1 = plus urgent.
- Phase 4 bis : liste de séance écrite 2 h avant chaque créneau à partir des tests_manuels.md des favoris ; liste complète de 109 tests conservée.
- Vocal abandonné : phase 5 abandonnée, relais vocal retiré du démarrage du serveur.
- Demandes de Roberto confirmées : créneau SérénIATech ajouté à la roadmap, tests VertIA à automatiser avec VertIA_v3 ; synthèses de séance à OrguIA seul.

## Livrables produits ou modifiés
- `orguia/roadmap.py`, `atlas.py`, `seances.py`, `base.py` (schéma v2), `serveur.py` (E05, E06, favoris), `discussion.py`, `relais_vocal.py` : OK, 73 tests réussis.
- `roadmap_mvp.md`, `tests_manuels.md`, `README.md`, `CHANGELOG.md` : mis à jour. Rien n'était commité avant cette clôture.

## Hypothèses validées / invalidées
- VALIDE : glisser-déposer des favoris au doigt ; séance du 12/12 guidée par Roberto sur la liste d'OrguIA (36 tests traités).
- INVALIDE : canal vocal pour piloter OrguIA -> abandonné par l'utilisateur.
- EN ATTENTE : bilan VertIA_v3 ; activation de l'agenda via sereniatech_dev.

## Prochaine étape exacte
Séance du 15/12 à 18:30 (liste prête à 16:30) ; valider l'ordre de la roadmap E05 ; recevoir le bilan de VertIA_v3.

## Question bloquante pour la session suivante
Aucune
