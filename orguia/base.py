import sqlite3
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_BASE = RACINE / "data" / "orguia.db"
VERSION_SCHEMA = 2

SCHEMA = """
CREATE TABLE IF NOT EXISTS projet (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    nom TEXT NOT NULL,
    chemin TEXT,
    description TEXT,
    categorie_scan TEXT,
    potentiel_scan TEXT,
    notes_scan TEXT,
    protocole_vibecoding INTEGER NOT NULL DEFAULT 0,
    maj_signals TEXT,
    actions_ouvertes INTEGER NOT NULL DEFAULT 0,
    roadmaps TEXT NOT NULL DEFAULT '[]',
    phase_en_cours TEXT,
    dernier_commit TEXT,
    derniere_modif TEXT,
    present_scan INTEGER NOT NULL DEFAULT 1,
    source TEXT NOT NULL DEFAULT 'scan' CHECK (source IN ('scan', 'manuel')),
    importe_le TEXT,
    categorie_manuelle TEXT,
    potentiel_manuel TEXT,
    statut TEXT NOT NULL DEFAULT 'à définir',
    priorite INTEGER,
    favori INTEGER NOT NULL DEFAULT 0,
    notes TEXT,
    cree_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    modifie_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS phase (
    id INTEGER PRIMARY KEY,
    projet_id INTEGER NOT NULL REFERENCES projet(id) ON DELETE CASCADE,
    titre TEXT NOT NULL,
    ordre INTEGER NOT NULL DEFAULT 0,
    statut TEXT NOT NULL DEFAULT 'todo' CHECK (statut IN ('todo', 'en cours', 'fait', 'abandonné')),
    echeance TEXT,
    source TEXT NOT NULL DEFAULT 'manuel',
    cree_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    modifie_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (projet_id, titre)
);

CREATE TABLE IF NOT EXISTS tache (
    id INTEGER PRIMARY KEY,
    projet_id INTEGER NOT NULL REFERENCES projet(id) ON DELETE CASCADE,
    phase_id INTEGER REFERENCES phase(id) ON DELETE SET NULL,
    titre TEXT NOT NULL,
    statut TEXT NOT NULL DEFAULT 'todo' CHECK (statut IN ('todo', 'en cours', 'fait', 'abandonné')),
    priorite INTEGER,
    echeance TEXT,
    source TEXT NOT NULL DEFAULT 'manuel',
    cree_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    modifie_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS element (
    id INTEGER PRIMARY KEY,
    titre TEXT NOT NULL,
    detail TEXT,
    projet_id INTEGER REFERENCES projet(id) ON DELETE SET NULL,
    projet_texte TEXT,
    echeance TEXT,
    echeance_texte TEXT,
    bloquant INTEGER NOT NULL DEFAULT 0,
    statut TEXT NOT NULL DEFAULT 'todo' CHECK (statut IN ('todo', 'en cours', 'fait', 'abandonné')),
    rang INTEGER NOT NULL,
    ordre_valide INTEGER NOT NULL DEFAULT 0,
    source TEXT NOT NULL DEFAULT 'manuel' CHECK (source IN ('manuel', 'note')),
    cle_source TEXT UNIQUE,
    note_le TEXT NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    modifie_le TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_element_rang ON element(rang);
CREATE INDEX IF NOT EXISTS idx_tache_echeance ON tache(echeance);
CREATE INDEX IF NOT EXISTS idx_tache_projet ON tache(projet_id);
CREATE INDEX IF NOT EXISTS idx_phase_projet ON phase(projet_id);

CREATE VIEW IF NOT EXISTS projet_vue AS
SELECT p.*,
       COALESCE(p.categorie_manuelle, p.categorie_scan, 'à classer') AS categorie,
       COALESCE(p.potentiel_manuel, p.potentiel_scan, 'à évaluer') AS potentiel_commercial,
       (SELECT MAX(d) FROM (SELECT p.dernier_commit AS d UNION SELECT p.derniere_modif UNION SELECT p.maj_signals)) AS dernier_signe_de_vie
FROM projet p;
"""


def connecter(chemin=CHEMIN_BASE):
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    cnx = sqlite3.connect(chemin)
    cnx.row_factory = sqlite3.Row
    cnx.execute("PRAGMA foreign_keys = ON")
    initialiser(cnx)
    return cnx


def initialiser(cnx):
    version = cnx.execute("PRAGMA user_version").fetchone()[0]
    if version > VERSION_SCHEMA:
        raise RuntimeError(f"Base en version {version}, code en version {VERSION_SCHEMA}.")
    cnx.executescript(SCHEMA)
    colonnes = {r[1] for r in cnx.execute("PRAGMA table_info(projet)")}
    if "favori" not in colonnes:
        cnx.execute("ALTER TABLE projet ADD COLUMN favori INTEGER NOT NULL DEFAULT 0")
    cnx.execute(f"PRAGMA user_version = {VERSION_SCHEMA}")
    cnx.commit()
