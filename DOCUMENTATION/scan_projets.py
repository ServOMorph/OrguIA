import argparse
import json
import re
import subprocess
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINES = [Path(r"D:\ServOMorph")]
PROJETS_ISOLES = [Path(r"C:\Users\raph6\Documents\SerenIATech\SérénIATech_dev")]
EXCLUS = {"notes_privees", "BACKUPS", "_sauvegardes", "archives"}
LECTURE_MAX = 8192


def slug(nom):
    s = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower()
    return s or "projet"


def lire_debut(chemin, taille=LECTURE_MAX):
    try:
        with open(chemin, encoding="utf-8", errors="replace") as f:
            return f.read(taille)
    except OSError:
        return ""


def description_readme(texte):
    bloc_code = False
    for ligne in texte.splitlines():
        l = ligne.strip()
        if l.startswith("```"):
            bloc_code = not bloc_code
            continue
        if bloc_code or not l:
            continue
        if l.startswith(("#", "<", "[![", "![", "|", "---", "[[")):
            continue
        l = l.lstrip("> ").strip()
        if not l or l.lower().startswith("projet cree via") or l.startswith("[!"):
            continue
        l = re.sub(r"\*\*|__|`", "", l)
        return l[:200]
    return ""


def objectif_contexte(texte):
    lignes = texte.splitlines()
    for i, ligne in enumerate(lignes):
        if ligne.lower().startswith("## objectif"):
            for suite in lignes[i + 1:]:
                s = suite.strip()
                if s.startswith("#"):
                    return ""
                if s and not s.startswith("<!--"):
                    return s[:200]
    return ""


def infos_signals(texte):
    m = re.search(r"MAJ (\d{4}-\d{2}-\d{2})", texte)
    ouvertes, dans_section = 0, False
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            dans_section = ligne.lower().startswith("## actions ouvertes")
        elif dans_section and re.match(r"- \[", ligne):
            ouvertes += 1
    return (m.group(1) if m else None), ouvertes


def infos_roadmaps(dossier):
    noms, phase = [], None
    for r in sorted(dossier.glob("roadmap*.md")):
        noms.append(r.name)
        if phase is None:
            for ligne in lire_debut(r).splitlines():
                if "[EN COURS]" in ligne and ligne.lstrip().startswith("#"):
                    phase = f"{r.name} : {ligne.strip('# ').replace('[EN COURS]', '').strip()}"
                    break
    return noms, phase


def dernier_commit(dossier):
    if not (dossier / ".git").exists():
        return None
    try:
        r = subprocess.run(["git", "-C", str(dossier), "log", "-1", "--format=%cs"],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def derniere_modif(dossier):
    dates = []
    try:
        for e in dossier.iterdir():
            if e.name.startswith(".env"):
                continue
            try:
                dates.append(e.stat().st_mtime)
            except OSError:
                pass
    except OSError:
        return None
    return datetime.fromtimestamp(max(dates)).date().isoformat() if dates else None


def analyser(dossier):
    readme = lire_debut(dossier / "README.md")
    contexte = lire_debut(dossier / "_contexte" / "contexte.md")
    signals = lire_debut(dossier / "_contexte" / "signals.md", 262144)
    description = description_readme(readme) or objectif_contexte(contexte)
    maj_signals, actions = infos_signals(signals) if signals else (None, 0)
    roadmaps, phase = infos_roadmaps(dossier)
    return {
        "nom": dossier.name,
        "slug": slug(dossier.name),
        "chemin": str(dossier),
        "description": description,
        "protocole_vibecoding": (dossier / "_contexte").is_dir(),
        "maj_signals": maj_signals,
        "actions_ouvertes": actions,
        "roadmaps": roadmaps,
        "phase_en_cours": phase,
        "dernier_commit": dernier_commit(dossier),
        "derniere_modif": derniere_modif(dossier),
    }


def lister_projets(racines, isoles, exclus):
    projets = []
    for racine in racines:
        if racine.is_dir():
            projets += [d for d in sorted(racine.iterdir()) if d.is_dir() and d.name not in exclus and not d.name.startswith(".")]
    projets += [p for p in isoles if p.is_dir()]
    return projets


def fiche(p, c):
    meta = {**p, "categorie": c.get("categorie", "à classer"),
            "potentiel_commercial": c.get("potentiel_commercial", "à évaluer")}
    lignes = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items()] + ["---", ""]
    lignes += [f"# {p['nom']}", "", p["description"] or "_Aucune description trouvée._", ""]
    if c.get("notes"):
        lignes += ["## Notes", "", c["notes"], ""]
    lignes += [f"Fiche générée le {date.today().isoformat()} par scan_projets.py. Ne pas modifier : corriger classement.json.", ""]
    return "\n".join(lignes)


def index(projets, classement):
    lignes = ["# INDEX — Projets", "",
              "Une ligne par projet. Lire ce fichier en premier, n'ouvrir que les fiches utiles.", "",
              "| Projet | Catégorie | Potentiel | Dernier signe de vie | Description |", "|---|---|---|---|---|"]
    for p in projets:
        c = classement.get(p["slug"], {})
        vie = max(filter(None, [p["dernier_commit"], p["derniere_modif"], p["maj_signals"]]), default="")
        desc = (p["description"] or "").replace("|", "/")[:100]
        lignes.append(f"| [{p['nom']}](projets/{p['slug']}.md) | {c.get('categorie', 'à classer')} | "
                      f"{c.get('potentiel_commercial', 'à évaluer')} | {vie} | {desc} |")
    return "\n".join(lignes) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Génère les fiches projets de DOCUMENTATION/.")
    ap.add_argument("--seul", help="noms de dossiers séparés par des virgules (test)")
    ap.add_argument("--sortie", default=str(ICI))
    a = ap.parse_args(argv)
    sortie = Path(a.sortie)
    chemin_classement = sortie / "classement.json"
    classement = json.loads(chemin_classement.read_text(encoding="utf-8")) if chemin_classement.exists() else {}
    dossiers = lister_projets(RACINES, PROJETS_ISOLES, EXCLUS)
    if a.seul:
        voulus = {n.strip() for n in a.seul.split(",")}
        dossiers = [d for d in dossiers if d.name in voulus]
    projets = [analyser(d) for d in dossiers]
    (sortie / "projets").mkdir(parents=True, exist_ok=True)
    for p in projets:
        (sortie / "projets" / f"{p['slug']}.md").write_text(fiche(p, classement.get(p["slug"], {})), encoding="utf-8")
    if not a.seul:
        (sortie / "INDEX.md").write_text(index(projets, classement), encoding="utf-8")
    print(f"{len(projets)} fiche(s) écrite(s) dans {sortie / 'projets'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
