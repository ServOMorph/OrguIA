import subprocess
import sys
from datetime import datetime
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.discussion import RACINE, commande_claude, environnement

DESTINATAIRE = "sereniatech_dev"
JOURNAL = RACINE / "data" / "demande_agenda.log"

MESSAGE = ("Demande quotidienne d'OrguIA : autorises-tu la transmission de l'agenda professionnel de l'utilisateur "
           "pour aujourd'hui ? Si oui, envoie-le par SendMessage à la session nommée OrguIA ; sinon, réponds-lui ton refus.")

CONSIGNE = (f"Tâche automatique planifiée. Appelle ListAgents (charge les outils par ToolSearch si besoin). "
            f"Si une session nommée exactement {DESTINATAIRE} est listée, envoie-lui par SendMessage ce message, mot pour mot :\n"
            f"{MESSAGE}\n"
            f"N'envoie rien à aucune autre session. Réponds ensuite par une seule ligne : « envoyé » ou « échec : <raison> ».")


def commande():
    return [*commande_claude(), "-p", "--restricted",
            "--allowedTools", "ToolSearch,ListAgents,SendMessage", "--", CONSIGNE]


def journaliser(texte):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} | {texte}\n")


def main():
    options = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
    try:
        r = subprocess.run(commande(), cwd=RACINE, env=environnement(), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600, **options)
        sortie = (r.stdout.strip().splitlines() or [f"code {r.returncode} {r.stderr.strip()[-300:]}"])[-1]
    except (OSError, subprocess.TimeoutExpired) as err:
        sortie = f"échec : {err}"
    journaliser(sortie)
    return 0 if sortie.startswith("envoyé") else 1


if __name__ == "__main__":
    sys.exit(main())
