# Recherche : 2 découpages x 3 méthodes

Modèle dense : `intfloat/multilingual-e5-small` (préfixes `query: ` / `passage: `) ; BM25 k1 = 1,5, b = 0,75 ; RRF k = 60 ; 10 passages par question. Les 7 questions `inexistant` n'ont pas de preuve et ne comptent pas.

| découpage | passages | longueur médiane (car.) | longueur max |
|---|---|---|---|
| symbole | 90 | 336 | 1100 |
| fenetre | 267 | 200 | 200 |

## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| fenetre_bm25 | 33 | 0.424 | 0.697 | 0.727 | 0.497 |
| fenetre_dense | 33 | 0.364 | 0.515 | 0.545 | 0.422 |
| fenetre_rrf | 33 | 0.394 | 0.697 | 0.788 | 0.513 |
| symbole_bm25 | 33 | 0.667 | 0.818 | 0.879 | 0.722 |
| symbole_dense | 33 | 0.424 | 0.758 | 0.909 | 0.560 |
| symbole_rrf | 33 | 0.667 | 0.879 | 0.879 | 0.759 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| fenetre_bm25 | 1.000 | 0.857 | 0.833 | 0.857 | 0.000 |
| fenetre_dense | 1.000 | 0.714 | 0.500 | 0.429 | 0.000 |
| fenetre_rrf | 1.000 | 0.857 | 0.833 | 0.571 | 0.286 |
| symbole_bm25 | 1.000 | 1.000 | 1.000 | 1.000 | 0.143 |
| symbole_dense | 1.000 | 1.000 | 0.500 | 1.000 | 0.286 |
| symbole_rrf | 1.000 | 1.000 | 1.000 | 1.000 | 0.429 |
