import json
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.base import connecter
from orguia.discussion import Discussion, valider
from orguia.serveur import creer_serveur

FAUX_CLAUDE = r'''
import json, sys, time
args = sys.argv[1:]
with open(sys.argv[0] + ".args.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(args) + "\n")
for ligne in sys.stdin:
    contenu = json.loads(ligne)["message"]["content"]
    with open(sys.argv[0] + ".contenus.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(contenu) + "\n")
    texte = contenu.split("[Message]\n", 1)[1]
    if texte == "plante":
        sys.stderr.write("panne simulée")
        sys.exit(3)
    if texte == "lent":
        time.sleep(1.5)
    print(json.dumps({"type": "system", "subtype": "init", "session_id": "sess-1"}), flush=True)
    print(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Read", "input": {"file_path": "orguia/serveur.py"}},
        {"type": "text", "text": "Reçu : " + texte}]}}), flush=True)
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "ok", "session_id": "sess-1"}), flush=True)
'''


@pytest.fixture
def env(tmp_path):
    faux = tmp_path / "faux_claude.py"
    faux.write_text(FAUX_CLAUDE, encoding="utf-8")
    chemin = tmp_path / "t.db"
    cnx = connecter(chemin)
    with cnx:
        cnx.execute("INSERT INTO projet (slug, nom) VALUES ('alpha', 'Alpha')")
    cnx.close()
    disc = Discussion(tmp_path, commande=[sys.executable, str(faux)], cwd=tmp_path)
    srv = creer_serveur(chemin, port=0, discussion=disc)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    hote = f"127.0.0.1:{srv.server_address[1]}"
    yield {"url": f"http://{hote}", "hote": hote, "faux": faux, "disc": disc, "dossier": tmp_path}
    disc.arreter()
    srv.shutdown()
    srv.server_close()


def requete(url, methode="GET", corps=None, entetes=None):
    donnees = json.dumps(corps).encode("utf-8") if isinstance(corps, dict) else corps
    req = urllib.request.Request(url, data=donnees, headers=entetes or {}, method=methode)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers), err.read().decode("utf-8")


def poster(env, corps, origine=None, entetes=None):
    h = {"Content-Type": "application/json", "Origin": origine or f"http://{env['hote']}"}
    h.update(entetes or {})
    return requete(env["url"] + "/api/message", "POST", corps, h)


def attendre(env, delai=15):
    fin = time.time() + delai
    while time.time() < fin:
        d = json.loads(requete(env["url"] + "/api/conversation")[2])
        if not d["en_cours"]:
            return d
        time.sleep(0.1)
    raise AssertionError("échange non terminé")


def test_codes_ecran_et_lien(env):
    _, _, liste = requete(env["url"] + "/")
    assert '<span class="ecran">E01</span>' in liste
    assert 'href="discussion?ecran=E01&amp;url=%2F"' in liste
    assert '<script src="discussion.js"></script>' in liste
    _, _, fiche = requete(env["url"] + "/projet/alpha")
    assert '<span class="ecran">E02</span>' in fiche
    assert "discussion?ecran=E02&amp;url=%2Fprojet%2Falpha&amp;projet=alpha" in fiche


def test_page_discussion(env):
    code, _, corps = requete(env["url"] + "/discussion?ecran=E02&url=%2Fprojet%2Falpha&projet=alpha")
    assert code == 200
    assert '<span class="ecran">E03</span>' in corps
    assert 'data-ecran="E02"' in corps and 'data-projet="alpha"' in corps
    assert 'href="projet/alpha"' in corps
    _, _, corps = requete(env["url"] + '/discussion?ecran=X"><b>&url=javascript:alert(1)')
    assert 'data-ecran="E03"' in corps and "javascript" not in corps


def test_script_servi(env):
    code, h, corps = requete(env["url"] + "/discussion.js")
    assert code == 200 and h["Content-Type"].startswith("text/javascript")
    assert "api/message" in corps and "textContent" in corps and "innerHTML" not in corps


def test_controle_origine(env):
    corps = {"texte": "bonjour", "ecran": "E01"}
    assert poster(env, corps, origine="http://malveillant.example")[0] == 403
    h = {"Content-Type": "application/json"}
    assert requete(env["url"] + "/api/message", "POST", corps, h)[0] == 403
    code, _, _ = poster(env, corps, origine="https://passerelle.example",
                        entetes={"X-Forwarded-Host": "passerelle.example"})
    assert code == 202
    attendre(env)


def test_validation(env):
    assert poster(env, {"texte": "  "})[0] == 400
    assert poster(env, {"texte": "x" * 9000})[0] == 400
    assert poster(env, {"texte": "a", "ecran": "ZZ"})[0] == 400
    assert poster(env, b"{pas du json", entetes={})[0] == 400
    assert poster(env, b"x" * (70 * 1024))[0] == 413
    h = {"Origin": f"http://{env['hote']}", "Content-Type": "text/plain"}
    assert requete(env["url"] + "/api/message", "POST", {"texte": "a"}, h)[0] == 415
    assert requete(env["url"] + "/", "POST", {"texte": "a"}, h)[0] == 405


