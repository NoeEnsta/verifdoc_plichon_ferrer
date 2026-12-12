"""Génération de réponses : sources numérotées, citations obligatoires, refus explicite.

    repondre(question, passages=None)  -> {reponse, code, refus, passages_fournis, latence_s, tokens_prompt, ...}

`passages=None` : sans RAG (le modèle répond de mémoire, refus si l'API n'existe pas).
Sinon les passages sont donnés sous la forme `[toolz.partition#0]` + texte, et la réponse doit les citer.
"""
import re

from verifdoc import llm

MODELE = "qwen3:4b-q4_K_M"
NUM_CTX = 16384
MARQUE_REFUS = "REFUS :"

CONSIGNES_COMMUNES = (
    "Tu es VérifDoc, un assistant qui répond en français sur la bibliothèque Python toolz 1.2.0.\n"
    "- Si tu donnes du code, un seul bloc ```python à la fin, avec `import toolz` et des appels pointés "
    "(`toolz.partition(...)`), jamais `from toolz import ...`. Aucun exemple de code dans le texte : "
    "le code va seulement dans ce bloc.\n"
    "- N'invente jamais de fonction ni de paramètre.\n"
    f"- Seulement si la fonction ou le paramètre demandé n'existe pas dans toolz, ou si tu ne peux pas "
    f"répondre, commence ta réponse par « {MARQUE_REFUS} » puis explique en une phrase, et propose si "
    "possible la vraie fonction de toolz qui s'en approche. Si la réponse existe, réponds directement, "
    f"sans écrire « {MARQUE_REFUS} ».\n"
    "- Réponse courte : 2 à 6 phrases, puis le code s'il est utile."
)

CONSIGNES_SANS_RAG = CONSIGNES_COMMUNES

CONSIGNES_RAG = CONSIGNES_COMMUNES + (
    "\n- Réponds UNIQUEMENT à partir des sources fournies. Après chaque affirmation, cite la source entre "
    "crochets avec son identifiant exact, par exemple [toolz.partition#0]. Ne cite jamais un identifiant "
    "absent des sources.\n"
    f"- Si les sources ne contiennent pas la réponse, commence par « {MARQUE_REFUS} » ; sinon, jamais."
)

_BLOC_PY = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.S)
_REFUS = re.compile(r"^\s*\**\s*refus\s*:", re.I)


def formater_sources(passages):
    return "\n\n".join(f"[{p['id']}]\n{p['texte']}" for p in passages)


def messages(question, passages=None):
    if passages is None:
        return [{"role": "system", "content": CONSIGNES_SANS_RAG},
                {"role": "user", "content": question}]
    return [{"role": "system", "content": CONSIGNES_RAG},
            {"role": "user", "content": f"Sources :\n\n{formater_sources(passages)}\n\nQuestion : {question}"}]


def extraire_code(texte):
    blocs = _BLOC_PY.findall(texte)
    return blocs[-1].strip() if blocs else ""


def est_refus(texte):
    return bool(_REFUS.match(texte))


def repondre(question, passages=None, modele=MODELE, temperature=0.0, seed=0, num_ctx=NUM_CTX):
    r = llm.generer(messages(question, passages), modele=modele, temperature=temperature, seed=seed,
                    num_ctx=num_ctx)
    texte = r["texte"].strip()
    # le code va dans `code` : sans cela, `evaluer.py` lirait les listes Python `[1, 2]` comme des citations
    prose = _BLOC_PY.sub("", texte).strip()
    return {"reponse": prose, "code": extraire_code(texte), "refus": est_refus(texte), "texte_brut": texte,
            "passages_fournis": [{"id": p["id"], "symbole": p["symbole"]} for p in (passages or [])],
            "latence_s": r["latence_s"], "tokens_prompt": r.get("tokens_prompt"),
            "tokens_sortie": r.get("tokens_sortie"), "reflexion": r.get("reflexion"),
            "modele": modele, "temperature": temperature, "seed": seed}
