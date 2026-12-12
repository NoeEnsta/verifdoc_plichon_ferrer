"""Lot 4 (T7) : 2 découpages x 3 recherches, 10 passages par question.

    python scripts/lot4_recherche.py

Découpages (src/verifdoc/corpus.py) : "symbole" (max 1 000 caractères, en-tête répété) et "fenetre"
(200 caractères, 50 de chevauchement). Recherches (src/verifdoc/recherche.py) : bm25, dense
(multilingual-e5-small), rrf (k = 60). Config = "<découpage>_<recherche>".
Sorties : resultats/recherche.jsonl (une ligne par question x config, format du kit) ;
resultats/tableaux/recherche.md (sortie de `evaluer.py recherche`, précédée des tailles des découpages).
"""
import json
import os
import subprocess
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc import corpus  # noqa: E402
from verifdoc.recherche import MODELE_DENSE, Recherche  # noqa: E402

K = 10
DECOUPAGES = {
    "symbole": lambda d: corpus.decouper_symbole(d, max_car=1000),
    "fenetre": lambda d: corpus.decouper_fenetre(d, taille=200, chevauchement=50),
}
QUESTIONS = os.path.join(RACINE, "data", "questions.jsonl")
SORTIE = os.path.join(RACINE, "resultats", "recherche.jsonl")
TABLEAU = os.path.join(RACINE, "resultats", "tableaux", "recherche.md")


def main():
    with open(QUESTIONS, encoding="utf-8") as f:
        questions = [json.loads(l) for l in f if l.strip()]
    docs = corpus.charger()
    lignes, tailles = [], []
    for nom_d, decoupe in DECOUPAGES.items():
        passages = decoupe(docs)
        longueurs = sorted(len(p["texte"]) for p in passages)
        tailles.append((nom_d, len(passages), longueurs[len(longueurs) // 2], longueurs[-1]))
        for methode in Recherche.METHODES:
            t0 = time.perf_counter()
            r = Recherche(passages, methode)
            t_index = time.perf_counter() - t0
            t0 = time.perf_counter()
            for q in questions:
                lignes.append({"qid": q["id"], "config": f"{nom_d}_{methode}",
                               "passages": r.chercher(q["question"], K)})
            t_q = (time.perf_counter() - t0) / len(questions)
            print(f"{nom_d}_{methode} : index {t_index:.2f} s, {1000 * t_q:.1f} ms par question")
    with open(SORTIE, "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print(f"{len(lignes)} lignes -> {SORTIE}")

    ev = subprocess.run([sys.executable, os.path.join(RACINE, "evaluer.py"), "recherche", QUESTIONS, SORTIE],
                        capture_output=True, text=True, encoding="utf-8", check=True, cwd=RACINE).stdout
    md = ["# Recherche : 2 découpages x 3 méthodes\n",
          f"Modèle dense : `{MODELE_DENSE}` (préfixes `query: ` / `passage: `) ; BM25 k1 = 1,5, b = 0,75 ;"
          f" RRF k = 60 ; {K} passages par question. Les 7 questions `inexistant` n'ont pas de preuve et ne"
          " comptent pas.\n",
          "| découpage | passages | longueur médiane (car.) | longueur max |", "|---|---|---|---|"]
    md += [f"| {n} | {p} | {med} | {mx} |" for n, p, med, mx in tailles]
    md += ["", ev]
    os.makedirs(os.path.dirname(TABLEAU), exist_ok=True)
    with open(TABLEAU, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(ev)


if __name__ == "__main__":
    main()
