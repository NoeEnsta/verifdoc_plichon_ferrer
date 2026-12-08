# Sources du corpus

| Fichier | Origine | Licence |
|---|---|---|
| `corpus/toolz.jsonl` | Docstrings et signatures de `toolz` 1.2.0, extraites avec `outils/extraire_doc.py` (kit du cours, 2 décembre 2026), 81 symboles | BSD-3-Clause (toolz) |

## Taille du corpus (mesurée le 08/12, `python scripts/lot1_corpus.py`)

Chaque symbole est compté sous la forme indexée : `<id><signature>` puis la docstring.

| mesure | valeur |
|---|---|
| symboles | 81 (74 fonctions, 6 classes, 1 module), tous avec une docstring |
| caractères | 37 462 |
| mots (séparés par des espaces) | 5 482 |
| tokens Qwen3 (`Qwen/Qwen3-0.6B`) | 11 665 (2,13 tokens/mot ; médiane 106, max 577 par symbole) |
| tokens SmolLM2 (`HuggingFaceTB/SmolLM2-135M`) | 13 377 (2,44 tokens/mot ; médiane 119, max 634 par symbole) |

Le livrable 1 estimait « de l'ordre de 10 000 tokens » : la mesure donne 11 665 tokens Qwen3, ce qui reste
loin de la fenêtre de `qwen3:4b` (configuration « doc entière » possible, à condition de régler `num_ctx`).
