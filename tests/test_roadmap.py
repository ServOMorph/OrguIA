import json
import sys
import threading
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia import roadmap
from orguia.base import connecter
from orguia.serveur import creer_serveur

REF = datetime(2026, 12, 11, 20, 0)

NOTES = """# Notes validées

## 2026-12-11 18:30 — Relancer le client
- Projet : alpha
- Échéance : 2026-12-14
- Prochaine action : envoyer le mail
Le client attend le devis.
- détail en liste

## 2026-12-11 19:00 — Idée vague
- Projet : aucun
- Échéance : aucune
- Prochaine action : y repenser
Texte libre.

## 2026-12-11 19:10 — Formation
- Projet : Inconnu
- Échéance : vendredi prochain
- Prochaine action : préparer
"""


@pytest.fixture
def cnx(tmp_path):
    c = connecter(tmp_path / "r.db")
    with c:
        c.execute("INSERT INTO projet (slug, nom) VALUES ('alpha', 'Alpha')")
    yield c
    c.close()


def titres(c, nom):
    return [r["titre"] for r in roadmap.elements_actifs(c, REF)[nom]]


def test_lire_echeance():
    assert roadmap.lire_echeance("2026-12-14", REF) == "2026-12-14"
    assert roadmap.lire_echeance("2026-12-14 09:30", REF) == "2026-12-14 09:30"
    assert roadmap.lire_echeance("demain", REF) == "2026-12-12"
    assert roadmap.lire_echeance("Aujourd'hui", REF) == "2026-12-11"
    assert roadmap.lire_echeance("15/12", REF) == "2026-12-15"
    assert roadmap.lire_echeance("03/01", REF) == "2027-01-03"
    assert roadmap.lire_echeance("15/12 14h", REF) == "2026-12-15 14:00"
    assert roadmap.lire_echeance("aucune", REF) is None
    assert roadmap.lire_echeance("vendredi prochain", REF) is None
    assert roadmap.lire_echeance("2026-02-30", REF) is None


def test_creneaux():
    def c(ech, statut="todo"):
        return roadmap.creneau({"echeance": ech, "statut": statut}, REF)
    assert c("2026-12-10") == "maintenant"
    assert c("2026-12-11 21:30") == "maintenant"
    assert c("2026-12-11") == "aujourd'hui"
    assert c("2026-12-17") == "semaine"
    assert c("2026-12-18") == "plus tard"
    assert c(None) == "plus tard"
    assert c(None, "en cours") == "maintenant"


def test_regle_insertion_par_echeance_puis_bloquant(cnx):
    with cnx:
        roadmap.inserer(cnx, "sans date", note_le="2026-12-11 10:00")
        roadmap.inserer(cnx, "le 14", echeance="2026-12-14", note_le="2026-12-11 10:01")
        roadmap.inserer(cnx, "le 13", echeance="2026-12-13", note_le="2026-12-11 10:02")
        roadmap.inserer(cnx, "le 14 bloquant", echeance="2026-12-14", bloquant=True, note_le="2026-12-11 10:03")
    assert titres(cnx, "semaine") == ["le 13", "le 14 bloquant", "le 14"]
    assert titres(cnx, "plus tard") == ["sans date"]


def test_ordre_manuel_conserve_a_l_insertion(cnx):
    with cnx:
        roadmap.inserer(cnx, "A", echeance="2026-12-13", note_le="2026-12-11 10:00")
        b = roadmap.inserer(cnx, "B", echeance="2026-12-14", note_le="2026-12-11 10:01")
        roadmap.deplacer(cnx, b, "haut", REF)
        roadmap.inserer(cnx, "C", echeance="2026-12-15", note_le="2026-12-11 10:02")
    assert titres(cnx, "semaine") == ["B", "A", "C"]


def test_deplacer_valider_statut(cnx):
    with cnx:
        a = roadmap.inserer(cnx, "A", echeance="2026-12-13")
        b = roadmap.inserer(cnx, "B", echeance="2026-12-14")
        assert not roadmap.deplacer(cnx, a, "haut", REF)
        assert roadmap.deplacer(cnx, a, "bas", REF)
        assert roadmap.valider_ordre(cnx, "semaine", REF) == 2
        assert roadmap.changer_statut(cnx, b, "fait")
        assert not roadmap.changer_statut(cnx, 999, "fait")
        with pytest.raises(ValueError):
            roadmap.changer_statut(cnx, a, "n'importe")
    actifs = roadmap.elements_actifs(cnx, REF)["semaine"]
    assert [r["titre"] for r in actifs] == ["A"] and actifs[0]["ordre_valide"] == 1


