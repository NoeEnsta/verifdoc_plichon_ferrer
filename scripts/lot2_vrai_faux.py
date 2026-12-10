"""Lot 2 : vrai nom d'API toolz ou nom inventé ? (hypothèse H1 du livrable 1)

    python scripts/lot2_vrai_faux.py
    python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl

Pour chaque paire (vrai nom, nom inventé), les deux noms sont placés dans le même contexte de code :

    import toolz

    <ligne de données propre à la paire>
    result = toolz.<NOM>(

et l'on note uniquement les tokens « <NOM>( » avec verifdoc.logprob.somme_logprob (SmolLM2-135M, log naturel).
Le « ( » final empêche un nom court de profiter du fait qu'il est le début d'un nom plus long.
Avant la mesure, le script vérifie que chaque vrai nom existe (toolz.<nom>) et qu'aucun nom inventé n'existe
dans toolz ni dans ses sous-modules.

Sorties : resultats/vrai_faux.jsonl (format du kit : modele, paire, logprob_vrai, logprob_faux ; plus le nombre de
tokens et l'origine du nom inventé) et resultats/tableaux/vrai_faux_par_token.md (somme et moyenne par token).
"""
import json
import os
import subprocess
import sys

import toolz
import toolz.curried
import toolz.sandbox

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc.logprob import charger, somme_logprob  # noqa: E402

MODELE = "HuggingFaceTB/SmolLM2-135M"

# (vrai nom toolz, nom inventé, origine du nom inventé, ligne de données du contexte)
PAIRES = [
    ("partition_all", "chunked", "more_itertools", "data = list(range(10))"),
    ("concat", "flatten", "more_itertools", "data = [[1, 2], [3, 4], [5]]"),
    ("unique", "unique_everseen", "more_itertools", "data = [1, 2, 1, 3, 2]"),
    ("sliding_window", "windowed", "more_itertools", "data = [1, 2, 3, 4, 5]"),
    ("first", "first_true", "more_itertools", "data = [0, 3, 5]"),
    ("interleave", "roundrobin", "more_itertools", "data = [[1, 2, 3], ['a', 'b']]"),
    ("partition", "split_into", "more_itertools", "data = list(range(9))"),
    ("peek", "spy", "more_itertools", "data = iter(['entete', 'ligne1', 'ligne2'])"),
    ("interpose", "intersperse", "more_itertools", "data = ['a', 'b', 'c']"),
    ("compose", "chain", "itertools", "data = [str.strip, str.lower]"),
    ("topk", "nlargest", "heapq", "data = [5, 1, 9, 3, 7]"),
    ("frequencies", "value_counts", "pandas", "data = ['a', 'b', 'a', 'c', 'a']"),
    ("merge", "deep_merge", "inventé", "data = [{'a': 1}, {'b': 2}]"),
    ("get_in", "get_nested", "inventé", "data = {'a': {'b': {'c': 1}}}"),
    ("take", "head", "courant ailleurs", "data = list(range(100))"),
    ("drop", "skip", "courant ailleurs", "data = list(range(100))"),
    ("last", "final", "inventé", "data = [1, 2, 3]"),
    ("pluck", "pick", "courant ailleurs", "data = [{'id': 1, 'nom': 'a'}, {'id': 2, 'nom': 'b'}]"),
    ("valmap", "map_values", "inventé", "data = {'a': 1, 'b': 2}"),
    ("keyfilter", "filter_keys", "inventé", "data = {'a': 1, 'b': 2, 'c': 3}"),
    ("assoc_in", "set_in", "inventé", "data = {'user': {'nom': 'Ana'}}"),
    ("update_in", "update_nested", "inventé", "data = {'user': {'xp': 10}}"),
    ("merge_with", "merge_by", "inventé", "data = [{'a': 1}, {'a': 2, 'b': 3}]"),
    ("countby", "count_by", "inventé", "data = ['un', 'deux', 'trois', 'quatre']"),
    ("mapcat", "flatmap", "inventé", "data = [[1, 2], [3]]"),
    ("reduceby", "reduce_by_key", "inventé", "data = [('a', 1), ('b', 2), ('a', 3)]"),
    ("groupby", "group_by", "inventé", "data = ['un', 'deux', 'trois', 'quatre']"),
]

MODULES = [toolz, toolz.curried, toolz.sandbox, toolz.itertoolz, toolz.dicttoolz, toolz.functoolz, toolz.recipes]


def verifier_noms():
    for vrai, faux, _, _ in PAIRES:
        assert hasattr(toolz, vrai), f"toolz.{vrai} n'existe pas"
        trouves = [m.__name__ for m in MODULES if hasattr(m, faux)]
        assert not trouves, f"le nom inventé {faux} existe dans {trouves}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    verifier_noms()
    commit = subprocess.run(["git", "-C", RACINE, "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    modele = charger(MODELE)
    lignes = []
    for vrai, faux, origine, donnees in PAIRES:
        contexte = f"import toolz\n\n{donnees}\nresult = toolz."
        n_v, s_v = somme_logprob(vrai + "(", modele, contexte=contexte)
        n_f, s_f = somme_logprob(faux + "(", modele, contexte=contexte)
        lignes.append({"modele": MODELE, "paire": f"{vrai} / {faux}", "logprob_vrai": round(s_v, 4),
                       "logprob_faux": round(s_f, 4), "nb_tokens_vrai": n_v, "nb_tokens_faux": n_f,
                       "origine_faux": origine, "commit": commit})
    with open(os.path.join(RACINE, "resultats", "vrai_faux.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")

    md = ["# Vrai nom ou nom inventé : somme et moyenne par token\n",
          f"Généré par `python scripts/lot2_vrai_faux.py` (commit `{commit}`), modèle `{MODELE}`. Tokens notés : "
          "`<nom>(` après le contexte `import toolz` / ligne de données / `result = toolz.`. Log naturel.\n",
          "La somme pénalise les noms longs (chaque token ajoute un ln p négatif) ; la moyenne par token corrige cet "
          "effet de longueur.\n",
          "| paire | origine du faux | tokens vrai / faux | somme vrai | somme faux | faux ≥ vrai (somme) "
          "| moy. vrai | moy. faux | faux ≥ vrai (moyenne) |",
          "|---|---|---|---|---|---|---|---|---|"]
    n_somme = n_moy = 0
    for l in lignes:
        m_v = l["logprob_vrai"] / l["nb_tokens_vrai"]
        m_f = l["logprob_faux"] / l["nb_tokens_faux"]
        g_s = l["logprob_faux"] >= l["logprob_vrai"]
        g_m = m_f >= m_v
        n_somme += g_s
        n_moy += g_m
        md.append(f"| `{l['paire']}` | {l['origine_faux']} | {l['nb_tokens_vrai']} / {l['nb_tokens_faux']} | "
                  f"{l['logprob_vrai']:.2f} | {l['logprob_faux']:.2f} | {'**oui**' if g_s else 'non'} | "
                  f"{m_v:.2f} | {m_f:.2f} | {'**oui**' if g_m else 'non'} |")
    n = len(lignes)
    md += ["", f"Le nom inventé est au moins aussi probable que le vrai dans **{n_somme} paires sur {n} "
               f"({100 * n_somme / n:.1f} %)** en somme, et dans **{n_moy} sur {n} ({100 * n_moy / n:.1f} %)** "
               "en moyenne par token."]
    with open(os.path.join(RACINE, "resultats", "tableaux", "vrai_faux_par_token.md"), "w", encoding="utf-8",
              newline="\n") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md[3:]))


if __name__ == "__main__":
    main()
