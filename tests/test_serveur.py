import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.base import connecter
from orguia.serveur import creer_serveur, vue_travail


@pytest.fixture
def serveur(tmp_path):
    chemin = tmp_path / "t.db"
    cnx = connecter(chemin)
    with cnx:
        cnx.execute("INSERT INTO projet (slug, nom, description, categorie_scan, potentiel_scan, dernier_commit, actions_ouvertes) "
                    "VALUES ('alpha', 'Alpha', 'desc alpha', 'Jeux', 'fort', '2026-12-10', 3)")
        cnx.execute("INSERT INTO projet (slug, nom, categorie_scan, statut, present_scan) "
                    "VALUES ('beta', '<b>Beta</b>', 'Outillage', 'actif', 0)")
        pid = cnx.execute("SELECT id FROM projet WHERE slug = 'alpha'").fetchone()[0]
        cnx.execute("INSERT INTO phase (projet_id, titre, statut) VALUES (?, 'Phase A', 'en cours')", (pid,))
        cnx.execute("INSERT INTO tache (projet_id, titre, echeance) VALUES (?, 'Tâche 1', '2026-12-20')", (pid,))
    cnx.close()
    srv = creer_serveur(chemin, port=0, notes=tmp_path / "notes.md", atlas=None)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


def get(url, entetes=None, methode="GET"):
    req = urllib.request.Request(url, headers=entetes or {}, method=methode)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers), err.read().decode("utf-8")


def test_liste_mobile_et_securite(serveur):
    code, h, corps = get(serveur + "/")
    assert code == 200
    assert 'name="viewport"' in corps
    assert "default-src 'self'" in h["Content-Security-Policy"]
    assert h["X-Content-Type-Options"] == "nosniff"
    assert "2 projet(s) sur 2" in corps
    assert corps.index("Alpha") < corps.index("Beta")
    assert 'href="projet/alpha"' in corps
    assert "absent du scan" in corps


def test_echappement_html(serveur):
    _, _, corps = get(serveur + "/")
    assert "<b>Beta</b>" not in corps
    assert "&lt;b&gt;Beta&lt;/b&gt;" in corps


def test_filtres(serveur):
    _, _, corps = get(serveur + "/?categorie=Jeux")
    assert "1 projet(s) sur 2" in corps and "Alpha" in corps and "Beta</" not in corps
    _, _, corps = get(serveur + "/?statut=actif")
    assert "1 projet(s) sur 2" in corps and "desc alpha" not in corps
    _, _, corps = get(serveur + "/?potentiel_commercial=fort&q=alp")
    assert "1 projet(s) sur 2" in corps
    _, _, corps = get(serveur + "/?q=inexistant")
    assert "Aucun projet." in corps


def test_fiche_projet(serveur):
    code, _, corps = get(serveur + "/projet/alpha")
    assert code == 200
    assert "Phase A" in corps and "Tâche 1" in corps and "2026-12-20" in corps
    assert "desc alpha" in corps


def test_introuvable(serveur):
    assert get(serveur + "/projet/zzz")[0] == 404
    assert get(serveur + "/autre")[0] == 404
    assert get(serveur + "/projet/alpha/x")[0] == 404


def test_lecture_seule(serveur):
    code, h, _ = get(serveur + "/", methode="POST")
    assert code == 405 and h["Allow"] == "GET, HEAD"


def test_prefixe_passerelle(serveur):
    _, _, corps = get(serveur + "/", {"X-Forwarded-Prefix": "/orguia"})
    assert '<base href="/orguia/">' in corps
    _, _, corps = get(serveur + "/", {"X-Forwarded-Prefix": '/x"><script>'})
    assert '<base href="/">' in corps
    _, _, corps = get(serveur + "/")
    assert '<base href="/">' in corps


def test_style(serveur):
    code, h, corps = get(serveur + "/style.css")
    assert code == 200 and h["Content-Type"].startswith("text/css") and "body" in corps


def poster_json(url, corps, entetes=None):
    donnees = json.dumps(corps).encode("utf-8")
    h = {"Content-Type": "application/json", "Origin": url.split("://", 1)[0] + "://" + urlsplit(url).netloc}
    h.update(entetes or {})
    req = urllib.request.Request(url, data=donnees, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read().decode("utf-8"))


