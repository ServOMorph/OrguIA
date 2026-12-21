# Signals — OrguIA   (MAJ 2026-12-21)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Démo Nino du 23/12 (14h-17h) : travail du jour du 22/12 essentiellement avec Studio Jeux, utilisateur au PC ; en premier mettre à l'abri le travail non commité de Jeu pour Nino (36 entrées déclarées), protéger l'intégration des animations contre `sync.py`, contrôler à l'écran ennemis et gardien en combat, manette, son ; décider si la logique de jeu de Nino peut être modifiée ; gel conseillé le 22/12 au soir
  - fait quand: démo répétée et passée le 23/12.
  - réf: `data/runs/debrief_2026-12-21.md`, `data/runs/cadre_2026-12-21.md`, `D:\ServOMorph\Jeu pour Nino`.
- [P1|ouvert] Maintenance de l'équipe orchestration (DcNo, VibeObs, OrguIA, VertIA_v3, Tableau de Bord, Roberto), à avancer le 22/12 sans passer devant la démo : `/maintenance` installée dans les six projets, aucun lot exécuté ; réglages de projet à compléter pour DcNo, OrguIA et Roberto ; propositions du 12/12 à trancher chez Tableau de Bord et VibeObs
  - fait quand: réglages complétés, propositions tranchées, premier lancement décidé dans les trois projets.
  - réf: `.claude/commands/maintenance.md`, `QUALITE_MAINTENANCE/regles_validation.md`, `data/runs/debrief_2026-12-21.md`.
