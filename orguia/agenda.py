import json
import os
from datetime import datetime
from pathlib import Path

CHEMIN_AGENDA = os.environ.get("ORGUIA_AGENDA") or None
MOTIF_EXPORT = "agenda_*.json"
FORMAT = "%Y-%m-%d %H:%M"


def lire_instant(texte):
    try:
        instant = datetime.fromisoformat(str(texte).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if instant.tzinfo is not None:
        instant = instant.astimezone().replace(tzinfo=None)
    return instant.replace(second=0, microsecond=0)


def fichier_export(chemin):
    chemin = Path(chemin)
    if chemin.is_dir():
        exports = [f for f in chemin.glob(MOTIF_EXPORT) if f.is_file()]
        return max(exports, key=lambda f: (f.stat().st_mtime, f.name)) if exports else None
    return chemin if chemin.is_file() else None


def lire_agenda(chemin, maintenant=None):
    try:
        return extraire_agenda(chemin, maintenant or datetime.now())
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):
        return None


def extraire_agenda(chemin, maintenant):
    fichier = fichier_export(chemin)
    if fichier is None:
        return None
    donnees = json.loads(fichier.read_text(encoding="utf-8-sig"))
    if not isinstance(donnees, dict) or not isinstance(donnees.get("evenements"), list):
        return None
    evenements = []
    for x in donnees["evenements"]:
        if not isinstance(x, dict):
            continue
        debut = lire_instant(x.get("debut"))
        if debut is None:
            continue
        fin = lire_instant(x.get("fin")) or debut
        if fin < debut:
            fin = debut
        if fin < maintenant:
            continue
        evenements.append({
            "debut": debut.strftime(FORMAT),
            "fin": fin.strftime(FORMAT),
            "titre": str(x.get("titre") or "").strip() or "(sans titre)",
            "lieu": str(x.get("lieu") or "").strip(),
        })
    evenements.sort(key=lambda x: (x["debut"], x["fin"], x["titre"]))
    return {
        "du": str(donnees.get("du") or "")[:10],
        "au": str(donnees.get("au") or "")[:10],
        "releve": datetime.fromtimestamp(fichier.stat().st_mtime).strftime(FORMAT),
        "evenements": evenements,
    }


def par_jour(evenements):
    jours = {}
    for x in evenements:
        jours.setdefault(x["debut"][:10], []).append(x)
    return jours
