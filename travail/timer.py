import argparse
import ctypes
from ctypes import wintypes
import json
import time
import tkinter as tk
from datetime import datetime, timedelta
from pathlib import Path

CONFIG = Path(__file__).resolve().parent / "timer_config.json"
DEFAUT = {"design": "cadran", "taille": 1.0, "opacite": 0.9, "x": None, "y": None}
DESIGNS = ["tache", "minimal", "cadran", "bande"]
TAILLES = {"Petit": 0.7, "Moyen": 1.0, "Grand": 1.4}
OPACITES = {"50 %": 0.5, "70 %": 0.7, "90 %": 0.9, "100 %": 1.0}
FOND = "#120a35"
ACCENT = "#ffb100"
ALERTE = "#ff3d81"
TEXTE = "#ffffff"


def charger():
    cfg = dict(DEFAUT)
    if CONFIG.exists():
        try:
            cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            pass
    return cfg


def sauver(cfg):
    CONFIG.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def hauteur_barre(root):
    try:
        zone = wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(zone), 0)
        h = root.winfo_screenheight() - zone.bottom
    except (AttributeError, OSError):
        h = 0
    return h if 24 <= h <= 120 else 40


def calculer_fin(args):
    if args.fin:
        h, m = (int(v) for v in args.fin.split(":"))
        fin = datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
        if fin < datetime.now():
            fin += timedelta(days=1)
        return fin
    return datetime.now() + timedelta(minutes=args.minutes or 60)


class Timer:
    def __init__(self, debut, fin, cfg):
        self.debut, self.fin, self.cfg = debut, fin, cfg
        self.total = max((fin - debut).total_seconds(), 1)
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=FOND)
        self.canvas = tk.Canvas(self.root, bg=FOND, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<ButtonPress-1>", self.debut_glisse)
        self.canvas.bind("<B1-Motion>", self.glisse)
        self.canvas.bind("<ButtonRelease-1>", lambda e: self.memoriser())
        self.canvas.bind("<Button-3>", self.menu)
        self.appliquer()
        if cfg["x"] is not None:
            self.root.geometry(f"+{cfg['x']}+{cfg['y']}")
        else:
            self.root.geometry(f"+{self.root.winfo_screenwidth() - self.largeur - 30}+30")
        self.boucle()

    def appliquer(self):
        s = self.cfg["taille"]
        d = self.cfg["design"]
        if d == "tache":
            self.hauteur = hauteur_barre(self.root) - 8
            self.largeur = int(self.hauteur * 3.2)
        else:
            dims = {"minimal": (150, 56), "cadran": (130, 130), "bande": (220, 52)}[d]
            self.largeur, self.hauteur = int(dims[0] * s), int(dims[1] * s)
        self.canvas.configure(width=self.largeur, height=self.hauteur)
        self.root.attributes("-alpha", self.cfg["opacite"])
        self.dessiner()
        if d == "tache":
            y = self.root.winfo_screenheight() - self.hauteur - 4
            self.root.geometry(f"+{self.root.winfo_x()}+{y}")

    def restant(self):
        return (self.fin - datetime.now()).total_seconds()

    def dessiner(self):
        c, s = self.canvas, self.cfg["taille"]
        c.delete("all")
        r = self.restant()
        avance = min(max(1 - r / self.total, 0), 1)
        couleur = ALERTE if r < self.total * 0.1 else ACCENT
        if r >= 0:
            m, sec = divmod(int(r), 60)
            h, m = divmod(m, 60)
            texte = f"{h}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"
        else:
            texte = "FIN"
            couleur = ALERTE
        w, h_ = self.largeur, self.hauteur
        d = self.cfg["design"]
        if d == "tache":
            c.create_text(w / 2, h_ * 0.45, text=texte, fill=couleur, font=("Segoe UI Semibold", max(int(h_ * 0.38), 8)))
            c.create_rectangle(4, h_ - 5, w - 4, h_ - 2, fill="#3a2f6b", outline="")
            c.create_rectangle(4, h_ - 5, 4 + (w - 8) * (1 - avance), h_ - 2, fill=couleur, outline="")
        elif d == "minimal":
            c.create_text(w / 2, h_ / 2, text=texte, fill=couleur, font=("Segoe UI Semibold", int(22 * s)))
        elif d == "cadran":
            m_ = 10 * s
            c.create_oval(m_, m_, w - m_, h_ - m_, outline="#3a2f6b", width=int(8 * s))
            c.create_arc(m_, m_, w - m_, h_ - m_, start=90, extent=-359.9 * (1 - avance),
                         style="arc", outline=couleur, width=int(8 * s))
            c.create_text(w / 2, h_ / 2, text=texte, fill=TEXTE, font=("Segoe UI Semibold", int(17 * s)))
        else:
            c.create_text(w / 2, h_ * 0.38, text=texte, fill=TEXTE, font=("Segoe UI Semibold", int(16 * s)))
            x0, x1, y0, y1 = 12 * s, w - 12 * s, h_ * 0.7, h_ * 0.7 + 8 * s
            c.create_rectangle(x0, y0, x1, y1, fill="#3a2f6b", outline="")
            c.create_rectangle(x0, y0, x0 + (x1 - x0) * (1 - avance), y1, fill=couleur, outline="")

    def boucle(self):
        self.dessiner()
        self.root.after(500, self.boucle)

    def debut_glisse(self, e):
        self.dx, self.dy = e.x, e.y

    def glisse(self, e):
        x = self.root.winfo_x() + e.x - self.dx
        y = self.root.winfo_y() + e.y - self.dy
        self.root.geometry(f"+{x}+{y}")

    def memoriser(self):
        self.cfg["x"], self.cfg["y"] = self.root.winfo_x(), self.root.winfo_y()
        sauver(self.cfg)

    def regler(self, cle, valeur):
        self.cfg[cle] = valeur
        sauver(self.cfg)
        self.appliquer()

    def menu(self, e):
        m = tk.Menu(self.root, tearoff=0)
        for titre, cle, options in (
            ("Design", "design", {n.capitalize(): n for n in DESIGNS}),
            ("Taille", "taille", TAILLES),
            ("Opacité", "opacite", OPACITES),
        ):
            sm = tk.Menu(m, tearoff=0)
            for nom, val in options.items():
                sm.add_command(label=nom, command=lambda c=cle, v=val: self.regler(c, v))
            m.add_cascade(label=titre, menu=sm)
        m.add_separator()
        m.add_command(label="Fermer", command=self.root.destroy)
        m.tk_popup(e.x_root, e.y_root)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--fin", help="heure de fin HH:MM")
    p.add_argument("--minutes", type=float)
    p.add_argument("--design", choices=DESIGNS)
    a = p.parse_args()
    cfg = charger()
    if a.design:
        cfg["design"] = a.design
    t = Timer(datetime.now(), calculer_fin(a), cfg)
    t.root.mainloop()


if __name__ == "__main__":
    main()
