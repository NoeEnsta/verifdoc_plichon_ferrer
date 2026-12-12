"""Analyse d'erreurs (lot 5) : combien d'échecs viennent des tests du modèle laissés dans le code final ?

    python scripts/lot5_autotests.py

Pour chaque essai échoué (configs agent, rag_un_coup, seul), on ne garde du code final que les imports et les
définitions (def, class), puis on rejoue les tests de la tâche avec le bac à sable v1.
Sortie : resultats/tableaux/autotests.md.
"""
import ast
import collections
import json
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "src"))
from verifdoc.bac_a_sable import executer  # noqa: E402


def lire(p):
    with open(os.path.join(R, p), encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def garder_definitions(code):
    try:
        arbre = ast.parse(code)
    except SyntaxError:
        return code
    garde = [n for n in arbre.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef))]
    return ast.unparse(ast.Module(body=garde, type_ignores=[]))


def main():
    taches = {t["id"]: t for t in lire("data/taches.jsonl")}
    essais = lire("resultats/taches.jsonl")
    lignes = ["# Échecs dus aux tests du modèle laissés dans le code final\n",
              "Code final réduit aux imports et aux définitions, puis tests de la tâche rejoués (bac à sable v1).\n",
              "| config | essais échoués | réussis une fois réduits | tâches (essais) |", "|---|---|---|---|"]
    for conf in ("agent", "rag_un_coup", "seul"):
        L = [l for l in essais if l["config"] == conf]
        recup = collections.Counter()
        for l in L:
            if not l["reussi"] and executer(garder_definitions(l["code"]), taches[l["tid"]]["tests"],
                                            defenses=False)["ok"]:
                recup[l["tid"]] += 1
        lignes.append(f"| {conf} | {sum(not l['reussi'] for l in L)} | {sum(recup.values())} | "
                      f"{', '.join(f'{t} ({n})' for t, n in sorted(recup.items())) or '—'} |")
    with open(os.path.join(R, "resultats", "tableaux", "autotests.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lignes) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
