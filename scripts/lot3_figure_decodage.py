"""Figure du lot 3 : pass@1 et pass@5 selon la température (configs seul_tX.X de resultats/taches.jsonl).

    python scripts/lot3_figure_decodage.py        -> resultats/figures/decodage.png

Les valeurs sont calculées avec l'estimateur pass_at_k d'evaluer.py (même chiffres que
`python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5`, à condition que le
rejeu ne signale aucun désaccord avec le champ `reussi`).
"""
import json
import os
import re
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from evaluer import pass_at_k  # noqa: E402


def main():
    par = defaultdict(lambda: defaultdict(list))
    with open(os.path.join(RACINE, "resultats", "taches.jsonl"), encoding="utf-8") as f:
        for l in f:
            if l.strip():
                r = json.loads(l)
                m = re.fullmatch(r"seul_t(\d+\.\d+)", r["config"])
                if m:
                    par[float(m.group(1))][r["tid"]].append(bool(r["reussi"]))
    temps = sorted(par)
    courbes = {}
    for k in (1, 5):
        courbes[k] = []
        for t in temps:
            vals = [pass_at_k(len(v), sum(v), k) for v in par[t].values()]
            courbes[k].append(100 * sum(vals) / len(vals))
    for t, p1, p5 in zip(temps, courbes[1], courbes[5]):
        print(f"t={t:.1f} : {len(par[t])} tâches, pass@1 = {p1:.1f} %, pass@5 = {p5:.1f} %")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(temps, courbes[1], "o-", label="pass@1")
    ax.plot(temps, courbes[5], "s--", label="pass@5")
    ax.set_xlabel("température")
    ax.set_ylabel("tâches réussies (%)")
    ax.set_xticks(temps)
    ax.set_ylim(0, 100)
    ax.grid(alpha=0.3)
    ax.legend()
    n = len(next(iter(par.values())))
    ax.set_title(f"qwen3:4b-q4_K_M sans RAG, {n} tâches × 5 essais")
    fig.tight_layout()
    sortie = os.path.join(RACINE, "resultats", "figures", "decodage.png")
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    fig.savefig(sortie, dpi=150)
    print("écrit", os.path.relpath(sortie, RACINE))


if __name__ == "__main__":
    main()
