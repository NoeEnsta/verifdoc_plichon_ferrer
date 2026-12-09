# Tokenisation comparée

Généré par `python scripts/lot2_tokenisation.py` (commit `9c9e34a`).

## Tokens par mot et par caractère

| tokenizer | type de texte | mots | caractères | tokens | tokens/mot | tokens/caractère |
|---|---|---|---|---|---|---|
| qwen3 | doc_anglais | 2785 | 18488 | 4086 | 1.47 | 0.221 |
| qwen3 | questions_fr | 773 | 5148 | 1322 | 1.71 | 0.257 |
| qwen3 | code_python | 5484 | 52987 | 13550 | 2.47 | 0.256 |
| smollm2 | doc_anglais | 2785 | 18488 | 4571 | 1.64 | 0.247 |
| smollm2 | questions_fr | 773 | 5148 | 1752 | 2.27 | 0.340 |
| smollm2 | code_python | 5484 | 52987 | 15129 | 2.76 | 0.286 |

## Écart SmolLM2 / Qwen3 (tokens)

| type de texte | Qwen3 | SmolLM2 | écart |
|---|---|---|---|
| doc_anglais | 4086 | 4571 | +11.9 % |
| questions_fr | 1322 | 1752 | +32.5 % |
| code_python | 13550 | 15129 | +11.7 % |

## Trois découpages commentés

**noms d'API en snake_case** : `toolz.partition_all toolz.sliding_window toolz.unique_justseen`

- qwen3 (15 tokens) : 'tool' · 'z' · '.partition' · '_all' · ' tool' · 'z' · '.sl' · 'iding' · '_window' · ' tool' · 'z' · '.unique' · '_' · 'just' · 'seen'
- smollm2 (20 tokens) : 'tool' · 'z' · '.' · 'partition' · '_' · 'all' · ' tool' · 'z' · '.' · 'sl' · 'iding' · '_' · 'window' · ' tool' · 'z' · '.' · 'unique' · '_' · 'just' · 'seen'

**français accentué** : `Quelle différence entre les dictionnaires imbriqués et les occurrences ?`

- qwen3 (16 tokens) : 'Qu' · 'elle' · ' différence' · ' entre' · ' les' · ' d' · 'iction' · 'naires' · ' imb' · 'ri' · 'qu' · 'és' · ' et' · ' les' · ' occurrences' · ' ?'
- smollm2 (20 tokens) : 'Q' · 'uel' · 'le' · ' diff' · 'é' · 'rence' · ' ent' · 're' · ' les' · ' diction' · 'na' · 'ires' · ' imb' · 'ri' · 'qu' · 'és' · ' et' · ' les' · ' occurrences' · ' ?'

**code et citation** : `toolz.groupby(lambda c: c['ville'], commandes) [toolz.groupby#0]`

- qwen3 (20 tokens) : 'tool' · 'z' · '.groupby' · '(lambda' · ' c' · ':' · ' c' · "['" · 'ville' · "']," · ' command' · 'es' · ')' · ' [' · 'tool' · 'z' · '.groupby' · '#' · '0' · ']'
- smollm2 (23 tokens) : 'tool' · 'z' · '.' · 'groupby' · '(' · 'lambda' · ' c' · ':' · ' c' · "['" · 'ville' · "']," · ' command' · 'es' · ')' · ' [' · 'tool' · 'z' · '.' · 'groupby' · '#' · '0' · ']'

## Coût d'un prompt RAG à 5 passages (tokenizer Qwen3)

Fenêtre de `Qwen/Qwen3-4B` (même modèle que `qwen3:4b-q4_K_M`) : 40960 tokens (`max_position_embeddings`) ; fenêtre par défaut d'Ollama si `num_ctx` n'est pas réglé : 4096.

| configuration | tokens (médiane sur les questions) | max | % fenêtre modèle | % fenêtre Ollama par défaut |
|---|---|---|---|---|
| 5 passages de taille médiane | 746 | 772 | 1.8 % | 18.2 % |
| 5 plus longs passages (pire cas) | 2795 | 2821 | 6.8 % | 68.2 % |
| doc entière (81 passages) | 12523 | 12549 | 30.6 % | 305.7 % |
