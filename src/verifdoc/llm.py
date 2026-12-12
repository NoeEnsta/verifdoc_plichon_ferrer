"""Client Ollama minimal (bibliothèque standard seulement) : génération, appel d'outils, mesures.

Contrat (plan, section 3) :
    generer(messages, modele, temperature, seed, tools=None, num_ctx=None)
    -> {texte, tool_calls, latence_s, tokens_sortie, tokens_par_s, ...}

Choix :
  - la réflexion de Qwen3 est coupée (`"think": false` dans la requête) : sinon le modèle produit un long bloc
    <think> avant la réponse, ce qui multiplie la latence et pollue le code extrait. Cela ne marche que pour le
    Qwen3 d'origine (`qwen3:4b-q4_K_M`, `qwen3:4b-q8_0`, `qwen3:1.7b`) : le tag `qwen3:4b` désigne aujourd'hui
    Qwen3-4B-Thinking-2507, qui raisonne toujours ; le champ `reflexion` le détecte ;
  - `num_ctx` est TOUJOURS envoyé (16 384 par défaut) : sans lui Ollama utilise 4 096 tokens et tronque le
    début d'un prompt trop long sans lever d'erreur (cas « doc entière » ≈ 12 500 tokens) ;
  - `tokens_prompt` (= prompt_eval_count d'Ollama) permet de vérifier après coup qu'un prompt n'a pas été coupé ;
  - `latence_s` est le temps mur de l'appel HTTP ; `tokens_par_s` le débit de décodage mesuré par Ollama
    (eval_count / eval_duration), indépendant du chargement du modèle et du traitement du prompt.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

HOTE = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
if not HOTE.startswith("http"):
    HOTE = "http://" + HOTE
NUM_CTX_DEFAUT = 16384
DELAI_HTTP_S = 600

_THINK = re.compile(r"<think>.*?</think>\s*", re.DOTALL)


def _post(chemin, charge, delai=DELAI_HTTP_S):
    requete = urllib.request.Request(
        HOTE + chemin, data=json.dumps(charge).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(requete, timeout=delai) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Ollama {chemin} : HTTP {e.code} : {e.read().decode('utf-8', 'replace')}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Ollama injoignable sur {HOTE} ({e.reason}) : lancer `ollama serve`") from e


def _get(chemin, delai=10):
    with urllib.request.urlopen(HOTE + chemin, timeout=delai) as r:
        return json.loads(r.read().decode("utf-8"))


def generer(messages, modele="qwen3:4b-q4_K_M", temperature=0.0, seed=0, tools=None, num_ctx=None,
            max_tokens=None, keep_alive="10m"):
    """Un appel /api/chat non streamé. `messages` : liste de {role, content} (format Ollama/OpenAI).

    Renvoie un dict :
      texte          réponse du modèle (bloc <think> éventuel retiré)
      tool_calls     liste de {"nom", "arguments"} (vide si aucun appel d'outil)
      latence_s      temps mur de l'appel
      tokens_sortie  tokens générés (eval_count)
      tokens_par_s   débit de décodage (eval_count / eval_duration)
      tokens_prompt  tokens du prompt réellement traités (prompt_eval_count) : vérifie l'absence de troncature
      chargement_s   temps de chargement du modèle (load_duration), > 0 au premier appel
      reflexion      True si le modèle a raisonné malgré "think": false (raisonnement retiré de texte,
                     mais compté dans tokens_sortie et latence_s) : le signaler, la mesure n'est pas propre
      modele, num_ctx, temperature, seed : paramètres effectivement envoyés
    """
    num_ctx = num_ctx or NUM_CTX_DEFAUT
    options = {"temperature": temperature, "seed": seed, "num_ctx": num_ctx}
    if max_tokens is not None:
        options["num_predict"] = max_tokens
    charge = {"model": modele, "messages": messages, "stream": False, "think": False,
              "options": options, "keep_alive": keep_alive}
    if tools:
        charge["tools"] = tools
    t0 = time.perf_counter()
    d = _post("/api/chat", charge)
    latence = time.perf_counter() - t0

    message = d.get("message", {})
    brut = message.get("content", "") or ""
    texte = _THINK.sub("", brut)
    if "</think>" in texte:  # gabarit qui ouvre <think> lui-même : seule la balise fermante arrive
        texte = texte.split("</think>")[-1]
    texte = texte.strip()
    # Vrai si le modèle a raisonné malgré "think": false (cas de qwen3:4b = Qwen3-4B-Thinking-2507)
    reflexion = bool(message.get("thinking")) or "</think>" in brut
    appels = []
    for tc in message.get("tool_calls") or []:
        f = tc.get("function", {})
        args = f.get("arguments", {})
        if isinstance(args, str):  # certains modèles renvoient une chaîne JSON
            try:
                args = json.loads(args)
            except json.JSONDecodeError:
                pass
        appels.append({"nom": f.get("name"), "arguments": args})

    n_sortie = d.get("eval_count", 0)
    duree_eval = d.get("eval_duration", 0) / 1e9
    return {
        "texte": texte,
        "tool_calls": appels,
        "latence_s": round(latence, 3),
        "tokens_sortie": n_sortie,
        "tokens_par_s": round(n_sortie / duree_eval, 2) if duree_eval > 0 else None,
        "tokens_prompt": d.get("prompt_eval_count", 0),
        "chargement_s": round(d.get("load_duration", 0) / 1e9, 3),
        "reflexion": reflexion,
        "modele": modele,
        "num_ctx": num_ctx,
        "temperature": temperature,
        "seed": seed,
    }


def chauffer(modele, num_ctx=None):
    """Charge le modèle en mémoire avant une série de mesures : le premier appel paie le chargement
    (plusieurs secondes), ce qui fausserait la latence du premier essai."""
    return generer([{"role": "user", "content": "OK"}], modele=modele, num_ctx=num_ctx, max_tokens=1)


def modeles_installes():
    """{nom: {"digest", "taille", "quantification"}} d'après /api/tags."""
    requete = urllib.request.Request(HOTE + "/api/tags")
    with urllib.request.urlopen(requete, timeout=10) as r:
        d = json.loads(r.read().decode("utf-8"))
    return {m["name"]: {"digest": m["digest"], "taille": m["size"],
                        "quantification": m.get("details", {}).get("quantization_level")}
            for m in d.get("models", [])}
