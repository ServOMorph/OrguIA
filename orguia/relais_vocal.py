import json
import queue
import re
import threading
import time
import urllib.request
from pathlib import Path

LOG_VOCAL = Path(r"D:\ServOMorph\Roberto\com_telephone\voice-code-bridge\server\logs\messages_orguia.log")
URL_ENVOI = "http://127.0.0.1:5100/send"
PROJET = "orguia"
ECRAN_VOCAL = "E04"


def envoyer_pont(texte):
    donnees = json.dumps({"text": texte, "project": PROJET}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(URL_ENVOI, data=donnees, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=15) as r:
        r.read()


URL_PRESENCE = "http://127.0.0.1:5100/connect"
PERIODE_PRESENCE = 600


def signaler_presence():
    donnees = json.dumps({"project": PROJET}).encode("utf-8")
    req = urllib.request.Request(URL_PRESENCE, data=donnees, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        r.read()


ATTENTE = "Je m'en occupe, ça peut prendre un moment."


def nettoyer_oral(texte):
    texte = re.sub(r"```.*?```", " ", texte, flags=re.S)
    texte = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texte)
    texte = re.sub(r"^\s*#+\s*", "", texte, flags=re.M)
    texte = re.sub(r"^\s*[-*•]\s+", "", texte, flags=re.M)
    texte = re.sub(r"^\s*\|.*\|\s*$", "", texte, flags=re.M)
    texte = re.sub(r"[*`~]+|__", "", texte)
    texte = re.sub(r"[ \t]+", " ", texte)
    texte = re.sub(r"\n\s*\n+", "\n", texte)
    return texte.strip()


def extraire(ligne):
    if "[DEBUG]" in ligne:
        return None
    champs = ligne.rstrip("\r\n").split("\t")
    if len(champs) < 2 or not champs[1].strip():
        return None
    return champs[1].strip()


class RelaisVocal:
    def __init__(self, discussion, log=LOG_VOCAL, envoyer=envoyer_pont, intervalle=0.2,
                 presence=signaler_presence, periode_presence=PERIODE_PRESENCE):
        self.discussion = discussion
        self.log = Path(log)
        self.envoyer = envoyer
        self.intervalle = intervalle
        self.presence = presence
        self.periode_presence = periode_presence
        self.file = queue.Queue()
        self.arret = threading.Event()

    def demarrer(self):
        threading.Thread(target=self.lire_log, daemon=True).start()
        threading.Thread(target=self.traiter, daemon=True).start()
        threading.Thread(target=self.maintenir_presence, daemon=True).start()
        return self

    def maintenir_presence(self):
        while not self.arret.is_set():
            try:
                self.presence()
            except OSError:
                pass
            self.arret.wait(self.periode_presence)

    def arreter(self):
        self.arret.set()

    def lire_log(self):
        position = self.log.stat().st_size if self.log.exists() else 0
        reste = b""
        while not self.arret.is_set():
            try:
                taille = self.log.stat().st_size
                if taille < position:
                    position, reste = 0, b""
                if taille > position:
                    with self.log.open("rb") as f:
                        f.seek(position)
                        donnees = f.read()
                    position += len(donnees)
                    *lignes, reste = (reste + donnees).split(b"\n")
                    for brute in lignes:
                        texte = extraire(brute.decode("utf-8", errors="replace"))
                        if texte:
                            self.file.put(texte)
            except OSError:
                pass
            self.arret.wait(self.intervalle)

    def attendre_libre(self):
        while self.discussion.lire()["en_cours"] and not self.arret.is_set():
            time.sleep(0.3)

    def traiter(self):
        while not self.arret.is_set():
            try:
                texte = self.file.get(timeout=self.intervalle)
            except queue.Empty:
                continue
            self.relayer(texte)

    def regrouper(self, textes):
        while True:
            try:
                textes.append(self.file.get_nowait())
            except queue.Empty:
                return " ".join(textes)

    def relayer(self, texte):
        textes = [texte]
        while True:
            self.attendre_libre()
            depart = len(self.discussion.lire()["messages"])
            try:
                if self.discussion.envoyer({"texte": self.regrouper(textes), "ecran": ECRAN_VOCAL}):
                    break
            except ValueError as err:
                return self.repondre(f"Message refusé : {err}")
            time.sleep(0.3)
        annonce = None
        while True:
            etat = self.discussion.lire()
            nouveaux = etat["messages"][depart:]
            if annonce is None:
                for i, m in enumerate(nouveaux):
                    if m["role"] == "outil":
                        avant = [x["texte"] for x in nouveaux[:i] if x["role"] == "claude"]
                        annonce = avant[0] if avant else ATTENTE
                        self.repondre(annonce)
                        break
            if not etat["en_cours"]:
                break
            time.sleep(0.3)
        textes = [m["texte"] for m in nouveaux if m["role"] == "claude"]
        erreurs = [m["texte"] for m in nouveaux if m["role"] == "erreur"]
        if textes and textes[-1] != annonce:
            self.repondre(textes[-1])
        if erreurs:
            self.repondre("Désolé, un problème est survenu : " + erreurs[-1][:300])
        if not textes and not erreurs:
            self.repondre("Je n'ai pas de réponse, peux-tu répéter ?")

    def repondre(self, texte):
        texte = nettoyer_oral(texte)
        if not texte:
            return
        try:
            self.envoyer(texte)
        except OSError:
            pass
