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

## Textes de la mesure de perplexité (`data/ppl/`, lot 2, préparés par `python scripts/lot2_ppl_textes.py`)

| Fichier | Origine | Licence |
|---|---|---|
| `ppl/docstrings_toolz.txt` | Docstrings complètes (prose et exemples `>>>`) des 81 symboles de `corpus/toolz.jsonl`, dans l'ordre du corpus ; 34 299 caractères, 12 059 tokens SmolLM2 | BSD-3-Clause (toolz) |
| `ppl/code_toolz.txt` | Code source des modules de `toolz` 1.2.0 installé (`toolz/*.py` sauf `_version.py`), docstrings et commentaires retirés avec `ast` ; 52 987 caractères, 15 129 tokens SmolLM2 | BSD-3-Clause (toolz) |
| `ppl/francais_verne.txt` | Jules Verne, *Le Tour du monde en quatre-vingts jours* (1873), Projet Gutenberg n° 800 (https://www.gutenberg.org/ebooks/800, téléchargé le 10/12/2026) ; en-tête et licence Gutenberg retirés, paragraphes recollés, 40 000 premiers caractères à partir du chapitre I ; 39 788 caractères, 14 582 tokens SmolLM2 | Domaine public |
