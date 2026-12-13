"""Lot 4 (T8) : génération sans RAG, RAG top-5 (symbole_rrf), doc entière, sur les 40 questions.

    python scripts/lot4_generation.py [--configs sans_rag rag_top5 doc_entiere] [--questions Q01 Q02]

qwen3:4b-q4_K_M, t = 0, graine 0, num_ctx = 16 384. Les configurations alternent question par question
(Q01 : sans_rag, rag_top5, doc_entiere ; Q02 : ...) : deux appels « doc entière » ne se suivent jamais, donc
Ollama ne réutilise pas le cache KV de la doc et la latence mesurée est celle d'un prompt traité en entier.
Le champ `exacte` reste à null : il ne contient que le jugement humain (rempli plus tard).
Sorties : resultats/generation.jsonl (une ligne par question x config ; reprise : les paires déjà présentes
ne sont pas refaites) ; resultats/tableaux/generation.md (sortie de `evaluer.py generation` + tokens de prompt).
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc import corpus, generation, llm  # noqa: E402
from verifdoc.recherche import Recherche  # noqa: E402

QUESTIONS = os.path.join(RACINE, "data", "questions.jsonl")
SORTIE = os.path.join(RACINE, "resultats", "generation.jsonl")
TABLEAU = os.path.join(RACINE, "resultats", "tableaux", "generation.md")
CONFIGS = ("sans_rag", "rag_top5", "doc_entiere")


def lire_jsonl(chemin):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def tableau(sortie=SORTIE, chemin=TABLEAU):
    ev = subprocess.run([sys.executable, os.path.join(RACINE, "evaluer.py"), "generation", QUESTIONS, sortie,
                         "--bib", "toolz"], capture_output=True, text=True, encoding="utf-8", check=True,
                        cwd=RACINE).stdout
    lignes = lire_jsonl(sortie)
    md = ["# Génération : sans RAG, RAG top-5, doc entière\n",
          "`qwen3:4b-q4_K_M`, t = 0, num_ctx 16 384. Exactitude : jugement humain seulement.\n",
          "| config | n | tokens de prompt (médiane) | tokens de sortie (médiane) | latence médiane (s) |",
          "|---|---|---|---|---|"]
    for c in sorted({l["config"] for l in lignes}):
        v = [l for l in lignes if l["config"] == c]
        md.append(f"| {c} | {len(v)} | {statistics.median(l['tokens_prompt'] or 0 for l in v):.0f} | "
                  f"{statistics.median(l['tokens_sortie'] or 0 for l in v):.0f} | "
                  f"{statistics.median(l['latence_s'] for l in v):.2f} |")
    # `evaluer.py` compte comme citation tout texte entre crochets, y compris les listes Python écrites dans
    # la prose ([1, 2, 3]) : on recompte ici les seules citations de la forme `toolz.xxx#n`.
    md += ["", "Citations de la forme `toolz.xxx#n` seulement (les listes Python entre crochets exclues) :", "",
           "| config | citations | dont dans les passages fournis | réponses avec ≥ 1 citation valide |",
           "|---|---|---|---|"]
    for c in sorted({l["config"] for l in lignes}):
        tot = ok = avec = 0
        for l in (l for l in lignes if l["config"] == c):
            fournis = {p["id"] for p in l["passages_fournis"]}
            ids = [y.strip() for x in re.findall(r"\[([^\[\]]+)\]", l["reponse"]) for y in x.split(",")]
            ids = [y for y in ids if re.fullmatch(r"toolz\.[\w.]+#\d+", y)]
            tot += len(ids)
            ok += sum(y in fournis for y in ids)
            avec += any(y in fournis for y in ids)
        md.append(f"| {c} | {tot} | {ok} | {avec} / {sum(l['config'] == c for l in lignes)} |")
    md += ["", ev]
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(ev)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS))
    ap.add_argument("--questions", nargs="+", default=None)
    ap.add_argument("--tableau-seul", action="store_true", help="réécrit le tableau depuis resultats/generation.jsonl")
    a = ap.parse_args()
    if a.tableau_seul:
        return tableau()

    questions = lire_jsonl(QUESTIONS)
    if a.questions:
        questions = [q for q in questions if q["id"] in a.questions]
    passages = corpus.decouper_symbole(corpus.charger(), max_car=1000)
    rech = Recherche(passages, "rrf")
    faits = {(l["qid"], l["config"]) for l in lire_jsonl(SORTIE)}

    llm.chauffer(generation.MODELE, num_ctx=generation.NUM_CTX)
    with open(SORTIE, "a", encoding="utf-8") as f:
        for q in questions:
            for c in a.configs:
                if (q["id"], c) in faits:
                    continue
                fournis = {"sans_rag": None, "rag_top5": lambda: rech.chercher(q["question"], 5),
                           "doc_entiere": lambda: passages}[c]
                r = generation.repondre(q["question"], fournis() if fournis else None)
                ligne = {"qid": q["id"], "config": c, **r, "exacte": None}
                f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                f.flush()
                print(f"{q['id']} {c:12s} {r['latence_s']:6.2f} s  prompt {r['tokens_prompt']:>6}  "
                      f"refus={r['refus']}")
    tableau()


if __name__ == "__main__":
    main()
