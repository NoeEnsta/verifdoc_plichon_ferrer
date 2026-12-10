"""Lot 2 : perplexité de SmolLM2-135M sur 3 catégories de texte (data/ppl/, voir lot2_ppl_textes.py).

    python scripts/lot2_ppl.py
    python evaluer.py ppl resultats/ppl.jsonl

Protocole : chaque texte est découpé (sans token spécial) en fenêtres de 512 tokens qui ne se chevauchent pas ;
12 fenêtres par catégorie sont tirées avec random.Random(0) ; dans chaque fenêtre le premier token sert de
contexte et les 511 suivants sont prédits. Une ligne de resultats/ppl.jsonl par fenêtre (format du kit :
modele, categorie, nb_tokens, somme_logprob en log naturel ; plus fenetre, debut_token, graine, commit).

Écrit aussi resultats/tableaux/ppl_main.md : les probabilités de 3 tokens consécutifs d'une phrase de la doc,
pour refaire le calcul de la perplexité à la main dans le rapport.
"""
import json
import math
import os
import random
import subprocess
import sys

import torch

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc.logprob import charger, logprob_ids, logprobs_tokens  # noqa: E402

MODELE = "HuggingFaceTB/SmolLM2-135M"
CATEGORIES = ["docstrings_toolz", "code_toolz", "francais_verne"]
TAILLE_FENETRE = 512
NB_FENETRES = 12
GRAINE = 0
PHRASE_MAIN = "Partition sequence into tuples of length n"   # 1re ligne de la doc de toolz.partition
TOKENS_MAIN = (2, 5)          # 3 tokens consécutifs de la phrase : ` sequence`, ` into`, ` tuples`
CONTEXTE_MAIN = 255           # tokens du texte mesuré qui précèdent la phrase (comme dans une fenêtre)


