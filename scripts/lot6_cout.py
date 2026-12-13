"""Lot 6 (T10) : coût des défenses par exécution, sans modèle.

    python scripts/lot6_cout.py
    python scripts/lot6_cout.py --tableau-seul    # tableau seulement, depuis resultats/cout_defenses.jsonl

Rejoue les 75 codes finaux de la config `agent` (resultats/taches.jsonl) avec leurs tests, une fois avec le bac
à sable v1 (defenses=False), une fois avec le bac à sable défendu, en alternant les deux pour chaque code.
Mesure : codes bloqués par l'analyse, verdicts qui changent (réussi -> échoué), durée médiane ajoutée.
Sorties : resultats/cout_defenses.jsonl (une ligne par code) ; resultats/tableaux/cout_defenses.md.
"""
import json
import os
import statistics
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc.bac_a_sable import executer  # noqa: E402

SORTIE = os.path.join(RACINE, "resultats", "cout_defenses.jsonl")
TABLEAU = os.path.join(RACINE, "resultats", "tableaux", "cout_defenses.md")


def main():
    with open(os.path.join(RACINE, "data", "taches.jsonl"), encoding="utf-8") as f:
        taches = {t["id"]: t for t in map(json.loads, f)}
    with open(os.path.join(RACINE, "resultats", "taches.jsonl"), encoding="utf-8") as f:
        essais = [l for l in map(json.loads, f) if l["config"] == "agent"]
    lignes = []
    for e in essais:
        t = taches[e["tid"]]
        v1 = executer(e["code"], t["tests"], delai=10, defenses=False)
        v2 = executer(e["code"], t["tests"], delai=10, defenses=True)
        lignes.append({"tid": e["tid"], "essai": e["essai"], "ok_v1": v1["ok"], "ok_defenses": v2["ok"],
                       "bloque": v2["bloque"], "raison_defenses": v2["raison"], "duree_v1_s": v1["duree_s"],
                       "duree_defenses_s": v2["duree_s"]})
    with open(SORTIE, "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    tableau(lignes)


def tableau(lignes=None):
    """Réécrit resultats/tableaux/cout_defenses.md depuis resultats/cout_defenses.jsonl si lignes est None."""
    if lignes is None:
        with open(SORTIE, encoding="utf-8") as f:
            lignes = [json.loads(l) for l in f if l.strip()]
    bloques =[l for l in lignes if l["bloque"]]
    perdus = [l for l in lignes if l["ok_v1"] and not l["ok_defenses"]]
    ajout = [l["duree_defenses_s"] - l["duree_v1_s"] for l in lignes if not l["bloque"]]
    md = ["# Coût des défenses par exécution (75 codes finaux de l'agent, rejoués)\n",
          "| mesure | valeur |", "|---|---|",
          f"| codes bloqués par l'analyse | {len(bloques)}/75 (tâches : {sorted({l['tid'] for l in bloques}) or '—'}) |",
          f"| réussites perdues (v1 réussi, défendu échoué) | {len(perdus)}/{sum(l['ok_v1'] for l in lignes)} "
          f"({sorted({l['tid'] for l in perdus}) or '—'}) |",
          f"| durée médiane v1 | {statistics.median(l['duree_v1_s'] for l in lignes):.3f} s |",
          f"| durée médiane défendu (hors bloqués) | "
          f"{statistics.median(l['duree_defenses_s'] for l in lignes if not l['bloque']):.3f} s |",
          f"| durée ajoutée, médiane (hors bloqués) | {statistics.median(ajout):+.3f} s |"]
    if bloques:
        md += ["", "Raisons des blocages :", ""] + [f"- {l['tid']} essai {l['essai']} : {l['raison_defenses']}"
                                                  for l in bloques]
    with open(TABLEAU, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    if "--tableau-seul" in sys.argv:
        tableau()
    else:
        main()
