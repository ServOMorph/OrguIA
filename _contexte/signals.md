# Signals — OrguIA   (MAJ 2026-12-20)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Séance de travail au PC dimanche 20/12, 10:00-11:00 (créneau ajouté à `data/creneaux_travail.json`) : lancer `/travail` (objectif, étapes, minuteur ; créatif de 12 min à confirmer ou retirer, priorité de l'utilisateur : activité professionnelle qui rapporte vite) ; Roberto dérouler la séance de tests, reprise au test 13 de celle du 15/12 (94 restants), SérénIATech_dev en tête, adaptations notées à sa tâche 16 ; avant 10h l'utilisateur relance tunnel, pont vocal et passerelle (suspendus par la veille)
  - fait quand: séance passée, bilan fait, résultats relayés aux projets, tests validés retirés de `tests_manuels.md`.
  - réf: `.claude/commands/travail.md`, `data/seances/`, `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P1|attente] Mise en veille du PC cette nuit : les 18 sessions sont PRÊTES (/close ou état noté), OrguIA clôturée ; la veille est lancée par Tableau de Bord à la demande d'OrguIA (décision de l'utilisateur) ; aucune consommation Claude de 4h à 9h ; limite de semaine Claude de ce soir 10 %, dernier relevé connu 7 % vers 00h30 (non relu)
  - fait quand: veille lancée par Tableau de Bord et PC réveillé avant 10h, serveur OrguIA relancé par sa tâche.
  - réf: `.claude/commands/mise_en_veille_pc.md`.
- [P1|ouvert] Test urgent transmis par Orga : changer le mot de passe Zimbra (identifiants servis sur le réseau local avant le correctif de `run.py` d'Orga)
  - fait quand: nouveau mot de passe actif, section retirée de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- [P1|ouvert] Roadmap dynamique (E05) : valider l'ordre ; l'élément « créneau de travail SérénIATech » (échéance 18/12, l'utilisateur dit l'avoir écrit dans son agenda, élément E05 non mis à jour) ; contrôler l'affichage des 6 jalons de planning
  - fait quand: élément marqué fait sur E05, ordre validé, jalons contrôlés.
  - réf: `orguia/roadmap.py`, écran E05 `/roadmap`.
- [P2|ouvert] Synthèse du débrief du 19/12 avec l'utilisateur (onglet Débrief, 15 étapes), puis corrections de la commande `/lancement_process_fin_de_semaine` : cadre écrit validé une fois, reprise graduée, prévenir avant un arrêt, relevé de quota à heure fixe (16h59) et relevés datés conservés par Tableau de Bord, coût du pilotage, tests au PC planifiés
  - fait quand: corrections appliquées à la commande après accord, historique de la commande mis à jour.
  - réf: `data/runs/debrief_2026-12-19.md`, `.claude/commands/lancement_process_fin_de_semaine.md`.
- [P2|ouvert] Système de retours « Commenter » (bouton + case Urgent sur chaque écran, `orguia/retours.py`, `data/retours/`, 92 tests) : essayer le tri Haïku en réel (`python -m orguia.retours trier`), relancer le surveillant des urgents après chaque `/compact` ou expiration (`python -m orguia.retours attendre`, Monitor), lire la file (`file`) et classer les retours dans la roadmap ; VibeObs doit proposer après 9h un plugin unifié pour les applis (validation de l'utilisateur) ; session cible des urgents par appli à trancher (décision actée : urgent gardé et remis au retour si la session est fermée ou en pause)
  - fait quand: tri réel essayé, file lue et classée au moins une fois, plugin VibeObs validé ou écarté, test manuel du bouton sur téléphone validé.
  - réf: `orguia/retours.py`, `tests/test_retours.py`, `tests_manuels.md`.
- [P2|ouvert] Phase 4 restante : ranger les rendez-vous dans les créneaux (schéma à élargir), réactiver ou non la demande d'agenda de 6h (`OrguIA_DemandeAgenda` désactivée), retirer le bloc Atlas d'E05 et sa ligne de `tests_manuels.md` (Atlas hors de la boucle) ; agenda E05 laissé inactif (« pas maintenant »)
  - fait quand: trois décisions prises et appliquées, Phase 4 marquée faite.
  - réf: `roadmap_mvp.md`, `orguia/agenda.py`, `orguia/atlas.py`.
- [P2|ouvert] Planning validé avec empreinte (part d'OrguIA dans l'organisation version 3 de DcNo) : cadrage à la séance du 20/12, puis annoncer la date de livraison à DcNo ; organisation v3 et règles communes de VibeObs non validées par l'utilisateur (26-28/12)
  - fait quand: date de livraison annoncée à DcNo, validation de l'utilisateur reçue.
  - réf: `data/plannings/`.
- [P2|ouvert] Relais des résultats de la séance du 15/12 (n° 1 à 12) fait le 2026-12-15 ; reste le relais des tests suivants (Roberto, VertIA_v3, Atlas, OrguIA) et la confirmation de lecture par les projets
  - fait quand: résultats des tests suivants relayés, chaque projet a retiré ses tests validés de son `tests_manuels.md`.
  - réf: `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P2|ouvert] Écrans de `/travail` : lanceur, quatre écrans et ouverture de VS Code en place, premier usage réel à la séance du 20/12 ; reste les images `debut.png`, `bilan.png`, `fin.png` (non voulues pour le moment)
  - fait quand: clic réel sur l'écran de pause ouvrant VS Code sur BD_IA_V2, timer suivi sur une session entière.
  - réf: `travail/lancer.py`, `travail/overlay.html`, `tests_manuels.md`.