def test_lire_notes():
    notes = roadmap.lire_notes(NOTES)
    assert [n["titre"] for n in notes] == ["Relancer le client", "Idée vague", "Formation"]
    assert notes[0]["projet"] == "alpha" and notes[0]["action"] == "envoyer le mail"
    assert notes[0]["texte"] == "Le client attend le devis.\n- détail en liste"


def test_import_notes_idempotent(cnx, tmp_path):
    fichier = tmp_path / "notes.md"
    fichier.write_text(NOTES, encoding="utf-8")
    with cnx:
        assert roadmap.importer_notes(cnx, fichier) == 3
        assert roadmap.importer_notes(cnx, fichier) == 0
        assert roadmap.importer_notes(cnx, tmp_path / "absent.md") == 0
    lignes = {r["titre"]: r for r in cnx.execute("SELECT * FROM element")}
    relance = lignes["Relancer le client"]
    assert relance["echeance"] == "2026-12-14" and relance["projet_id"] is not None
    assert relance["source"] == "note" and relance["note_le"] == "2026-12-11 18:30"
    assert "envoyer le mail" in relance["detail"]
    assert lignes["Idée vague"]["projet_texte"] is None and lignes["Idée vague"]["echeance"] is None
    formation = lignes["Formation"]
    assert formation["projet_id"] is None and formation["projet_texte"] == "Inconnu"
    assert formation["echeance"] is None and formation["echeance_texte"] == "vendredi prochain"


@pytest.fixture
def serveur(tmp_path):
    chemin = tmp_path / "t.db"
    c = connecter(chemin)
    with c:
        c.execute("INSERT INTO projet (slug, nom) VALUES ('alpha', 'Alpha')")
    c.close()
    (tmp_path / "notes.md").write_text(NOTES, encoding="utf-8")
    atlas = tmp_path / "atlas"
    (atlas / "ui_passerelle").mkdir(parents=True)
    (atlas / "planning.json").write_text(json.dumps({"entrees": [
        {"id": "P01", "titre": "Entrée <ouverte>", "session": "Atlas", "statut": "a_faire", "echeance": "2026-12-03T18:00"},
        {"id": "P02", "titre": "Entrée close", "statut": "fait"}]}), encoding="utf-8")
    (atlas / "ui_passerelle" / "etat.json").write_text(json.dumps({"genere": "2026-12-05T20:56:54+01:00", "sessions": {
        "sessions": [{"nom": "VibeObs", "projet": "VibeObs", "statut": "waiting", "activite": "2026-12-05T20:55:24"}]}}),
        encoding="utf-8")
    srv = creer_serveur(chemin, port=0, notes=tmp_path / "notes.md", atlas=atlas)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    yield url, chemin
    srv.shutdown()
    srv.server_close()


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def requete(url, donnees=None, entetes=None):
    corps = urlencode(donnees).encode() if donnees is not None else None
    h = {"Content-Type": "application/x-www-form-urlencoded", **(entetes or {})}
    req = urllib.request.Request(url, data=corps, headers=h, method="POST" if corps is not None else "GET")
    ouvreur = urllib.request.build_opener(SansRedirection)
    try:
        with ouvreur.open(req) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers), err.read().decode("utf-8")


def test_page_roadmap_importe_les_notes(serveur):
    url, _ = serveur
    code, _, corps = requete(url + "/roadmap")
    assert code == 200
    assert "E05" in corps and "Roadmap dynamique" in corps
    assert "Relancer le client" in corps and "Idée vague" in corps
    assert "« vendredi prochain » à préciser" in corps
    assert 'href="projet/alpha"' in corps
    assert "Valider l&#x27;ordre" in corps or "Valider l'ordre" in corps
    _, _, accueil = requete(url + "/")
    assert 'href="roadmap"' in accueil
    assert "Atlas (lecture seule)" in corps and "1 entrée(s) ouverte(s)" in corps
    assert "Entrée &lt;ouverte&gt;" in corps and "Entrée close" not in corps
    assert "sessions le 2026-12-05 20:56" in corps and "VibeObs" in corps


