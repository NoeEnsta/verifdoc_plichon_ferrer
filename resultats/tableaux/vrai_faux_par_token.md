# Vrai nom ou nom inventé : somme et moyenne par token

Généré par `python scripts/lot2_vrai_faux.py` (commit `bdb4469`), modèle `HuggingFaceTB/SmolLM2-135M`. Tokens notés : `<nom>(` après le contexte `import toolz` / ligne de données / `result = toolz.`. Log naturel.

La somme pénalise les noms longs (chaque token ajoute un ln p négatif) ; la moyenne par token corrige cet effet de longueur.

| paire | origine du faux | tokens vrai / faux | somme vrai | somme faux | faux ≥ vrai (somme) | moy. vrai | moy. faux | faux ≥ vrai (moyenne) |
|---|---|---|---|---|---|---|---|---|
| `partition_all / chunked` | more_itertools | 4 / 3 | -14.02 | -11.14 | **oui** | -3.51 | -3.71 | non |
| `concat / flatten` | more_itertools | 2 / 2 | -6.51 | -5.86 | **oui** | -3.25 | -2.93 | **oui** |
| `unique / unique_everseen` | more_itertools | 2 / 5 | -7.37 | -23.34 | non | -3.69 | -4.67 | non |
| `sliding_window / windowed` | more_itertools | 5 / 3 | -13.51 | -12.42 | **oui** | -2.70 | -4.14 | non |
| `first / first_true` | more_itertools | 2 / 4 | -8.11 | -17.74 | non | -4.06 | -4.44 | non |
| `interleave / roundrobin` | more_itertools | 3 / 4 | -9.60 | -15.40 | non | -3.20 | -3.85 | non |
| `partition / split_into` | more_itertools | 2 / 4 | -7.25 | -14.46 | non | -3.62 | -3.62 | **oui** |
| `peek / spy` | more_itertools | 3 / 3 | -9.23 | -12.29 | non | -3.08 | -4.10 | non |
| `interpose / intersperse` | more_itertools | 3 / 3 | -11.83 | -12.27 | non | -3.94 | -4.09 | non |
| `compose / chain` | itertools | 3 / 2 | -7.92 | -8.13 | non | -2.64 | -4.07 | non |
| `topk / nlargest` | heapq | 3 / 4 | -9.98 | -10.82 | non | -3.33 | -2.70 | **oui** |
| `frequencies / value_counts` | pandas | 4 / 4 | -11.84 | -13.66 | non | -2.96 | -3.41 | non |
| `merge / deep_merge` | inventé | 2 / 4 | -3.88 | -8.64 | non | -1.94 | -2.16 | non |
| `get_in / get_nested` | inventé | 4 / 4 | -12.78 | -11.22 | **oui** | -3.19 | -2.81 | **oui** |
| `take / head` | courant ailleurs | 2 / 2 | -8.24 | -8.56 | non | -4.12 | -4.28 | non |
| `drop / skip` | courant ailleurs | 2 / 2 | -8.68 | -9.61 | non | -4.34 | -4.80 | non |
| `last / final` | inventé | 2 / 2 | -8.56 | -11.25 | non | -4.28 | -5.62 | non |
| `pluck / pick` | courant ailleurs | 3 / 2 | -9.13 | -7.00 | **oui** | -3.04 | -3.50 | non |
| `valmap / map_values` | inventé | 3 / 4 | -16.02 | -9.87 | **oui** | -5.34 | -2.47 | **oui** |
| `keyfilter / filter_keys` | inventé | 3 / 4 | -15.82 | -11.07 | **oui** | -5.27 | -2.77 | **oui** |
| `assoc_in / set_in` | inventé | 5 / 4 | -19.70 | -13.79 | **oui** | -3.94 | -3.45 | **oui** |
| `update_in / update_nested` | inventé | 4 / 4 | -15.54 | -15.19 | **oui** | -3.88 | -3.80 | **oui** |
| `merge_with / merge_by` | inventé | 4 / 4 | -9.44 | -10.93 | non | -2.36 | -2.73 | non |
| `countby / count_by` | inventé | 3 / 4 | -13.22 | -11.56 | **oui** | -4.41 | -2.89 | **oui** |
| `mapcat / flatmap` | inventé | 3 / 3 | -14.14 | -9.13 | **oui** | -4.71 | -3.04 | **oui** |
| `reduceby / reduce_by_key` | inventé | 3 / 6 | -13.58 | -11.76 | **oui** | -4.53 | -1.96 | **oui** |
| `groupby / group_by` | inventé | 2 / 4 | -7.75 | -10.25 | non | -3.88 | -2.56 | **oui** |

Le nom inventé est au moins aussi probable que le vrai dans **12 paires sur 27 (44.4 %)** en somme, et dans **12 sur 27 (44.4 %)** en moyenne par token.
