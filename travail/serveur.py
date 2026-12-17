import ctypes
import json
import struct
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
PORT = 8765
PROJET_CREATIF = r"D:\ServOMorph\BD_IA_V2"
CODE = r"C:\Users\raph6\AppData\Local\Programs\Microsoft VS Code\bin\code.cmd"
TYPES = {".html": "text/html; charset=utf-8", ".png": "image/png", ".json": "application/json"}


def fenetre_ecran_principal(fragment, delai=40):
    user32 = ctypes.windll.user32
    trouvees = []
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            n = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if fragment.lower() in buf.value.lower() and "Visual Studio Code" in buf.value:
                trouvees.append(hwnd)
        return True

    rect = ctypes.create_string_buffer(16)
    fin = time.time() + delai
    place = 0
    while time.time() < fin:
        trouvees.clear()
        user32.EnumWindows(proto(cb), 0)
        if trouvees:
            hwnd = trouvees[0]
            user32.GetWindowRect(hwnd, rect)
            gauche, haut, _, _ = struct.unpack("4i", rect.raw)
            sur_principal = -16 <= gauche < user32.GetSystemMetrics(0) and -16 <= haut < user32.GetSystemMetrics(1)
            if sur_principal and user32.IsZoomed(hwnd):
                place += 1
                if place >= 6:
                    user32.SetForegroundWindow(hwnd)
                    return True
            else:
                place = 0
                user32.ShowWindow(hwnd, 9)
                user32.SetWindowPos(hwnd, 0, 100, 100, 1200, 800, 0x0004)
                user32.ShowWindow(hwnd, 3)
        time.sleep(0.5)
    return False


def ouvrir_projet():
    subprocess.Popen([CODE, "-n", PROJET_CREATIF], creationflags=0x08000000)
    fenetre_ecran_principal(Path(PROJET_CREATIF).name)


class Gestionnaire(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        chemin = self.path.split("?")[0].lstrip("/") or "overlay.html"
        f = (DOSSIER / chemin).resolve()
        if DOSSIER not in f.parents or f.suffix not in TYPES or not f.is_file():
            self.send_error(404)
            return
        data = f.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", TYPES[f.suffix])
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/ouvrir_projet":
            self.send_error(404)
            return
        threading.Thread(target=ouvrir_projet, daemon=True).start()
        self.send_response(204)
        self.end_headers()


def main():
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), Gestionnaire).serve_forever()
    except OSError:
        sys.exit(0)


if __name__ == "__main__":
    main()
