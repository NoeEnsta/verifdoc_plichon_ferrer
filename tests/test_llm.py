"""Tests de src/verifdoc/llm.py (Ollama doit tourner, qwen3:1.7b installé).

    python tests/test_llm.py        (ou : python -m pytest tests/test_llm.py)

1. un appel simple : champs du contrat présents, réflexion coupée, réponse reproductible à graine fixée ;
2. un prompt d'au moins 12 000 tokens (corpus toolz entier) : avec num_ctx = 16 384 il est traité en entier
   (prompt_eval_count >= nombre de tokens compté par le tokenizer Qwen3) ; avec num_ctx = 4 096 Ollama le
   coupe sans erreur, ce qui justifie de toujours fixer num_ctx.
"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc import llm  # noqa: E402

MODELE = "qwen3:1.7b"


def _prompt_long(min_tokens=12000):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
    with open(os.path.join(RACINE, "data", "corpus", "toolz.jsonl"), encoding="utf-8") as f:
        docs = [json.loads(l) for l in f if l.strip()]
    blocs = [f"{d['id']}{d.get('signature', '')}\n{d['doc']}" for d in docs]
    texte, i = "", 0
    while len(tok.encode(texte)) < min_tokens:  # corpus entier, puis on reboucle jusqu'au seuil
        texte += blocs[i % len(blocs)] + "\n\n"
        i += 1
    texte += "Question : combien de fonctions sont documentées ci-dessus ? Réponds par un nombre."
    return texte, len(tok.encode(texte))


def test_appel_simple():
    msg = [{"role": "user", "content": "Réponds seulement par le mot : bonjour"}]
    llm.chauffer(MODELE)
    r1 = llm.generer(msg, modele=MODELE, temperature=0.0, seed=1)
    r2 = llm.generer(msg, modele=MODELE, temperature=0.0, seed=1)
    for cle in ("texte", "tool_calls", "latence_s", "tokens_sortie", "tokens_par_s", "tokens_prompt"):
        assert cle in r1, cle
    assert "<think>" not in r1["texte"] and r1["texte"], r1["texte"]
    assert r1["texte"] == r2["texte"], (r1["texte"], r2["texte"])
    assert r1["tokens_par_s"] and r1["tokens_par_s"] > 0
    print(f"appel simple : {r1['texte']!r}, {r1['tokens_sortie']} tokens, {r1['latence_s']} s, "
          f"{r1['tokens_par_s']} tok/s")


def test_contexte_long_non_tronque():
    texte, n = _prompt_long()
    msg = [{"role": "user", "content": texte}]
    complet = llm.generer(msg, modele=MODELE, num_ctx=16384, max_tokens=8)
    court = llm.generer(msg, modele=MODELE, num_ctx=4096, max_tokens=8)
    print(f"prompt : {n} tokens (tokenizer Qwen3) ; prompt_eval_count = {complet['tokens_prompt']} "
          f"avec num_ctx=16384, {court['tokens_prompt']} avec num_ctx=4096")
    assert n >= 12000
    assert complet["tokens_prompt"] >= n, "prompt tronqué malgré num_ctx=16384"
    assert court["tokens_prompt"] < n, "attendu : troncature silencieuse avec num_ctx=4096"


def test_reflexion_coupee_qwen3_4b():
    # le Qwen3-4B d'origine respecte think=false ; qwen3:4b (Thinking-2507) raisonnait des milliers de tokens
    msg = [{"role": "user", "content": "Écris une fonction Python carre(x) qui renvoie x au carré."}]
    r = llm.generer(msg, modele="qwen3:4b-q4_K_M", temperature=0.0, seed=0)
    print(f"qwen3:4b-q4_K_M : {r['tokens_sortie']} tokens, {r['latence_s']} s, reflexion={r['reflexion']}")
    assert not r["reflexion"] and r["tokens_sortie"] < 1000, r


if __name__ == "__main__":
    test_appel_simple()
    test_reflexion_coupee_qwen3_4b()
    test_contexte_long_non_tronque()
    print("OK")
