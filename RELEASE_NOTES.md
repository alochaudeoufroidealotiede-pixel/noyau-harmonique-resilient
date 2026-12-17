# v2.0.0 — Fusion Noyau Harmonique Résilient (NHR) & Protocole Symbiotique Causal (CSP)

Cette version majeure unit la frugalité matérielle du cœur **C11 (3 Ko RAM)** à un cortex d'auto-réparation causale et d'arbitrage humain cryptographique.

## Nouveautés principales
* **Architecture Hybride à Deux Étages** : Exécution déterministe instantanée en C11 couplée à une vérification formelle (SQLite WAL + Z3 + Redteam).
* **Patrimoine Évolutif (`evolution_archive`)** : Les erreurs passées sont conservées comme leçons historiques auditées plutôt que détruites.
* **Gouvernance & Conformité** : Sas de validation humaine obligatoire par signature cryptographique et journal immuable chaîné (conforme **Loi 25** au Québec et **EU AI Act**).

## Démarrage rapide
```bash
clang -O2 -Wall -Wextra -std=c11 noyau_harmonique.c -o noyau_harmonique && ./test_resilience.sh
sqlite3 memoire.db < csp_symbiotic/schema.sql
python3 csp_symbiotic/symbiotic_core.py
```
