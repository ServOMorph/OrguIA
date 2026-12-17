import argparse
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


def overlay(phase, projet):
    demarrer_serveur()
    url = f"http://127.0.0.1:{PORT}/overlay.html?phase={phase}&projet={projet}"
    subprocess.Popen([EDGE, f"--app={url}", "--start-fullscreen"])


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
    t.add_argument("--design", choices=["minimal", "cadran", "bande"])
    a = p.parse_args()
    if a.cmd == "overlay":
        overlay(a.phase, a.projet)
    else:
        timer(a.fin, a.minutes, a.design)