def test_echange_et_reprise(env):
    code, _, _ = poster(env, {"texte": "salut", "ecran": "E02", "url": "/projet/alpha", "projet": "alpha"})
    assert code == 202
    d = attendre(env)
    roles = [m["role"] for m in d["messages"]]
    assert roles == ["utilisateur", "outil", "claude"]
    assert d["messages"][0]["ecran"] == "E02" and d["messages"][0]["projet"] == "alpha"
    assert d["messages"][1]["texte"] == "Read orguia/serveur.py"
    assert d["messages"][2]["texte"] == "Reçu : salut"

    poster(env, {"texte": "suite", "ecran": "E04"})
    attendre(env)
    lire = lambda nom: [json.loads(l) for l in Path(str(env["faux"]) + nom).read_text(encoding="utf-8").splitlines()]
    appels = lire(".args.jsonl")
    assert len(appels) == 1
    premier = appels[0]
    assert "--resume" not in premier and "--input-format" in premier
    assert premier[premier.index("--model") + 1] == "sonnet"
    assert premier[premier.index("--permission-mode") + 1] == "acceptEdits"
    assert premier[premier.index("--allowedTools") + 1] == "Bash(python -m pytest:*)"
    assert "--restricted" in premier and "garde_bash.py" in premier[premier.index("--settings") + 1]
    systeme = premier[premier.index("--append-system-prompt") + 1]
    assert "prise de notes" in systeme and "data/notes_validees.md" in systeme and "validé" in systeme
    c1, c2 = lire(".contenus.jsonl")
    assert "E02" in c1 and "/projet/alpha" in c1 and "alpha" in c1 and c1.endswith("[Message]\nsalut")
    assert "lue à voix haute" in c2 and "lue à voix haute" not in c1

    env["disc"].arreter()
    poster(env, {"texte": "après redémarrage"})
    d = attendre(env)
    assert d["messages"][-1]["texte"] == "Reçu : après redémarrage"
    second = lire(".args.jsonl")[1]
    assert second[second.index("--resume") + 1] == "sess-1"

    sauve = json.loads((env["dossier"] / "discussion.json").read_text(encoding="utf-8"))
    assert sauve["session_id"] == "sess-1" and len(sauve["messages"]) == 9
    assert Discussion(env["dossier"]).lire()["messages"] == sauve["messages"]


def test_prechauffage(env):
    disc = env["disc"]
    disc.prechauffer()
    assert attendre_vrai(lambda: disc.proc is not None and disc.proc.poll() is None)
    proc = disc.proc
    poster(env, {"texte": "chaud"})
    attendre(env)
    assert disc.proc is proc
    assert len(Path(str(env["faux"]) + ".args.jsonl").read_text(encoding="utf-8").splitlines()) == 1


def attendre_vrai(condition, delai=10):
    fin = time.time() + delai
    while time.time() < fin:
        if condition():
            return True
        time.sleep(0.05)
    return False


def test_un_seul_echange(env):
    assert poster(env, {"texte": "lent"})[0] == 202
    assert poster(env, {"texte": "autre"})[0] == 409
    attendre(env)
    assert poster(env, {"texte": "autre"})[0] == 202
    attendre(env)


def test_erreur_claude(env):
    poster(env, {"texte": "plante"})
    d = attendre(env)
    assert d["messages"][-1]["role"] == "erreur"
    assert "code 3" in d["messages"][-1]["texte"] and "panne simulée" in d["messages"][-1]["texte"]


def test_garde_bash():
    from orguia.garde_bash import autorise
    assert autorise("python -m pytest")
    assert autorise("python -m pytest tests -q")
    assert autorise("python -m pytest tests/test_serveur.py::test_style -x")
    for refus in ("git status", "python -m pytest && del x", "python -m pytest; rm -rf /",
                  "python -m pytest > sortie.txt", "python -m pytest | more", "python -m pytest $(whoami)",
                  "python -m pytestx", "python -c print(1)", "type C:/secret", None):
        assert not autorise(refus), refus


def test_garde_bash_processus():
    import subprocess
    garde = Path(__file__).resolve().parent.parent / "orguia" / "garde_bash.py"
    def lancer(cmd):
        return subprocess.run([sys.executable, str(garde)], input=json.dumps({"tool_input": {"command": cmd}}),
                              capture_output=True, text=True, encoding="utf-8")
    assert lancer("python -m pytest tests").returncode == 0
    r = lancer("git status")
    assert r.returncode == 2 and "refusée" in r.stderr


def test_valider_contexte():
    m = valider({"texte": " a ", "ecran": "E02", "url": "/projet/x", "projet": "x"})
    assert m == {"texte": "a", "ecran": "E02", "url": "/projet/x", "projet": "x"}
    with pytest.raises(ValueError):
        valider({"texte": "a", "url": "http://ailleurs"})
    with pytest.raises(ValueError):
        valider({"texte": "a", "projet": "<x>"})
