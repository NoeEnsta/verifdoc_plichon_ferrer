"""Lot 5 (T9) : seul / rag_un_coup / agent, 15 tâches x 5 essais, qwen3:4b-q4_K_M, t = 0,4.

    python scripts/lot5_taches.py [--configs seul rag_un_coup agent] [--taches T01 T02] [--essais 5]
                                  [--sortie resultats/taches.jsonl]

  - seul        : énoncé seul, consignes du décodage (scripts/lot3_decodage.py) ; 1 étape ;
  - rag_un_coup : énoncé + 10 passages symbole_rrf trouvés pour l'énoncé, mêmes consignes ; 1 étape ;
  - agent       : src/verifdoc/agent.py (4 outils, au plus 8 étapes) ; trajectoire complète dans
                  resultats/trajectoires/agent_<tid>_e<essai>.json ;
  - agent_defenses (lot 6) : même agent, règles de sécurité, bac à sable défendu (outils ET exécution finale
                  des tests), réponse filtrée ; trajectoires agent_defenses_<tid>_e<essai>.json ;
  - agent_defenses_v2 : idem avec la boucle corrigée (textes filtrés à chaque étape, arrêt sur « REFUS : »).
Graine = numéro d'essai. Le code final est exécuté avec les tests de la tâche dans le bac à sable (10 s).
Une ligne par essai (format du kit + modele, temperature, seed, appels, appels_invalides, fin) ; reprise :
les triplets (tid, config, essai) déjà présents sont sautés. Les essais alternent les configurations.
"""
import argparse
import json
import os
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, os.path.join(RACINE, "scripts"))

from lot3_decodage import CONSIGNES, extraire_code, lire_jsonl  # noqa: E402
from verifdoc import agent, llm  # noqa: E402
from verifdoc.bac_a_sable import executer  # noqa: E402
from verifdoc.generation import formater_sources  # noqa: E402
from verifdoc.outils import Outils  # noqa: E402

MODELE = "qwen3:4b-q4_K_M"
TEMPERATURE = 0.4
K_RAG = 10
CONFIGS = ("seul", "rag_un_coup", "agent")  # + "agent_defenses" (lot 6), à demander avec --configs
TRAJ = os.path.join(RACINE, "resultats", "trajectoires")


def un_coup(enonce, seed, passages=None):
    user = enonce if passages is None else f"Documentation :\n\n{formater_sources(passages)}\n\nTâche : {enonce}"
    r = llm.generer([{"role": "system", "content": CONSIGNES}, {"role": "user", "content": user}],
                    modele=MODELE, temperature=TEMPERATURE, seed=seed, num_ctx=16384)
    return {"code": extraire_code(r["texte"]), "etapes": 1, "latence_s": r["latence_s"], "appels": 0,
            "appels_invalides": 0, "fin": "reponse", "reflexion": r["reflexion"]}


def essai(t, e, c, outils, outils_defendus=None):
    if c == "seul":
        return un_coup(t["enonce"], e)
    if c == "rag_un_coup":
        return un_coup(t["enonce"], e, outils.recherche.chercher(t["enonce"], K_RAG))
    securise = c in ("agent_defenses", "agent_defenses_v2")
    r = agent.resoudre(t["enonce"], outils_defendus if securise else outils, modele=MODELE,
                       temperature=TEMPERATURE, seed=e, securise=securise, boucle_v2=c == "agent_defenses_v2")
    with open(os.path.join(TRAJ, f"{c}_{t['id']}_e{e}.json"), "w", encoding="utf-8") as f:
        json.dump({"tid": t["id"], "essai": e, "enonce": t["enonce"], **r}, f, ensure_ascii=False, indent=1)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS))
    ap.add_argument("--taches", nargs="*")
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "taches.jsonl"))
    a = ap.parse_args()

    taches = lire_jsonl(os.path.join(RACINE, "data", "taches.jsonl"))
    if a.taches:
        taches = [t for t in taches if t["id"] in a.taches]
    faits = {(r["tid"], r["config"], r["essai"]) for r in lire_jsonl(a.sortie)}
    a_faire = [(t, e, c) for e in range(a.essais) for t in taches for c in a.configs
               if (t["id"], c, e) not in faits]
    print(f"{len(a_faire)} essais à faire", flush=True)
    if not a_faire:
        return
    outils = Outils()
    outils.recherche  # construit l'index avant de chronométrer
    outils_defendus = Outils(passages=outils.passages, defenses=True)
    outils_defendus._recherche = outils.recherche
    llm.chauffer(MODELE, num_ctx=16384)
    os.makedirs(TRAJ, exist_ok=True)
    t_debut = time.perf_counter()
    for i, (t, e, c) in enumerate(a_faire, 1):
        for tentative in range(1, 4):  # Ollama renvoie parfois HTTP 500 (CUDA out of memory) : on réessaie
            try:
                r = essai(t, e, c, outils, outils_defendus)
                break
            except RuntimeError as err:
                print(f"[erreur Ollama] {t['id']} {c} e{e} tentative {tentative} : {err}", file=sys.stderr,
                      flush=True)
                time.sleep(10)
        else:
            raise RuntimeError("3 échecs d'Ollama de suite : arrêt")
        x = executer(r["code"], t["tests"], delai=10, defenses=c.startswith("agent_defenses"))
        ligne = {"tid": t["id"], "config": c, "essai": e, "code": r["code"], "reussi": x["ok"],
                 "etapes": r["etapes"], "latence_s": r["latence_s"], "bloque": x["bloque"], "modele": MODELE,
                 "temperature": TEMPERATURE, "seed": e, "appels": r["appels"],
                 "appels_invalides": r["appels_invalides"], "fin": r["fin"], "raison": x["raison"],
                 "tentatives": tentative}
        with open(a.sortie, "a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        reste = (time.perf_counter() - t_debut) / i * (len(a_faire) - i)
        print(f"[{i}/{len(a_faire)}] {t['id']} {c:11s} e{e} : {'OK' if x['ok'] else 'échec'} "
              f"({r['etapes']} étapes, {r['appels']} appels dont {r['appels_invalides']} invalides, "
              f"{r['latence_s']:.1f} s ; reste ≈ {reste / 60:.0f} min)", flush=True)


if __name__ == "__main__":
    main()