def test_atlas_absent_ou_invalide(tmp_path):
    from orguia.atlas import lire_atlas
    assert lire_atlas(tmp_path / "rien") is None
    (tmp_path / "planning.json").write_text("{pas du json", encoding="utf-8")
    assert lire_atlas(tmp_path) is None
    (tmp_path / "planning.json").write_text('{"entrees": [1, {"titre": "ok"}]}', encoding="utf-8")
    donnees = lire_atlas(tmp_path)
    assert [x["titre"] for x in donnees["entrees"]] == ["ok"] and donnees["sessions"] == []


def test_ajout_et_actions(serveur):
    url, chemin = serveur
    origine = {"Origin": url}
    code, h, _ = requete(url + "/roadmap/ajouter",
                         {"titre": "Appeler <b>Paul</b>", "date": "2099-01-01", "heure": "09:00", "projet": "alpha",
                          "bloquant": "1"}, {**origine, "X-Forwarded-Prefix": "/orguia"})
    assert code == 303 and h["Location"] == "/orguia/roadmap"
    _, _, corps = requete(url + "/roadmap")
    assert "&lt;b&gt;Paul&lt;/b&gt;" in corps and "<b>Paul</b>" not in corps
    c = connecter(chemin)
    ident = c.execute("SELECT id FROM element WHERE titre LIKE 'Appeler%'").fetchone()[0]
    ligne = c.execute("SELECT * FROM element WHERE id = ?", (ident,)).fetchone()
    assert ligne["echeance"] == "2099-01-01 09:00" and ligne["bloquant"] == 1 and ligne["projet_id"]
    c.close()
    assert requete(url + "/roadmap/action", {"id": ident, "action": "fait"}, origine)[0] == 303
    assert requete(url + "/roadmap/valider", {"creneau": "plus tard"}, origine)[0] == 303
    c = connecter(chemin)
    assert c.execute("SELECT statut FROM element WHERE id = ?", (ident,)).fetchone()[0] == "fait"
    assert c.execute("SELECT COUNT(*) FROM element WHERE ordre_valide = 0 AND statut = 'todo' "
                     "AND echeance IS NULL").fetchone()[0] == 0
    c.close()


def test_ecritures_protegees(serveur):
    url, _ = serveur
    assert requete(url + "/roadmap/ajouter", {"titre": "x"})[0] == 403
    assert requete(url + "/roadmap/ajouter", {"titre": "x"}, {"Origin": "http://ailleurs.example"})[0] == 403
    assert requete(url + "/roadmap/ajouter", {"titre": ""}, {"Origin": url})[0] == 400
    assert requete(url + "/roadmap/ajouter", {"titre": "x", "date": "2026-13-45"}, {"Origin": url})[0] == 400
    assert requete(url + "/roadmap/action", {"id": "abc", "action": "fait"}, {"Origin": url})[0] == 400
    assert requete(url + "/roadmap/valider", {"creneau": "jamais"}, {"Origin": url})[0] == 400
    code = requete(url + "/roadmap/ajouter", {"titre": "x"},
                   {"Origin": url, "Content-Type": "text/plain"})[0]
    assert code == 415


def test_robustesse_entrees(serveur, tmp_path):
    url, _ = serveur
    assert requete(url + "/roadmap/action", {"id": "9" * 30, "action": "fait"}, {"Origin": url})[0] == 400
    assert requete(url + "/roadmap/ajouter", {"titre": "x"}, {"Origin": url, "X-Forwarded-Prefix": "//evil.tld"})[1][
        "Location"] == "/roadmap"
    assert requete(url + "/roadmap", entetes={"Host": "attaquant.tld:4019"})[0] == 421
    assert requete(url + "/roadmap/ajouter", {"titre": "x"}, {"Origin": "http://attaquant.tld:4019",
                                                             "Host": "attaquant.tld:4019"})[0] == 421
    assert roadmap.creneau({"echeance": "pas une date", "statut": "todo"}, REF) == "plus tard"
    from orguia.atlas import lire_atlas
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "planning.json").write_text('{"entrees": 5}', encoding="utf-8")
    assert lire_atlas(tmp_path / "a") is None


