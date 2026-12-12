import re
from datetime import date, datetime, timedelta
from pathlib import Path

CRENEAUX = ("maintenant", "aujourd'hui", "semaine", "plus tard")
STATUTS = ("todo", "en cours", "fait", "abandonné")
ACTIFS = ("todo", "en cours")
DELAI_MAINTENANT = timedelta(hours=2)
SANS_ECHEANCE = "9999-12-31 23:59"

ENTETE_NOTE = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s+[—–-]\s+(.+?)\s*$")
CHAMP_NOTE = re.compile(r"^(?:-\s*)?(Projet|Échéance|Echéance|Echeance|Prochaine action)\s*:\s*(.*?)\s*$", re.I)
AUCUN = {"", "aucun", "aucune", "-", "—", "non", "sans"}


def maintenant_local():
    return datetime.now().replace(second=0, microsecond=0)


def lire_echeance(texte, reference=None):
    texte = (texte or "").strip()
    reference = reference or maintenant_local()
    bas = texte.lower().rstrip(".")
    if bas in AUCUN:
        return None
    if bas in ("aujourd'hui", "aujourd’hui"):
        return reference.date().isoformat()
    if bas == "demain":
        return (reference.date() + timedelta(days=1)).isoformat()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?", texte)
    if m:
        a, mo, j, h, mi = m.groups()
        return valider_date(int(a), int(mo), int(j), h, mi)
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?(?:\s+(\d{1,2})[h:](\d{2})?)?", texte)
    if m:
        j, mo, a, h, mi = m.groups()
        minute = mi or ("00" if h else None)
        if a:
            return valider_date(int(a), int(mo), int(j), h, minute)
        for annee in range(reference.year, reference.year + 5):
            resultat = valider_date(annee, int(mo), int(j), h, minute)
            if resultat and resultat[:10] >= reference.date().isoformat():
                return resultat
    return None


def valider_date(a, mo, j, h=None, mi=None):
    try:
        d = date(a, mo, j)
    except ValueError:
        return None
    if h is None:
        return d.isoformat()
    h, mi = int(h), int(mi or 0)
    if not (0 <= h < 24 and 0 <= mi < 60):
        return None
    return f"{d.isoformat()} {h:02d}:{mi:02d}"


def creneau(element, maintenant=None):
    maintenant = maintenant or maintenant_local()
    if element["statut"] == "en cours":
        return "maintenant"
    ech = element["echeance"]
    if not ech:
        return "plus tard"
    try:
        jour = date.fromisoformat(ech[:10])
    except ValueError:
        return "plus tard"
    if len(ech) > 10:
        try:
            if datetime.fromisoformat(ech.replace(" ", "T", 1)) <= maintenant + DELAI_MAINTENANT:
                return "maintenant"
        except (ValueError, TypeError):
            pass
    aujourd_hui = maintenant.date()
    if jour < aujourd_hui:
        return "maintenant"
    if jour == aujourd_hui:
        return "aujourd'hui"
    if jour <= aujourd_hui + timedelta(days=6):
        return "semaine"
    return "plus tard"


def cle_tri(echeance, bloquant, note_le):
    ech = echeance or SANS_ECHEANCE
    if len(ech) == 10:
        ech += " 23:59"
    return (ech, 0 if bloquant else 1, note_le)


def liberer_rang(cnx, cle, exclure=None):
    for r in cnx.execute("SELECT id, rang, echeance, bloquant, note_le FROM element "
                         "WHERE statut IN ('todo', 'en cours') ORDER BY rang"):
        if r["id"] != exclure and cle_tri(r["echeance"], r["bloquant"], r["note_le"]) > cle:
            cnx.execute("UPDATE element SET rang = rang + 1 WHERE rang >= ?", (r["rang"],))
            return r["rang"]
    return (cnx.execute("SELECT MAX(rang) FROM element").fetchone()[0] or 0) + 1


def changer_echeance(cnx, element_id, echeance):
    r = cnx.execute("SELECT bloquant, note_le FROM element WHERE id = ?", (element_id,)).fetchone()
    if r is None:
        return False
    rang = liberer_rang(cnx, cle_tri(echeance, r["bloquant"], r["note_le"]), exclure=element_id)
    cnx.execute("UPDATE element SET echeance = ?, echeance_texte = NULL, rang = ?, ordre_valide = 0, "
                "modifie_le = datetime('now', 'localtime') WHERE id = ?", (echeance, rang, element_id))
    return True


def inserer(cnx, titre, echeance=None, bloquant=False, detail=None, projet_id=None, projet_texte=None,
            echeance_texte=None, source="manuel", cle_source=None, note_le=None):
    titre = (titre or "").strip()
    if not titre:
        raise ValueError("titre vide")
    note_le = note_le or maintenant_local().strftime("%Y-%m-%d %H:%M")
    rang = liberer_rang(cnx, cle_tri(echeance, bloquant, note_le))
    cur = cnx.execute(
        "INSERT INTO element (titre, detail, projet_id, projet_texte, echeance, echeance_texte, bloquant, rang, "
        "source, cle_source, note_le) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (titre, detail, projet_id, projet_texte, echeance, echeance_texte, 1 if bloquant else 0, rang,
         source, cle_source, note_le))
    return cur.lastrowid