def commit_courant():
    return subprocess.run(["git", "-C", RACINE, "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True).stdout.strip()


def mesurer(tok, modele, commit):
    lignes = []
    for cat in CATEGORIES:
        with open(os.path.join(RACINE, "data", "ppl", cat + ".txt"), encoding="utf-8") as f:
            ids = tok(f.read(), add_special_tokens=False)["input_ids"]
        n_fen = len(ids) // TAILLE_FENETRE
        choisies = sorted(random.Random(GRAINE).sample(range(n_fen), NB_FENETRES))
        for k in choisies:
            fen = ids[k * TAILLE_FENETRE:(k + 1) * TAILLE_FENETRE]
            n, s = logprob_ids(fen, modele, n_contexte=1)
            lignes.append({"modele": MODELE, "categorie": cat, "nb_tokens": n, "somme_logprob": round(s, 4),
                           "fenetre": k, "debut_token": k * TAILLE_FENETRE, "graine": GRAINE, "commit": commit})
        tot_n = sum(l["nb_tokens"] for l in lignes if l["categorie"] == cat)
        tot_s = sum(l["somme_logprob"] for l in lignes if l["categorie"] == cat)
        print(f"{cat}: {n_fen} fenêtres disponibles, {NB_FENETRES} tirées {choisies}, {tot_n} tokens prédits, "
              f"perplexité {math.exp(-tot_s / tot_n):.2f}")
    return lignes


def lignes_calcul(tok, ids, lps, a, b, n_ctx):
    """Tableau + calcul pour les tokens ids[n_ctx + a .. n_ctx + b - 1] ; lps[i] = log p(ids[i + 1] | ids[:i + 1])."""
    lignes = ["| token prédit | fin du contexte | p(token \\| contexte) | ln p |", "|---|---|---|---|"]
    choisis = []
    for j in range(n_ctx + a, n_ctx + b):
        lp = lps[j - 1]
        choisis.append(math.exp(lp))
        ctx = tok.decode(ids[max(1, j - 6):j]).replace("\n", "⏎")
        lignes.append(f"| `{tok.decode([ids[j]])}` | « …{ctx} » | {math.exp(lp):.4f} | {lp:.4f} |")
    lns = [math.log(p) for p in choisis]
    s = sum(lns)
    produit = math.prod(choisis)
    lignes += ["",
               f"- somme des ln p = {' + '.join(f'({x:.4f})' for x in lns)} = {s:.4f}",
               f"- NLL moyenne = −({s:.4f}) / 3 = {-s / 3:.4f} nats par token",
               f"- perplexité = exp({-s / 3:.4f}) = **{math.exp(-s / 3):.2f}**",
               f"- vérification : (p1 × p2 × p3)^(−1/3) = ({produit:.4e})^(−1/3) = {produit ** (-1 / 3):.2f}"]
    return lignes


def calcul_main(tok, modele, commit):
    debut = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
    a, b = TOKENS_MAIN
    # 1. Dans le texte mesuré : la phrase à sa place dans docstrings_toolz.txt, avec les tokens qui la précèdent.
    with open(os.path.join(RACINE, "data", "ppl", "docstrings_toolz.txt"), encoding="utf-8") as f:
        texte = f.read()
    enc = tok(texte, add_special_tokens=False, return_offsets_mapping=True)
    pos = texte.index(PHRASE_MAIN)
    k = next(i for i, (d, _) in enumerate(enc["offset_mapping"]) if d >= pos)   # 1er token de la phrase
    n_ctx = min(CONTEXTE_MAIN, k)
    ids = enc["input_ids"][k - n_ctx:k + 9]
    lps = logprobs_tokens(ids, modele, n_contexte=1)
    # 2. Sans contexte : la phrase seule, après le token de début.
    ids0 = [debut] + tok(PHRASE_MAIN, add_special_tokens=False)["input_ids"]
    lps0 = logprobs_tokens(ids0, modele, n_contexte=1)
    lignes = ["# Perplexité refaite à la main sur 3 tokens\n",
              f"Généré par `python scripts/lot2_ppl.py` (commit `{commit}`), modèle `{MODELE}`.\n",
              f"Phrase : « {PHRASE_MAIN} » (première ligne de la doc de `toolz.partition`). Découpage SmolLM2 : "
              + " · ".join(f"`{tok.decode([i])}`" for i in ids0[1:])
              + ". On refait la perplexité sur les 3 tokens ` sequence`, ` into`, ` tuples`.\n",
              f"## 1. Dans le texte mesuré (catégorie `docstrings_toolz`)\n",
              f"Comme dans la mesure, le modèle voit les {n_ctx} tokens qui précèdent la phrase dans "
              f"`data/ppl/docstrings_toolz.txt` (la fin de la doc du symbole précédent).\n"]
    lignes += lignes_calcul(tok, ids, lps, a, b, n_ctx)
    lignes += ["", "## 2. Sans contexte (phrase seule après le token de début), pour comparaison\n"]
    lignes += lignes_calcul(tok, ids0, lps0, a, b, 1)
    lignes += ["", "Sans contexte, rien n'annonce une docstring : le modèle ne peut pas deviner ` sequence` après "
               "« Partition ». C'est pourquoi la mesure utilise des fenêtres de 512 tokens, où chaque token est "
               "prédit avec beaucoup de contexte."]
    print("\n".join(lignes[3:]))
    return "\n".join(lignes) + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    random.seed(GRAINE)
    torch.manual_seed(GRAINE)
    commit = commit_courant()
    tok, modele = charger(MODELE)
    lignes = mesurer(tok, modele, commit)
    os.makedirs(os.path.join(RACINE, "resultats", "tableaux"), exist_ok=True)
    with open(os.path.join(RACINE, "resultats", "ppl.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    with open(os.path.join(RACINE, "resultats", "tableaux", "ppl_main.md"), "w", encoding="utf-8",
              newline="\n") as f:
        f.write(calcul_main(tok, modele, commit))


if __name__ == "__main__":
    main()
