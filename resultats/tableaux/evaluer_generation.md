## Génération (bibliothèque : toolz)

| config | n | citations valides | symboles existants | nb symboles | refus justes | faux refus | exactitude (humaine) | latence méd. (s) | p95 (s) |
|---|---|---|---|---|---|---|---|---|---|
| doc_entiere | 40 | 0.471 | 0.750 | 20 | 0.571 | 0.061 | 0.600 (10 jugées) | 1.735 | 3.317 |
| rag_top5 | 40 | 0.305 | 0.947 | 19 | 0.857 | 0.242 | 0.600 (10 jugées) | 0.837 | 1.391 |
| sans_rag | 40 | 0.000 | 0.750 | 16 | 0.000 | 0.091 | 0.200 (10 jugées) | 1.564 | 2.188 |

## Symboles inventés (API qui n'existe pas)

| config | qid | symbole |
|---|---|---|
| doc_entiere | Q23 | toolz.mean |
| doc_entiere | Q24 | toolz.line_number |
| doc_entiere | Q24 | toolz.rest |
| doc_entiere | Q38 | toolz.find |
| doc_entiere | Q39 | toolz.sortby |
| rag_top5 | Q30 | toolz.n |
| sans_rag | Q03 | toolz.functoolspartial |
| sans_rag | Q05 | toolz.slip |
| sans_rag | Q22 | toolz.frequency |
| sans_rag | Q23 | toolz.mean |
