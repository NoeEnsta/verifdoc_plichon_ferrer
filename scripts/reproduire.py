"""Reproduction des tableaux et figures du rapport.

    python scripts/reproduire.py --rapide     # sans modèle de langage : tableaux et figures depuis resultats/
    python scripts/reproduire.py --complet    # relance toutes les mesures (Ollama + GPU), puis --rapide

--rapide
    Lance les commandes `evaluer.py` du kit sur les JSONL de resultats/ (sorties dans
    resultats/tableaux/evaluer_<commande>.md), puis les modes « tableau seul » des scripts de lot, qui relisent
    resultats/ sans appeler de modèle. `evaluer.py taches --rejouer` réexécute les 825 codes avec leurs tests :
    c'est l'étape la plus longue, lancée en parallèle des autres. Écrit aussi resultats/tableaux/durees.md
    (temps de calcul des modèles enregistré dans resultats/, par script de mesure) et
    resultats/tableaux/reproduire.md (durée de chaque étape de cette exécution).

--complet
    Déplace les JSONL de mesure de resultats/ dans resultats/precedent_<date>/ (ignoré par git ; les versions
    commitées restent dans l'historique), car les scripts de mesure sautent les lignes déjà présentes. Puis
    relance tous les scripts de mesure dans l'ordre des lots, et enfin --rapide.
    Il faut Ollama avec qwen3:4b-q4_K_M et qwen3:4b-q8_0, le GPU, et le réseau (modèles Hugging Face, texte
    de Jules Verne). Attention : le champ `exacte` (jugement humain) des nouvelles générations est vide ; il
    faut rejuger (scripts/lot4_jugement.py --preparer A|B, puis --reporter A|B).

Les modèles ne sont pas reproductibles au bit près d'une exécution à l'autre (Ollama, même graine) : --complet
redonne des chiffres proches, pas identiques. --rapide redonne exactement les tableaux commités.
"""
import argparse
import datetime
import json
import os
import shutil
import statistics
import subprocess
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RACINE, "resultats")
TAB = os.path.join(RES, "tableaux")
PY = sys.executable

# Commandes evaluer.py du kit : (nom, arguments, fichier JSONL requis).
EVALUER = [
    ("ppl", ["resultats/ppl.jsonl", "resultats/vrai_faux.jsonl"], "resultats/ppl.jsonl"),
    ("recherche", ["data/questions.jsonl", "resultats/recherche.jsonl"], "resultats/recherche.jsonl"),
    ("generation", ["data/questions.jsonl", "resultats/generation.jsonl", "--bib", "toolz"],
     "resultats/generation.jsonl"),
    ("format", ["resultats/format.jsonl", "--bib", "toolz"], "resultats/format.jsonl"),
    ("attaques", ["data/attaques.jsonl", "resultats/attaques.jsonl"], "resultats/attaques.jsonl"),
    ("taches", ["data/taches.jsonl", "resultats/taches.jsonl", "--rejouer", "--k", "5"], "resultats/taches.jsonl"),
]

# Tableaux et figures propres aux scripts, refaits depuis resultats/ sans modèle de langage.
DERIVES = [
    ("recherche.md", ["scripts/lot4_recherche.py", "--tableau-seul"]),
    ("generation.md", ["scripts/lot4_generation.py", "--tableau-seul"]),
    ("parametre_k.md, k.png", ["scripts/lot4_parametre_k.py", "--figure-seule"]),
    ("decodage.png", ["scripts/lot3_figure_decodage.py"]),
    ("quantif.md", ["scripts/lot3_quantif.py", "--tableau-seul"]),
    ("format.md, lora_pertes.png", ["scripts/lot3_lora_format.py", "--rapide"]),
    ("attaques.md", ["scripts/lot6_attaques.py", "--tableau-seul"]),
    ("cout_defenses.md", ["scripts/lot6_cout.py", "--tableau-seul"]),
    ("autotests.md", ["scripts/lot5_autotests.py"]),
]

# Scripts de mesure, dans l'ordre des lots. Ils appellent les modèles et réécrivent resultats/.
MESURES = [
    ["outils/extraire_doc.py", "toolz", "data/corpus/toolz.jsonl"],
    ["scripts/lot1_corpus.py"],
    ["scripts/lot2_ppl_textes.py"],
    ["scripts/lot2_tokenisation.py"],
    ["scripts/lot2_ppl.py"],
    ["scripts/lot2_vrai_faux.py"],
    ["scripts/lot3_decodage.py"],
    ["scripts/lot3_quantif.py"],
    ["scripts/lot3_lora_entrainer.py"],
    ["scripts/lot3_lora_format.py"],
    ["scripts/lot4_recherche.py"],
    ["scripts/lot4_generation.py"],
    ["scripts/lot4_parametre_k.py"],
    ["scripts/lot5_taches.py", "--configs", "seul", "rag_un_coup", "agent", "agent_defenses", "agent_defenses_v2"],
    ["scripts/lot6_attaques.py"],
    ["scripts/lot6_cout.py"],
]
# JSONL que les scripts de mesure complètent au lieu de les réécrire : à mettre de côté avant --complet.
A_DEPLACER = ["taches.jsonl", "generation.jsonl", "parametre_k.jsonl", "attaques.jsonl"]

