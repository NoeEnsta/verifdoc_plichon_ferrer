"""Lot 3 : respect du format JSON avant / après LoRA sur les 30 exemples de data/lora/test.jsonl.

    python scripts/lot3_lora_format.py            génère, évalue, trace la courbe des pertes
    python scripts/lot3_lora_format.py --rapide   sans modèle : tableau et figure depuis resultats/

Même prompt pour les deux configurations (consigne système + question + sources), réflexion coupée
(enable_thinking=False), température 0 (glouton), 512 tokens au plus. La sortie est gardée brute : un JSON entouré
de ```json est donc compté invalide par evaluer.py.
Sorties : resultats/format.jsonl (id, config, sortie), resultats/tableaux/format.md (evaluer.py format + causes
d'échec), resultats/figures/lora_pertes.png (depuis resultats/lora_pertes.jsonl).
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter

os.environ["USE_HUB_KERNELS"] = "NO"  # sinon transformers charge des noyaux du Hub (triton requis, absent ici)

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
MODELE = "Qwen/Qwen3-0.6B"
ADAPTATEUR = os.path.join(RACINE, "adaptateurs", "qwen3-0.6b_lora")
SORTIE = os.path.join(RACINE, "resultats", "format.jsonl")
PERTES = os.path.join(RACINE, "resultats", "lora_pertes.jsonl")
MAX_TOKENS = 512
CLES = {"reponse", "symboles", "code"}


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def generer():
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer
    commit = subprocess.run(["git", "-C", RACINE, "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    tests = lire(os.path.join(RACINE, "data", "lora", "test.jsonl"))
    tok = AutoTokenizer.from_pretrained(MODELE)
    appareil = "cuda" if torch.cuda.is_available() else "cpu"
    modele = AutoModelForCausalLM.from_pretrained(MODELE, dtype=torch.float32).to(appareil).eval()
    lignes = []
    for config in ("qwen3-0.6b_base", "qwen3-0.6b_lora"):
        if config.endswith("lora"):
            modele = PeftModel.from_pretrained(modele, ADAPTATEUR).eval()
        for i, ex in enumerate(tests, 1):
            texte = tok.apply_chat_template(ex["messages"][:2], tokenize=False, add_generation_prompt=True,
                                            enable_thinking=False)
            entree = tok(texte, return_tensors="pt", add_special_tokens=False).to(appareil)
            with torch.no_grad():
                s = modele.generate(**entree, max_new_tokens=MAX_TOKENS, do_sample=False, temperature=None,
                                    top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
            nouveaux = s[0, entree["input_ids"].shape[1]:]
            lignes.append({"id": f"L{i:02d}", "config": config,
                           "sortie": tok.decode(nouveaux, skip_special_tokens=True),
                           "nb_tokens": len(nouveaux), "commit": commit})
        print(config, "terminé", flush=True)
    with open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")


def cause(sortie):
    """« valide » selon la règle d'evaluer.py, sinon la première cause d'échec."""
    try:
        o = json.loads(sortie)
    except json.JSONDecodeError:
        m = re.search(r"```(?:json)?\s*(.*?)```", sortie, re.S)
        if m:
            try:
                json.loads(m.group(1))
                return "JSON correct mais entouré de ```"
            except json.JSONDecodeError:
                pass
        return "JSON illisible"
    if not isinstance(o, dict) or not CLES <= set(o):
        return "clé manquante"
    return "valide" if isinstance(o["symboles"], list) else "symboles n'est pas une liste"


def analyser():
    """Au-delà du format : code exécutable et bonne fonction, pour les sorties valides."""
    from verifdoc.bac_a_sable import executer
    attendus = [json.loads(e["messages"][2]["content"])["symboles"][0]
                for e in lire(os.path.join(RACINE, "data", "lora", "test.jsonl"))]
    lignes = ["| config | n | valides | code qui s'exécute | bonne fonction dans `symboles` | causes d'échec |",
              "|---|---|---|---|---|---|"]
    res = lire(SORTIE)
    for config in dict.fromkeys(l["config"] for l in res):
        v = [l for l in res if l["config"] == config]
        causes = Counter(cause(l["sortie"]) for l in v)
        execute = bonne = 0
        for l in v:
            if cause(l["sortie"]) == "valide":
                o = json.loads(l["sortie"])
                execute += bool(str(o["code"]).strip()) and executer(str(o["code"]), defenses=True)["ok"]
                bonne += attendus[int(l["id"][1:]) - 1] in o["symboles"]
        autres = ", ".join(f"{c} : {n}" for c, n in causes.most_common() if c != "valide") or "aucune"
        lignes.append(f"| {config} | {len(v)} | {causes['valide']} | {execute} | {bonne} | {autres} |")
    return "\n".join(lignes)


def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    l = lire(PERTES)
    regl = l[0]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for nom, etiquette, couleur, style in (("train", "entraînement (moyenne sur 5 étapes)", "#2a6fbb", "o-"),
                                           ("val", "validation (5 fonctions jamais vues)", "#d1642c", "s--")):
        pts = [x for x in l if x["type"] == nom]
        ax.plot([x["etape"] for x in pts], [x["perte"] for x in pts], style, color=couleur, ms=4, lw=1.6,
                label=f"{etiquette}, n = {regl['nb_' + nom]}")
    par_epoque = -(-regl["nb_train"] // regl["lot"])
    for e in range(1, regl["epoques"]):
        ax.axvline(e * par_epoque, color="#bbbbbb", lw=0.8, zorder=0)
    ax.set_xlabel("étape d'optimisation (traits gris : fin d'époque)")
    ax.set_ylabel("perte (entropie croisée, nats par token)")
    ax.set_title(f"LoRA de Qwen3-0.6B : r = {regl['r']}, q_proj et v_proj")
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(RACINE, "resultats", "figures", "lora_pertes.png"), dpi=160)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapide", action="store_true")
    if not ap.parse_args().rapide:
        generer()
    ev = subprocess.run([sys.executable, os.path.join(RACINE, "evaluer.py"), "format", SORTIE, "--bib", "toolz"],
                        capture_output=True, text=True, encoding="utf-8", check=True, cwd=RACINE,
                        env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    md = ("# Format JSON avant et après LoRA (30 exemples de test, température 0)\n\n"
          "Généré par `python scripts/lot3_lora_format.py`.\n\n" + ev.strip() + "\n\n## Au-delà du format "
          "(sorties valides seulement)\n\n" + analyser() + "\n")
    with open(os.path.join(RACINE, "resultats", "tableaux", "format.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    print(md)
    figure()


if __name__ == "__main__":
    main()
