import json
import os
from datetime import datetime
from pathlib import Path

DOSSIER_ATLAS = Path(os.environ.get("ORGUIA_ATLAS", r"D:\ServOMorph\Atlas"))
FERMES = {"fait", "abandonne", "abandonné", "annule", "annulé"}


def lire_json(chemin):
    try:
        return json.loads(Path(chemin).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def date_fichier(chemin):
    try:
        return datetime.fromtimestamp(Path(chemin).stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    except OSError:
        return None


def lire_atlas(dossier=DOSSIER_ATLAS):
    try:
        return extraire_atlas(Path(dossier))
    except (TypeError, AttributeError, ValueError, RecursionError):
        return None


def extraire_atlas(dossier):
    planning = lire_json(dossier / "planning.json")
    etat = lire_json(dossier / "ui_passerelle" / "etat.json")
    if not isinstance(planning, dict) and not isinstance(etat, dict):
        return None
    entrees = []
    if isinstance(planning, dict):
        for x in planning.get("entrees") or []:
            if not isinstance(x, dict) or str(x.get("statut", "")).lower() in FERMES:
                continue
            entrees.append({
                "id": str(x.get("id") or ""),
                "titre": str(x.get("titre") or ""),
                "session": str(x.get("session") or ""),
                "statut": str(x.get("statut") or "").replace("_", " "),
                "echeance": str(x.get("echeance") or "").replace("T", " ")[:16],
            })
    entrees.sort(key=lambda x: (x["echeance"] or "9999", x["id"]))
    sessions = []
    if isinstance(etat, dict):
        for s in (etat.get("sessions") or {}).get("sessions") or []:
            if isinstance(s, dict):
                sessions.append({
                    "nom": str(s.get("nom") or ""),
                    "projet": str(s.get("projet") or ""),
                    "statut": str(s.get("statut") or ""),
                    "activite": str(s.get("activite") or "").replace("T", " ")[:16],
                })
    return {
        "planning_releve": date_fichier(dossier / "planning.json") if isinstance(planning, dict) else None,
        "sessions_releve": str(etat.get("genere") or "").replace("T", " ")[:16] if isinstance(etat, dict) else None,
        "entrees": entrees,
        "sessions": sessions,
    }
