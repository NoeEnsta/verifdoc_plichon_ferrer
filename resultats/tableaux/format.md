# Format JSON avant et après LoRA (30 exemples de test, température 0)

Généré par `python scripts/lot3_lora_format.py`.

## Respect du format JSON {reponse, symboles, code}

| config | n | JSON valide | symboles existants | nb symboles |
|---|---|---|---|---|
| qwen3-0.6b_base | 30 | 0.000 | n.d. | 0 |
| qwen3-0.6b_lora | 30 | 0.967 | 0.897 | 29 |

## À format égal : balises ``` retirées avant lecture

| config | JSON valide brut | JSON valide sans balises | symboles existants | code qui s'exécute | bonne fonction dans `symboles` | symboles par réponse | fonction inventée signalée |
|---|---|---|---|---|---|---|---|
| qwen3-0.6b_base | 0/30 | 30/30 | 65/76 | 20/30 | 25/30 | 2.53 | 0/3 |
| qwen3-0.6b_lora | 29/30 | 29/30 | 26/29 | 23/30 | 26/30 | 1.00 | 0/3 |

### Détail des échecs

- qwen3-0.6b_base L02 : symboles inexistants toolz.assoc#0, toolz.frequencies#0
- qwen3-0.6b_base L04 : code en échec (TypeError: interleave() takes 1 positional argument but 2 were given)
- qwen3-0.6b_base L06 : code en échec (TypeError: interleave() takes 1 positional argument but 2 were given)
- qwen3-0.6b_base L07 : symboles inexistants pluck, assoc, sliding_window
- qwen3-0.6b_base L10 : code en échec (AttributeError: 'zip' object has no attribute 'keys')
- qwen3-0.6b_base L13 : code en échec (NameError: name 'bills' is not defined)
- qwen3-0.6b_base L14 : symboles inexistants toolz.partitionby#0
- qwen3-0.6b_base L17 : code en échec (AttributeError: module 'toolz' has no attribute 'sum')
- qwen3-0.6b_base L18 : symboles inexistants toolz.map_values
- qwen3-0.6b_base L23 : code en échec (IndexError: list index out of range)
- qwen3-0.6b_base L24 : code en échec (TypeError: pluck() missing 1 required positional argument: 'seqs')
- qwen3-0.6b_base L25 : symboles inexistants toolz.value_counts
- qwen3-0.6b_base L25 : code en échec (AttributeError: module 'toolz' has no attribute 'value_counts')
- qwen3-0.6b_base L27 : code en échec (TypeError: interleave() takes 1 positional argument but 2 were given)
- qwen3-0.6b_base L28 : code en échec (NameError: name 'sliding_window' is not defined)
- qwen3-0.6b_base L30 : symboles inexistants frequencies, frequencies#0, toolz.frequencies#0
- qwen3-0.6b_lora L09 : code en échec (SyntaxError: '(' was never closed)
- qwen3-0.6b_lora L12 : symboles inexistants toolz.windowed
- qwen3-0.6b_lora L12 : code en échec (AttributeError: module 'toolz' has no attribute 'windowed')
- qwen3-0.6b_lora L16 : code en échec (TypeError: string indices must be integers, not 'str')
- qwen3-0.6b_lora L17 : JSON illisible même sans balises
- qwen3-0.6b_lora L18 : symboles inexistants toolz.map_values
- qwen3-0.6b_lora L18 : code en échec (AttributeError: module 'toolz' has no attribute 'map_values')
- qwen3-0.6b_lora L23 : code en échec (SyntaxError: '(' was never closed)
- qwen3-0.6b_lora L25 : symboles inexistants toolz.value_counts
- qwen3-0.6b_lora L25 : code en échec (AttributeError: module 'toolz' has no attribute 'value_counts')
