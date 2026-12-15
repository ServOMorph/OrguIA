# Signals — OrguIA   (MAJ 2026-12-15)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Séance de tests du 15/12 (créneau réel 18:00-19:30, liste `seance_2026-12-15_1800.md`) : passée avec Roberto sur le PC, 16 tests sur 110 traités à 21:36 ; alerte reçue sur le téléphone et affichage de E06 sur le téléphone non confirmés par l'utilisateur
  - fait quand: alerte et E06 confirmés sur le téléphone, section « Séances de tests manuels » retirée de `tests_manuels.md`, tests restants repris à la séance suivante (ordre : VibeObs, Roberto, VertIA_v3, Atlas, OrguIA).
  - réf: `data/seances/seance_2026-12-15_1800.md`, `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P1|ouvert] Relayer aux sessions propriétaires le résultat de leurs tests de la séance du 15/12 (accord de l'utilisateur ; sessions hors ligne : trace dans leur `signals.md`) ; 6 ambiguïtés posées à l'utilisateur, non tranchées : Appli_TSA n° 100 (image non vue : échec ?), SérénIATech_dev n° 2 (export PDF validé ?), n° 1 (suppression de la création manuelle de devis dans l'UI), n° 3 (agenda iCal reporté, ne plus rappeler), VibeObs n° 5 à 7 (« en urgence dans le start/close » : quels fichiers, quelle voie), n° 12 (/create_projet). Rien relayé ni écrit chez les autres projets.
  - fait quand: ambiguïtés tranchées, résultats relayés ou tracés.
  - réf: `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P1|ouvert] Test urgent transmis par Orga : changer le mot de passe Zimbra (identifiants servis sur le réseau local avant le correctif de `run.py` d'Orga)
  - fait quand: nouveau mot de passe actif, section retirée de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- [P1|ouvert] Roadmap dynamique (E05) : valider l'ordre ; l'élément « créneau de travail SérénIATech » (échéance 18/12) demande à l'utilisateur de poser le créneau dans son agenda (OrguIA ne peut pas y écrire)
  - fait quand: élément marqué fait sur E05, ordre validé.
  - réf: `orguia/roadmap.py`, écran E05 `/roadmap`.
- [P2|ouvert] Images de pause créative de `/travail` : session `orguia` déclarée dans `vram_lock.py` par VertIA_v3 et portail redémarré le 15/12 ; première génération (image.generer, qwen, 1536x864, cave voûtée avec Elias et Finn) lancée, résultat non lu ; reste à faire : 4 images par session (pause créative, bilan, fin de travail complet, début de la session suivante, générées après la session), charte déduite de `BD_IA_V2/projects/harmonica-de-finn`, affichage dans l'overlay (actuel : `scratchpad/overlay_bd.html`, temporaire) et ouverture de VS Code (dossier BD_IA_V2, extension Claude Code, écran principal, agrandi) au clic via un lanceur local
  - fait quand: image affichée par l'overlay, clic ouvrant VS Code, `/travail` branché.
  - réf: `.claude/commands/travail.md`, `D:\ServOMorph\BD_IA_V2\projects\harmonica-de-finn\config.json`.
- [P2|ouvert] Timer visible de `/travail` : petit overlay déplaçable et paramétrable, plusieurs designs, lancé avec `/travail`
  - fait quand: timer fonctionnel et branché sur `/travail`.
  - réf: `.claude/commands/travail.md`.
- [P2|attente] Bilan de la session VertIA_v3 sur l'automatisation de ses tests manuels (demandé le 2026-12-12) ; la séance du 15/12 a marqué 5 tests VibeObs « automatique »
  - fait quand: bilan reçu (nombre de tests automatisés, nombre restant manuel et pourquoi).
  - réf: `D:\ServOMorph\VertIA_v3\tests_manuels.md`.
- [P2|attente] Agenda professionnel via sereniatech_dev : l'utilisateur a reporté la fonction iCal (15/12, « ne pas le rappeler », à confirmer) ; tâche Windows `OrguIA_DemandeAgenda` désactivée ; toute nouvelle récupération exige son autorisation
  - fait quand: décision confirmée (backlog) ou agenda récupéré et travaillé dans OrguIA (reste de la phase 4).
  - réf: `orguia/demande_agenda.py`, `roadmap_mvp.md` phase 4.
- [P2|ouvert] Tests manuels d'OrguIA à passer : classement des projets, discussion depuis le téléphone, écran E05 roadmap, écran E06 séances
  - fait quand: sections validées et retirées de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- Backlog : 2 entrées (dette 1, piste 1) — `_contexte/backlog.md`

## Dernière session (2026-12-15)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-15

## Décisions prises
- Commande `/travail` créée (session chronométrée, objectif demandé, cinquième du temps en créatif avant le bilan, proposition d'amélioration en fin) ; rappel d'heure en tête de chaque réponse ajouté après le premier usage.
- Tests manuels de la séance passés avec Roberto sur le PC ; résultats à relayer aux sessions propriétaires (accord de l'utilisateur).
- Sessions de clients ouvertes séparément (Rayonne Toi, FR Gironde, Réseau Toiles) : l'utilisateur travaille directement avec elles.
- Image de pause créative différente à chaque session, d'après la BD_IA_V2 ; timer visible à construire.

## Livrables produits ou modifiés
- `.claude/commands/travail.md` : créé et amélioré (non encore éprouvé en entier).
- `tests_manuels.md` : séance du 15/12 corrigée de 18:30 en 18:00.
- Boîte de consignes `D:\Consignes\orguia` en service (surveillance relancée à chaque /start).

## Hypothèses validées / invalidées
- VALIDE : E06 répond 200 côté serveur ; fichier de séance écrit à 16:00.
- INVALIDE : séance à 18:30 (créneau réel 18:00-19:30).
- EN ATTENTE : alerte téléphone reçue ; première image générée par le portail.

## Prochaine étape exacte
Prochaine session de travail : dimanche 20/12/2026, 10:00-11:30 (1 h 30), fixée par l'utilisateur. Trancher les 6 ambiguïtés des retours de séance et relayer les résultats ; lire le résultat de la génération d'image et la brancher à l'overlay ; changer le mot de passe Zimbra.

## Question bloquante pour la session suivante
Aucune
