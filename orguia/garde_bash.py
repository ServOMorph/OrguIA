import json
import re
import sys

AUTORISE = re.compile(r"^python -m pytest(\s+[^\s&|;<>`$()\r\n]+)*\s*$")


def autorise(commande):
    return isinstance(commande, str) and bool(AUTORISE.match(commande.strip()))


def main():
    try:
        evt = json.load(sys.stdin)
    except ValueError:
        evt = {}
    commande = (evt.get("tool_input") or {}).get("command")
    if autorise(commande):
        return 0
    sys.stderr.write("Commande refusée : seule `python -m pytest` (sans enchaînement ni redirection) est autorisée depuis l'UI.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
