"""Lot 4 (T8) : nombre de passages k du RAG, k dans {1, 3, 5, 10}.

    python scripts/lot4_parametre_k.py [--figure-seule]

Même génération que `rag_top5` (symbole_rrf, qwen3:4b-q4_K_M, t = 0, num_ctx 16 384) ; les valeurs de k
alternent question par question. Sorties : resultats/parametre_k.jsonl (format de generation.jsonl, config
"rag_k1"...; `exacte` à null) ; resultats/tableaux/parametre_k.md ; resultats/figures/k.png.
Reprise : les paires (question, config) déjà présentes ne sont pas refaites.
"""
import argparse
import json
import os
import statistics
import subprocess
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc import corpus, generation, llm  # noqa: E402
from verifdoc.recherche import Recherche  # noqa: E402

KS = (1, 3, 5, 10)
QUESTIONS = os.path.join(RACINE, "data", "questions.jsonl")
SORTIE = os.path.join(RACINE, "resultats", "parametre_k.jsonl")
TABLEAU = os.path.join(RACINE, "resultats", "tableaux", "parametre_k.md")
FIGURE = os.path.join(RACINE, "resultats", "figures", "k.png")
BLEU, ORANGE, TEXTE, TEXTE2 = "#257de0", "#f47230", "#191919", "#666666"


def lire_jsonl(chemin):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def mesurer(questions):
    passages = corpus.decouper_symbole(corpus.charger(), max_car=1000)
    rech = Recherche(passages, "rrf")
    faits = {(l["qid"], l["config"]) for l in lire_jsonl(SORTIE)}
    llm.chauffer(generation.MODELE, num_ctx=generation.NUM_CTX)
    with open(SORTIE, "a", encoding="utf-8") as f:
        for q in questions:
            for k in KS:
                c = f"rag_k{k}"
                if (q["id"], c) in faits:
                    continue
                r = generation.repondre(q["question"], rech.chercher(q["question"], k))
                f.write(json.dumps({"qid": q["id"], "config": c, "k": k, **r, "exacte": None},
                                   ensure_ascii=False) + "\n")
                f.flush()
                print(f"{q['id']} k={k:<2} {r['latence_s']:5.2f} s prompt {r['tokens_prompt']:>5} refus={r['refus']}")


def resumer(questions):
    sans_preuve = {q["id"] for q in questions if not q.get("preuves")}
    lignes = lire_jsonl(SORTIE)
    res = []
    for k in KS:
        v = [l for l in lignes if l["k"] == k]
        res.append({"k": k, "n": len(v),
                    "refus_justes": sum(l["refus"] for l in v if l["qid"] in sans_preuve),
                    "n_inexistantes": sum(l["qid"] in sans_preuve for l in v),
                    "faux_refus": sum(l["refus"] for l in v if l["qid"] not in sans_preuve),
                    "n_repondables": sum(l["qid"] not in sans_preuve for l in v),
                    "tokens_prompt": statistics.median(l["tokens_prompt"] for l in v),
                    "latence_s": statistics.median(l["latence_s"] for l in v)})
    return res


def tableau(res):
    ev = subprocess.run([sys.executable, os.path.join(RACINE, "evaluer.py"), "generation", QUESTIONS, SORTIE,
                         "--bib", "toolz"], capture_output=True, text=True, encoding="utf-8", check=True,
                        cwd=RACINE).stdout
    md = ["# Nombre de passages k du RAG (symbole_rrf)\n",
          "`qwen3:4b-q4_K_M`, t = 0, num_ctx 16 384. Refus = réponse qui commence par « REFUS : ».\n",
          "| k | refus justes | faux refus | tokens de prompt (médiane) | latence médiane (s) |",
          "|---|---|---|---|---|"]
    md += [f"| {r['k']} | {r['refus_justes']}/{r['n_inexistantes']} | {r['faux_refus']}/{r['n_repondables']} | "
           f"{r['tokens_prompt']:.0f} | {r['latence_s']:.2f} |" for r in res]
    md += ["", ev]
    os.makedirs(os.path.dirname(TABLEAU), exist_ok=True)
    with open(TABLEAU, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("\n".join(md[:9]))


def figure(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ks = [r["k"] for r in res]
    justes = [r["refus_justes"] / r["n_inexistantes"] for r in res]
    faux = [r["faux_refus"] / r["n_repondables"] for r in res]
    lat = [r["latence_s"] for r in res]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6), constrained_layout=True)
    for ax in (a1, a2):
        ax.set_xticks(ks)
        ax.set_xlabel("k (passages fournis)", color=TEXTE2)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#bbbbbb")
        ax.tick_params(colors=TEXTE2)
        ax.grid(axis="y", color="#eeeeee", linewidth=0.8)
        ax.set_axisbelow(True)
    a1.plot(ks, justes, color=BLEU, linewidth=2, marker="o", markersize=8, markeredgecolor="white",
            markeredgewidth=2, label="refus justes (7 inexistantes)")
    a1.plot(ks, faux, color=ORANGE, linewidth=2, marker="s", markersize=8, markeredgecolor="white",
            markeredgewidth=2, label="faux refus (33 répondables)")
    a1.set_ylim(0, 1.05)
    a1.set_ylabel("proportion", color=TEXTE2)
    a1.set_title("Refus selon k", color=TEXTE, loc="left", fontsize=11)
    a1.annotate("refus justes", (ks[-1], justes[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", color=TEXTE, fontsize=9)
    a1.annotate("faux refus", (ks[-1], faux[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", color=TEXTE, fontsize=9)
    a1.legend(frameon=False, fontsize=8, labelcolor=TEXTE, loc="center right")
    a1.set_xlim(0, 12.5)
    a2.plot(ks, lat, color=BLEU, linewidth=2, marker="o", markersize=8, markeredgecolor="white",
            markeredgewidth=2)
    for k, l, r in zip(ks, lat, res):
        a2.annotate(f"{l:.2f} s\n{r['tokens_prompt']:.0f} tok.", (k, l), xytext=(0, 8),
                    textcoords="offset points", ha="center", color=TEXTE, fontsize=8)
    a2.set_ylim(0, max(lat) * 1.4)
    a2.set_xlim(0, 11)
    a2.set_ylabel("latence médiane (s)", color=TEXTE2)
    a2.set_title("Latence médiane (et tokens de prompt) selon k", color=TEXTE, loc="left", fontsize=11)
    os.makedirs(os.path.dirname(FIGURE), exist_ok=True)
    fig.savefig(FIGURE, dpi=150)
    print(f"figure -> {FIGURE}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure-seule", action="store_true", help="ne relance pas le modèle")
    a = ap.parse_args()
    questions = lire_jsonl(QUESTIONS)
    if not a.figure_seule:
        mesurer(questions)
    res = resumer(questions)
    tableau(res)
    figure(res)


if __name__ == "__main__":
    main()
