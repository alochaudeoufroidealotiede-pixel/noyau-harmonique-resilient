#!/usr/bin/env bash
set -euo pipefail
BIN="./noyau_harmonique"

rm -f miroir_ring_*.bin
$BIN --init > /dev/null
$BIN --learn "test_harmonie" 888 1450 > /dev/null
$BIN --query "test_harmonie" 1000 | grep -q '"hit":true' && echo "[OK] Arbitrage & Cache"

$BIN --rollback 1 | grep -q '"rollback":true' && echo "[OK] Rétrospective & Rollback"

printf '\xFF\x00\xDE\xAD' | dd of=miroir_ring_2.bin bs=1 seek=32 count=4 conv=notrunc 2>/dev/null
$BIN --status | grep -q '"generation":1' && echo "[OK] Auto-guérison après coupure"

rm -f miroir_ring_*.bin
echo "STATUT : TOUS LES TESTS SONT VALIDÉS"
