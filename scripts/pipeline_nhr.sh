#!/usr/bin/env bash
set -euo pipefail

# === Configuration ===
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DB_PATH="${ROOT_DIR}/memoire.db"
BACKUP_DIR="${ROOT_DIR}/backups"
DATA_DIR="${ROOT_DIR}/data"
EXPORT_DPO="${DATA_DIR}/evolution_dpo.jsonl"
EXPORT_OFT="${DATA_DIR}/evolution_oft.jsonl"
LOCK_FILE="${ROOT_DIR}/.nhr_pipeline.lock"
MIN_SAMPLES="${MIN_SAMPLES:-50}"
ENGINE="${ENGINE:-soup}" # soup | llamafactory

log()  { printf "\033[1;34m[NHR %s]\033[0m %s\n" "$(date +%H:%M:%S)" "$1"; }
err()  { printf "\033[1;31m[ERR]\033[0m %s\n" "$1" >&2; exit 1; }

acquire_lock() {
    if command -v flock >/dev/null 2>&1; then
        exec 9>"$LOCK_FILE"
        flock -n 9 || err "Un autre processus pipeline_nhr.sh est deja en cours."
    fi
}

check_env() {
    for cmd in clang sqlite3 python3 make; do
        command -v "$cmd" >/dev/null 2>&1 || err "Commande manquante : $cmd"
    done
    log "Environnement systeme OK."
}

backup_db() {
    if [[ -f "$DB_PATH" ]]; then
        mkdir -p "$BACKUP_DIR"
        local snap="${BACKUP_DIR}/memoire_$(date +%Y%m%d_%H%M%S).db"
        sqlite3 "$DB_PATH" ".backup '${snap}'"
        log "Snapshot SQLite cree : $snap"
    fi
}

ensure_db() {
    if [[ ! -f "$DB_PATH" ]]; then
        log "Initialisation de memoire.db..."
        (cd "$ROOT_DIR" && make init-db)
    fi
}

archive_count() {
    ensure_db
    sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM evolution_archive;" 2>/dev/null || echo "0"
}

cmd_status() {
    check_env
    local n
    n="$(archive_count)"
    log "Coeur C11 : $([[ -x "${ROOT_DIR}/noyau_harmonique" ]] && echo 'pret' || echo 'non compile')"
    log "Archives Z3 (evolution_archive) : ${n} (seuil auto-train : ${MIN_SAMPLES})"
    log "Moteur actif : ${ENGINE}"
}

cmd_build() {
    check_env
    log "Compilation C11 + execution test_resilience.sh..."
    (cd "$ROOT_DIR" && make test)
}

cmd_export() {
    local fmt="${1:-dpo}"
    local out="$EXPORT_DPO"
    [[ "$fmt" == "oft" ]] && out="$EXPORT_OFT"

    ensure_db
    backup_db
    python3 "${ROOT_DIR}/csp_symbiotic/export_training_data.py" \
        --db "$DB_PATH" \
        --out "$out" \
        --format "$fmt" \
        --min-rows "$MIN_SAMPLES"
}

cmd_train() {
    local engine="${1:-$ENGINE}"
    acquire_lock
    ensure_db

    local n
    n="$(archive_count)"
    (( n >= MIN_SAMPLES )) || err "Seulement ${n} entrees (< ${MIN_SAMPLES}). Entrainement annule."

    case "$engine" in
        soup)
            command -v soup >/dev/null 2>&1 || err "soup-cli absent (pip install \"soup-cli[train]\")"
            cmd_export dpo
            log "Lancement fine-tuning Soup (basse VRAM / layer streaming)..."
            (cd "$ROOT_DIR" && soup train)
            ;;
        llamafactory)
            command -v llamafactory-cli >/dev/null 2>&1 || err "llamafactory-cli absent."
            cmd_export oft
            [[ -f "${ROOT_DIR}/configs/oft_nhr.yaml" ]] || err "Config absente : configs/oft_nhr.yaml"
            log "Lancement fine-tuning LlamaFactory (OFT - Orthogonal Fine-Tuning)..."
            (cd "$ROOT_DIR" && llamafactory-cli train configs/oft_nhr.yaml)
            ;;
        *)
            err "Moteur inconnu : $engine (utiliser 'soup' ou 'llamafactory')"
            ;;
    esac
}

cmd_mcp() {
    ensure_db
    log "Demarrage du serveur MCP (stdio)..."
    exec python3 "${ROOT_DIR}/csp_symbiotic/mcp_server.py"
}

case "${1:-status}" in
    status) cmd_status ;;
    build)  cmd_build ;;
    backup) backup_db ;;
    export) cmd_export "${2:-dpo}" ;;
    train)  cmd_train "${2:-$ENGINE}" ;;
    mcp)    cmd_mcp ;;
    *)
        echo "Usage: $0 {status|build|backup|export [dpo|oft]|train [soup|llamafactory]|mcp}"
        exit 1
        ;;
esac
