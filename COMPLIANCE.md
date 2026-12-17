# Conformité & Gouvernance — Noyau Harmonique Résilient (NHR)

Ce document décrit les mesures techniques mises en place dans **`noyau-harmonique-resilient`** pour anticiper la **Loi 25 (Québec)** et l'**EU AI Act (2026–2027)**.

* **Loi 25 (Art. 12.1 & 14) :** Supervision humaine obligatoire, traçabilité des décisions dans `evolution_archive` (SQLite WAL) et anonymisation automatique **PII** (`scrub_pii`) avant tout export JSONL pour le *fine-tuning* (Soup / LlamaFactory OFT).
* **EU AI Act (Art. 12, 14 & 50) :** Retour arrière déterministe en C11 (`--rollback`), vérification formelle Z3 avec justification lisible et empreinte SHA-256 des jeux d'entraînement exportés.
