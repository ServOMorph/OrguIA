import json
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.base import connecter
from orguia.importer import importer, lire_fiche


def ecrire_fiche(dossier, slug, nom, notes=None, **meta):
    meta = {"nom": nom, "slug": slug, "chemin": f"D:\\X\\{nom}", "description": f"desc {nom}",
            "protocole_vibecoding": True, "maj_signals": "2026-12-01", "actions_ouvertes": 2,
            "roadmaps": ["roadmap_a.md"], "phase_en_cours": None, "dernier_commit": "2026-12-05",
            "derniere_modif": "2026-12-03", "categorie": "Produit IA", "potentiel_commercial": "à évaluer", **meta}
    lignes = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items()] + ["---", "", f"# {nom}", ""]
    if notes:
        lignes += ["## Notes", "", notes, ""]
    lignes += ["Fiche générée le 2026-12-11 par scan_projets.py. Ne pas modifier : corriger classement.json.", ""]
    (dossier / f"{slug}.md").write_text("\n".join(lignes), encoding="utf-8")


@pytest.fixture
def env(tmp_path):
    fiches = tmp_path / "projets"
    fiches.mkdir()
    cnx = connecter(tmp_path / "data" / "t.db")
    yield cnx, fiches
    cnx.close()


def test_schema_cree_et_version(env):
    cnx, _ = env
    tables = {r[0] for r in cnx.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')")}
    assert {"projet", "phase", "tache", "element", "projet_vue"} <= tables
    assert cnx.execute("PRAGMA user_version").fetchone()[0] == 2


def test_lire_fiche_notes_et_metadonnees(tmp_path):
    ecrire_fiche(tmp_path, "a", "Àlpha", notes="note utile")
    m = lire_fiche((tmp_path / "a.md").read_text(encoding="utf-8"))
    assert m["nom"] == "Àlpha" and m["roadmaps"] == ["roadmap_a.md"] and m["notes"] == "note utile"


def test_lire_fiche_invalide():
    with pytest.raises(ValueError):
        lire_fiche("# pas d'en-tête")


def test_import_idempotent(env):
    cnx, fiches = env
    ecrire_fiche(fiches, "a", "A")
    ecrire_fiche(fiches, "b", "B")
    assert importer(cnx, fiches)["crees"] == 2
    b = importer(cnx, fiches)
    assert (b["crees"], b["maj"], b["inchanges"]) == (0, 0, 2)
    assert cnx.execute("SELECT COUNT(*) FROM projet").fetchone()[0] == 2


def test_saisies_manuelles_conservees(env):
    cnx, fiches = env
    ecrire_fiche(fiches, "a", "A")
    importer(cnx, fiches)
    pid = cnx.execute("SELECT id FROM projet WHERE slug = 'a'").fetchone()[0]
    with cnx:
        cnx.execute("UPDATE projet SET statut = 'actif', priorite = 1, notes = 'perso', "
                    "categorie_manuelle = 'SérénIA Tech' WHERE id = ?", (pid,))
        ph = cnx.execute("INSERT INTO phase (projet_id, titre) VALUES (?, 'P1')", (pid,)).lastrowid
        cnx.execute("INSERT INTO tache (projet_id, phase_id, titre, echeance) VALUES (?, ?, 't', '2026-12-20')", (pid, ph))
    ecrire_fiche(fiches, "a", "A", description="nouvelle", actions_ouvertes=7, categorie="Outillage / pilotage")
    assert importer(cnx, fiches)["maj"] == 1
    p = cnx.execute("SELECT * FROM projet_vue WHERE slug = 'a'").fetchone()
    assert (p["statut"], p["priorite"], p["notes"]) == ("actif", 1, "perso")
    assert p["description"] == "nouvelle" and p["actions_ouvertes"] == 7
    assert p["categorie_scan"] == "Outillage / pilotage" and p["categorie"] == "SérénIA Tech"
    assert cnx.execute("SELECT COUNT(*) FROM tache").fetchone()[0] == 1


def test_projet_absent_marque_sans_suppression(env):
    cnx, fiches = env
    ecrire_fiche(fiches, "a", "A")
    ecrire_fiche(fiches, "b", "B")
    importer(cnx, fiches)
    (fiches / "b.md").unlink()
    assert importer(cnx, fiches)["absents"] == 1
    assert cnx.execute("SELECT present_scan FROM projet WHERE slug = 'b'").fetchone()[0] == 0
    ecrire_fiche(fiches, "b", "B")
    assert importer(cnx, fiches)["maj"] == 1
    assert cnx.execute("SELECT present_scan FROM projet WHERE slug = 'b'").fetchone()[0] == 1


def test_fiche_invalide_signalee_sans_bloquer(env):
    cnx, fiches = env
    ecrire_fiche(fiches, "a", "A")
    (fiches / "z.md").write_text("pas de fiche", encoding="utf-8")
    b = importer(cnx, fiches)
    assert b["crees"] == 1 and len(b["erreurs"]) == 1


def test_vue_categorie_et_signe_de_vie(env):
    cnx, fiches = env
    ecrire_fiche(fiches, "a", "A", categorie=None, maj_signals="2026-12-09")
    importer(cnx, fiches)
    p = cnx.execute("SELECT categorie, dernier_signe_de_vie FROM projet_vue").fetchone()
    assert (p[0], p[1]) == ("à classer", "2026-12-09")


def test_migration_ajoute_colonne_favori(tmp_path):
    chemin = tmp_path / "ancienne.db"
    cnx = sqlite3.connect(chemin)
    cnx.execute("CREATE TABLE projet (id INTEGER PRIMARY KEY, slug TEXT NOT NULL UNIQUE, nom TEXT NOT NULL)")
    cnx.execute("PRAGMA user_version = 1")
    cnx.execute("INSERT INTO projet (slug, nom) VALUES ('x', 'X')")
    cnx.commit()
    cnx.close()
    cnx = connecter(chemin)
    assert cnx.execute("SELECT favori FROM projet WHERE slug = 'x'").fetchone()[0] == 0


def test_contraintes_statut_et_cle_etrangere(env):
    cnx, _ = env
    with pytest.raises(sqlite3.IntegrityError):
        cnx.execute("INSERT INTO tache (projet_id, titre) VALUES (999, 't')")
    cnx.execute("INSERT INTO projet (slug, nom, source) VALUES ('m', 'M', 'manuel')")
    with pytest.raises(sqlite3.IntegrityError):
        cnx.execute("INSERT INTO tache (projet_id, titre, statut) VALUES (1, 't', 'inconnu')")
