---
description: Écrit le débrief du travail du jour dans l'UI passerelle (onglet Débrief) — synthèse lisible sur téléphone, recueil des rapports des sessions, puis demande de /close aux sessions
argument-hint: [date AAAA-MM-JJ, défaut aujourd'hui]
---

# /debrief_du_jour [date]

## Objectif

Après chaque travail du jour (`/lancement_travail_du_jour`), produire une synthèse que l'utilisateur lit
dans l'UI passerelle, onglet « Débrief », au même format que `data/runs/debrief_2026-12-19.md`. Le
débrief est toujours présent : un fichier par jour, jamais écrasé ni supprimé.

## Procédure

0. **Anticipation.** Demander les rapports des sessions et le relevé de quota 15 minutes avant l'heure
   de fin du cadre, pour que le débrief soit prêt à l'heure.

1. **Date et fichier.** Date = argument, sinon aujourd'hui (`date +%Y-%m-%d`). Fichier :
   `data/runs/debrief_AAAA-MM-JJ.md`. S'il existe déjà, le dire et demander s'il faut le compléter ;
   ne jamais l'écraser. Ne jamais toucher aux autres `debrief_*.md`.

2. **Recueil.** Lire le journal de session d'OrguIA, le cadre du jour (`data/runs/cadre_AAAA-MM-JJ.md`),
   `~/.codex/etat_rythme.json`. Demander à chaque session du run, par `SendMessage` (références relues
   par `ListAgents`, elles changent à chaque redémarrage), un rapport de 5 lignes : fait, état laissé,
   gêne, manque, fichiers non commités. Demander à Tableau de Bord le dernier relevé de quota daté.
   Relever les commits du jour dans les dépôts des sessions (`git log --since`), en lecture seule.
   Un chiffre ou un état venant d'une session est écrit comme déclaré, avec son heure ; ce que
   OrguIA n'a pas contrôlé n'est jamais écrit comme vérifié.

3. **Rédaction.** Format lu par l'onglet : un titre `# Débrief ...`, puis des sections `## N. titre`
   (une section = un écran sur téléphone). Une ligne `? titre` ouvre un détail déplié au toucher, suivi
   de lignes `- ...`, jusqu'à une ligne vide. Phrases courtes, sans jargon, un écran = quelques phrases.
   Sections types : à quoi sert le parcours et d'où viennent les chiffres ; le but du jour ; qui faisait
   quoi ; le déroulé heure par heure ; ce qui a été produit par session ; le quota consommé (relevés
   datés, trous signalés) ; ce qui a coincé ; ce qui reste à contrôler au PC ; ce qui attend une
   décision de l'utilisateur ; la suite (prochaine séance, plan du lendemain) ; où commenter (bouton « Commenter »)
   et le rappel que tous les commentaires sont relus à la séance suivante. Ajouter la réflexion
   commune ou toute décision d'équipe prise ce jour si elle existe.

4. **Contrôle.** Le serveur lit le fichier à chaque requête, sans redémarrage : `curl` de
   `http://127.0.0.1:4019/debrief` doit répondre 200 avec le titre du jour (l'onglet affiche le dernier
   `debrief_*.md` par ordre de nom) ; contrôler aussi `debrief?n=2`. Le rendu sur téléphone et l'accès par
   la passerelle ne sont pas contrôlables d'ici : les inscrire dans `tests_manuels.md`.

5. **Demande de /close aux sessions.** Seulement une fois les rapports recueillis et le débrief écrit,
   et seulement si l'utilisateur l'a demandé pour ce jour. Envoyer à chaque session du run : « Fais ton
   /close ». Tableau de Bord en dernier, après le dernier relevé. Ne fermer aucune fenêtre ; ne pas
   lancer le `/close` d'OrguIA : le proposer.

6. **Retours.** Lire `python -m orguia.retours urgents` puis `file` (écrans E07 débrief et E08 travail du jour
   en priorité). Traiter, ranger ou marquer chaque commentaire, puis proposer les améliorations qui en
   découlent pour `/debrief_du_jour`, `/lancement_travail_du_jour` et `/travail_du_jour` (tableau numéroté,
   un avis par ligne), appliquées seulement après accord, avec une ligne d'historique dans la commande.

7. **Retour à l'utilisateur.** En 6 lignes : chemin du fichier, nombre de sections, état du contrôle,
   rapports manquants, demandes de /close envoyées.

8. **Amélioration de la commande.** Une proposition concrète, posée avec `AskUserQuestion`
   (« Appliquer », « Autre formulation », « Ignorer »), appliquée seulement après accord, avec une
   ligne d'historique.

## Limites connues

- Le contenu vient des rapports et du journal ; OrguIA ne contrôle pas chez les sessions ce qu'elles
  déclarent. Les heures reconstituées sont dites approximatives.
- L'onglet n'affiche que le débrief le plus récent : les précédents restent dans `data/runs/` mais ne
  sont pas listés dans l'UI.

## Historique des améliorations

- 2026-12-21 : étape 0, rapports et relevé demandés 15 minutes avant l'heure de fin.
- 2026-12-20 : étape « Retours » (lecture et traitement des commentaires de l'interface, améliorations des trois commandes).
- 2026-12-20 : création, à la demande de l'utilisateur (débrief du travail du jour visible dans l'UI
  passerelle après chaque run).
