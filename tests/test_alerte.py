import json
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

from orguia import alerte


def test_envoi_avec_jeton_et_mode_texte(tmp_path, monkeypatch):
    jeton = tmp_path / "jeton.txt"
    jeton.write_text("abc\n", encoding="utf-8")
    monkeypatch.setenv("PONT_LOCAL_TOKEN_FILE", str(jeton))
    recus = []

    class Gestion(BaseHTTPRequestHandler):
        def do_POST(self):
            corps = self.rfile.read(int(self.headers["Content-Length"]))
            recus.append((self.headers["X-Local-Token"], json.loads(corps)))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"{}")

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), Gestion)
    threading.Thread(target=srv.handle_request, daemon=True).start()
    ok, statut = alerte.envoyer("bonjour", url=f"http://127.0.0.1:{srv.server_port}/send")
    srv.server_close()
    assert ok and statut == 200
    assert recus == [("abc", {"text": "bonjour", "project": "orguia", "mode": "texte"})]


def test_pont_absent(tmp_path, monkeypatch):
    monkeypatch.setenv("PONT_LOCAL_TOKEN_FILE", str(tmp_path / "absent.txt"))
    ok, detail = alerte.envoyer("x", url="http://127.0.0.1:9/send")
    assert not ok and detail


def test_texte_seance():
    t = alerte.texte_seance({"debut": datetime(2026, 12, 15, 18, 30)}, 12)
    assert "18:30" in t and "15/12" in t and "12 test(s)" in t
