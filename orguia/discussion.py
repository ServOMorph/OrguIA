import json
import os
import re
import shutil
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

ECRANS = {
    "E01": "liste des projets",
    "E02": "fiche projet",
    "E03": "discussion avec Claude",
    "E04": "canal vocal du téléphone (pont Roberto)",
    "E05": "roadmap dynamique", "E06": "séances de tests manuels",
}

FICHIER_NOTES = os.environ.get("ORGUIA_NOTES", "data/notes_validees.md")
TEXTE_MAX = 8000
HISTORIQUE_MAX = 500
MOTIF_ECRAN = re.compile(r"^E\d{2}$")
MOTIF_SLUG = re.compile(r"^[\w.\- ]{1,200}$")

MODELE = os.environ.get("ORGUIA_MODELE", "sonnet")

GARDE = Path(__file__).resolve().parent / "garde_bash.py"
REGLAGES = json.dumps({"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
    {"type": "command", "command": f'"{Path(sys.executable).as_posix()}" "{GARDE.as_posix()}"'}]}]}})

DROITS = ["--restricted", "--tools", "Read,Edit,Write,Glob,Grep,Bash", "--settings", REGLAGES,
          "--permission-mode", "acceptEdits", "--allowedTools", "Bash(python -m pytest:*)"]


def commande_claude():
    chemin = os.environ.get("ORGUIA_CLAUDE") or shutil.which("claude")
    if not chemin:
        candidat = Path.home() / ".local" / "bin" / "claude.exe"
        chemin = str(candidat) if candidat.exists() else "claude"
    return [chemin]


def environnement():
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE")}
    if sys.platform == "win32":
        import winreg
        for racine, cle in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                            (winreg.HKEY_CURRENT_USER, "Environment")):
            try:
                with winreg.OpenKey(racine, cle) as k:
                    i = 0
                    while True:
                        try:
                            nom, valeur, _ = winreg.EnumValue(k, i)
                        except OSError:
                            break
                        if nom.upper().startswith("CLAUDE"):
                            env[nom] = str(valeur)
                        i += 1
            except OSError:
                pass
    return env


def valider(donnees):
    if not isinstance(donnees, dict):
        raise ValueError("requête invalide")
    texte = donnees.get("texte")
    if not isinstance(texte, str) or not texte.strip():
        raise ValueError("message vide")
    if len(texte) > TEXTE_MAX:
        raise ValueError(f"message trop long ({TEXTE_MAX} caractères au plus)")
    ecran = donnees.get("ecran") or "E03"
    if not isinstance(ecran, str) or not MOTIF_ECRAN.match(ecran):
        raise ValueError("code d'écran invalide")
    url = donnees.get("url") or ""
    if (not isinstance(url, str) or len(url) > 500 or (url and not url.startswith("/"))
            or any(c in url for c in "\r\n\\") or ":" in url.split("?")[0] or url.startswith("//")):
        raise ValueError("adresse de page invalide")
    projet = donnees.get("projet") or ""
    if not isinstance(projet, str) or (projet and not MOTIF_SLUG.match(projet)):
        raise ValueError("projet invalide")
    return {"texte": texte.strip(), "ecran": ecran, "url": url, "projet": projet}


CONSIGNE_VOCALE = (
    "Message dicté à la voix, souvent en voiture : ta réponse sera lue à voix haute. Tutoie l'utilisateur. "
    "Parle comme une personne au téléphone, "
    "en deux ou trois phrases courtes. Termine au plus par une seule question qui ne demande qu'une seule information : "
    "jamais deux questions, même reliées par « et » ou « ou bien ». Pas de markdown, pas de symboles, pas de code ni de nom "
    "de fichier sauf demande. Si l'utilisateur répond « oui », « ok », « d'accord » ou « c'est ça » à ta proposition, "
    "considère-la acceptée et passe à la suite sans redemander. La transcription vocale peut déformer les mots : si une "
    "réponse semble incohérente, repose ta dernière question avec deux ou trois choix numérotés. Avant de chercher dans "
    "les fichiers ou de modifier quoi que ce soit, dis d'abord en une phrase courte ce que tu vas faire.")


