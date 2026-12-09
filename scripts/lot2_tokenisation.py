"""Lot 2 : tokenisation comparée (Qwen3 contre SmolLM2) sur trois types de textes.

    python scripts/lot2_tokenisation.py

Types de textes :
  - doc_anglais : la prose des docstrings du corpus (lignes de doctest `>>>` et leurs sorties retirées) ;
  - questions_fr : les questions de data/questions.jsonl ;
  - code_python : le code source de toolz 1.2.0 installé, docstrings et commentaires retirés (ast).
Sorties :
  - resultats/tokenisation.jsonl : une ligne par (tokenizer, type de texte) et par configuration de prompt RAG ;
  - resultats/tableaux/tokenisation.md : tableaux + 3 découpages commentés.
"""
import ast
import glob
import json
import os
import re
import subprocess
import sys

import toolz
from transformers import AutoConfig, AutoTokenizer

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKENIZERS = {"qwen3": "Qwen/Qwen3-0.6B", "smollm2": "HuggingFaceTB/SmolLM2-135M"}
MODELE_GENERATION = "Qwen/Qwen3-4B"  # même modèle que qwen3:4b-q4_K_M (Ollama) : on lit sa fenêtre dans sa config
NUM_CTX_OLLAMA_DEFAUT = 4096          # fenêtre effective d'Ollama si num_ctx n'est pas réglé
CONSIGNES = (
    "Tu es un assistant de documentation pour la bibliothèque Python toolz 1.2.0. Réponds en français, "
    "uniquement à partir des sources numérotées ci-dessous. Cite chaque affirmation avec l'identifiant de "
    "sa source entre crochets, par exemple [toolz.partition#0]. Écris les noms complets (toolz.partition) "
    "et un code qui commence par `import toolz`. Si les sources ne contiennent pas la réponse, ou si la "
    "fonction ou l'option demandée n'existe pas, réponds qu'elle n'existe pas dans la documentation, "
    "sans rien inventer."
)
DECOUPAGES = [
    ("noms d'API en snake_case", "toolz.partition_all toolz.sliding_window toolz.unique_justseen"),
    ("français accentué", "Quelle différence entre les dictionnaires imbriqués et les occurrences ?"),
    ("code et citation", "toolz.groupby(lambda c: c['ville'], commandes) [toolz.groupby#0]"),
]


