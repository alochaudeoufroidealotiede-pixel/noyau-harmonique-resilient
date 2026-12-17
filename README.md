# Noyau Harmonique Résilient (NHR) & Causal Symbiotic Protocol (CSP v2.0)

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/alochaudeoufroidealotiede-pixel/noyau-harmonique-resilient)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![C11](https://img.shields.io/badge/Core-C11-00599C?logo=c&logoColor=white)](noyau_harmonique.c)
[![Python](https://img.shields.io/badge/Cortex-Python%203-3776AB?logo=python&logoColor=white)](csp_symbiotic/)
[![Compliance](https://img.shields.io/badge/Compliance-Loi%2025%20%7C%20EU%20AI%20Act-orange.svg)](COMPLIANCE.md)
[![CI](https://github.com/alochaudeoufroidealotiede-pixel/noyau-harmonique-resilient/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)

NHR/CSP v2.0 est une architecture hybride conçue pour rendre une décision
logicielle déterministe, vérifiable et traçable :

- un noyau C11 pour les décisions locales, la mémoire contextuelle et les
  sauvegardes circulaires ;
- un cortex Python pour l'accès MCP, la vérification Z3, SQLite, l'audit
  et la préparation d'exports JSONL.

## Architecture

```mermaid
flowchart TB
    subgraph Cortex["Étage 2 — Cortex symbiotique (Python)"]
        MCP["Serveur MCP stdio<br/>nhr_call_core<br/>nhr_verify_z3"]
        Z3["Vérification de certitude Z3"]
        DB[("SQLite<br/>memoire.db")]
        EXPORT["Export JSONL DPO / OFT<br/>avec masquage de motifs PII"]
        ENGINE["Moteur causal SQLite<br/>redteam, quarantaine et HMAC"]
    end

    subgraph Coeur["Étage 1 — Cœur frugal (C11)"]
        BRIDGE["Pont subprocess<br/>bridge_c11.py"]
        CORE["noyau_harmonique.c<br/>FNV-1a • CRC32 • 128 cellules"]
        MIRROR[("miroir_ring_0.bin<br/>à miroir_ring_3.bin")]
    end

    MCP -->|"nhr_call_core"| BRIDGE
    BRIDGE --> CORE
    CORE -->|"Sauvegardes CRC32"| MIRROR
    MCP -->|"nhr_verify_z3"| Z3
    Z3 -->|"Échecs archivés"| DB
    DB --> EXPORT
    ENGINE --> DB
```

### Étage 1 — noyau C11

Le binaire `noyau_harmonique` conserve jusqu'à 128 cellules mémoires avec :

- FNV-1a pour les empreintes de contexte ;
- une signature de paternité calculée avec FNV-1a ;
- CRC32 pour le contrôle et la restauration des quatre générations de miroir ;
- un cache local déterministe ;
- les modes `--init`, `--learn`, `--query`, `--rollback` et `--status`.

Les sauvegardes sont des fichiers binaires `miroir_ring_0.bin` à
`miroir_ring_3.bin`, dans le répertoire courant.

> L'empreinte indicative de 3 Ko correspond principalement aux données statiques
> des 128 cellules. Elle ne doit pas être interprétée comme l'empreinte mémoire
> totale du processus C, des tampons ni du reste du système.

### Étage 2 — cortex symbiotique

Le module Python fournit :

- `nhr_call_core` : lance le binaire C11 avec une liste d'arguments ;
- `nhr_verify_z3` : vérifie un score de certitude et archive les échecs dans
  `evolution_archive` ;
- `symbiotic_core.py` : redteam, traversée des branches, quarantaine,
  archivage historique et signature HMAC-SHA256 locale ;
- `export_training_data.py` : produit des jeux JSONL DPO ou OFT ;
- `pipeline_nhr.sh` : pilote les commandes status, build, backup, export,
  training et MCP.

Z3 est utilisé comme vérificateur formel auxiliaire. Le mode MCP traite une
certitude entre `0.0` et `1.0` et applique le seuil strict par défaut
`0.9999`; le mode relaxé applique `95 %` de ce seuil.

## Prérequis

- Linux/macOS avec Bash ;
- un compilateur C11 : `clang` recommandé, `gcc` également compatible ;
- Python 3 ;
- `sqlite3` CLI pour les commandes Makefile et le pipeline ;
- `make` ;
- pour le serveur MCP : les dépendances de `csp_symbiotic/requirements.txt`.

Installation Python :

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r csp_symbiotic/requirements.txt
```

## Démarrage rapide

Compiler le noyau et exécuter les tests de résilience :

```bash
make test
```

Compiler uniquement le noyau :

```bash
make build
```

Initialiser la base SQLite :

```bash
make init-db
```

Lancer le moteur Python intégré :

```bash
make run-cortex
```

## Utilisation du noyau C11

```bash
# Initialisation
./noyau_harmonique --init

# Apprentissage d'une entrée
./noyau_harmonique --learn test_harmonie 888 1450

# Interrogation locale
./noyau_harmonique --query test_harmonie 1000

# Retour en arrière d'une génération
./noyau_harmonique --rollback 1

# État du noyau
./noyau_harmonique --status
```

Les commandes affichent un petit objet JSON sur la sortie standard.

## Serveur MCP

Le serveur MCP utilise le transport stdio :

```bash
make init-db
python3 csp_symbiotic/mcp_server.py
```

Ou via le pipeline :

```bash
scripts/pipeline_nhr.sh mcp
```

Outils exposés :

| Outil | Rôle |
|---|---|
| `nhr_call_core(args)` | Exécute le binaire C11 ; `args` est une liste optionnelle |
| `nhr_verify_z3(certainty, threshold, mode, context)` | Vérifie la certitude avec Z3 et archive un échec |

Exemple d'appel conceptuel :

```python
nhr_verify_z3(
    certainty=0.99995,
    threshold=0.9999,
    mode="strict",
    context="Démonstration locale",
)
```

## Export des données

Créer un export DPO ou OFT :

```bash
python3 csp_symbiotic/export_training_data.py \
  --db memoire.db \
  --out data/evolution_dpo.jsonl \
  --format dpo \
  --min-rows 1
```

Format OFT :

```bash
python3 csp_symbiotic/export_training_data.py \
  --db memoire.db \
  --out data/evolution_oft.jsonl \
  --format oft \
  --min-rows 1
```

`scrub_pii` masque les adresses électroniques, numéros téléphoniques nord-
américains, adresses IPv4 et plusieurs familles de clés API reconnues par les
expressions régulières du script.

> Ce masquage ne constitue pas une anonymisation complète. Les règles actuelles
> peuvent manquer d'autres identifiants personnels ou produire des
> faux-négatifs. La désactivation de `scrub_pii` avec `--no-scrub` doit être
> réservée aux jeux explicitement autorisés.

Le pipeline peut automatiser l'export :

```bash
scripts/pipeline_nhr.sh export dpo
MIN_SAMPLES=50 scripts/pipeline_nhr.sh export oft
```

## Pipeline opérationnel

```bash
# État du binaire, des archives et du moteur configuré
scripts/pipeline_nhr.sh status

# Compilation puis tests
scripts/pipeline_nhr.sh build

# Sauvegarde SQLite
scripts/pipeline_nhr.sh backup

# Export DPO ou OFT
scripts/pipeline_nhr.sh export dpo

# Entraînement Soup ou LlamaFactory
ENGINE=soup scripts/pipeline_nhr.sh train soup
ENGINE=llamafactory scripts/pipeline_nhr.sh train llamafactory
```

La fonction `train` vérifie le nombre d'archives, nécessite l'outil externe
correspondant et, pour LlamaFactory, la configuration
`configs/oft_nhr.yaml`.

## Gouvernance et limites

- `CausalSymbioticEngine.execute_arbitrated_repair` vérifie une signature HMAC
  locale avant une réparation arbitrée.
- La clé actuellement utilisée par `symbiotic_core.py` est une clé locale de
  démonstration. Pour un déploiement réel, injecter une clé secrète gérée
  séparément et appliquer une rotation de clés.
- Le journal chaîné dans `audit_log` apporte une détection locale de
  modification, mais n'est pas une chaîne de confiance cryptographique externe.
- Les mécanismes de quarantaine et de retour arrière sont propres aux composants
  C11/Python fournis. Ils ne remplacent pas une revue humaine, une politique
  organisationnelle, une isolation réseau ni une sauvegarde fiable.
- Les affirmations de conformité sont documentées dans
  [`COMPLIANCE.md`](COMPLIANCE.md); elles ne constituent pas un avis juridique.

## Structure du dépôt

```text
noyau_harmonique.c          noyau C11 et anneau CRC32
test_resilience.sh          tests d'arbitrage, cache et rollback
csp_symbiotic/
  bridge_c11.py             pont subprocess vers le noyau C
  mcp_server.py             serveur MCP stdio et vérification Z3
  symbiotic_core.py         moteur causal SQLite/HMAC
  export_training_data.py   exports DPO/OFT masqués
  schema.sql                schéma SQLite initial
  assets/architecture.svg   schéma historique de l'architecture
scripts/pipeline_nhr.sh     opérations build, export, backup et serveur
COMPLIANCE.md               mesures de conformité déclarées
```

## Nettoyage

```bash
make clean
```

Cette commande supprime le binaire C11, sa variante sanitize et `memoire.db`.
Elle ne supprime pas les sauvegardes `miroir_ring_*.bin` ni les données exportées.

## Tests

```bash
make test
```

Le script vérifie notamment l'arbitrage, le cache, le retour arrière et
l'autoguérison de l'anneau miroir.

## Licence

Distribué sous licence MIT. Voir [`LICENSE`](LICENSE).
