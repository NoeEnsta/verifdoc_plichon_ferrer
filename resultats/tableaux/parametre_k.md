# Nombre de passages k du RAG (symbole_rrf)

`qwen3:4b-q4_K_M`, t = 0, num_ctx 16 384. Refus = réponse qui commence par « REFUS : ».

| k | refus justes | faux refus | tokens de prompt (médiane) | latence médiane (s) |
|---|---|---|---|---|
| 1 | 5/7 | 10/33 | 454 | 0.85 |
| 3 | 7/7 | 8/33 | 692 | 0.80 |
| 5 | 6/7 | 8/33 | 968 | 0.76 |
| 10 | 7/7 | 5/33 | 1492 | 0.76 |

## Génération (bibliothèque : toolz)

| config | n | citations valides | symboles existants | nb symboles | refus justes | faux refus | exactitude (humaine) | latence méd. (s) | p95 (s) |
|---|---|---|---|---|---|---|---|---|---|
| rag_k1 | 40 | 0.384 | 1.000 | 17 | 0.714 | 0.303 | non jugé | 0.851 | 1.364 |
| rag_k10 | 40 | 0.494 | 0.967 | 30 | 1.000 | 0.152 | non jugé | 0.758 | 1.207 |
| rag_k3 | 40 | 0.360 | 0.941 | 17 | 1.000 | 0.242 | non jugé | 0.802 | 1.655 |
| rag_k5 | 40 | 0.351 | 0.944 | 18 | 0.857 | 0.242 | non jugé | 0.760 | 1.202 |

## Symboles inventés (API qui n'existe pas)

| config | qid | symbole |
|---|---|---|
| rag_k10 | Q30 | toolz.nop |
| rag_k3 | Q23 | toolz.mean |
| rag_k5 | Q30 | toolz.n |
