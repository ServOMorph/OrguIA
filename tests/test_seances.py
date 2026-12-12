import json
import sys
import threading
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia import seances
from orguia.base import connecter
from orguia.serveur import creer_serveur

REF = datetime(2026, 12, 12, 16, 0)

TESTS_A = """# Tests manuels en attente

Consignes générales.

## Premier test
- faire ceci

## Test daté
1. À passer avant mercredi 15/12 sur le PC.
"""

TESTS_B = """# Tests manuels en attente
## Test B urgent (avant 2026-12-13)
## Test B sans date
Daté du 2026-10-27, sans échéance.
"""


@pytest.fixture
def env(tmp_path):
    base = tmp_path / "o.db"
    a, b, vide = tmp_path / "a", tmp_path / "b", tmp_path / "vide"
    for d in (a, b, vide):
        d.mkdir()
    (a / "tests_manuels.md").write_text(TESTS_A, encoding="utf-8-sig")
    (b / "tests_manuels.md").write_text(TESTS_B, encoding="utf-8")
    (vide / "tests_manuels.md").write_text("", encoding="utf-8")
    c = connecter(base)
    with c:
        c.executemany("INSERT INTO projet (slug, nom, chemin, favori, priorite) VALUES (?, ?, ?, ?, ?)", [
            ("a", "Projet A", str(a), 1, 1), ("b", "Projet B", str(b), 1, 2),
            ("vide", "Vide", str(vide), 1, 3), ("absent", "Absent", str(tmp_path / "x"), 1, 4),
            ("hors", "Hors favoris", str(a), 0, None)])
    c.close()
    creneaux = tmp_path / "creneaux.json"
    creneaux.write_text(json.dumps({"preparation_avant_heures": 2, "creneaux": [
        {"debut": "2026-12-12 18:00", "fin": "2026-12-12 20:00", "nature": "séance"},
        {"debut": "2026-12-15 18:30", "fin": "2026-12-15 20:00", "nature": "séance 2"}]}), encoding="utf-8")
    return base, creneaux, tmp_path / "seances"


def test_lire_tests_absent(tmp_path):
    assert seances.lire_tests(tmp_path / "absent.md") is None


def test_lire_tests_sections(tmp_path):
    f = tmp_path / "t.md"
    f.write_text(TESTS_A, encoding="utf-8-sig")
    tests = seances.lire_tests(f)
    assert [t["titre"] for t in tests] == ["Premier test", "Test daté"]
    assert tests[0]["corps"] == "- faire ceci"


def test_echeance_test():
    assert seances.echeance_test("avant mercredi 15/12", REF) == "2026-12-15"
    assert seances.echeance_test("avant mercredi 02/12", REF) == "2026-12-02"
    assert seances.echeance_test("avant le 03/01", REF) == "2027-01-03"
    assert seances.echeance_test("avant la séance du 2026-11-05", REF) == "2026-11-05"
    assert seances.echeance_test("Daté du 2026-10-27", REF) is None
    assert seances.echeance_test("avant 31/02", REF) is None


def test_classement_par_echeance_puis_favoris(env):
    base, _, _ = env
    cnx = seances.lecture(base)
    try:
        elements, illisibles = seances.liste_tests(cnx, REF)
    finally:
        cnx.close()
    assert [(x["projet"], x["titre"]) for x in elements] == [
        ("Projet B", "Test B urgent (avant 2026-12-13)"),
        ("Projet A", "Test daté"),
        ("Projet A", "Premier test"),
        ("Projet B", "Test B sans date")]
    assert elements[1]["echeance"] == "2026-12-15" and illisibles == []


def test_creneaux_invalides(tmp_path):
    f = tmp_path / "c.json"
    f.write_text("{pas du json", encoding="utf-8")
    assert seances.lire_creneaux(f) == (timedelta(hours=2), [])
    assert seances.lire_creneaux(tmp_path / "absent.json")[1] == []


def test_declenchement_deux_heures_avant(env):
    base, creneaux, dossier = env
    assert seances.preparer(base, creneaux, dossier, datetime(2026, 12, 12, 15, 59)) == []
    ecrits = seances.preparer(base, creneaux, dossier, datetime(2026, 12, 12, 16, 0))
    assert [f.name for f in ecrits] == ["seance_2026-12-12_1800.md"]
    texte = ecrits[0].read_text(encoding="utf-8")
    assert "4 test(s) en attente." in texte
    assert texte.index("Test B urgent") < texte.index("Premier test")
    assert seances.preparer(base, creneaux, dossier, datetime(2026, 12, 12, 17, 0)) == []
    assert seances.preparer(base, creneaux, dossier, datetime(2026, 12, 12, 20, 0)) == []
    assert [f.name for f in seances.preparer(base, creneaux, dossier, datetime(2026, 12, 15, 16, 30))] == [
        "seance_2026-12-15_1830.md"]


def test_lecture_seule_des_tests(env):
    base, creneaux, dossier = env
    avant = {p: p.read_bytes() for p in Path(base).parent.glob("*/tests_manuels.md")}
    seances.preparer(base, creneaux, dossier, REF)
    assert {p: p.read_bytes() for p in Path(base).parent.glob("*/tests_manuels.md")} == avant


def test_page_seances(env):
    base, creneaux, dossier = env
    srv = creer_serveur(base, port=0, notes=Path(base).parent / "notes.md", atlas=None,
                        creneaux=creneaux, dossier_seances=dossier)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{srv.server_address[1]}/seances"
        with urllib.request.urlopen(url) as r:
            corps = r.read().decode("utf-8")
        assert r.status == 200 and "E06" in corps
        assert "Tests en attente (4)" in corps and "Test B urgent" in corps
    finally:
        srv.shutdown()
        srv.server_close()


def test_date_entre_parentheses_ignoree():
    assert seances.echeance_test("images avant les vidéos (2026-12-06)", REF) is None


def test_alerte_une_fois_par_seance(env):
    base, creneaux, dossier = env
    appels = []
    alerter = lambda c, n: appels.append((c["debut"], n))
    seances.preparer(base, creneaux, dossier, datetime(2026, 12, 12, 16, 0), alerter=alerter)
    seances.preparer(base, creneaux, dossier, datetime(2026, 12, 12, 17, 0), alerter=alerter)
    assert appels == [(datetime(2026, 12, 12, 18, 0), 4)]
