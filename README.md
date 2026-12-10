# Noyau Harmonique Résilient (NHR)

![Tests & Résilience](https://shields.io)
![Licence](https://shields.io)
![Langage](https://shields.io)

**Noyau Harmonique Résilient (NHR)** est un moteur décisionnel expérimental ultra-léger écrit en **C11 pur** (sans allocation dynamique, empreinte fixe de **3 Ko en RAM**). Il est conçu pour encadrer l'autonomie logicielle par des règles mathématiques d'équité, de traçabilité et d'auto-guérison matérielle.

---

## Architecture & Principes Fondateurs

```text
[ Requête / Contexte ]
         │
         ▼
┌───────────────────────────────────────────────────────────┐
│ 1. MÉMOIRE FRACTALE & PATERNITÉ (FNV-1a 64 bits)           │
│    • Vérification de la signature d'origine               │
│    • Protection des règles fondatrices (INVIOLABLE)       │
└────────┬──────────────────────────────────────────┬───────┘
         │ (Hit local : 1 cycle)                    │ (Miss : inédit)
         ▼                                          ▼
┌────────────────────────┐              ┌───────────────────────────┐
│ Résolution immédiate   │              │ 2. ARBITRAGE ÉCONOMIQUE   │
│ • 0 token dépensé      │              │    Énergie vs Tokens IA   │
│ • Latence < 1 ms       │              │    • Validation budget    │
└────────┬───────────────┘              └───────────┬───────────────┘
         │                                          │
         ▼                                          ▼
┌───────────────────────────────────────────────────────────┐
│ 3. ANNEAU MIROIR & RÉTROSPECTIVE (CRC32 + 4 Générations)  │
│    • Auto-guérison en cas de coupure ou corruption        │
│    • Détection de boucle & retour arrière (--rollback)    │
└───────────────────────────────────────────────────────────┘
```

### Les 5 piliers techniques
1. **Causalité harmonique :** Évaluation proactive qui rejette les actions à somme nulle ($\Delta U < 0$) et prévient la saturation matérielle.
2. **Intériorité & Compaction fractale :** Table statique de 128 cellules (3 072 octets) fusionnant les expériences validées tout en verrouillant les invariants (`DRAPEAU_INVIOLABLE`).
3. **Paternité incontournable :** Chaque cellule est scellée par un hachage FNV-1a liant l'identifiant d'origine, le contexte et l'action. Toute altération invalide immédiatement la cellule.
4. **Auto-guérison & Rétrospective :** Sauvegarde circulaire sur 4 générations (`miroir_ring_0.bin` à `3.bin`) avec contrôle d'intégrité CRC32, mise en quarantaine des dérives et retour arrière (`--rollback`).
5. **Arbitrage économique (Énergie / Tokens) :** Agit comme un cache déterministe pour éviter de solliciter des modèles lourds sur des problèmes déjà résolus.

---

## Compilation & Banc d'essai automatisé

```bash
# Compiler le noyau et exécuter la suite de tests (coupure de courant, corruption, rollback)
clang -O2 -Wall -Wextra -std=c11 noyau_harmonique.c -o noyau_harmonique && ./test_resilience.sh
```

### Utilisation en ligne de commande (CLI)

| Commande | Rôle | Exemple de sortie JSON |
| :--- | :--- | :--- |
| `./noyau_harmonique --init` | Initialise l'anneau miroir et scelle l'invariant de base | `{"status":"initialized","generation":1}` |
| `./noyau_harmonique --learn "<ctx>" <act> <score>` | Enregistre et scelle une nouvelle règle validée | `{"learned":true,"generation":2}` |
| `./noyau_harmonique --query "<ctx>" <budget>` | Interroge la mémoire locale ou arbitre la dépense de tokens | `{"hit":true,"action":42,"latency_us":246}` |
| `./noyau_harmonique --rollback <recul>` | Restaure une génération saine antérieure (1 à 3) | `{"rollback":true,"generation":2}` |
| `./noyau_harmonique --status` | Affiche l'état actif et lance l'auto-guérison si besoin | `{"generation":2,"active":2,"inviolable":1}` |

---

## Prudence & Cadre d'utilisation
Ce projet est une **architecture de recherche et d'expérimentation** distribuée sous licence **MIT** (Copyright 2026 Bruno C.). Il propose des garde-fous mathématiques pour la régulation de ressources et la résilience logicielle, sans se substituer au discernement ni à la responsabilité humaine.
