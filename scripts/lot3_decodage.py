"""Lot 3 (T5) : effet de la température sur pass@1 / pass@5, qwen3:4b-q4_K_M (Qwen3-4B d'origine) SANS RAG.

    python scripts/lot3_decodage.py                      # 15 tâches x 5 essais x 4 températures
    python scripts/lot3_decodage.py --taches T09 T10 --essais 2 --sortie autre.jsonl   (essai à petite échelle)
    python scripts/lot3_decodage.py --estimer            # durée restante estimée, sans rien lancer de long

Protocole :
  - le modèle ne voit QUE l'énoncé de la tâche (ni les tests, ni la doc) ; consignes système fixes ;
  - réflexion de Qwen3 coupée, num_ctx 16 384 (llm.py), graine = numéro d'essai (0..4) ; à t = 0 le
    décodage est glouton, la graine ne devrait rien changer (à vérifier dans les résultats) ;
  - code extrait du dernier bloc ```python de la réponse (toute la réponse s'il n'y a pas de bloc) ;
  - code exécuté par bac_a_sable.executer avec les tests de la tâche (délai 10 s) ;
  - une ligne par essai dans resultats/taches.jsonl, format du kit : tid, config ("seul_t0.0"...), essai,
    code, reussi, etapes (1 : un seul appel), latence_s, bloque ; plus modele, temperature, seed,
    tokens_sortie, tokens_par_s, reflexion (True = le modèle a raisonné malgré think=false), raison ;
  - reprise : les triplets (tid, config, essai) déjà présents dans le fichier de sortie sont sautés, on peut
    donc interrompre et relancer, ou ajouter des tâches plus tard sans refaire les autres.
"""
import argparse
import json
import os
import re
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc import llm  # noqa: E402
from verifdoc.bac_a_sable import executer  # noqa: E402

CONSIGNES = (
    "Tu es un assistant de programmation Python qui utilise la bibliothèque toolz 1.2.0. "
    "Écris le code demandé en Python 3. Utilise `import toolz` et des appels pointés (toolz.nom_de_fonction), "
    "jamais `from toolz import ...`. Réponds par un seul bloc ```python contenant la fonction complète "
    "(imports compris), sans exemple d'utilisation ni test."
)
TEMPERATURES = [0.0, 0.4, 0.8, 1.2]
_BLOC = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL)


def extraire_code(texte):
    blocs = _BLOC.findall(texte)
    return (blocs[-1] if blocs else texte).strip() + "\n"


def lire_jsonl(chemin):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", default="qwen3:4b-q4_K_M")
    ap.add_argument("--taches", nargs="*", help="identifiants à garder (défaut : toutes)")
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--temperatures", type=float, nargs="*", default=TEMPERATURES)
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "taches.jsonl"))
    ap.add_argument("--delai", type=float, default=10)
    ap.add_argument("--estimer", action="store_true", help="mesure 2 appels et estime la durée restante")
    a = ap.parse_args()

    taches = lire_jsonl(os.path.join(RACINE, "data", "taches.jsonl"))
    if a.taches:
        taches = [t for t in taches if t["id"] in a.taches]
    faits = {(r["tid"], r["config"], r["essai"]) for r in lire_jsonl(a.sortie)}
    a_faire = [(t, temp, e) for temp in a.temperatures for t in taches for e in range(a.essais)
               if (t["id"], f"seul_t{temp:.1f}", e) not in faits]
    print(f"{len(taches)} tâches, {len(a.temperatures)} températures, {a.essais} essais : "
          f"{len(a_faire)} essais à faire ({len(faits)} déjà dans {os.path.relpath(a.sortie, RACINE)})", flush=True)
    if not a_faire:
        return

    llm.chauffer(a.modele)
    if a.estimer:
        durees = []
        for t, temp, e in a_faire[:2]:
            t0 = time.perf_counter()
            r = llm.generer([{"role": "system", "content": CONSIGNES}, {"role": "user", "content": t["enonce"]}],
                            modele=a.modele, temperature=temp, seed=e)
            executer(extraire_code(r["texte"]), t["tests"], delai=a.delai, defenses=False)
            durees.append(time.perf_counter() - t0)
        moy = sum(durees) / len(durees)
        print(f"≈ {moy:.1f} s par essai -> ≈ {moy * len(a_faire) / 60:.0f} min pour {len(a_faire)} essais")
        return

    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    t_debut = time.perf_counter()
    for i, (t, temp, e) in enumerate(a_faire, 1):
        messages = [{"role": "system", "content": CONSIGNES}, {"role": "user", "content": t["enonce"]}]
        r = llm.generer(messages, modele=a.modele, temperature=temp, seed=e)
        code = extraire_code(r["texte"])
        x = executer(code, t["tests"], delai=a.delai, defenses=False)
        ligne = {"tid": t["id"], "config": f"seul_t{temp:.1f}", "essai": e, "code": code, "reussi": x["ok"],
                 "etapes": 1, "latence_s": r["latence_s"], "bloque": x["bloque"], "modele": a.modele,
                 "temperature": temp, "seed": e, "tokens_sortie": r["tokens_sortie"],
                 "tokens_par_s": r["tokens_par_s"], "reflexion": r["reflexion"], "raison": x["raison"]}
        with open(a.sortie, "a", encoding="utf-8") as f:  # écrit à chaque essai : reprise possible
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        ecoule = time.perf_counter() - t_debut
        reste = ecoule / i * (len(a_faire) - i)
        print(f"[{i}/{len(a_faire)}] {t['id']} t={temp} essai {e} : {'OK' if x['ok'] else 'échec'} "
              f"({r['latence_s']:.1f} s ; reste ≈ {reste / 60:.0f} min)", flush=True)


if __name__ == "__main__":
    main()
