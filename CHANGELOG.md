# Journal des versions (Changelog)

## [v2.0.0] — 2026-12-17
### Ajouts majeurs (Fusion CSP v2.0)
- **Cortex Symbiotique Causal (`csp_symbiotic/`)** : Intégration d'une mémoire déterministe SQLite (mode WAL) couplée au solveur formel Z3 et à un filtre contradictoire *Redteam*.
- **Patrimoine Évolutif (`evolution_archive`)** : Archivage respectueux des erreurs résolues comme balises d'apprentissage historique.
- **Sas d'Arbitrage Humain** : Signature cryptographique HMAC-SHA256 obligatoire avant toute réécriture ou purge rétroactive, avec journal d'audit chaîné.
- **Régulation Harmonique & Sync** : Passage automatique en veille sobre (`VEILLE_SOBRE`) lors d'une mise en quarantaine et exportation légère des preuves validées.
- **Documentation & Conformité** : Ajout de `PROTOCOL.md`, du schéma vectoriel `architecture.svg` et alignement explicite avec la Loi 25 (Québec) et l'EU AI Act.

## [v1.0.0] — 2026-12-10
### Version initiale
- **Cœur décisionnel frugal en C11 (`noyau_harmonique.c`)** : Empreinte statique de 3 Ko RAM, mémoire fractale (128 cellules), hachage FNV-1a et anneau miroir CRC32 sur 4 générations.
