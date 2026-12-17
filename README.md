# Noyau Harmonique Résilient (NHR) & Protocole Symbiotique Causal (CSP v2.0)

![Architecture Symbiotique](csp_symbiotic/assets/architecture.svg)

**Noyau Harmonique Résilient (NHR)** est une architecture hybride open source dédiée à la fiabilité des systèmes d'intelligence artificielle et à l'équilibre homme-machine. Elle associe un **cœur décisionnel ultra-frugal en C11** (3 Ko RAM) à un **cortex d'auto-réparation causale (CSP v2.0)** propulsé par SQLite, le solveur formel Z3 et un sas d'arbitrage humain cryptographique.

## Architecture à Deux Étages

1. **Étage 1 — Le Cœur Frugal (`noyau_harmonique.c` | C11 pur, 3 Ko RAM)**
   * **Mémoire fractale & paternité (FNV-1a) :** Table statique de 128 cellules verrouillant les invariants fondateurs (`DRAPEAU_INVIOLABLE`).
   * **Anneau miroir & rétrospective (CRC32) :** Sauvegarde circulaire sur 4 générations avec auto-guérison instantanée et retour arrière (`--rollback`).
   * **Arbitrage économique :** Cache déterministe (< 1 ms) évitant les calculs lourds inutiles.

2. **Étage 2 — Le Cortex Symbiotique (`csp_symbiotic/` | Python, SQLite WAL & Z3)**
   * **Vérification formelle & Redteam :** Chaque nouvelle donnée ou équation est auditée mathématiquement avant d'être validée (`certainty >= 0.9999`).
   * **Patrimoine évolutif (`evolution_archive`) :** Les erreurs détectées ne sont jamais détruites mais archivées avec respect comme leçons historiques pour guider l'évolution future.
   * **Quarantaine & régulation sobre :** Isolation récursive des branches contaminées avec mise en veille énergétique immédiate.
   * **Sas d'arbitrage humain :** Aucune réécriture majeure n'est exécutée sans la signature cryptographique de l'orchestrateur humain (conforme à la **Loi 25** au Québec et à l'**EU AI Act**).

## Démarrage Rapide

### 1. Compiler et tester le cœur C11
```bash
clang -O2 -Wall -Wextra -std=c11 noyau_harmonique.c -o noyau_harmonique && ./test_resilience.sh
```

### 2. Initialiser le cortex symbiotique (CSP v2.0)
```bash
sqlite3 memoire.db < csp_symbiotic/schema.sql
python3 csp_symbiotic/symbiotic_core.py
```

## Licence & Cadre d'Utilisation
Distribué sous licence **MIT** (Copyright 2026 Bruno C.). Ce projet constitue une architecture de recherche visant à encadrer l'autonomie logicielle par des garde-fous mathématiques et un contrôle humain effectif.
