"""Log-probabilités d'un texte sous un modèle de langage causal (transformers).

Utilisé par la perplexité (scripts/lot2_ppl.py) et le test vrai / inventé (lot 2).

    from verifdoc.logprob import somme_logprob
    n, s = somme_logprob("toolz.partition_all(3, data)", "HuggingFaceTB/SmolLM2-135M", contexte="result = ")

Conventions :
  - log naturel ; la somme porte uniquement sur les tokens PRÉDITS ;
  - somme_logprob : un token de début (bos, ou à défaut eos) est placé avant le contexte, donc tous les tokens du
    texte sont prédits, y compris le premier ; un token à cheval sur la frontière contexte / texte (ex. « Ġtoolz »
    qui absorbe l'espace final du contexte) est compté dans le texte ;
  - logprob_ids : sur une suite d'identifiants déjà découpée (fenêtres de perplexité), les n_contexte premiers
    tokens servent de contexte et ne sont pas comptés (au moins 1 : le premier token n'a rien qui le précède).
"""
import functools

import torch

MODELE_DEFAUT = "HuggingFaceTB/SmolLM2-135M"


def charger(nom=MODELE_DEFAUT):
    """Charge (tokenizer, modèle) une seule fois ; GPU si disponible, float32, mode évaluation."""
    return _charger(nom)


@functools.lru_cache(maxsize=2)
def _charger(nom):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(nom)
    appareil = "cuda" if torch.cuda.is_available() else "cpu"
    modele = AutoModelForCausalLM.from_pretrained(nom, dtype=torch.float32).to(appareil).eval()
    return tok, modele


@torch.no_grad()
def logprobs_tokens(ids, modele, n_contexte=1):
    """Log-probabilité de chaque token prédit de la suite ids (liste d'entiers).

    Renvoie la liste des log p(ids[i] | ids[:i]) pour i >= max(n_contexte, 1).
    """
    if not isinstance(modele, torch.nn.Module):
        modele = charger(modele)[1]
    debut = max(n_contexte, 1)
    if len(ids) <= debut:
        return []
    x = torch.tensor([ids], device=modele.device)
    logits = modele(x).logits[0, :-1].float()            # logits[i] prédit ids[i + 1]
    lp = torch.log_softmax(logits, dim=-1)
    cibles = x[0, 1:]
    par_token = lp.gather(1, cibles[:, None])[:, 0]       # log p(ids[i + 1] | ids[:i + 1])
    return par_token[debut - 1:].tolist()


def logprob_ids(ids, modele, n_contexte=1):
    """(nb_tokens prédits, somme des log-probabilités) sur une suite d'identifiants."""
    lps = logprobs_tokens(ids, modele, n_contexte)
    return len(lps), float(sum(lps))


def somme_logprob(texte, modele=MODELE_DEFAUT, contexte=""):
    """(nb_tokens, somme_logprob) du texte sachant le contexte, en log naturel, sur les tokens prédits.

    modele : nom Hugging Face (chargé et mis en cache) ou couple (tokenizer, modèle) déjà chargé.
    """
    tok, m = charger(modele) if isinstance(modele, str) else modele
    debut = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
    enc = tok(contexte + texte, return_offsets_mapping=True, add_special_tokens=False)
    frontiere = len(contexte)
    n_ctx = sum(1 for _, fin in enc["offset_mapping"] if fin <= frontiere)   # tokens entièrement dans le contexte
    ids = [debut] + enc["input_ids"]
    return logprob_ids(ids, m, n_contexte=1 + n_ctx)
