"""Lot 1 : taille du corpus toolz en symboles, caractères, mots et tokens.

    python scripts/lot1_corpus.py

Chaque symbole est compté sous la forme qui sera indexée par le RAG :
« <id><signature> » sur une ligne, puis la docstring.
Écrit resultats/tableaux/corpus.md (tableau recopié dans data/SOURCES.md et le rapport).
"""
import json
import os
import re
import sys

from transformers import AutoTokenizer

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(RACINE, "data", "corpus", "toolz.jsonl")
SORTIE = os.path.join(RACINE, "resultats", "tableaux", "corpus.md")
TOKENIZERS = {"Qwen3 (Qwen/Qwen3-0.6B)": "Qwen/Qwen3-0.6B",
              "SmolLM2 (HuggingFaceTB/SmolLM2-135M)": "HuggingFaceTB/SmolLM2-135M"}


def texte_symbole(d):
    return f"{d['id']}{d.get('signature') or ''}\n{d.get('doc') or ''}"


def main():
    with open(CORPUS, encoding="utf-8") as f:
        docs = [json.loads(l) for l in f if l.strip()]
    textes = [texte_symbole(d) for d in docs]
    tout = "\n\n".join(textes)
    nb_mots = len(re.findall(r"\S+", tout))
    nb_car = len(tout)
    types = {}
    for d in docs:
        types[d.get("type", "?")] = types.get(d.get("type", "?"), 0) + 1
    sans_doc = [d["id"] for d in docs if not (d.get("doc") or "").strip()]

    lignes = ["| mesure | valeur |", "|---|---|",
              f"| symboles | {len(docs)} ({', '.join(f'{k} : {v}' for k, v in sorted(types.items()))}) |",
              f"| symboles sans docstring | {len(sans_doc)} |",
              f"| caractères | {nb_car} |",
              f"| mots (séparés par des espaces) | {nb_mots} |"]
    for nom, depot in TOKENIZERS.items():
        tok = AutoTokenizer.from_pretrained(depot)
        n = len(tok(tout, add_special_tokens=False)["input_ids"])
        par_sym = [len(tok(t, add_special_tokens=False)["input_ids"]) for t in textes]
        lignes.append(f"| tokens {nom} | {n} ({n / nb_mots:.2f} tokens/mot ; "
                      f"médiane {sorted(par_sym)[len(par_sym) // 2]}, max {max(par_sym)} par symbole) |")
    tableau = "\n".join(lignes)
    os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write("# Taille du corpus `toolz` 1.2.0\n\nGénéré par `python scripts/lot1_corpus.py`.\n\n" + tableau + "\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(tableau)
    if sans_doc:
        print("\nsymboles sans docstring :", ", ".join(sans_doc))


if __name__ == "__main__":
    main()
