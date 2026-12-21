# Tests manuels en attente

## Classement des projets (phase 1, roadmap_mvp.md)
- Ouvrir `DOCUMENTATION/INDEX.md` : vérifier la catégorie de chaque projet (certaines sont déduites du seul nom du dossier).
- Corriger `DOCUMENTATION/classement.json` (catégorie, potentiel commercial, notes), puis relancer `python DOCUMENTATION/scan_projets.py`.
- Validé quand : catégories justes et potentiel commercial renseigné pour les projets vendables.

## Discussion avec Claude depuis le téléphone (phase 3 bis, roadmap_mvp.md)
- Par la passerelle, ouvrir une fiche projet : le code E02 et le bouton « Claude » apparaissent en haut.
- Toucher « Claude » (écran E03), envoyer une question sur le projet affiché : la réponse arrive au fil de l'eau, Claude cite le bon projet.
- Envoyer un second message : Claude se souvient du premier.
- Validé quand : l'envoi passe par la passerelle (pas d'« origine refusée »), réponses et historique s'affichent.

## Roadmap dynamique (phase 4, roadmap_mvp.md)
- Par la passerelle, toucher « Roadmap » en haut à droite : écran E05, créneaux Maintenant, Aujourd'hui, Cette semaine, Plus tard.
- Valider une note avec le Claude des notes, puis recharger E05 : la note apparaît dans le bon créneau, marquée « à valider ».
- Ajouter un élément avec date et heure, le monter, le descendre, le commencer, le marquer fait ; toucher « Valider l'ordre ».
- Ouvrir le bloc « Atlas (lecture seule) » : entrées et sessions d'Atlas, avec leur date de relevé.
- Validé quand : chaque action revient sur E05 sans « origine refusée » et l'ordre affiché correspond à tes choix.

## Séances de tests manuels (phase 4 bis, roadmap_mvp.md)
- Par la passerelle, toucher « Séances » en haut : écran E06, prochaines séances avec leur état de préparation et liste des tests en attente des favoris.
- Le 15/12 à 16:00 (serveur en marche) : `data/seances/seance_2026-12-15_1800.md` apparaît ; la liste reprend les tests encore présents dans les `tests_manuels.md` des favoris.
- Le 15/12 vers 16:00 : une notification « Séance de tests à 18:00 » arrive sur le téléphone.
- Validé quand : E06 s'affiche sans erreur sur le téléphone, la liste de la séance du 15/12 est écrite à l'heure et l'alerte est reçue.

## Timer et écrans de /travail (commande /travail)
- Lancer `/travail` : le timer apparaît, se déplace à la souris, le clic droit change design, taille et opacité.
- À la bascule créative, cliquer sur l'écran de pause : VS Code s'ouvre sur `BD_IA_V2`, sur l'écran principal, agrandi.
- Validé quand : timer suivi sur une session entière et ouverture de VS Code par un clic réel.

## Onglet Débrief sur le téléphone (ajouté le 2026-12-20)
- Ouvrir OrguIA par la passerelle, toucher « Débrief » dans l'en-tête.
- Attendu : « Étape 1 sur 15 », boutons Précédent et Suivant, lignes bleues qui se déplient au toucher.
- Parcourir jusqu'à l'étape 15 ; l'en-tête ne doit pas déborder de l'écran.

## Bouton Commenter sur le téléphone (ajouté le 2026-12-20)
- Sur un écran de l'interface, toucher « Commenter », écrire un texte, cocher « Urgent », envoyer.
- Attendu : le bouton affiche « Urgent envoyé » puis revient à « Commenter » ; l'en-tête reste lisible sur deux lignes.
- Validé quand : un commentaire urgent déposé du téléphone arrive dans la session OrguIA.

## Onglet Travail du jour (route /travail, écran E08)
- Sur le téléphone, via la passerelle de Roberto : ouvrir OrguIA, toucher « Travail du jour » dans l'en-tête.
- Contrôler que le cadre du 20/12 s'affiche en sections lisibles (But, Horaire, Budget, Sessions, Permis, Interdit, Règle d'arrêt, Questions, Ménage, Suivi, À contrôler au PC, Réflexion Fable), sans défilement horizontal, et que l'en-tête reste utilisable avec quatre boutons.
- Validé quand : l'onglet s'ouvre via la passerelle et se lit sur téléphone.

## Écrans de travail au premier plan (début, pause, bilan, fin)
- Lancer `python travail/lancer.py overlay <phase>` pour chaque phase, avec d'autres fenêtres ouvertes devant.
- Attendu : l'écran s'affiche plein écran devant toutes les autres fenêtres ; sur « pause », un clic ouvre VS Code sur BD_IA_V2.
- Contrôlé le 2026-12-20 : état des fenêtres seulement (toujours au-dessus, premier plan), pas l'aspect visuel ni l'ouverture de VS Code.
- Validé quand : les quatre écrans se lisent devant toutes les fenêtres et la pause ouvre VS Code.

## Débrief du 21/12 sur le téléphone (ajouté le 2026-12-21)
- Ouvrir OrguIA par la passerelle, toucher « Débrief ».
- Attendu : titre du lundi 21/12, 14 écrans, lignes « ? » qui se déplient.