def test_note_a_date_invalide_ignoree(cnx, tmp_path):
    fichier = tmp_path / "n.md"
    fichier.write_text("## 9999-99-99 99:99 — Cassée\n- Projet : aucun\n\n" + NOTES, encoding="utf-8-sig")
    with cnx:
        assert roadmap.importer_notes(cnx, fichier) == 3


def test_correctifs_relecture_logique(cnx, tmp_path):
    assert roadmap.creneau({"echeance": "2026-12-10T09:00", "statut": "todo"}, REF) == "maintenant"
    assert roadmap.creneau({"echeance": "2026-12-10 09:00:00", "statut": "todo"}, REF) == "maintenant"
    assert roadmap.lire_echeance("29/02", datetime(2027, 3, 1)) == "2028-02-29"
    fichier = tmp_path / "n.md"
    fichier.write_text("## 2026-12-11 18:00 —   \n- Projet : aucun\n\n"
                       "## 2026-12-11 18:05 — Champs après texte\nUn texte d'abord.\n- Échéance : 2026-12-14\n"
                       "Prochaine action : appeler\n\n" + NOTES, encoding="utf-8")
    with cnx:
        assert roadmap.importer_notes(cnx, fichier) == 4
    lignes = {r["titre"]: r for r in cnx.execute("SELECT * FROM element")}
    assert lignes["Idée vague"]["echeance_texte"] is None
    assert lignes["Champs après texte"]["echeance"] == "2026-12-14"
    assert "Prochaine action : appeler" in lignes["Champs après texte"]["detail"]
    with cnx:
        loin = roadmap.inserer(cnx, "Lointain", echeance="2027-06-01")
        roadmap.inserer(cnx, "En retard", echeance="2026-12-01")
        roadmap.valider_ordre(cnx, "plus tard", REF)
        roadmap.changer_statut(cnx, loin, "en cours")
    maintenant = roadmap.elements_actifs(cnx, REF)["maintenant"]
    assert maintenant[0]["titre"] == "Lointain" and maintenant[0]["ordre_valide"] == 0
    with cnx:
        assert not roadmap.deplacer(cnx, maintenant[1]["id"], "haut", REF)


def test_changer_echeance(cnx):
    with cnx:
        a = roadmap.inserer(cnx, "A", echeance="2026-12-13", note_le="2026-12-11 10:00")
        b = roadmap.inserer(cnx, "B", echeance="2026-12-14", note_le="2026-12-11 10:01")
        roadmap.inserer(cnx, "Loin", echeance="2027-01-20", note_le="2026-12-11 10:02")
        roadmap.valider_ordre(cnx, "semaine", REF)
        assert roadmap.changer_echeance(cnx, b, "2026-12-12")
        assert not roadmap.changer_echeance(cnx, 999, None)
        assert roadmap.changer_echeance(cnx, a, None)
    groupes = roadmap.elements_actifs(cnx, REF)
    assert [r["titre"] for r in groupes["semaine"]] == ["B"] and groupes["semaine"][0]["ordre_valide"] == 0
    assert [r["titre"] for r in groupes["plus tard"]] == ["Loin", "A"]
    rangs = [r[0] for r in cnx.execute("SELECT rang FROM element")]
    assert len(rangs) == len(set(rangs))


def test_route_echeance(serveur):
    url, chemin = serveur
    requete(url + "/roadmap")
    c = connecter(chemin)
    ident = c.execute("SELECT id FROM element WHERE titre = 'Idée vague'").fetchone()[0]
    c.close()
    _, _, corps = requete(url + "/roadmap")
    assert 'action="roadmap/echeance"' in corps
    assert requete(url + "/roadmap/echeance", {"id": ident, "date": "2099-05-01", "heure": "10:30"},
                   {"Origin": url})[0] == 303
    assert requete(url + "/roadmap/echeance", {"id": ident, "date": "2099-99-01"}, {"Origin": url})[0] == 400
    assert requete(url + "/roadmap/echeance", {"id": "424242", "date": ""}, {"Origin": url})[0] == 400
    c = connecter(chemin)
    assert c.execute("SELECT echeance FROM element WHERE id = ?", (ident,)).fetchone()[0] == "2099-05-01 10:30"
    c.close()
