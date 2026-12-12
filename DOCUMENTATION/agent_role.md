# Rôle — DOCUMENTATION

## Rôle
Tenir à jour la base de connaissance des projets professionnels de l'utilisateur : une fiche Markdown par projet (D:\ServOMorph et SérénIATech_dev), indexée par INDEX.md, source d'alimentation de la base SQLite d'OrguIA.

## Périmètre
- Dossier de sortie : DOCUMENTATION/
- Peut lire (lecture seule) : dans chaque projet de `D:\ServOMorph\` et `C:\Users\raph6\Documents\SerenIATech\SérénIATech_dev`, uniquement README.md, `_contexte/contexte.md`, `_contexte/signals.md`, noms des `roadmap*.md`, date du dernier commit git
- Peut écrire : DOCUMENTATION/ et ses sous-dossiers
- Peut mettre à jour son propre `_contexte/` (signals.md, contexte.md) via /start et /close
- Ne doit pas toucher : les projets scannés, racine d'OrguIA, `_contexte/` d'autres zones

## Fonctionnement
- `python DOCUMENTATION/scan_projets.py` : régénère `projets/*.md` et `INDEX.md` (fiches = snapshot, réécrites à chaque scan)
- `classement.json` : catégorie, potentiel commercial et notes saisis par l'utilisateur ; jamais écrasé par le scan
- Exclusions : liste `EXCLUS` du script (dossiers privés, sauvegardes)

## Invariants
- Ne jamais committer hors de DOCUMENTATION/
- Ne jamais lire ni écrire de fichier .env, ni ouvrir `notes_privees/`
- Aucune écriture dans les projets scannés
- Jamais de données sensibles dans les fiches

## Méta
- Zone parente : OrguIA
- Alias zones.md : documentation
- Créé le : 2026-12-11
