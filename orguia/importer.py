import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.base import CHEMIN_BASE, RACINE, connecter

DOSSIER_FICHES = RACINE / "DOCUMENTATION" / "projets"

CHAMPS_SCAN = ["nom", "chemin", "description", "categorie_scan", "potentiel_scan", "notes_scan",
               "protocole_vibecoding", "maj_signals", "actions_ouvertes", "roadmaps",
               "phase_en_cours", "dernier_commit", "derniere_modif"]


def lire_fiche(texte):
    lignes = texte.splitlines()
    if not lignes or lignes[0].strip() != "---":
        raise ValueError("en-tête --- absent")
    meta, i = {}, 1
    while i < len(lignes) and lignes[i].strip() != "---":
        cle, _, valeur = lignes[i].partition(":")
        if cle.strip():
            meta[cle.strip()] = json.loads(valeur.strip())
        i += 1
    if i >= len(lignes):
        raise ValueError("en-tête non fermé")
    notes, dans_notes = [], False
    for ligne in lignes[i + 1:]:
        if ligne.startswith("## "):
            dans_notes = ligne.strip() == "## Notes"
        elif dans_notes and not ligne.startswith("Fiche générée le"):
            notes.append(ligne)
    meta["notes"] = "\n".join(notes).strip() or None
    if not meta.get("slug") or not meta.get("nom"):
        raise ValueError("slug ou nom manquant")
    return meta


def vers_ligne(meta):
    return {
        "nom": meta["nom"],
        "chemin": meta.get("chemin"),
        "description": meta.get("description") or None,
        "categorie_scan": meta.get("categorie"),
        "potentiel_scan": meta.get("potentiel_commercial"),
        "notes_scan": meta.get("notes"),
        "protocole_vibecoding": int(bool(meta.get("protocole_vibecoding"))),
        "maj_signals": meta.get("maj_signals"),
        "actions_ouvertes": int(meta.get("actions_ouvertes") or 0),
        "roadmaps": json.dumps(meta.get("roadmaps") or [], ensure_ascii=False),
        "phase_en_cours": meta.get("phase_en_cours"),
        "dernier_commit": meta.get("dernier_commit"),
        "derniere_modif": meta.get("derniere_modif"),
    }


def importer(cnx, dossier=DOSSIER_FICHES):
    maintenant = datetime.now().isoformat(timespec="seconds")
    bilan = {"crees": 0, "maj": 0, "inchanges": 0, "absents": 0, "erreurs": []}
    vus = set()
    with cnx:
        for f in sorted(Path(dossier).glob("*.md")):
            try:
                meta = lire_fiche(f.read_text(encoding="utf-8"))
            except (ValueError, json.JSONDecodeError) as e:
                bilan["erreurs"].append(f"{f.name} : {e}")
                continue
            slug, ligne = meta["slug"], vers_ligne(meta)
            vus.add(slug)
            existant = cnx.execute("SELECT * FROM projet WHERE slug = ?", (slug,)).fetchone()
            if existant is None:
                cols = ["slug", *CHAMPS_SCAN, "importe_le"]
                cnx.execute(f"INSERT INTO projet ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                            [slug, *(ligne[c] for c in CHAMPS_SCAN), maintenant])
                bilan["crees"] += 1
            elif any(existant[c] != ligne[c] for c in CHAMPS_SCAN) or not existant["present_scan"]:
                affect = ", ".join(f"{c} = ?" for c in CHAMPS_SCAN)
                cnx.execute(f"UPDATE projet SET {affect}, present_scan = 1, importe_le = ?, "
                            "modifie_le = datetime('now', 'localtime') WHERE slug = ?",
                            [*(ligne[c] for c in CHAMPS_SCAN), maintenant, slug])
                bilan["maj"] += 1
            else:
                bilan["inchanges"] += 1
        for r in cnx.execute("SELECT slug FROM projet WHERE source = 'scan' AND present_scan = 1").fetchall():
            if r["slug"] not in vus:
                cnx.execute("UPDATE projet SET present_scan = 0 WHERE slug = ?", (r["slug"],))
                bilan["absents"] += 1
    return bilan


def main(argv=None):
    ap = argparse.ArgumentParser(description="Importe les fiches DOCUMENTATION/projets dans la base SQLite.")
    ap.add_argument("--fiches", default=str(DOSSIER_FICHES))
    ap.add_argument("--base", default=str(CHEMIN_BASE))
    a = ap.parse_args(argv)
    cnx = connecter(a.base)
    try:
        b = importer(cnx, a.fiches)
    finally:
        cnx.close()
    print(f"créés {b['crees']}, mis à jour {b['maj']}, inchangés {b['inchanges']}, absents du scan {b['absents']}")
    for e in b["erreurs"]:
        print(f"erreur : {e}")
    return 1 if b["erreurs"] else 0


if __name__ == "__main__":
    sys.exit(main())