def contexte_message(m):
    lignes = [f"Écran courant : {m['ecran']} ({ECRANS.get(m['ecran'], 'écran inconnu')})."]
    if m["url"]:
        lignes.append(f"Page affichée : {m['url']}")
    if m["projet"]:
        lignes.append(f"Projet affiché (slug) : {m['projet']}")
    lignes.append(f"Date et heure : {datetime.now():%Y-%m-%d %H:%M}.")
    if m["ecran"] == "E04":
        lignes.append(CONSIGNE_VOCALE)
    return "[Contexte OrguIA]\n" + "\n".join(lignes) + "\n[Message]\n" + m["texte"]


def contexte_systeme():
    lignes = [
        "Tu es interrogé depuis l'interface web mobile d'OrguIA (téléphone) : réponses courtes, en français.",
        "Chaque message commence par un bloc [Contexte OrguIA] (écran, page, projet, date) suivi du [Message] de l'utilisateur.",
        "Codes d'écran : " + ", ".join(f"{k} {v}" for k, v in ECRANS.items()) + ".",
        "Rôle actuel : aide à la prise de notes. L'utilisateur dépose des notes au fil de la journée. "
        "Aide-le à les organiser et à aller au bout de sa pensée : reformule, pose une seule question à la fois sur ce qui manque "
        "(objectif, projet concerné, échéance, prochaine action), puis propose une version structurée de la note.",
        "Ne modifie aucun fichier tant que l'utilisateur n'a pas validé explicitement la note. "
        f"Une fois validée, ajoute-la à la fin de {FICHIER_NOTES} (crée-le s'il manque) au format :\n"
        "## AAAA-MM-JJ HH:MM — <titre>\n- Projet : <slug ou aucun>\n- Échéance : <AAAA-MM-JJ, AAAA-MM-JJ HH:MM ou aucune>\n"
        "- Prochaine action : <action>\n<texte de la note validée>\n"
        "S'il existe déjà, ajoute la note à la fin sans jamais réécrire ni supprimer les notes précédentes. "
        "Pour savoir s'il existe, utilise Glob ou Read, jamais Bash. "
        "Puis confirme l'enregistrement. OrguIA intègre ces notes d'elle-même à la roadmap dynamique (écran E05) : "
        "ne modifie aucune roadmap ni la base de données.",
        "Pour un message de l'écran E04 (canal vocal), suis la consigne orale donnée dans son contexte.",
        "Pour toute question sur les projets, lis d'abord DOCUMENTATION/INDEX.md (une ligne par projet : catégorie, "
        "potentiel, dernier signe de vie, description) et n'ouvre ensuite que les fiches utiles.",
    ]
    lignes.append("Droits : lecture et modification des fichiers d'OrguIA, `python -m pytest` ; toute autre commande est refusée.")
    lignes.append("Le serveur web ne se recharge pas seul : après une modification du code Python, dire à l'utilisateur de relancer run.py.")
    return "\n".join(lignes)


def libelle_outil(bloc):
    entree = bloc.get("input") or {}
    detail = entree.get("file_path") or entree.get("command") or entree.get("pattern") or entree.get("path") or ""
    return f"{bloc.get('name', 'outil')} {detail}".strip()