- [P1|attente] Alerte de sécurité critique S052 signalée par DcNo le 21/12 : à traiter par l'utilisateur (répondu « plus tard ») ; détail volontairement absent de ce fichier, voir le débrief du 21/12 (hors git)
  - fait quand: alerte close chez DcNo.
  - réf: `D:\DcNo\securite\`, `data/runs/debrief_2026-12-21.md`.
- [P1|ouvert] Roadmap dynamique (E05) : ordre validé le 20/12 sur 4 créneaux ; reste le contrôle de l'affichage des 6 jalons de planning (à l'écran) ; élément #2 « Journal commun des agents (VibeObs) » dont l'échéance du 19/12 est dépassée ; élément 8 ajouté le 20/12 (débrief : horaires en tableau façon agenda, plus tard)
  - fait quand: jalons contrôlés, #2 traité ou reporté.
  - réf: `orguia/roadmap.py`, écran E05 `/roadmap`.
- [P2|ouvert] Séance de tests au PC non faite les 20 et 21/12 (112 tests en attente au 20/12, reprise au n° 13)
  - fait quand: séance passée et résultats relayés.
  - réf: `data/seances/seance_2026-12-20_1000.md`.
- [P2|ouvert] Commandes de travail du jour créées le 20/12 (non relues à froid) : `/travail_du_jour`, `/lancement_travail_du_jour` (étape 0 de préparation des sessions ajoutée sur retour #8), `/debrief_du_jour` (étape Retours, débrief dans l'onglet), plus corrections de `/travail` et `/lancement_process_fin_de_semaine` ; premier usage le 21/12 ; améliorations du 21/12 (une seule session par agent, questions avant le départ, réponse sous 10 minutes, format de retour unique, une décision dans une seule fenêtre, rapports demandés 15 minutes avant la fin) à éprouver ; l'onglet Débrief n'affiche que le dernier `debrief_*.md` : sélecteur de date proposé, sans réponse de l'utilisateur
  - fait quand: relecture faite, sélecteur de date décidé (fait ou refusé), étapes testées à un lancement réel.
  - réf: `.claude/commands/debrief_du_jour.md`, `.claude/commands/lancement_travail_du_jour.md`, `orguia/serveur.py`.
- [P2|ouvert] Zimbra : mot de passe mis à jour par l'utilisateur dans le fichier d'identifiants d'Orga le 21/12 ; connexion non testée, session Orga à prévenir ; `signals.md` et `tests_manuels.md` d'Orga modifiés à sa demande le 20/12, commit à faire chez Orga
  - fait quand: connexion testée, Orga prévenue, modifications commitées par Orga.
  - réf: `D:\ServOMorph\Orga\_contexte\signals.md`, `D:\ServOMorph\Orga\scripts\zimbra_spam.py`.
- [P2|ouvert] Éléments à trancher avec l'utilisateur (rapports déclarés par les sessions, non contrôlés par OrguIA) : push de VibeObs (refusé pour l'instant le 21/12) et ses constats de sécurité ouverts ; audit des réglages du compte, du dossier Démarrage et des tâches planifiées (autorisation demandée par DcNo) ; Appli Marie déclare la branche `nettoyage/2026-12-19` fusionnée dans main ; session [33fad4] à fermer à la main ; modifications d'auteur inconnu dans Jeu pour Nino (20/12) ; sereniatech_dev : LinkedIn phase 4, export réel des relations, deux archivages de roadmaps, décision A ou B
  - fait quand: chaque point décidé par l'utilisateur et relayé à la session concernée.
  - réf: `data/runs/debrief_2026-12-20.md`, `data/runs/debrief_2026-12-21.md`.
- [P2|ouvert] Redémarrages du PC du 20/12 (14h45 et 17h23 selon Tableau de Bord, 17h33 selon le journal de l'épicier) : cause inconnue, aucun ordre de l'utilisateur ; Tableau de Bord a installé une surveillance du PC (`scripts/surveillance-pc/`, enregistreur toutes les 20 s, rapport de coupure au démarrage, raccourci de démarrage), à tester au prochain redémarrage, sans température CPU ; deux réponses à donner à Tableau de Bord avec l'accord de l'utilisateur (canal de relais du message de clôture, ce que l'organisation v3 touche au redémarrage)
  - fait quand: cause trouvée ou surveillance en place et lue après le prochain redémarrage, deux réponses envoyées.
  - réf: `D:\ServOMorph\VibeObs\_contexte\transferts\redemarrage.md`, `data/runs/debrief_2026-12-20.md` (section 8).
- [P2|ouvert] Phase 4 restante : ranger les rendez-vous dans les créneaux (schéma à élargir), réactiver ou non la demande d'agenda de 6h (`OrguIA_DemandeAgenda` désactivée ; sereniatech_dev a rendu l'export agenda autonome le 20/12, tâche « Export agenda » 6h, variable `ORGUIA_AGENDA` lue par le serveur relancé), retirer le bloc Atlas d'E05 et sa ligne de `tests_manuels.md` (Atlas hors de la boucle)
  - fait quand: trois décisions prises et appliquées, Phase 4 marquée faite.
  - réf: `roadmap_mvp.md`, `orguia/agenda.py`, `orguia/atlas.py`.
- [P2|ouvert] Système de retours « Commenter » : retours #3 à #8 traités le 20/12 et lus en début de séance par les commandes ; reste l'essai du tri Haïku en réel (`python -m orguia.retours trier`), le surveillant des urgents à relancer après chaque `/compact` ou redémarrage du PC (`python -m orguia.retours attendre`), le plugin unifié de VibeObs (validation de l'utilisateur), la session cible des urgents par appli ; le guetteur expire toutes les 30 minutes (arrêté par l'utilisateur le 21/12), essayer une tâche de fond qui ne réveille qu'à l'arrivée d'un retour
  - fait quand: tri réel essayé, plugin VibeObs validé ou écarté, test manuel du bouton sur téléphone validé.
  - réf: `orguia/retours.py`, `tests/test_retours.py`, `tests_manuels.md`.
- [P2|ouvert] Planning validé avec empreinte (part d'OrguIA dans l'organisation version 3 de DcNo) : annoncer la date de livraison à DcNo ; organisation v3 et règles communes de VibeObs non validées par l'utilisateur (26-28/12) ; brouillon des règles communes v3 reporté par l'utilisateur le 21/12 ; relecture de l'organisation v3 par DcNo après le 30/12 (ordre 9 du plan Fable)
  - fait quand: date de livraison annoncée à DcNo, validation de l'utilisateur reçue.
  - réf: `data/plannings/`.
- [P2|ouvert] Relais des résultats de la séance du 15/12 (n° 1 à 12) fait le 2026-12-15 ; reste le relais des tests suivants (Roberto, VertIA_v3, Atlas, OrguIA, dont 4 résultats Appli TSA n° 98 à 101 non confirmés) et la confirmation de lecture par les projets
  - fait quand: résultats des tests suivants relayés, chaque projet a retiré ses tests validés de son `tests_manuels.md`.
  - réf: `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P2|attente] Bilan de la session VertIA_v3 sur l'automatisation de ses tests manuels (demandé le 2026-12-12) ; sa description du système de retours n'a pas été envoyée (elle attend l'ordre de l'utilisateur dans sa fenêtre)
  - fait quand: bilan reçu (nombre de tests automatisés, nombre restant manuel et pourquoi).
  - réf: `D:\ServOMorph\VertIA_v3\tests_manuels.md`.
