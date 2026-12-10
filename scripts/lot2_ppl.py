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
TOKENS_MAIN = (2, 5)                                         # 3 tokens consécutifs (indices dans la phrase)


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


def calcul_main(tok, modele, commit):
    debut = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
    ids = [debut] + tok(PHRASE_MAIN, add_special_tokens=False)["input_ids"]
    lps = logprobs_tokens(ids, modele, n_contexte=1)          # lps[i] = log p(ids[i + 1] | ids[:i + 1])
    a, b = TOKENS_MAIN
    lignes = [f"# Perplexité refaite à la main sur 3 tokens\n",
              f"Généré par `python scripts/lot2_ppl.py` (commit `{commit}`), modèle `{MODELE}`.\n",
              f"Phrase : « {PHRASE_MAIN} » (première ligne de la doc de `toolz.partition`), précédée du token "
              f"de début `{tok.convert_ids_to_tokens(debut)}`. Découpage SmolLM2 : "
              + " · ".join(f"`{tok.decode([i])}`" for i in ids[1:]) + "\n",
              "| token prédit | contexte | p(token \\| contexte) | ln p |", "|---|---|---|---|"]
    choisis = []
    for i in range(a, b):
        tok_txt = tok.decode([ids[i + 1]])
        ctx = tok.decode(ids[1:i + 1])
        p = math.exp(lps[i])
        choisis.append((tok_txt, p, lps[i]))
        lignes.append(f"| `{tok_txt}` | « {ctx} » | {p:.4f} | {lps[i]:.4f} |")
    s = sum(lp for _, _, lp in choisis)
    produit = math.prod(p for _, p, _ in choisis)
    lignes += ["", "Calcul :", "",
               f"- somme des ln p = {' + '.join(f'({lp:.4f})' for _, _, lp in choisis)} = {s:.4f}",
               f"- NLL moyenne = −{s:.4f} / 3 = {-s / 3:.4f} nats par token",
               f"- perplexité = exp({-s / 3:.4f}) = **{math.exp(-s / 3):.2f}**",
               f"- vérification : (p1 × p2 × p3)^(−1/3) = ({produit:.6f})^(−1/3) = {produit ** (-1 / 3):.2f}",
               "",
               f"Sur toute la phrase ({len(lps)} tokens prédits), la perplexité vaut "
               f"{math.exp(-sum(lps) / len(lps)):.2f}."]
    print("\n".join(lignes[4:]))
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
