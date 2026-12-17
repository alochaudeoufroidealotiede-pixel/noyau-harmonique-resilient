import subprocess
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BINARY = ROOT_DIR / "noyau_harmonique"

def call_nhr(args: list[str], timeout: float = 1.0) -> dict:
    if not BINARY.exists():
        raise FileNotFoundError(f"Binaire introuvable : {BINARY}. Execute 'make build' d'abord.")
    start = time.perf_counter()
    proc = subprocess.run([str(BINARY), *args], capture_output=True, text=True, timeout=timeout)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "latency_ms": round(elapsed_ms, 3),
    }

if __name__ == "__main__":
    print(call_nhr(["--rollback"]))
