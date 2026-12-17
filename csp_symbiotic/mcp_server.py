"""
Serveur MCP pour le Noyau Harmonique Resilient (NHR) & CSP v2.0.
Expose :
  - nhr_call_core : appel du binaire C11 avec mesure de latence (ms)
  - nhr_verify_z3 : verification formelle via Z3 + archivage SQLite automatique
                    des echecs dans memoire.db (table evolution_archive)
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP
from z3 import Real, Solver, sat, unsat

from bridge_c11 import call_nhr

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "memoire.db"

mcp = FastMCP("noyau-harmonique-resilient")


def _archive_failure(
    certainty: float,
    threshold: float,
    mode: str,
    z3_status: str,
    context: str,
) -> dict:
    """Enregistre un echec Z3 dans evolution_archive (SQLite WAL)."""
    timestamp = datetime.now(timezone.utc).isoformat()
    reason = f"certainty={certainty} < threshold={threshold} (mode={mode}, z3={z3_status})"

    try:
        with sqlite3.connect(DB_PATH, timeout=5.0) as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS evolution_archive (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    certainty REAL,
                    threshold REAL,
                    mode TEXT,
                    z3_status TEXT,
                    reason TEXT,
                    context TEXT
                )
                """
            )
            cursor = conn.execute(
                """
                INSERT INTO evolution_archive (
                    created_at, event_type, certainty, threshold, mode, z3_status, reason, context
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    timestamp,
                    "QUARANTINE_AND_ARCHIVE",
                    certainty,
                    threshold,
                    mode,
                    z3_status,
                    reason,
                    context,
                ),
            )
            conn.commit()
            return {"archived": True, "archive_id": cursor.lastrowid, "db_path": str(DB_PATH)}
    except sqlite3.Error as exc:
        return {"archived": False, "db_error": str(exc), "db_path": str(DB_PATH)}


@mcp.tool()
def nhr_call_core(args: list[str] | None = None) -> str:
    """
    Execute le noyau decisionnel frugal en C11 (noyau_harmonique).
    Exemples d'arguments : ["--rollback"] ou [] pour l'execution par defaut.
    """
    safe_args = args or []
    try:
        result = call_nhr(safe_args, timeout=2.0)
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as exc:
        return json.dumps({"error": str(exc)}, ensure_ascii=False)


@mcp.tool()
def nhr_verify_z3(
    certainty: float,
    threshold: float = 0.9999,
    mode: Literal["strict", "relaxed"] = "strict",
    context: str = "",
) -> str:
    """
    Verifie formellement avec Z3 si un score de certitude respecte
    le seuil invariant du protocole CSP v2.0.
    Archive automatiquement tout echec dans memoire.db (evolution_archive).
    """
    c = Real("certainty")
    t = Real("threshold")

    solver = Solver()
    solver.add(c == certainty)
    solver.add(t == threshold)

    if mode == "strict":
        solver.add(c >= t)
        solver.add(c <= 1.0)
    else:
        solver.add(c >= t * 0.95)
        solver.add(c <= 1.0)

    status = solver.check()
    is_valid = status == sat
    z3_status = "sat" if status == sat else ("unsat" if status == unsat else "unknown")

    payload: dict = {
        "valid": is_valid,
        "z3_status": z3_status,
        "certainty": certainty,
        "threshold": threshold,
        "mode": mode,
        "action": "ACCEPT" if is_valid else "QUARANTINE_AND_ARCHIVE",
    }

    if not is_valid:
        payload["archive"] = _archive_failure(
            certainty=certainty,
            threshold=threshold,
            mode=mode,
            z3_status=z3_status,
            context=context,
        )

    return json.dumps(payload, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
