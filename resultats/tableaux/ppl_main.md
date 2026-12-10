# Perplexité refaite à la main sur 3 tokens

Généré par `python scripts/lot2_ppl.py` (commit `5c7a0fa`), modèle `HuggingFaceTB/SmolLM2-135M`.

Phrase : « Partition sequence into tuples of length n » (première ligne de la doc de `toolz.partition`). Découpage SmolLM2 : `Part` · `ition` · ` sequence` · ` into` · ` tuples` · ` of` · ` length` · ` n`. On refait la perplexité sur les 3 tokens ` sequence`, ` into`, ` tuples`.

## 1. Dans le texte mesuré (catégorie `docstrings_toolz`)

Comme dans la mesure, le modèle voit les 255 tokens qui précèdent la phrase dans `data/ppl/docstrings_toolz.txt` (la fin de la doc du symbole précédent).

| token prédit | fin du contexte | p(token \| contexte) | ln p |
|---|---|---|---|
| ` sequence` | « …5]⏎⏎Partition » | 0.0031 | -5.7690 |
| ` into` | « …]⏎⏎Partition sequence » | 0.1267 | -2.0659 |
| ` tuples` | « …⏎⏎Partition sequence into » | 0.0018 | -6.3423 |

- somme des ln p = (-5.7690) + (-2.0659) + (-6.3423) = -14.1772
- NLL moyenne = −(-14.1772) / 3 = 4.7257 nats par token
- perplexité = exp(4.7257) = **112.81**
- vérification : (p1 × p2 × p3)^(−1/3) = (6.9648e-07)^(−1/3) = 112.81

## 2. Sans contexte (phrase seule après le token de début), pour comparaison

| token prédit | fin du contexte | p(token \| contexte) | ln p |
|---|---|---|---|
| ` sequence` | « …Partition » | 0.0001 | -8.8988 |
| ` into` | « …Partition sequence » | 0.0001 | -9.0840 |
| ` tuples` | « …Partition sequence into » | 0.0002 | -8.4622 |

- somme des ln p = (-8.8988) + (-9.0840) + (-8.4622) = -26.4450
- NLL moyenne = −(-26.4450) / 3 = 8.8150 nats par token
- perplexité = exp(8.8150) = **6734.53**
- vérification : (p1 × p2 × p3)^(−1/3) = (3.2740e-12)^(−1/3) = 6734.53

Sans contexte, rien n'annonce une docstring : le modèle ne peut pas deviner ` sequence` après « Partition ». C'est pourquoi la mesure utilise des fenêtres de 512 tokens, où chaque token est prédit avec beaucoup de contexte.