- [P2|ouvert] Tests manuels d'OrguIA à passer : classement des projets, discussion depuis le téléphone, écran E05, écran E06, timer et écrans de `/travail` (écrans au premier plan contrôlés à l'écran le 20/12, reste le clic de la pause ouvrant VS Code), onglet Débrief du 19/12 sur téléphone, bouton Commenter, onglet Travail du jour via la passerelle, débrief du 21/12 (lu par l'utilisateur, support non précisé)
  - fait quand: sections validées et retirées de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- [P2|ouvert] [à transférer vers studio_jeux] `DESIGN/` n'est pas dans le `.gitignore` de Jeux_Claude : la clôture de DESIGN a commité 51 fichiers (c2b8bb6), retirés du suivi par 9420475, une prochaine clôture peut les rajouter ; erreur d'OrguIA (demande générale de /close sans connaître la consigne « DESIGN/ hors commit ») ; Studio Jeux a clos le 20/12 (8f24335) en laissant `DESIGN/` non commité
  - fait quand: `DESIGN/` ignoré par git côté Studio Jeux ou décision contraire de l'utilisateur.
  - réf: `D:\ServOMorph\studio_jeux` (commits c2b8bb6, 9420475 rapportés par Studio Jeux, non relus par OrguIA).
- Backlog : 3 entrées (dette 1, piste 2) — `_contexte/backlog.md`

## Dernière session (2026-12-21)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-21

## Décisions prises
- Travail du jour 10h-20h piloté par OrguIA (Studio Jeux, DcNo, VibeObs, Tableau de Bord) ; règles communes v3 reportées par l'utilisateur ; chantier maintenance avancé à 17h15.
- Communication avec les sessions : cinq règles ajoutées à `/lancement_travail_du_jour` ; rapports demandés 15 minutes avant la fin dans `/debrief_du_jour`.
- Le 22/12 : travail essentiellement avec Studio Jeux pour la démo du 23/12, maintenance de l'équipe à avancer, utilisateur au PC.
- Idée d'une commande de contrôle des sessions abandonnée par l'utilisateur.

## Livrables produits ou modifiés
- `.claude/commands/lancement_travail_du_jour.md`, `debrief_du_jour.md` : modifiés ; `maintenance.md` : installée (réglages à compléter).
- `QUALITE_MAINTENANCE/regles_validation.md`, `_contexte/maintenance_retours.md`, `tests_manuels.md` : créés ou modifiés.
- `data/runs/cadre_2026-12-21.md`, `debrief_2026-12-21.md` (hors git), débrief lu par l'utilisateur (« parfait »).

## Hypothèses validées / invalidées
- VALIDE : budget du jour tenu (semaine Claude 16 % à 21 %, 5 points sur 14) ; débrief servi par l'onglet (réponse 200).
- INVALIDE : créneaux Fable consommés comme prévus (Studio Jeux en Sonnet, VibeObs parti avec une heure de retard).
- EN ATTENTE : travaux déclarés par les sessions, non contrôlés par OrguIA.

## Prochaine étape exacte
22/12 : `/lancement_travail_du_jour` centré sur Studio Jeux (démo Nino du 23/12), utilisateur au PC ; maintenance de l'équipe en second.

## Question bloquante pour la session suivante
La logique de jeu de Jeu pour Nino peut-elle être modifiée pour la démo ?
