import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia import demande_agenda


def test_commande_restreinte():
    cmd = demande_agenda.commande()
    assert "-p" in cmd and "--restricted" in cmd
    assert cmd[cmd.index("--allowedTools") + 1] == "ToolSearch,ListAgents,SendMessage"
    assert cmd[-2] == "--" and "sereniatech_dev" in cmd[-1] and demande_agenda.MESSAGE in cmd[-1]


def test_journal(tmp_path, monkeypatch):
    monkeypatch.setattr(demande_agenda, "JOURNAL", tmp_path / "j.log")
    monkeypatch.setattr(demande_agenda, "commande", lambda: [sys.executable, "-c", "print('envoyé')"])
    assert demande_agenda.main() == 0
    monkeypatch.setattr(demande_agenda, "commande", lambda: [sys.executable, "-c", "print('échec : absente')"])
    assert demande_agenda.main() == 1
    lignes = (tmp_path / "j.log").read_text(encoding="utf-8").splitlines()
    assert lignes[0].endswith("| envoyé") and lignes[1].endswith("| échec : absente")
