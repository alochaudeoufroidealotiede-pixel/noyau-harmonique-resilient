PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS nodes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_hash TEXT UNIQUE NOT NULL,
    content TEXT NOT NULL,
    certainty REAL NOT NULL CHECK (certainty >= 0.0 AND certainty <= 1.0),
    energy_state TEXT NOT NULL DEFAULT 'ACTIF' CHECK (energy_state IN ('ACTIF', 'VEILLE_SOBRE')),
    status TEXT NOT NULL DEFAULT 'VALIDE' CHECK (status IN ('VALIDE', 'QUARANTAINE', 'ARCHIVE_HISTORIQUE')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS edges (
    parent_id INTEGER NOT NULL,
    child_id INTEGER NOT NULL,
    PRIMARY KEY (parent_id, child_id),
    FOREIGN KEY (parent_id) REFERENCES nodes(id),
    FOREIGN KEY (child_id) REFERENCES nodes(id)
);

CREATE TABLE IF NOT EXISTS evolution_archive (
    archive_id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_node_id INTEGER NOT NULL,
    content_hash TEXT NOT NULL,
    lesson_learned TEXT NOT NULL,
    resolved_by_node_id INTEGER,
    archived_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    prev_log_hash TEXT NOT NULL,
    current_log_hash TEXT NOT NULL,
    arbitrator_sig TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
