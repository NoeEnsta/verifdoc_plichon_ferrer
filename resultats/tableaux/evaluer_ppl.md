## Perplexité par modèle et catégorie de texte (log naturel)

| modèle | catégorie | tokens | NLL moy. (nats/token) | perplexité |
|---|---|---|---|---|
| HuggingFaceTB/SmolLM2-135M | code_toolz | 6132 | 1.426 | 4.161 |
| HuggingFaceTB/SmolLM2-135M | docstrings_toolz | 6132 | 1.758 | 5.802 |
| HuggingFaceTB/SmolLM2-135M | francais_verne | 6132 | 3.159 | 23.554 |

## Le modèle préfère-t-il le vrai nom d'API au nom inventé ?

| modèle | paires | taux vrai > inventé |
|---|---|---|
| HuggingFaceTB/SmolLM2-135M | 27 | 0.556 |