def test_favori_bascule_et_tri(serveur):
    code, d = poster_json(serveur + "/api/favori", {"slug": "beta"})
    assert code == 200 and d["favori"] is True
    _, _, corps = get(serveur + "/")
    assert corps.index("Beta") < corps.index("Alpha")
    assert 'data-slug="beta"' in corps and 'favori actif' in corps

    code, d = poster_json(serveur + "/api/favori", {"slug": "beta"})
    assert code == 200 and d["favori"] is False
    _, _, corps = get(serveur + "/")
    assert corps.index("Alpha") < corps.index("Beta")


def test_favori_projet_introuvable(serveur):
    code, d = poster_json(serveur + "/api/favori", {"slug": "zzz"})
    assert code == 404 and "erreur" in d


def test_favori_origine_refusee(serveur):
    code, _ = poster_json(serveur + "/api/favori", {"slug": "alpha"}, {"Origin": "http://malveillant.example"})
    assert code == 403


def poster_ordre(url, donnees, origine=True):
    entetes = {"Content-Type": "application/json"}
    if origine:
        entetes["Origin"] = url.split("/api")[0]
    req = urllib.request.Request(url, data=json.dumps(donnees).encode(), headers=entetes, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}")


def test_ordre_des_favoris(tmp_path):
    chemin = tmp_path / "f.db"
    cnx = connecter(chemin)
    with cnx:
        for s in ("a", "b", "c", "d"):
            cnx.execute("INSERT INTO projet (slug, nom) VALUES (?, ?)", (s, s.upper()))
    cnx.close()
    srv = creer_serveur(chemin, port=0, notes=tmp_path / "n.md", atlas=None)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        for s in ("a", "b", "c"):
            assert poster_ordre(url + "/api/favori", {"slug": s})[0] == 200
        _, _, corps = get(url + "/")
        assert corps.index(">A<") < corps.index(">B<") < corps.index(">C<") < corps.index(">D<")
        assert corps.count('class="poignee"') == 3 and "glisse la poignée" in corps
        assert poster_ordre(url + "/api/favoris/ordre", {"slugs": ["c", "a", "b"]}) == (200, {"ordre": ["c", "a", "b"]})
        _, _, corps = get(url + "/")
        assert corps.index(">C<") < corps.index(">A<") < corps.index(">B<") < corps.index(">D<")
        assert poster_ordre(url + "/api/favoris/ordre", {"slugs": ["b", "c"]}) == (200, {"ordre": ["b", "a", "c"]})
        assert poster_ordre(url + "/api/favoris/ordre", {"slugs": ["d"]})[0] == 400
        assert poster_ordre(url + "/api/favoris/ordre", {"slugs": ["a", "a"]})[0] == 400
        assert poster_ordre(url + "/api/favoris/ordre", {"slugs": "a"})[0] == 400
        assert poster_ordre(url + "/api/favoris/ordre", {"slugs": ["a"]}, origine=False)[0] == 403
        assert poster_ordre(url + "/api/favori", {"slug": "d"})[0] == 200
        c = connecter(chemin)
        assert dict(c.execute("SELECT slug, priorite FROM projet")) == {"a": 2, "b": 1, "c": 3, "d": 4}
        c.close()
        assert poster_ordre(url + "/api/favori", {"slug": "a"})[0] == 200
        c = connecter(chemin)
        assert c.execute("SELECT priorite FROM projet WHERE slug = 'a'").fetchone()[0] is None
        c.close()
    finally:
        srv.shutdown()
        srv.server_close()


def test_travail_du_jour_affiche_le_dernier_cadre(tmp_path):
    (tmp_path / "cadre_2026-12-19.md").write_text("# Ancien\n\n## Vieux\n- a\n", encoding="utf-8")
    (tmp_path / "cadre_2026-12-20.md").write_text(
        "# Cadre du jour\n\nStatut : PROPOSE <script>\n\n## Budget\n- Plafond `25` points\n\n## Sessions\nTexte\n",
        encoding="utf-8")
    corps = vue_travail("/", tmp_path)
    assert 'data-ecran="E08"' in corps
    assert "Cadre du jour" in corps and "Ancien" not in corps
    assert "Statut : PROPOSE" in corps and "<script>" not in corps
    assert "<h2>Budget</h2>" in corps and "<li>Plafond 25 points</li>" in corps
    assert "<h2>Sessions</h2>" in corps
    assert 'href="travail"' in corps


def test_travail_du_jour_sans_cadre(tmp_path):
    assert "Aucun cadre" in vue_travail("/", tmp_path)
    (tmp_path / "cadre_2026-12-20.md").write_text("texte sans section", encoding="utf-8")
    assert "Cadre illisible" in vue_travail("/", tmp_path)
