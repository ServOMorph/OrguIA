import io
import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia import retours
from orguia.base import connecter
from orguia.serveur import creer_serveur


def poster(url, corps):
    h = {"Content-Type": "application/json", "Origin": "http://" + urlsplit(url).netloc}
    req = urllib.request.Request(url, data=json.dumps(corps).encode("utf-8"), headers=h, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read().decode("utf-8"))


@pytest.fixture
def serveur(tmp_path):
    chemin = tmp_path / "t.db"
    connecter(chemin).close()
    srv = creer_serveur(chemin, port=0, notes=tmp_path / "notes.md", atlas=None, dossier_retours=tmp_path / "retours")
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", tmp_path / "retours"
    srv.shutdown()
    srv.server_close()


def test_validation():
    ok = retours.valider({"texte": " bonjour ", "ecran": "E02", "url": "/projet/x", "projet": "x", "urgent": True})
    assert ok["texte"] == "bonjour" and ok["urgent"] is True
    for mauvais in ({}, {"texte": " "}, {"texte": "a", "ecran": "zz"}, {"texte": "a", "url": "http://x"},
                    {"texte": "a", "url": "//x"}, {"texte": "a", "projet": "../x"}, {"texte": "a", "urgent": "oui"},
                    {"texte": "a" * 2001}, "texte"):
        with pytest.raises(ValueError):
            retours.valider(mauvais)


def test_ajout_urgent_et_file(tmp_path):
    a = retours.ajouter(tmp_path, {"texte": "normal", "ecran": "E05"})
    b = retours.ajouter(tmp_path, {"texte": "vite", "ecran": "E02", "projet": "alpha", "urgent": True})
    assert a != b
    assert [r["id"] for r in retours.urgents_ouverts(tmp_path)] == [b]
    assert [r["id"] for r in retours.file_attente(tmp_path)] == [a]
    retours.marquer(tmp_path, b, "fait")
    assert retours.urgents_ouverts(tmp_path) == []
    assert retours.ligne_urgent({"id": "i", "ecran": "E02", "projet": "alpha", "texte": "a\nb"}) == "URGENT i [E02 alpha] a b"


def test_attendre_annonce_une_fois(tmp_path):
    retours.ajouter(tmp_path, {"texte": "u1", "urgent": True})
    sortie = io.StringIO()
    passages = []

    def arret():
        passages.append(1)
        if len(passages) == 2:
            retours.ajouter(tmp_path, {"texte": "u2", "urgent": True})
        return len(passages) > 4

    retours.attendre(tmp_path, intervalle=0, sortie=sortie, arret=arret)
    lignes = sortie.getvalue().splitlines()
    assert len(lignes) == 2 and "u1" in lignes[0] and "u2" in lignes[1]


def test_etat_inconnu(tmp_path):
    with pytest.raises(ValueError):
        retours.marquer(tmp_path, "x", "bizarre")


def test_lecture_tri():
    sortie = "intro\na-1|Résumé un|Ranger en phase 2\n[b-2]|Résumé deux\ninconnu|x|y\nmal formé"
    res = retours.lire_tri(sortie, {"a-1", "b-2"})
    assert res == {"a-1": {"resume": "Résumé un", "action": "Ranger en phase 2"},
                   "b-2": {"resume": "Résumé deux", "action": ""}}


def test_tri_par_lot_avec_commande_factice(tmp_path):
    a = retours.ajouter(tmp_path, {"texte": "idée A", "ecran": "E05"})
    u = retours.ajouter(tmp_path, {"texte": "urgent", "urgent": True})
    faux = tmp_path / "faux.py"
    faux.write_text("import sys\nfor l in sys.argv[-1].splitlines():\n    if l.startswith('['):\n"
                    "        print(l[1:l.index(']')] + '|résumé|action')\n", encoding="utf-8")
    assert retours.trier(tmp_path, [sys.executable, str(faux)]) == 1
    r = next(x for x in retours.file_attente(tmp_path) if x["id"] == a)
    assert r["etat"] == "trie" and r["resume"] == "résumé"
    assert retours.trier(tmp_path, [sys.executable, str(faux)]) == 0
    assert [x["id"] for x in retours.urgents_ouverts(tmp_path)] == [u]


def test_route_retour(serveur):
    url, dossier = serveur
    code, d = poster(url + "/api/retour", {"texte": "ça manque", "urgent": True, "ecran": "E02", "projet": "alpha",
                                          "url": "/projet/alpha"})
    assert code == 202 and d["urgent"] is True
    assert [r["texte"] for r in retours.urgents_ouverts(dossier)] == ["ça manque"]
    assert poster(url + "/api/retour", {"texte": ""})[0] == 400
    with urllib.request.urlopen(url + "/roadmap") as r:
        corps = r.read().decode("utf-8")
    assert 'id="retour-bouton"' in corps and 'data-ecran="E05"' in corps