def lire_jsonl(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def prose(doc):
    """Retire les lignes de doctest (>>> / ...) et les lignes de sortie qui les suivent."""
    garde, dans_exemple = [], False
    for l in doc.splitlines():
        s = l.strip()
        if s.startswith((">>>", "...")):
            dans_exemple = True
            continue
        if dans_exemple and s:
            continue  # sortie d'un exemple
        dans_exemple = False
        garde.append(l)
    return "\n".join(garde)


def code_sans_doc(chemin):
    arbre = ast.parse(open(chemin, encoding="utf-8").read())
    for noeud in ast.walk(arbre):
        corps = getattr(noeud, "body", None)
        if isinstance(corps, list) and corps and isinstance(corps[0], ast.Expr) \
                and isinstance(getattr(corps[0], "value", None), ast.Constant) and isinstance(corps[0].value.value, str):
            noeud.body = corps[1:] or [ast.Pass()]
    return ast.unparse(arbre)  # ast.unparse ne garde pas les commentaires


def textes():
    corpus = lire_jsonl(os.path.join(RACINE, "data", "corpus", "toolz.jsonl"))
    questions = lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl"))
    dossier = os.path.dirname(toolz.__file__)
    fichiers = sorted(f for f in glob.glob(os.path.join(dossier, "*.py")) if not f.endswith("_version.py"))
    return corpus, questions, {
        "doc_anglais": "\n\n".join(prose(d["doc"]) for d in corpus),
        "questions_fr": "\n".join(q["question"] for q in questions),
        "code_python": "\n\n".join(code_sans_doc(f) for f in fichiers),
    }


def passage(d):
    return f"[{d['id']}#0] {d['id']}{d.get('signature') or ''}\n{d.get('doc') or ''}"


def prompt_rag(question, passages):
    sources = "\n\n".join(passage(p) for p in passages)
    return f"{CONSIGNES}\n\nSources :\n{sources}\n\nQuestion : {question}\nRéponse :"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    commit = subprocess.run(["git", "-C", RACINE, "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    corpus, questions, T = textes()
    fenetre = AutoConfig.from_pretrained(MODELE_GENERATION).max_position_embeddings
    lignes, md = [], [f"# Tokenisation comparée\n\nGénéré par `python scripts/lot2_tokenisation.py` (commit `{commit}`).\n"]

    md.append("## Tokens par mot et par caractère\n")
    md.append("| tokenizer | type de texte | mots | caractères | tokens | tokens/mot | tokens/caractère |")
    md.append("|---|---|---|---|---|---|---|")
    toks = {}
    for nom, depot in TOKENIZERS.items():
        tok = AutoTokenizer.from_pretrained(depot)
        toks[nom] = tok
        for cat, texte in T.items():
            n = len(tok(texte, add_special_tokens=False)["input_ids"])
            mots, car = len(re.findall(r"\S+", texte)), len(texte)
            lignes.append({"tokenizer": depot, "categorie": cat, "nb_mots": mots, "nb_caracteres": car,
                           "nb_tokens": n, "tokens_par_mot": round(n / mots, 3),
                           "tokens_par_caractere": round(n / car, 4), "commit": commit})
            md.append(f"| {nom} | {cat} | {mots} | {car} | {n} | {n / mots:.2f} | {n / car:.3f} |")

    md.append("\n## Écart SmolLM2 / Qwen3 (tokens)\n")
    md.append("| type de texte | Qwen3 | SmolLM2 | écart |")
    md.append("|---|---|---|---|")
    for cat in T:
        q = next(l["nb_tokens"] for l in lignes if l["categorie"] == cat and "Qwen" in l["tokenizer"])
        s = next(l["nb_tokens"] for l in lignes if l["categorie"] == cat and "Smol" in l["tokenizer"])
        md.append(f"| {cat} | {q} | {s} | {100 * (s - q) / q:+.1f} % |")

    md.append("\n## Trois découpages commentés\n")
    for titre, texte in DECOUPAGES:
        md.append(f"**{titre}** : `{texte}`\n")
        for nom, tok in toks.items():
            ids = tok(texte, add_special_tokens=False)["input_ids"]
            morceaux = " · ".join(repr(tok.decode([i])) for i in ids)
            md.append(f"- {nom} ({len(ids)} tokens) : {morceaux}")
        md.append("")

    md.append("## Coût d'un prompt RAG à 5 passages (tokenizer Qwen3)\n")
    md.append(f"Fenêtre de `{MODELE_GENERATION}` (même modèle que `qwen3:4b-q4_K_M`) : {fenetre} tokens "
              f"(`max_position_embeddings`) ; fenêtre par défaut d'Ollama si `num_ctx` n'est pas réglé : "
              f"{NUM_CTX_OLLAMA_DEFAUT}.\n")
    md.append("| configuration | tokens (médiane sur les questions) | max | % fenêtre modèle | % fenêtre Ollama par défaut |")
    md.append("|---|---|---|---|---|")
    tq = toks["qwen3"]
    taille = {d["id"]: len(tq(passage(d), add_special_tokens=False)["input_ids"]) for d in corpus}
    par_taille = sorted(corpus, key=lambda d: taille[d["id"]])
    configs = {
        "5 passages de taille médiane": par_taille[len(par_taille) // 2 - 2: len(par_taille) // 2 + 3],
        "5 plus longs passages (pire cas)": par_taille[-5:],
        "doc entière (81 passages)": corpus,
    }
    for conf, passages in configs.items():
        n = sorted(len(tq(prompt_rag(q["question"], passages))["input_ids"]) for q in questions)
        med, mx = n[len(n) // 2], n[-1]
        lignes.append({"tokenizer": TOKENIZERS["qwen3"], "categorie": "prompt_rag", "config": conf,
                       "nb_tokens_median": med, "nb_tokens_max": mx, "fenetre_modele": fenetre,
                       "fenetre_ollama_defaut": NUM_CTX_OLLAMA_DEFAUT, "commit": commit})
        md.append(f"| {conf} | {med} | {mx} | {100 * med / fenetre:.1f} % | {100 * med / NUM_CTX_OLLAMA_DEFAUT:.1f} % |")

    with open(os.path.join(RACINE, "resultats", "tokenisation.jsonl"), "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    with open(os.path.join(RACINE, "resultats", "tableaux", "tokenisation.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
