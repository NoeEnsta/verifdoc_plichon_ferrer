"""Lot 2 : prépare les 3 textes de la mesure de perplexité (data/ppl/).

    python scripts/lot2_ppl_textes.py

Catégories :
  - docstrings_toolz : les docstrings complètes du corpus (prose ET exemples >>>), dans l'ordre du corpus ;
    c'est le texte que voit le RAG. (La prose seule fait moins de 5 000 tokens SmolLM2.)
  - code_toolz : le code source de toolz 1.2.0 installé, docstrings et commentaires retirés (même fonction
    que scripts/lot2_tokenisation.py) ; licence BSD-3-Clause.
  - francais_verne : Jules Verne, « Le Tour du monde en quatre-vingts jours » (1873), Projet Gutenberg n° 800,
    domaine public ; en-tête et licence Gutenberg retirés, lignes d'un même paragraphe recollées, les
    40 000 premiers caractères à partir du chapitre I.
Affiche le nombre de tokens SmolLM2 de chaque texte (minimum demandé : 5 000).
"""
import glob
import json
import os
import re
import sys
import urllib.request

import toolz
from transformers import AutoTokenizer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot2_tokenisation import code_sans_doc  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "data", "ppl")
URL_VERNE = "https://www.gutenberg.org/cache/epub/800/pg800.txt"
NB_CARACTERES_VERNE = 40_000
MODELE = "HuggingFaceTB/SmolLM2-135M"


def docstrings():
    with open(os.path.join(RACINE, "data", "corpus", "toolz.jsonl"), encoding="utf-8") as f:
        corpus = [json.loads(l) for l in f if l.strip()]
    return "\n\n".join(d["doc"] for d in corpus)


def code():
    dossier = os.path.dirname(toolz.__file__)
    fichiers = sorted(f for f in glob.glob(os.path.join(dossier, "*.py")) if not f.endswith("_version.py"))
    return "\n\n".join(code_sans_doc(f) for f in fichiers)


def verne():
    requete = urllib.request.Request(URL_VERNE, headers={"User-Agent": "Mozilla/5.0 (generic client)"})
    brut = urllib.request.urlopen(requete, timeout=60).read().decode("utf-8-sig").replace("\r\n", "\n")
    debut = brut.index("*** START OF")
    fin = brut.index("*** END OF")
    livre = brut[brut.index("\n", debut) + 1:fin]
    livre = livre[re.search(r"^\s*I\s*$", livre, re.M).start():]  # chapitre I
    paragraphes = [re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n", livre)]
    texte = "\n\n".join(p for p in paragraphes if p)
    return texte[:NB_CARACTERES_VERNE].rsplit("\n\n", 1)[0]  # coupe à une fin de paragraphe


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(DOSSIER, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(MODELE)
    for nom, f in [("docstrings_toolz", docstrings), ("code_toolz", code), ("francais_verne", verne)]:
        texte = f()
        with open(os.path.join(DOSSIER, nom + ".txt"), "w", encoding="utf-8", newline="\n") as s:
            s.write(texte)
        n = len(tok(texte)["input_ids"])
        print(f"{nom}: {len(texte)} caractères, {n} tokens SmolLM2 {'OK' if n >= 5000 else '< 5 000 !'}")


if __name__ == "__main__":
    main()
