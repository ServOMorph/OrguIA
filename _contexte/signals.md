# Signals — OrguIA   (MAJ 2026-12-12)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Séance de tests manuels du mardi 15/12 à 18:30 : la liste s'écrit seule à 16:30 (serveur lancé à l'ouverture de session par la tâche `OrguIA_Serveur`) et une alerte part sur le téléphone par le pont de Roberto (envoi réel jamais testé)
  - fait quand: `data/seances/seance_2026-12-15_1830.md` présent, alerte reçue, séance passée avec Roberto (`/tests`), qui reprend les tests non vus (n° 38 à 109 du 12/12).
  - réf: `orguia/seances.py`, `orguia/alerte.py`, `data/creneaux_travail.json`.
- [P1|ouvert] Test urgent transmis par Orga : changer le mot de passe Zimbra (identifiants servis sur le réseau local avant le correctif de `run.py` d'Orga)
  - fait quand: nouveau mot de passe actif, section retirée de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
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
# Session du 2026-12-12 (soir, mode jour Atlas puis téléphone)

## Décisions prises
- Maintenance continue de VibeObs limitée aux 7 favoris, dans l'ordre de la base (liste transmise à VibeObs).
- Démarrage automatique du serveur et alerte de séance sur le téléphone (propositions d'Atlas, validées par l'utilisateur).

## Livrables produits ou modifiés
- `orguia/alerte.py` (nouveau), `orguia/seances.py` : alerte par le pont de Roberto (jeton lu hors git) ; `tests/test_alerte.py`, `tests/test_seances.py` : 77 tests réussis.
- Tâche Windows `OrguIA_Serveur` créée ; serveur redémarré par elle (PID 53748), E06 répond.
- `tests_manuels.md` : test urgent Zimbra (Orga) et alerte attendue le 15/12.

## Hypothèses validées / invalidées
- EN ATTENTE : envoi réel de l'alerte au téléphone (jamais testé) ; bilan VertIA_v3 ; agenda via sereniatech_dev.

## Prochaine étape exacte
Changer le mot de passe Zimbra ; séance du 15/12 à 18:30 (liste et alerte vers 16:30) ; valider l'ordre de la roadmap E05 et décider de l'export PDF des devis.

## Question bloquante pour la session suivante
Aucune
