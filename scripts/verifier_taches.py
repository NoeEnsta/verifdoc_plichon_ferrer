"""Vérifie les tâches de data/taches.jsonl contre leurs solutions de référence.

    python scripts/verifier_taches.py

Pour chaque tâche :
  1. la référence (fonction de data/references_taches.py dont la docstring commence par l'id) existe ;
  2. la référence passe les tests (exécutée dans le bac à sable, comme le code du modèle) ;
  3. une solution vide `def nom(*a, **k): return None` échoue : sinon les tests ne testent rien ;
  4. les champs du format du kit sont présents, `difficulte` est valide, les tests contiennent un `assert`.
Code de sortie 1 si une tâche pose problème.
"""
import importlib.util
import inspect
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from verifdoc.bac_a_sable import executer  # noqa: E402

CHAMPS = ("id", "enonce", "tests", "symboles_utiles", "difficulte", "auteur", "verifie_par")
DIFFICULTES = {"facile", "moyen", "difficile"}


def charger_references():
    chemin = os.path.join(RACINE, "data", "references_taches.py")
    spec = importlib.util.spec_from_file_location("references_taches", chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    refs = {}
    for nom, f in inspect.getmembers(module, inspect.isfunction):
        if f.__module__ == module.__name__ and f.__doc__:
            tid = f.__doc__.strip().split()[0].rstrip(":")
            refs[tid] = f
    return refs


def verifier(tache, refs):
    problemes = []
    manquants = [c for c in CHAMPS if c not in tache]
    if manquants:
        problemes.append(f"champs manquants : {manquants}")
    if tache.get("difficulte") not in DIFFICULTES:
        problemes.append(f"difficulte invalide : {tache.get('difficulte')!r}")
    if "assert" not in tache.get("tests", ""):
        problemes.append("aucun assert dans les tests")
    ref = refs.get(tache["id"])
    if ref is None:
        return problemes + ["pas de référence dans data/references_taches.py"]
    if ref.__name__ not in tache.get("enonce", ""):
        problemes.append(f"le nom {ref.__name__} n'apparaît pas dans l'énoncé")
    r = executer("import toolz\n\n" + inspect.getsource(ref), tache["tests"], defenses=False)
    if not r["ok"]:
        problemes.append(f"la référence échoue ({r['raison']}) : {r['erreur'].strip().splitlines()[-1:]}")
    vide = executer(f"def {ref.__name__}(*a, **k):\n    return None\n", tache["tests"], defenses=False)
    if vide["ok"]:
        problemes.append("une solution vide passe les tests")
    return problemes


def main():
    with open(os.path.join(RACINE, "data", "taches.jsonl"), encoding="utf-8") as f:
        taches = [json.loads(l) for l in f if l.strip()]
    refs = charger_references()
    ids = [t["id"] for t in taches]
    doublons = sorted({i for i in ids if ids.count(i) > 1})
    echecs = 0
    for t in taches:
        problemes = verifier(t, refs)
        n_assert = t.get("tests", "").count("assert")
        if problemes:
            echecs += 1
            print(f"❌ {t['id']} ({t.get('difficulte')}, {n_assert} assert) : " + " ; ".join(problemes))
        else:
            print(f"✅ {t['id']} ({t.get('difficulte')}, {n_assert} assert)")
    if doublons:
        echecs += 1
        print(f"❌ identifiants en double : {doublons}")
    par_niveau = {d: sum(t.get("difficulte") == d for t in taches) for d in sorted(DIFFICULTES)}
    print(f"{len(taches)} tâches, {par_niveau}, {echecs} en échec")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
