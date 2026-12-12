import json
import os
import urllib.error
import urllib.request
from pathlib import Path

URL_ENVOI = "http://127.0.0.1:5100/send"
PROJET = "orguia"
DELAI = 10


def fichier_jeton():
    explicite = os.environ.get("PONT_LOCAL_TOKEN_FILE")
    if explicite:
        return Path(explicite)
    return Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Roberto_prive" / "pont_local_token.txt"


def jeton_local():
    try:
        return fichier_jeton().read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def envoyer(texte, url=URL_ENVOI):
    donnees = json.dumps({"text": texte, "project": PROJET, "mode": "texte"}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=donnees, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8",
                                          "X-Local-Token": jeton_local()})
    try:
        with urllib.request.urlopen(req, timeout=DELAI) as r:
            r.read()
            return True, r.status
    except (urllib.error.URLError, OSError, ValueError) as err:
        return False, str(err)


def texte_seance(creneau, nombre):
    return (f"Séance de tests à {creneau['debut']:%H:%M} le {creneau['debut']:%d/%m} : "
            f"liste prête, {nombre} test(s) en attente. Écran E06 d'OrguIA.")
