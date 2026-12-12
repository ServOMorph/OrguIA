import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scan_projets as sp


def test_description_readme_ignore_titres_badges_et_creation_appli():
    texte = "# Titre\n\n[![b](x)](y)\n> Projet cree via @creation-appli | x\n\nVraie **description**.\n"
    assert sp.description_readme(texte) == "Vraie description."


def test_description_readme_ignore_blocs_code():
    assert sp.description_readme("```bash\npip install x\n```\nTexte utile") == "Texte utile"


def test_objectif_contexte():
    assert sp.objectif_contexte("# C\n\n## Objectif (immuable)\nAider les gens\n\n## Stack\n") == "Aider les gens"


def test_infos_signals():
    texte = ("# Signals — x   (MAJ 2026-12-01)\n## Actions ouvertes\n- [P1|ouvert] a\n  - [sous] x\n- [P2] b\n"
             "## Dernière session\n- [fait] c\n")
    assert sp.infos_signals(texte) == ("2026-12-01", 2)


def test_slug_accents():
    assert sp.slug("SérénIATech_dev") == "sereniatech_dev"
    assert sp.slug("Jeu pour Nino") == "jeu_pour_nino"


def test_scan_complet_respecte_exclusions_et_classement(tmp_path, monkeypatch):
    racine = tmp_path / "racine"
    (racine / "ProjA" / "_contexte").mkdir(parents=True)
    (racine / "ProjA" / "README.md").write_text("# A\nOutil A", encoding="utf-8")
    (racine / "ProjA" / "roadmap_v1.md").write_text("## Phase 1 [EN COURS]\n", encoding="utf-8")
    (racine / "ProjA" / ".env").write_text("SECRET=1", encoding="utf-8")
    (racine / "notes_privees").mkdir()
    sortie = tmp_path / "doc"
    sortie.mkdir()
    (sortie / "classement.json").write_text(json.dumps({"proja": {"categorie": "Produit", "potentiel_commercial": "fort"}}), encoding="utf-8")
    monkeypatch.setattr(sp, "RACINES", [racine])
    monkeypatch.setattr(sp, "PROJETS_ISOLES", [])
    sp.main(["--sortie", str(sortie)])
    fiches = list((sortie / "projets").glob("*.md"))
    assert [f.name for f in fiches] == ["proja.md"]
    contenu = fiches[0].read_text(encoding="utf-8")
    assert '"Produit"' in contenu and '"fort"' in contenu and "SECRET" not in contenu
    assert "roadmap_v1.md : Phase 1" in contenu
    assert "ProjA" in (sortie / "INDEX.md").read_text(encoding="utf-8")
