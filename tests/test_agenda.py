import json
import os
import sys
import threading
import urllib.request
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.agenda import lire_agenda, lire_instant, par_jour
from orguia.base import connecter
from orguia.serveur import creer_serveur, vue_roadmap

REF = datetime(2031, 3, 10, 12, 0)

EXPORT = {"du": "2031-03-10", "au": "2031-03-12", "evenements": [
    {"jour": "2031-03-11", "debut": "2031-03-11T14:00:00", "fin": "2031-03-11T15:30:00",
     "titre": "Atelier <fictif>", "lieu": "Salle B"},
    {"jour": "2031-03-10", "debut": "2031-03-10T09:00:00", "fin": "2031-03-10T10:00:00",
     "titre": "Point passé", "lieu": ""},
    {"jour": "2031-03-10", "debut": "2031-03-10T11:30:00", "fin": "2031-03-10T12:30:00",
     "titre": "Point en cours", "lieu": ""},
    {"jour": "2031-03-11", "debut": "2031-03-11T08:00:00", "fin": "2031-03-11T08:30:00", "titre": "", "lieu": ""},
    {"jour": "2031-03-12", "debut": "pas une date", "fin": "", "titre": "Invalide"},
    "pas un événement",
]}


def ecrire(chemin, donnees=EXPORT):
    chemin.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    return chemin


def test_lire_instant():
    assert lire_instant("2031-03-11T14:00:00") == datetime(2031, 3, 11, 14, 0)
    assert lire_instant("2031-03-11 14:00:59") == datetime(2031, 3, 11, 14, 0)
    attendu = datetime.fromisoformat("2031-03-11T14:00:00+00:00").astimezone().replace(tzinfo=None)
    assert lire_instant("2031-03-11T16:00:00+02:00") == attendu
    assert lire_instant("2031-03-11T14:00:00Z") == attendu
    assert lire_instant("") is None and lire_instant(None) is None and lire_instant("demain") is None


def test_lecture_tri_et_filtre(tmp_path):
    donnees = lire_agenda(ecrire(tmp_path / "agenda.json"), REF)
    assert donnees["du"] == "2031-03-10" and donnees["au"] == "2031-03-12"
    assert [x["titre"] for x in donnees["evenements"]] == ["Point en cours", "(sans titre)", "Atelier <fictif>"]
    assert donnees["evenements"][2] == {"debut": "2031-03-11 14:00", "fin": "2031-03-11 15:30",
                                        "titre": "Atelier <fictif>", "lieu": "Salle B"}
    assert list(par_jour(donnees["evenements"])) == ["2031-03-10", "2031-03-11"]


def test_fin_absente_ou_incoherente(tmp_path):
    donnees = lire_agenda(ecrire(tmp_path / "a.json", {"evenements": [
        {"debut": "2031-03-11T14:00:00", "titre": "Sans fin"},
        {"debut": "2031-03-11T16:00:00", "fin": "2031-03-11T15:00:00", "titre": "Fin avant début"}]}), REF)
    assert [(x["debut"], x["fin"]) for x in donnees["evenements"]] == [
        ("2031-03-11 14:00", "2031-03-11 14:00"), ("2031-03-11 16:00", "2031-03-11 16:00")]
    assert donnees["du"] == "" and donnees["au"] == ""


def test_absent_ou_invalide(tmp_path):
    assert lire_agenda(tmp_path / "rien.json", REF) is None
    assert lire_agenda(tmp_path, REF) is None
    (tmp_path / "agenda_x.json").write_text("{pas du json", encoding="utf-8")
    assert lire_agenda(tmp_path / "agenda_x.json", REF) is None
    assert lire_agenda(ecrire(tmp_path / "agenda_y.json", [1, 2]), REF) is None
    assert lire_agenda(ecrire(tmp_path / "agenda_z.json", {"evenements": "non"}), REF) is None


def test_dossier_prend_l_export_le_plus_recent(tmp_path):
    ancien = ecrire(tmp_path / "agenda_2031-03-01_2031-03-07.json",
                    {"evenements": [{"debut": "2031-03-11T10:00:00", "titre": "Ancien"}]})
    recent = ecrire(tmp_path / "agenda_2031-03-10_2031-03-12.json")
    ecrire(tmp_path / "autre.json", {"evenements": [{"debut": "2031-03-11T10:00:00", "titre": "Hors motif"}]})
    os.utime(ancien, (1_900_000_000, 1_900_000_000))
    os.utime(recent, (1_900_000_100, 1_900_000_100))
    titres = [x["titre"] for x in lire_agenda(tmp_path, REF)["evenements"]]
    assert "Atelier <fictif>" in titres and "Ancien" not in titres and "Hors motif" not in titres


def test_vue_roadmap_avec_et_sans_agenda(tmp_path):
    cnx = connecter(tmp_path / "v.db")
    try:
        sans = vue_roadmap(cnx, "/", maintenant=REF)
        assert "Agenda professionnel" not in sans
        avec = vue_roadmap(cnx, "/", maintenant=REF, agenda=ecrire(tmp_path / "agenda.json"))
        assert "Agenda professionnel (lecture seule)" in avec
        assert "Atelier &lt;fictif&gt;" in avec and "Salle B" in avec and "14:00–15:30" in avec
        assert "Point passé" not in avec and "Invalide" not in avec
        assert "Export du 2031-03-10 au 2031-03-12" in avec
        absent = vue_roadmap(cnx, "/", maintenant=REF, agenda=tmp_path / "rien.json")
        assert "illisible ou absent" in absent
        vide = vue_roadmap(cnx, "/", maintenant=datetime(2032, 1, 1), agenda=tmp_path / "agenda.json")
        assert "Rien à venir." in vide
        assert cnx.execute("SELECT COUNT(*) FROM element").fetchone()[0] == 0
    finally:
        cnx.close()


@pytest.mark.parametrize("avec_agenda", [False, True])
def test_route_roadmap(tmp_path, avec_agenda):
    export = ecrire(tmp_path / "agenda.json", {"du": "2999-01-01", "au": "2999-01-02", "evenements": [
        {"debut": "2999-01-01T09:00:00", "fin": "2999-01-01T10:00:00", "titre": "Rendez-vous inventé"}]})
    (tmp_path / "notes.md").write_text("", encoding="utf-8")
    srv = creer_serveur(tmp_path / "t.db", port=0, notes=tmp_path / "notes.md", atlas=None,
                        agenda=export if avec_agenda else None)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{srv.server_address[1]}/roadmap") as r:
            corps = r.read().decode("utf-8")
    finally:
        srv.shutdown()
        srv.server_close()
    assert ("Rendez-vous inventé" in corps) is avec_agenda
    assert ("Agenda professionnel" in corps) is avec_agenda
