import argparse
import ctypes
import socket
import subprocess
import sys
import time
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
PORT = 8765
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def serveur_actif():
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def demarrer_serveur():
    if serveur_actif():
        return
    subprocess.Popen(
        [sys.executable, str(DOSSIER / "serveur.py")],
        creationflags=0x08000000 | 0x00000008,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(20):
        if serveur_actif():
            return
        time.sleep(0.25)


TITRE_OVERLAY = "Session de travail"


def premier_plan(fragment=TITRE_OVERLAY, delai=12):
    user32 = ctypes.windll.user32
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    trouvees = []

    def cb(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            n = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if fragment.lower() in buf.value.lower():
                trouvees.append(hwnd)
        return True

    fin = time.time() + delai
    essais = 0
    while time.time() < fin and essais < 4:
        trouvees.clear()
        user32.EnumWindows(proto(cb), 0)
        if trouvees:
            hwnd = trouvees[0]
            user32.keybd_event(0x12, 0, 0, 0)
            user32.keybd_event(0x12, 0, 2, 0)
            user32.ShowWindow(hwnd, 9)
            user32.SetWindowPos(ctypes.c_void_p(hwnd), ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0043)
            user32.SetForegroundWindow(hwnd)
            essais += 1
            time.sleep(0.4)
        else:
            time.sleep(0.3)
    return essais > 0


def overlay(phase, projet):
    demarrer_serveur()
    url = f"http://127.0.0.1:{PORT}/overlay.html?phase={phase}&projet={projet}"
    subprocess.Popen([EDGE, f"--app={url}", "--start-fullscreen"])
    premier_plan()


def timer(fin, minutes, design):
    cmd = [sys.executable, str(DOSSIER / "timer.py")]
    if fin:
        cmd += ["--fin", fin]
    if minutes:
        cmd += ["--minutes", str(minutes)]
    if design:
        cmd += ["--design", design]
    subprocess.Popen(cmd, creationflags=0x08000000 | 0x00000008)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    o = sp.add_parser("overlay")
    o.add_argument("phase", choices=["debut", "pause", "bilan", "fin"])
    o.add_argument("--projet", default="la BD")
    t = sp.add_parser("timer")
    t.add_argument("--fin")
    t.add_argument("--minutes", type=float)
    t.add_argument("--design", choices=["tache", "minimal", "cadran", "bande"])
    a = p.parse_args()
    if a.cmd == "overlay":
        overlay(a.phase, a.projet)
    else:
        timer(a.fin, a.minutes, a.design)
