import json
import re
import sqlite3
import sys
import threading
from datetime import datetime, timedelta
from pathlib import Path

from orguia import alerte
from orguia.base import RACINE
from orguia.roadmap import maintenant_local, valider_date

FICHIER_CRENEAUX = RACINE / "data" / "creneaux_travail.json"
DOSSIER_SEANCES = RACINE / "data" / "seances"
NOM_TESTS = "tests_manuels.md"
PERIODE = 60
SANS_ECHEANCE = "9999-12-31"
ECHEANCE_TEST = re.compile(
    r"avant\b[^\n(]{0,40}?(\d{4})-(\d{2})-(\d{2})|avant\b[^\n(]{0,40}?\b(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", re.I)


def lire_creneaux(fichier=FICHIER_CRENEAUX):
    try:
        donnees = json.loads(Path(fichier).read_text(encoding="utf-8-sig"))
        avance = timedelta(hours=float(donnees.get("preparation_avant_heures", 2)))
        resultat = []
        for c in donnees.get("creneaux", []):
            debut = datetime.strptime(c["debut"], "%Y-%m-%d %H:%M")
            fin = datetime.strptime(c["fin"], "%Y-%m-%d %H:%M")
            if fin > debut:
                resultat.append({"debut": debut, "fin": fin, "nature": str(c.get("nature", ""))})
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return timedelta(hours=2), []
    return avance, sorted(resultat, key=lambda c: c["debut"])


def lire_tests(fichier):
    try:
        lignes = Path(fichier).read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    tests, courant = [], None
    for ligne in lignes:
        if ligne.startswith("## "):
            courant = {"titre": ligne[3:].strip(), "corps": []}
            tests.append(courant)
        elif ligne.startswith("# "):
            courant = None
        elif courant is not None:
            courant["corps"].append(ligne)
    return [{"titre": t["titre"], "corps": "\n".join(t["corps"]).strip()} for t in tests if t["titre"]]


def echeance_test(texte, reference):
    m = ECHEANCE_TEST.search(texte)
    if not m:
        return None
    if m.group(1):
        return valider_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    j, mo, a = int(m.group(4)), int(m.group(5)), m.group(6)
    if a:
        return valider_date(int(a), mo, j)
    for annee in (reference.year, reference.year - 1, reference.year + 1):
        resultat = valider_date(annee, mo, j)
        if resultat and abs((datetime.fromisoformat(resultat) - reference).days) <= 183:
            return resultat
    return None


def lecture(chemin_base):
    cnx = sqlite3.connect(f"{Path(chemin_base).resolve().as_uri()}?mode=ro", uri=True)
    cnx.row_factory = sqlite3.Row
    return cnx


def favoris(cnx):
    return cnx.execute("SELECT slug, nom, chemin, priorite FROM projet WHERE favori = 1 "
                       "ORDER BY COALESCE(priorite, 1000000000), nom").fetchall()


def liste_tests(cnx, reference):
    elements, illisibles = [], []
    for rang, p in enumerate(favoris(cnx), 1):
        if not p["chemin"]:
            continue
        fichier = Path(p["chemin"]) / NOM_TESTS
        if not fichier.is_file():
            continue
        tests = lire_tests(fichier)
        if tests is None:
            illisibles.append(p["nom"])
            continue
        for ordre, t in enumerate(tests):
            elements.append({"projet": p["nom"], "slug": p["slug"], "rang": rang, "fichier": str(fichier),
                             "titre": t["titre"], "ordre": ordre,
                             "echeance": echeance_test(f"{t['titre']}\n{t['corps']}", reference)})
    elements.sort(key=lambda x: (x["echeance"] or SANS_ECHEANCE, x["rang"], x["ordre"]))
    return elements, illisibles


def nom_fichier(creneau):
    return f"seance_{creneau['debut']:%Y-%m-%d_%H%M}.md"


def rendu(creneau, elements, illisibles, genere_le):
    lignes = [f"# Séance du {creneau['debut']:%Y-%m-%d %H:%M} à {creneau['fin']:%H:%M}", "",
              f"Préparée par OrguIA le {genere_le:%Y-%m-%d %H:%M}. {creneau['nature']}".rstrip(), "",
              "Classement : échéance trouvée dans le test (« avant … »), puis ordre des favoris, "
              "puis ordre du fichier. Lecture seule : seul le projet propriétaire retire un test validé.", "",
              f"{len(elements)} test(s) en attente.", ""]
    for i, x in enumerate(elements, 1):
        echeance = f" — échéance {x['echeance']}" if x["echeance"] else ""
        lignes.append(f"{i}. {x['projet']} — {x['titre']}{echeance}")
        lignes.append(f"   `{x['fichier']}`")
    if illisibles:
        lignes += ["", "Fichiers illisibles : " + ", ".join(illisibles)]
    return "\n".join(lignes) + "\n"


def a_preparer(creneaux, avance, maintenant):
    return [c for c in creneaux if c["debut"] - avance <= maintenant < c["fin"]]


def preparer(chemin_base, fichier_creneaux=FICHIER_CRENEAUX, dossier=DOSSIER_SEANCES, maintenant=None,
             alerter=None):
    maintenant = maintenant or maintenant_local()
    avance, creneaux = lire_creneaux(fichier_creneaux)
    ecrits = []
    for c in a_preparer(creneaux, avance, maintenant):
        cible = Path(dossier) / nom_fichier(c)
        if cible.exists():
            continue
        cnx = lecture(chemin_base)
        try:
            elements, illisibles = liste_tests(cnx, maintenant)
        finally:
            cnx.close()
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(rendu(c, elements, illisibles, maintenant), encoding="utf-8")
        ecrits.append(cible)
        if alerter:
            alerter(c, len(elements))
    return ecrits


def alerter_telephone(creneau, nombre):
    ok, detail = alerte.envoyer(alerte.texte_seance(creneau, nombre))
    print(f"Alerte de séance {'envoyée' if ok else 'non envoyée'} : {detail}", file=sys.stdout if ok else sys.stderr)


def demarrer(chemin_base, fichier_creneaux=FICHIER_CRENEAUX, dossier=DOSSIER_SEANCES, periode=PERIODE,
             alerter=alerter_telephone):
    arret = threading.Event()

    def boucle():
        while not arret.is_set():
            try:
                for f in preparer(chemin_base, fichier_creneaux, dossier, alerter=alerter):
                    print(f"Séance préparée : {f}")
            except Exception as err:
                print(f"Préparation de séance impossible : {err}", file=sys.stderr)
            arret.wait(periode)

    threading.Thread(target=boucle, name="seances", daemon=True).start()
    return arret
