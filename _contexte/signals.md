# Signals — OrguIA   (MAJ 2026-12-17)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Séance de tests du 15/12 (créneau réel 18:00-19:30, liste `seance_2026-12-15_1800.md`) : passée avec Roberto sur le PC, 16 tests sur 110 traités à 21:36 ; alerte reçue sur le téléphone et affichage de E06 sur le téléphone non confirmés par l'utilisateur
  - fait quand: alerte et E06 confirmés sur le téléphone, section « Séances de tests manuels » retirée de `tests_manuels.md`, tests restants repris à la séance suivante (ordre : VibeObs, Roberto, VertIA_v3, Atlas, OrguIA).
  - réf: `data/seances/seance_2026-12-15_1800.md`, `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P2|ouvert] Relais des résultats de la séance du 15/12 (n° 1 à 12) fait le 2026-12-15 : VibeObs prévenu par message ; traces écrites dans les `signals.md` de SérénIATech_dev (hors ligne), Appli_TSA_SDI_TDAH et Rayonne_Toi ; reste le relais des tests suivants de la séance (Roberto, VertIA_v3, Atlas, OrguIA) et la confirmation de lecture par ces projets
  - fait quand: résultats des tests suivants relayés, chaque projet a retiré ses tests validés de son `tests_manuels.md`.
  - réf: `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P1|ouvert] Test urgent transmis par Orga : changer le mot de passe Zimbra (identifiants servis sur le réseau local avant le correctif de `run.py` d'Orga)
  - fait quand: nouveau mot de passe actif, section retirée de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- [P1|ouvert] Roadmap dynamique (E05) : valider l'ordre ; l'élément « créneau de travail SérénIATech » (échéance 18/12, soit le lendemain du 17/12) demande à l'utilisateur de poser le créneau dans son agenda (OrguIA ne peut pas y écrire)
  - fait quand: élément marqué fait sur E05, ordre validé.
  - réf: `orguia/roadmap.py`, écran E05 `/roadmap`.
- [P2|ouvert] Écrans de `/travail` : lanceur, quatre écrans plein écran et ouverture de VS Code en place (`travail/`), `pause.png` générée et posée ; reste les images `debut.png`, `bilan.png`, `fin.png` (l'utilisateur n'en veut pas pour le moment, 2026-12-16), la génération après chaque session pour la suivante, la charte à soumettre et le panneau Claude Code non ouvert automatiquement
  - fait quand: quatre images affichées et clic réel sur l'écran de pause ouvrant VS Code sur BD_IA_V2.
  - réf: `travail/lancer.py`, `travail/overlay.html`, `tests_manuels.md`.
- [P2|attente] Bilan de la session VertIA_v3 sur l'automatisation de ses tests manuels (demandé le 2026-12-12) ; la séance du 15/12 a marqué 5 tests VibeObs « automatique »
  - fait quand: bilan reçu (nombre de tests automatisés, nombre restant manuel et pourquoi).
  - réf: `D:\ServOMorph\VertIA_v3\tests_manuels.md`.
- [P2|ouvert] Tests manuels d'OrguIA à passer : classement des projets, discussion depuis le téléphone, écran E05 roadmap, écran E06 séances, timer et écrans de `/travail`
  - fait quand: sections validées et retirées de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- Backlog : 3 entrées (dette 1, piste 2) — `_contexte/backlog.md`

## Dernière session (2026-12-17)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-17

## Décisions prises
- Pas de nouvelle image pour le moment ; le reste du chantier `/travail` avancé sans elles.

## Livrables produits ou modifiés
- `travail/` (`lancer.py`, `serveur.py`, `timer.py`, `overlay.html`) : créé ; images hors git.
- `.claude/commands/travail.md` : timer et écrans branchés (non éprouvé sur une vraie session).
- `tests/conftest.py` : UTF-8 forcé, 71 tests passants sous Windows.
- `tests_manuels.md` : section timer et écrans de `/travail` ajoutée.

## Hypothèses validées / invalidées
- VALIDE : image `pause.png` générée par le portail le 16/12 ; trois designs du timer et écran « début » affichés ; VS Code sur l'écran principal, agrandi (requête directe au serveur).
- INVALIDE : VS Code maximisé dès l'ouverture (il revenait sur l'écran de gauche) -> repositionnement répété jusqu'à stabilité.
- EN ATTENTE : clic réel sur l'écran de pause ; alerte et E06 sur le téléphone ; validation de l'écran E05.

## Prochaine étape exacte
Valider l'écran E05 et poser le créneau SérénIATech (échéance 18/12). Prochaine session de travail : dimanche 20/12/2026, 10:00-11:30, avec le premier usage réel du timer et des écrans de `/travail`.

## Question bloquante pour la session suivante
Aucune