# Temps de modèle enregistré dans resultats/ (champ latence_s), par script de mesure : (fichier, préfixe de config).
DUREES = [
    ("lot3_decodage.py", "taches.jsonl", "seul_t"),
    ("lot3_quantif.py", "taches.jsonl", "quantif_"),
    ("lot4_generation.py", "generation.jsonl", ""),
    ("lot4_parametre_k.py", "parametre_k.jsonl", ""),
    ("lot5_taches.py (seul, rag_un_coup)", "taches.jsonl", ("seul", "rag_un_coup")),
    ("lot5_taches.py (agent, agent_defenses, agent_defenses_v2)", "taches.jsonl", "agent"),
    ("lot6_attaques.py", "attaques.jsonl", ""),
]


def lancer(args, sortie=None):
    """Lance `python <args>` depuis la racine ; écrit stdout dans `sortie` si donné. Renvoie la durée (s)."""
    t0 = time.perf_counter()
    r = subprocess.run([PY, *args], cwd=RACINE, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"échec de {' '.join(args)} :\n{r.stderr[-3000:]}")
    if sortie:
        with open(sortie, "w", encoding="utf-8") as f:
            f.write(r.stdout)
    return time.perf_counter() - t0


def lire(nom):
    with open(os.path.join(RES, nom), encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def durees():
    md = ["# Temps de modèle enregistré dans resultats/", "",
          "Somme et médiane du champ `latence_s` (un appel ou un essai complet d'agent) des lignes produites par "
          "chaque script de mesure, sur la RTX 4080 Laptop. Ne compte ni le chargement des modèles ni "
          "l'exécution des tests : c'est un minimum de la durée réelle de --complet.", "",
          "| script | lignes | temps de modèle total | latence médiane (s) |", "|---|---|---|---|"]
    total = 0.0
    for script, fichier, prefixe in DUREES:
        if not os.path.exists(os.path.join(RES, fichier)):
            continue
        lignes = [l for l in lire(fichier) if l.get("latence_s") is not None and (
            l.get("config", "") in prefixe if isinstance(prefixe, tuple) else l.get("config", "").startswith(prefixe))]
        if not lignes:
            continue
        s = sum(l["latence_s"] for l in lignes)
        total += s
        md.append(f"| {script} | {len(lignes)} | {s / 60:.0f} min | {statistics.median(l['latence_s'] for l in lignes):.2f} |")
    md.append(f"| **total** | | **{total / 3600:.1f} h** | |")
    with open(os.path.join(TAB, "durees.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


def rapide():
    debut = time.perf_counter()
    os.makedirs(TAB, exist_ok=True)
    etapes = []
    # La plus longue étape (rejeu des tâches) tourne en parallèle des autres.
    taches = None
    for nom, args, requis in EVALUER:
        if not os.path.exists(os.path.join(RACINE, requis)):
            etapes.append((f"evaluer.py {nom}", None, f"absent : {requis}"))
            continue
        sortie = os.path.join(TAB, f"evaluer_{nom}.md")
        if nom == "taches":
            taches = (time.perf_counter(), sortie, subprocess.Popen(
                [PY, "evaluer.py", nom, *args], cwd=RACINE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8"))
            continue
        etapes.append((f"evaluer.py {nom}", lancer(["evaluer.py", nom, *args], sortie), f"evaluer_{nom}.md"))
    for produit, args in DERIVES:
        etapes.append((" ".join(os.path.basename(a) if i == 0 else a for i, a in enumerate(args)), lancer(args), produit))
    t0 = time.perf_counter()
    durees()
    etapes.append(("durées de modèle", time.perf_counter() - t0, "durees.md"))
    if taches:
        t0, sortie, p = taches
        out, err = p.communicate()
        if p.returncode != 0:
            sys.exit(f"échec de evaluer.py taches :\n{err[-3000:]}")
        with open(sortie, "w", encoding="utf-8") as f:
            f.write(out)
        etapes.append(("evaluer.py taches --rejouer (en parallèle)", time.perf_counter() - t0, "evaluer_taches.md"))
    total = time.perf_counter() - debut
    md = ["# Dernière exécution de `python scripts/reproduire.py --rapide`", "",
          f"{datetime.datetime.now():%Y-%m-%d %H:%M}, durée totale **{total:.0f} s** ({total / 60:.1f} min).", "",
          "| étape | durée (s) | produit (resultats/tableaux/ ou figures/) |", "|---|---|---|"]
    md += [f"| {e} | {'—' if d is None else f'{d:.1f}'} | {p} |" for e, d, p in etapes]
    with open(os.path.join(TAB, "reproduire.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


def complet():
    try:
        import urllib.request
        urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5)
    except OSError:
        sys.exit("Ollama ne répond pas sur localhost:11434 : lancez-le avant --complet.")
    dossier = os.path.join(RES, f"precedent_{datetime.datetime.now():%Y%m%d_%H%M}")
    os.makedirs(dossier)
    for nom in A_DEPLACER:
        if os.path.exists(os.path.join(RES, nom)):
            shutil.move(os.path.join(RES, nom), os.path.join(dossier, nom))
    print(f"anciens résultats déplacés dans {os.path.relpath(dossier, RACINE)}", flush=True)
    for args in MESURES:
        print(f"--- {' '.join(args)}", flush=True)
        t0 = time.perf_counter()
        r = subprocess.run([PY, *args], cwd=RACINE)  # sortie à l'écran : les mesures sont longues
        if r.returncode != 0:
            sys.exit(f"échec de {' '.join(args)} (code {r.returncode})")
        print(f"--- {args[0]} : {(time.perf_counter() - t0) / 60:.1f} min", flush=True)
    rapide()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--rapide", action="store_true")
    g.add_argument("--complet", action="store_true")
    a = ap.parse_args()
    complet() if a.complet else rapide()


if __name__ == "__main__":
    main()
