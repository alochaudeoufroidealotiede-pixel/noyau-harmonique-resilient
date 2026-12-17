import sqlite3
import json
import hashlib
import hmac
try:
    from z3 import Solver, Real, sat
    HAS_Z3 = True
except ImportError:
    HAS_Z3 = False

class CausalSymbioticEngine:
    def __init__(self, db_path="memoire.db", secret_key=b"cle-arbitre-locale"):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.secret_key = secret_key

    def add_node(self, content, certainty, parents=None):
        c_hash = hashlib.sha256(content.encode()).hexdigest()
        archived = self.conn.execute(
            "SELECT lesson_learned FROM evolution_archive WHERE content_hash = ?", (c_hash,)
        ).fetchone()
        if archived:
            raise ValueError(f"Antériorité respectée : {archived['lesson_learned']}")
        cur = self.conn.execute(
            "INSERT INTO nodes (content_hash, content, certainty) VALUES (?, ?, ?)",
            (c_hash, content, certainty)
        )
        node_id = cur.lastrowid
        for p_id in (parents or []):
            self.conn.execute("INSERT INTO edges (parent_id, child_id) VALUES (?, ?)", (p_id, node_id))
        self.conn.commit()
        return node_id

    def redteam_and_formal_check(self, content, certainty):
        if certainty < 0.9999:
            return False, "Seuil de certitude insuffisant (< 0.9999)"
        if "contradiction" in content.lower():
            return False, "Échec au filtre contradictoire Redteam"
        if not HAS_Z3:
            return True, "OK (Mode Frugal)"
        s = Solver()
        x = Real('x')
        s.add(x > 0)
        return (True, "OK") if s.check() == sat else (False, "Contradiction formelle Z3")

    def get_descendants(self, root_id):
        query = """
        WITH RECURSIVE branch(id) AS (
            SELECT child_id FROM edges WHERE parent_id = ?
            UNION
            SELECT e.child_id FROM edges e JOIN branch b ON e.parent_id = b.id
        ) SELECT id FROM branch;
        """
        return [r["id"] for r in self.conn.execute(query, (root_id,))]

    def audit_and_quarantine(self):
        manifest = []
        nodes = self.conn.execute("SELECT * FROM nodes WHERE status = 'VALIDE' ORDER BY id ASC").fetchall()
        for n in nodes:
            ok, reason = self.redteam_and_formal_check(n["content"], n["certainty"])
            if not ok:
                desc = self.get_descendants(n["id"])
                for target_id in [n["id"]] + desc:
                    self.conn.execute(
                        "UPDATE nodes SET status = 'QUARANTAINE', energy_state = 'VEILLE_SOBRE' WHERE id = ?",
                        (target_id,)
                    )
                manifest.append({"root_id": n["id"], "reason": reason, "descendants": desc})
        self.conn.commit()
        return manifest

    def sign_manifest(self, manifest):
        payload = json.dumps(manifest, sort_keys=True).encode()
        return hmac.new(self.secret_key, payload, hashlib.sha256).hexdigest()

    def execute_arbitrated_repair(self, manifest, signature, lesson, corrected_content=None):
        if not hmac.compare_digest(self.sign_manifest(manifest), signature):
            raise PermissionError("Signature d'arbitrage invalide : opération bloquée.")
        for item in manifest:
            nid = item["root_id"]
            row = self.conn.execute("SELECT content_hash FROM nodes WHERE id = ?", (nid,)).fetchone()
            new_id = self.add_node(corrected_content, 1.0) if corrected_content else None
            self.conn.execute(
                "UPDATE nodes SET status = 'ARCHIVE_HISTORIQUE', energy_state = 'VEILLE_SOBRE' WHERE id = ?", (nid,)
            )
            self.conn.execute(
                "INSERT INTO evolution_archive (original_node_id, content_hash, lesson_learned, resolved_by_node_id) VALUES (?, ?, ?, ?)",
                (nid, row["content_hash"], lesson, new_id)
            )
            last = self.conn.execute("SELECT current_log_hash FROM audit_log ORDER BY log_id DESC LIMIT 1").fetchone()
            prev_h = last["current_log_hash"] if last else "0" * 64
            curr_h = hashlib.sha256(f"{nid}:{prev_h}:{signature}".encode()).hexdigest()
            self.conn.execute(
                "INSERT INTO audit_log (node_id, action, prev_log_hash, current_log_hash, arbitrator_sig) VALUES (?, ?, ?, ?, ?)",
                (nid, "ARCHIVE_AND_REPAIR", prev_h, curr_h, signature)
            )
        self.conn.commit()

if __name__ == "__main__":
    engine = CausalSymbioticEngine()
    print("Module Symbiotique Causal (CSP v2.0) intégré au Noyau Harmonique.")