- [P2|attente] Bilan de la session VertIA_v3 sur l'automatisation de ses tests manuels (demandé le 2026-12-12) ; sa description du système de retours n'a pas été envoyée (elle attend l'ordre de l'utilisateur dans sa fenêtre)
  - fait quand: bilan reçu (nombre de tests automatisés, nombre restant manuel et pourquoi).
  - réf: `D:\ServOMorph\VertIA_v3\tests_manuels.md`.
- [P2|ouvert] Tests manuels d'OrguIA à passer : classement des projets, discussion depuis le téléphone, écran E05, écran E06, timer et écrans de `/travail`, onglet Débrief, en-tête refait, bouton Commenter
  - fait quand: sections validées et retirées de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- [P2|ouvert] [à transférer vers studio_jeux] `DESIGN/` n'est pas dans le `.gitignore` de Jeux_Claude : la clôture de DESIGN a commité 51 fichiers (c2b8bb6), retirés du suivi par 9420475, une prochaine clôture peut les rajouter ; erreur d'OrguIA (demande générale de /close sans connaître la consigne « DESIGN/ hors commit »)
  - fait quand: `DESIGN/` ignoré par git côté Studio Jeux ou décision contraire de l'utilisateur.
  - réf: `D:\ServOMorph\studio_jeux` (commits c2b8bb6, 9420475 rapportés par Studio Jeux, non relus par OrguIA).
- Backlog : 3 entrées (dette 1, piste 2) — `_contexte/backlog.md`

## Dernière session (2026-12-19 au 20/12)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-19 au 2026-12-20

## Décisions prises
- Run de fin de semaine piloté par OrguIA (12h24-17h, semaine Claude de 89 % à 99 %) ; Atlas hors de la boucle ; commande `/lancement_process_fin_de_semaine` créée puis refondue après 7 retours.
- Soir : limite de semaine 10 %, aucune consommation Claude de 4h à 9h ; un seul chantier actif (nettoyage Appli TSA, Fable) ; débrief en 15 diapositives pour novice, synthèse à faire avec l'utilisateur.
- Retours à l'endroit courant : bouton Commenter avec Urgent, urgent sans modèle livré par surveillant, reste trié par lot par Haïku ; urgent gardé si la session cible est fermée.
- Séance de travail du 20/12 10:00-11:00 ; Roberto dérouler les tests, SérénIATech_dev en tête.
- Mise en veille : `/close` de 18 sessions confirmé par l'utilisateur, veille lancée par Tableau de Bord ; verrou des sessions pour toute autre demande.

## Livrables produits ou modifiés
- `.claude/commands/lancement_process_fin_de_semaine.md`, `.claude/commands/mise_en_veille_pc.md` : créés (jamais exécutés en entier).
- `orguia/serveur.py` (onglet Débrief, en-tête sur deux lignes, bouton Commenter, route `/api/retour`), `orguia/retours.py`, `orguia/agenda.py`, `tests/test_retours.py`, `tests/test_agenda.py` : 92 tests passants.
- `data/runs/debrief_2026-12-19.md`, `data/briefs/brief_nettoyage_appli_tsa_2026-12-19.md`, `data/creneaux_travail.json` : hors git.

## Hypothèses validées / invalidées
- VALIDE : urgent déposé par l'API reçu par le surveillant en environ une seconde (essai de bout en bout).
- INVALIDE : la limite « 10 % de semaine » donnée à tous : c'était la semaine Fable ; la semaine Claude était à 7 % (corrigé par l'utilisateur, session sur Sonnet).
- EN ATTENTE : tri Haïku en réel ; bouton Commenter et onglet Débrief sur le téléphone ; trou de relevé 16h17-17h (guetteur de Tableau de Bord arrêté au dernier seuil, supposé).

## Prochaine étape exacte
Séance du 20/12 à 10h : réveil du PC, tunnel, pont et passerelle relancés par l'utilisateur, puis `/travail` (créatif à confirmer) et séance de tests avec Roberto.

## Question bloquante pour la session suivante
Aucune
