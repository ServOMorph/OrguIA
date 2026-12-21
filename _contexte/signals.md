# Signals — OrguIA   (MAJ 2026-12-21)

## Actions ouvertes
<!-- ≤ 20 entrées (ligne « Backlog » exclue) ; dette et findings non urgents -> _contexte/backlog.md -->
- [P1|ouvert] Séance de travail lundi 21/12, 10:00-11:00 (SérénIATech, créneau dans `data/creneaux_travail.json`, E05 #1 marqué fait) : lancer `/travail` ; au programme la correction de la base de documentation d'OrguIA demandée par VibeObs (315 clés de frontmatter manquantes dans `projets/*.md`, 30 doublons potentiels, date MAJ de `INDEX.md`, `30_decisions/journal.md` introuvable ; reportée par l'utilisateur à lundi 10h) ; séance de tests au PC non faite le 20/12 (112 tests en attente, reprise au n° 13 de `data/seances/seance_2026-12-20_1000.md`)
  - fait quand: séance passée et bilan fait ; `check_docs.py` de VibeObs repassé sur la base d'OrguIA.
  - réf: `.claude/commands/travail.md`, `DOCUMENTATION/`, `data/seances/seance_2026-12-20_1000.md`.
- [P1|ouvert] Plan Fable du 21/12, VALIDÉ par l'utilisateur le 20/12 : 11:00-12:30 Studio Jeux (bilan E9, diff Versions avant le gel de 20h), 13:00-14:00 DcNo (audit lanceurs/hooks), 14:00-16:00 VibeObs (relecture sécurité du kit), 16:00-18:00 VibeObs (règles communes v3) ; une seule session Fable à la fois, hors 4h-9h, accord de l'utilisateur le jour même avant chaque lancement ; quota du jour +14 points de semaine Claude depuis le relevé de départ pris après 9h (seuils +7/+10/+12/+14 préparés par Tableau de Bord, à faire confirmer par l'utilisateur au démarrage) ; Studio Jeux attend sa REPRISE (redémarrage de C-Studio avec bandeau, contrôle manette et son à l'écran) ; boost Fable arrêté, réactivation sur ordre écrit
  - fait quand: créneaux lancés ou reportés par décision de l'utilisateur, quota confirmé, relevé du soir daté.
  - réf: `data/runs/reflexion_fable_2026-12-20.md`, `data/runs/cadre_2026-12-20.md`.
- [P1|ouvert] Roadmap dynamique (E05) : ordre validé le 20/12 sur 4 créneaux ; reste le contrôle de l'affichage des 6 jalons de planning (à l'écran) ; élément #2 « Journal commun des agents (VibeObs) » dont l'échéance du 19/12 est dépassée ; élément 8 ajouté le 20/12 (débrief : horaires en tableau façon agenda, plus tard)
  - fait quand: jalons contrôlés, #2 traité ou reporté.
  - réf: `orguia/roadmap.py`, écran E05 `/roadmap`.