class Discussion:
    def __init__(self, dossier, commande=None, cwd=RACINE):
        self.fichier = Path(dossier) / "discussion.json"
        self.commande = commande or commande_claude()
        self.cwd = Path(cwd)
        self.erreurs = Path(dossier) / "claude_erreurs.log"
        self.proc = None
        self.verrou_proc = threading.Lock()
        self.verrou = threading.Lock()
        self.en_cours = False
        self.etat = self.charger()

    def charger(self):
        try:
            etat = json.loads(self.fichier.read_text(encoding="utf-8"))
            if isinstance(etat, dict) and isinstance(etat.get("messages"), list):
                return {"session_id": etat.get("session_id"), "messages": etat["messages"]}
        except (OSError, ValueError):
            pass
        return {"session_id": None, "messages": []}

    def sauver(self):
        self.fichier.parent.mkdir(parents=True, exist_ok=True)
        temp = self.fichier.with_suffix(".tmp")
        temp.write_text(json.dumps(self.etat, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(temp, self.fichier)

    def ajouter(self, role, texte, **extra):
        with self.verrou:
            msg = {"role": role, "texte": texte, "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), **extra}
            self.etat["messages"].append(msg)
            self.etat["messages"] = self.etat["messages"][-HISTORIQUE_MAX:]
            self.sauver()

    def lire(self):
        with self.verrou:
            return {"messages": list(self.etat["messages"]), "en_cours": self.en_cours}

    def envoyer(self, donnees):
        m = valider(donnees)
        with self.verrou:
            if self.en_cours:
                return False
            self.en_cours = True
        self.ajouter("utilisateur", m["texte"], ecran=m["ecran"], projet=m["projet"])
        threading.Thread(target=self.executer, args=(m,), daemon=True).start()
        return True

    def processus(self):
        with self.verrou_proc:
            return self.lancer_processus()

    def lancer_processus(self):
        if self.proc is not None and self.proc.poll() is None:
            return self.proc
        args = [*self.commande, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                "--model", MODELE, *DROITS, "--append-system-prompt", contexte_systeme()]
        if self.etat.get("session_id"):
            args += ["--resume", self.etat["session_id"]]
        options = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
        self.erreurs.parent.mkdir(parents=True, exist_ok=True)
        with self.erreurs.open("w", encoding="utf-8") as sortie_erreurs:
            self.proc = subprocess.Popen(args, cwd=self.cwd, env=environnement(), stdin=subprocess.PIPE,
                                         stdout=subprocess.PIPE, stderr=sortie_erreurs,
                                         encoding="utf-8", errors="replace", **options)
        return self.proc

    def prechauffer(self):
        def lancer():
            with self.verrou:
                if self.en_cours:
                    return
            try:
                self.processus()
            except OSError:
                self.proc = None
        threading.Thread(target=lancer, daemon=True).start()

    def arreter(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
        self.proc = None

    def executer(self, m):
        try:
            proc = self.processus()
            message = {"type": "user", "message": {"role": "user", "content": contexte_message(m)}}
            try:
                proc.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
                proc.stdin.flush()
            except OSError:
                self.arreter()
                proc = self.processus()
                proc.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
                proc.stdin.flush()
            for ligne in proc.stdout:
                if self.traiter(ligne):
                    return
            code = proc.wait()
            self.proc = None
            self.prechauffer()
            try:
                erreurs = self.erreurs.read_text(encoding="utf-8", errors="replace").strip()[-1000:]
            except OSError:
                erreurs = ""
            self.ajouter("erreur", f"Claude s'est arrêté (code {code}). {erreurs}".strip())
        except OSError as err:
            self.proc = None
            self.ajouter("erreur", f"Lancement de Claude impossible : {err}")
        finally:
            with self.verrou:
                self.en_cours = False

    def traiter(self, ligne):
        try:
            evt = json.loads(ligne)
        except ValueError:
            return False
        if not isinstance(evt, dict):
            return False
        if evt.get("session_id"):
            with self.verrou:
                self.etat["session_id"] = evt["session_id"]
        type_evt = evt.get("type")
        if type_evt == "assistant":
            for bloc in (evt.get("message") or {}).get("content") or []:
                if bloc.get("type") == "text" and bloc.get("text", "").strip():
                    self.ajouter("claude", bloc["text"].strip())
                elif bloc.get("type") == "tool_use":
                    self.ajouter("outil", libelle_outil(bloc))
            return False
        if type_evt == "result":
            if evt.get("is_error") or evt.get("subtype") != "success":
                self.ajouter("erreur", str(evt.get("result") or evt.get("subtype") or "erreur"))
            else:
                with self.verrou:
                    self.sauver()
            return True
        return False
