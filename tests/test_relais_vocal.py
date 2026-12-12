import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.discussion import Discussion
from orguia.relais_vocal import ATTENTE, RelaisVocal, extraire, nettoyer_oral

FAUX_CLAUDE = r'''
import json, sys, time
for ligne in sys.stdin:
    contenu = json.loads(ligne)["message"]["content"]
    texte = contenu.split("[Message]\n", 1)[1]
    voix = "voix" if "lue à voix haute" in contenu else "sans voix"
    print(json.dumps({"type": "system", "subtype": "init", "session_id": "s"}), flush=True)
    if texte.startswith("travail"):
        if texte == "travail annoncé":
            print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Je modifie le fichier."}]}}), flush=True)
        print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {}}]}}), flush=True)
        time.sleep(0.8)
    else:
        print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "intermédiaire"}]}}), flush=True)
    print(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "**Réponse** à " + texte + " (" + voix + ")"}]}}), flush=True)
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "ok"}), flush=True)
'''


def attendre(condition, delai=15):
    fin = time.time() + delai
    while time.time() < fin:
        if condition():
            return True
        time.sleep(0.1)
    return False


def preparer(tmp_path):
    faux = tmp_path / "faux.py"
    faux.write_text(FAUX_CLAUDE, encoding="utf-8")
    log = tmp_path / "messages_orguia.log"
    log.write_text("2026-12-11T10:00:00Z\tancien message\t[canal:vocal]\n", encoding="utf-8")
    disc = Discussion(tmp_path, commande=[sys.executable, str(faux)], cwd=tmp_path)
    return disc, log


def ecrire(log, *textes):
    with log.open("a", encoding="utf-8") as f:
        for t in textes:
            f.write(f"2026-12-11T10:01:00Z\t{t}\t[canal:vocal]\n")


def test_extraire():
    assert extraire("2026-12-11T12:31:50.420Z\tTu es là ?\t[canal:vocal]\n") == "Tu es là ?"
    assert extraire("2026-12-11T12:31:50Z\t[DEBUG] x\n") is None
    assert extraire("ligne seule") is None
    assert extraire("t\t  \t[canal:vocal]") is None


def test_nettoyer_oral():
    texte = "## Titre\n**Gras** et `code` et [lien](http://x)\n- point un\n* point deux\n```py\nx=1\n```\n| a | b |\nnotes_validees"
    assert nettoyer_oral(texte) == "Titre\nGras et code et lien\npoint un\npoint deux\nnotes_validees"


def test_relais_bout_en_bout(tmp_path):
    disc, log = preparer(tmp_path)
    envois = []
    relais = RelaisVocal(disc, log=log, envoyer=envois.append, intervalle=0.1, presence=lambda: None).demarrer()
    try:
        time.sleep(0.3)
        with log.open("a", encoding="utf-8") as f:
            f.write("2026-12-11T10:01:00Z\t[DEBUG] bruit\n")
        ecrire(log, "première note")
        assert attendre(lambda: len(envois) == 1)
        assert envois == ["Réponse à première note (voix)"]
        messages = disc.lire()["messages"]
        assert [m["texte"] for m in messages if m["role"] == "utilisateur"] == ["première note"]
        assert messages[0]["ecran"] == "E04"
    finally:
        relais.arreter()
        disc.arreter()


def test_messages_regroupes_pendant_un_echange(tmp_path):
    disc, log = preparer(tmp_path)
    envois = []
    relais = RelaisVocal(disc, log=log, envoyer=envois.append, intervalle=0.1, presence=lambda: None).demarrer()
    try:
        time.sleep(0.3)
        ecrire(log, "travail")
        time.sleep(0.4)
        ecrire(log, "suite un", "suite deux")
        assert attendre(lambda: len(envois) == 3)
        assert envois == [ATTENTE, "Réponse à travail (voix)", "Réponse à suite un suite deux (voix)"]
    finally:
        relais.arreter()
        disc.arreter()


def test_annonce_avant_travail(tmp_path):
    disc, log = preparer(tmp_path)
    envois = []
    relais = RelaisVocal(disc, log=log, envoyer=envois.append, intervalle=0.1, presence=lambda: None).demarrer()
    try:
        time.sleep(0.3)
        ecrire(log, "travail annoncé")
        assert attendre(lambda: len(envois) == 2)
        assert envois == ["Je modifie le fichier.", "Réponse à travail annoncé (voix)"]
    finally:
        relais.arreter()
        disc.arreter()


def test_presence_signalee_periodiquement(tmp_path):
    appels = []
    relais = RelaisVocal(None, log=tmp_path / "absent.log", envoyer=lambda t: None, intervalle=0.1,
                         presence=lambda: appels.append(1), periode_presence=0.1).demarrer()
    time.sleep(0.35)
    relais.arreter()
    assert len(appels) >= 2