- [P2|ouvert] Commandes de travail du jour créées le 20/12 (non relues à froid, non commitées avant ce `/close`) : `/travail_du_jour`, `/lancement_travail_du_jour` (étape 0 de préparation des sessions ajoutée sur retour #8), `/debrief_du_jour` (étape Retours, débrief dans l'onglet), plus corrections de `/travail` et `/lancement_process_fin_de_semaine` ; premier usage complet des étapes 0 et 11 au prochain lancement ; l'onglet Débrief n'affiche que le dernier `debrief_*.md` : sélecteur de date proposé, sans réponse de l'utilisateur
  - fait quand: relecture faite, sélecteur de date décidé (fait ou refusé), étapes testées à un lancement réel.
  - réf: `.claude/commands/debrief_du_jour.md`, `.claude/commands/lancement_travail_du_jour.md`, `orguia/serveur.py`.
- [P2|ouvert] Zimbra : mot de passe de la boîte changé par l'utilisateur le 20/12 ; il reste à mettre à jour `config/zimbra.json` d'Orga (secret, action de l'utilisateur) et à prévenir la session Orga ; `signals.md` et `tests_manuels.md` d'Orga modifiés directement à sa demande, non commités chez Orga
  - fait quand: `config/zimbra.json` d'Orga à jour, Orga prévenue, modifications d'Orga commitées par Orga.
  - réf: `D:\ServOMorph\Orga\_contexte\signals.md`.
- [P2|ouvert] Éléments à trancher avec l'utilisateur après la journée du 20/12 (rapports déclarés par les sessions, non contrôlés par OrguIA) : push de VibeObs (62+ commits, la garde bloque 4 occurrences) ; Appli Marie déclare la branche `nettoyage/2026-12-19` fusionnée dans main (décision non vue) ; session « Reprise tâche roadmap_dynamique studio_jeux » [33fad4] à fermer à la main ; modifications par une autre session dans `level.gd`, `biome1.json` et planches joueur de Jeu pour Nino (auteur inconnu), contrôle visuel de `game_art/propositions_animations` ; sereniatech_dev : LinkedIn phase 4 (question), export réel des relations, deux archivages de roadmaps, ordre 6 du plan Fable après décision A ou B
  - fait quand: chaque point décidé par l'utilisateur et relayé à la session concernée.
  - réf: `data/runs/debrief_2026-12-20.md`, `D:\ServOMorph\Jeu pour Nino\game_art`.
- [P2|ouvert] Redémarrages du PC du 20/12 (14h45 et 17h23 selon Tableau de Bord, 17h33 selon le journal de l'épicier) : cause inconnue, aucun ordre de l'utilisateur ; Tableau de Bord a installé une surveillance du PC (`scripts/surveillance-pc/`, enregistreur toutes les 20 s, rapport de coupure au démarrage, raccourci de démarrage), à tester au prochain redémarrage, sans température CPU ; deux réponses à donner à Tableau de Bord avec l'accord de l'utilisateur (canal de relais du message de clôture, ce que l'organisation v3 touche au redémarrage)
  - fait quand: cause trouvée ou surveillance en place et lue après le prochain redémarrage, deux réponses envoyées.
  - réf: `D:\ServOMorph\VibeObs\_contexte\transferts\redemarrage.md`, `data/runs/debrief_2026-12-20.md` (section 8).
- [P2|ouvert] Phase 4 restante : ranger les rendez-vous dans les créneaux (schéma à élargir), réactiver ou non la demande d'agenda de 6h (`OrguIA_DemandeAgenda` désactivée ; sereniatech_dev a rendu l'export agenda autonome le 20/12, tâche « Export agenda » 6h, variable `ORGUIA_AGENDA` lue par le serveur relancé), retirer le bloc Atlas d'E05 et sa ligne de `tests_manuels.md` (Atlas hors de la boucle)
  - fait quand: trois décisions prises et appliquées, Phase 4 marquée faite.
  - réf: `roadmap_mvp.md`, `orguia/agenda.py`, `orguia/atlas.py`.
- [P2|ouvert] Système de retours « Commenter » : retours #3 à #8 traités le 20/12 et lus en début de séance par les commandes ; reste l'essai du tri Haïku en réel (`python -m orguia.retours trier`), le surveillant des urgents à relancer après chaque `/compact` ou redémarrage du PC (`python -m orguia.retours attendre`), le plugin unifié de VibeObs (validation de l'utilisateur), la session cible des urgents par appli
  - fait quand: tri réel essayé, plugin VibeObs validé ou écarté, test manuel du bouton sur téléphone validé.
  - réf: `orguia/retours.py`, `tests/test_retours.py`, `tests_manuels.md`.
- [P2|ouvert] Planning validé avec empreinte (part d'OrguIA dans l'organisation version 3 de DcNo) : annoncer la date de livraison à DcNo ; organisation v3 et règles communes de VibeObs non validées par l'utilisateur (26-28/12) ; relecture de l'organisation v3 par DcNo après le 30/12 (ordre 9 du plan Fable)
  - fait quand: date de livraison annoncée à DcNo, validation de l'utilisateur reçue.
  - réf: `data/plannings/`.
- [P2|ouvert] Relais des résultats de la séance du 15/12 (n° 1 à 12) fait le 2026-12-15 ; reste le relais des tests suivants (Roberto, VertIA_v3, Atlas, OrguIA, dont 4 résultats Appli TSA n° 98 à 101 non confirmés) et la confirmation de lecture par les projets
  - fait quand: résultats des tests suivants relayés, chaque projet a retiré ses tests validés de son `tests_manuels.md`.
  - réf: `D:\ServOMorph\Roberto\_docs\seances\resultats_2026-12-15.jsonl`.
- [P2|attente] Bilan de la session VertIA_v3 sur l'automatisation de ses tests manuels (demandé le 2026-12-12) ; sa description du système de retours n'a pas été envoyée (elle attend l'ordre de l'utilisateur dans sa fenêtre)
  - fait quand: bilan reçu (nombre de tests automatisés, nombre restant manuel et pourquoi).
  - réf: `D:\ServOMorph\VertIA_v3\tests_manuels.md`.
- [P2|ouvert] Tests manuels d'OrguIA à passer : classement des projets, discussion depuis le téléphone, écran E05, écran E06, timer et écrans de `/travail` (écrans au premier plan contrôlés à l'écran le 20/12, reste le clic de la pause ouvrant VS Code), onglet Débrief du 19/12 sur téléphone, bouton Commenter, onglet Travail du jour via la passerelle
  - fait quand: sections validées et retirées de `tests_manuels.md`.
  - réf: `tests_manuels.md`.
- [P2|ouvert] [à transférer vers studio_jeux] `DESIGN/` n'est pas dans le `.gitignore` de Jeux_Claude : la clôture de DESIGN a commité 51 fichiers (c2b8bb6), retirés du suivi par 9420475, une prochaine clôture peut les rajouter ; erreur d'OrguIA (demande générale de /close sans connaître la consigne « DESIGN/ hors commit ») ; Studio Jeux a clos le 20/12 (8f24335) en laissant `DESIGN/` non commité
  - fait quand: `DESIGN/` ignoré par git côté Studio Jeux ou décision contraire de l'utilisateur.
  - réf: `D:\ServOMorph\studio_jeux` (commits c2b8bb6, 9420475 rapportés par Studio Jeux, non relus par OrguIA).
- Backlog : 3 entrées (dette 1, piste 2) — `_contexte/backlog.md`

## Dernière session (2026-12-20 au 21/12)
<!-- Écrasé intégralement par /close. Synthèse < 25 lignes. -->
# Session du 2026-12-20 au 2026-12-21

## Décisions prises
- Séance du 20/12 10:00-11:30 : objet changé par l'utilisateur en travail autonome des sessions pendant qu'il est sur téléphone ; cadre écrit `cadre_2026-12-20.md` validé à 11:30, verrou des sessions levé dans ce cadre, contrôles à l'écran autorisés, quota du jour +14 points de semaine Claude (11 % vers 25 %).
- Run des sessions 11:30-21:00 piloté par OrguIA (Studio Jeux, VibeObs, sereniatech_dev ; DcNo, VertIA_v3, Appli Marie, Tableau de Bord en réflexion) ; les pilotes exigent la confirmation de l'utilisateur dans leur fenêtre ; deux redémarrages du PC, cause inconnue.
- Réflexion Fable à 8 participants : boost Fable arrêté, plan du 21/12 validé tel quel, quota du 21/12 +14 points, premier lancement à partir du 21/12 avec accord le jour même.
- Débrief dans l'onglet de l'UI après chaque travail du jour (`/debrief_du_jour`) ; retours de l'UI lus en début de séance ; étape 0 de préparation des sessions au lancement (retour #8).

## Livrables produits ou modifiés
- `.claude/commands/travail_du_jour.md`, `lancement_travail_du_jour.md`, `debrief_du_jour.md` : créés ; `travail.md`, `lancement_process_fin_de_semaine.md` : modifiés.
- `orguia/serveur.py` (onglet Travail du jour, `/travail`), `tests/test_serveur.py`, `travail/lancer.py`, `travail/timer.py` : modifiés (94 tests passants au 21/12).
- `data/runs/` (hors git) : cadre, réflexion Fable, débrief du 20/12 ; `debrief_2026-12-19.md` corrigé (retour #3).

## Hypothèses validées / invalidées
- VALIDE : écrans de travail au premier plan (4 sur 4, contrôle à l'écran) ; onglet Débrief du 20/12 contrôlé sur téléphone par l'utilisateur (retour #7).
- INVALIDE : « boost Fable jusqu'au 11/01 » (arrêté à 11:17 sur ordre de l'utilisateur).
- EN ATTENTE : travail déclaré par les 7 sessions (non contrôlé par OrguIA) ; cause des redémarrages.

## Prochaine étape exacte
Séance lundi 21/12 10:00-11:00 (SérénIATech) : `/travail`, correction de la base de documentation d'OrguIA (demande de VibeObs) ; premier lancement Fable possible à 11:00 avec l'accord de l'utilisateur.

## Question bloquante pour la session suivante
Aucune