def changer_statut(cnx, element_id, statut):
    if statut not in STATUTS:
        raise ValueError("statut inconnu")
    cur = cnx.execute("UPDATE element SET statut = ?, modifie_le = datetime('now', 'localtime'), "
                      "ordre_valide = CASE WHEN ? = 'en cours' AND statut <> 'en cours' THEN 0 ELSE ordre_valide END "
                      "WHERE id = ?", (statut, statut, element_id))
    return cur.rowcount == 1


def elements_actifs(cnx, maintenant=None):
    groupes = {c: [] for c in CRENEAUX}
    for r in cnx.execute(
            "SELECT e.*, p.nom AS projet_nom, p.slug AS projet_slug FROM element e "
            "LEFT JOIN projet p ON p.id = e.projet_id WHERE e.statut IN ('todo', 'en cours') "
            "ORDER BY e.statut <> 'en cours', e.rang"):
        groupes[creneau(r, maintenant)].append(r)
    return groupes


def deplacer(cnx, element_id, sens, maintenant=None):
    groupes = elements_actifs(cnx, maintenant)
    for liste in groupes.values():
        ids = [r["id"] for r in liste]
        if element_id not in ids:
            continue
        i = ids.index(element_id)
        j = i - 1 if sens == "haut" else i + 1
        if not 0 <= j < len(liste) or liste[i]["statut"] != liste[j]["statut"]:
            return False
        a, b = liste[i], liste[j]
        cnx.execute("UPDATE element SET rang = ? WHERE id = ?", (b["rang"], a["id"]))
        cnx.execute("UPDATE element SET rang = ? WHERE id = ?", (a["rang"], b["id"]))
        return True
    return False


def valider_ordre(cnx, nom_creneau, maintenant=None):
    if nom_creneau not in CRENEAUX:
        raise ValueError("créneau inconnu")
    ids = [r["id"] for r in elements_actifs(cnx, maintenant)[nom_creneau]]
    cnx.executemany("UPDATE element SET ordre_valide = 1 WHERE id = ?", [(i,) for i in ids])
    return len(ids)


def lire_notes(texte):
    notes, courante = [], None
    for ligne in texte.splitlines():
        m = ENTETE_NOTE.match(ligne)
        if m:
            courante = {"date": m.group(1), "titre": m.group(2), "projet": "", "echeance": "",
                        "action": "", "texte": []}
            notes.append(courante)
            continue
        if courante is None:
            continue
        c = CHAMP_NOTE.match(ligne)
        champ = None
        if c:
            cle = c.group(1).lower()
            champ = "projet" if cle == "projet" else "action" if cle.startswith("prochaine") else "echeance"
        if champ and not courante[champ]:
            courante[champ] = c.group(2)
        elif ligne.strip() or courante["texte"]:
            courante["texte"].append(ligne)
    for n in notes:
        n["texte"] = "\n".join(n["texte"]).strip()
    return notes


def trouver_projet(cnx, texte):
    texte = (texte or "").strip()
    if texte.lower() in AUCUN:
        return None
    r = cnx.execute("SELECT id FROM projet WHERE lower(slug) = lower(?) OR lower(nom) = lower(?) "
                    "ORDER BY lower(slug) = lower(?) DESC LIMIT 1", (texte, texte, texte)).fetchone()
    return r[0] if r else None


def importer_notes(cnx, chemin):
    chemin = Path(chemin)
    if not chemin.is_file():
        return 0
    ajoutees = 0
    for n in lire_notes(chemin.read_text(encoding="utf-8-sig", errors="replace")):
        titre = n["titre"].strip()
        cle = f"note:{n['date']} {titre}"
        if not titre or cnx.execute("SELECT 1 FROM element WHERE cle_source = ?", (cle,)).fetchone():
            continue
        try:
            reference = datetime.strptime(n["date"], "%Y-%m-%d %H:%M")
        except ValueError:
            continue
        detail = "\n".join(x for x in (f"Prochaine action : {n['action']}" if n["action"] else "", n["texte"]) if x)
        projet = n["projet"] if n["projet"].strip().lower() not in AUCUN else None
        echeance_texte = n["echeance"] if n["echeance"].strip().lower().rstrip(".") not in AUCUN else None
        inserer(cnx, titre, echeance=lire_echeance(n["echeance"], reference),
                echeance_texte=echeance_texte, detail=detail or None,
                projet_id=trouver_projet(cnx, n["projet"]), projet_texte=projet,
                source="note", cle_source=cle, note_le=n["date"])
        ajoutees += 1
    return ajoutees
