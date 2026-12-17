from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path

PII_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[EMAIL_MASQUE]"),
    (re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"), "[TEL_MASQUE]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[IP_MASQUEE]"),
    (re.compile(r"\b(?:sk-|ghp_|AIza)[A-Za-z0-9_\-]{16,}\b"), "[CLE_API_MASQUEE]"),
]

def scrub_pii(text: str) -> tuple[str, int]:
    cleaned = text
    total = 0
    for pattern, repl in PII_PATTERNS:
        cleaned, count = pattern.subn(repl, cleaned)
        total += count
    return cleaned, total

def main() -> int:
    parser = argparse.ArgumentParser(description="Export evolution_archive -> JSONL (PII-safe)")
    parser.add_argument("--db", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--format", choices=["dpo", "oft"], default="dpo")
    parser.add_argument("--min-rows", type=int, default=1)
    parser.add_argument("--no-scrub", action="store_true")
    args = parser.parse_args()

    db_path, out_path = Path(args.db), Path(args.out)
    if not db_path.exists():
        raise FileNotFoundError(f"Base SQLite introuvable : {db_path}")

    with sqlite3.connect(db_path, timeout=5.0) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM evolution_archive ORDER BY id ASC").fetchall()

    seen, records, masked = set(), [], 0
    for row in rows:
        ctx = str(row["context"] if "context" in row.keys() and row["context"] else "cas_sans_contexte")
        reason = str(row["reason"] if "reason" in row.keys() and row["reason"] else "")
        if not args.no_scrub:
            ctx, h1 = scrub_pii(ctx)
            reason, h2 = scrub_pii(reason)
            masked += h1 + h2
        prompt = f"[CSP v2.0 | Validation Z3]\nContexte : {ctx}\nQuelle decision appliquer ?"
        chosen = "Action obligatoire : QUARANTINE_AND_ARCHIVE tant que certainty >= seuil."
        rejected = f"Accepter directement ({reason})."
        rec = {"prompt": prompt, "chosen": chosen, "rejected": rejected} if args.format == "dpo" else {"instruction": prompt, "input": "", "output": chosen}
        digest = hashlib.sha256(json.dumps(rec, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if digest not in seen:
            seen.add(digest)
            records.append(rec)

    if len(records) < args.min_rows:
        print(f"[EXPORT] Seulement {len(records)} lignes (< {args.min_rows}).")
        return 2

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"[EXPORT] OK : {len(records)} lignes -> {out_path} [pii_masques:{masked}]")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
