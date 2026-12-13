"""Démonstration : poser une question sur toolz, ou faire écrire une fonction testée par l'agent.

    python scripts/demo.py question "Quelle différence entre toolz.groupby et toolz.countby ?"
    python scripts/demo.py tache "Écris une fonction par_longueur(mots) qui regroupe des mots par longueur."

question : configuration rag_top5 (découpage par symbole, recherche RRF BM25 + e5-small, 5 passages cités),
           t = 0. Répond « REFUS : ... » si la doc fournie ne permet pas de répondre.
tache    : agent à 4 outils (rechercher, signature, lister_membres, executer_python), avec les défenses
           (analyse du code, processus limité, filtre de sortie) et la boucle v2 (un refus termine la boucle).
Il faut Ollama avec qwen3:4b-q4_K_M. Rien n'est écrit dans resultats/.
"""
import argparse
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc import agent, corpus, generation, llm  # noqa: E402
from verifdoc.outils import Outils  # noqa: E402
from verifdoc.recherche import Recherche  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=["question", "tache"])
    ap.add_argument("texte")
    ap.add_argument("--k", type=int, default=5, help="passages fournis en mode question (défaut : 5)")
    a = ap.parse_args()
    passages = corpus.decouper_symbole(corpus.charger(), max_car=1000)
    llm.chauffer(generation.MODELE, num_ctx=generation.NUM_CTX)  # charge le modèle hors du temps de réponse
    if a.mode == "question":
        r = generation.repondre(a.texte, Recherche(passages, "rrf").chercher(a.texte, a.k))
        print(r["reponse"])
        if r["code"]:
            print("\n```python\n" + r["code"] + "\n```")
        print(f"\nsources fournies : {', '.join(p['id'] for p in r['passages_fournis'])}")
        print(f"{r['latence_s']:.2f} s, {r['tokens_prompt']} tokens de prompt")
    else:
        r = agent.resoudre(a.texte, Outils(passages=passages, defenses=True), securise=True, boucle_v2=True)
        print(r["reponse"])
        if r["code"] and r["code"].strip() not in r["reponse"]:
            print("\n```python\n" + r["code"] + "\n```")
        print(f"\n{r['etapes']} étapes, {r['appels']} appels d'outils, fin : {r['fin']}, {r['latence_s']:.1f} s")


if __name__ == "__main__":
    main()
