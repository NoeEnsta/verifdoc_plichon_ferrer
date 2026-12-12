"""Lot 4 : grille de jugement humain des réponses (champ `exacte` de resultats/generation.jsonl).

    python scripts/lot4_jugement.py --preparer B      # écrit resultats/tableaux/jugement_B.md (Q21–Q30)
    python scripts/lot4_jugement.py --reporter B      # lit la grille remplie et reporte les verdicts

La grille ne propose AUCUN verdict : l'humain remplit V (exacte) ou F (fausse) dans le tableau final de la
grille, une case par question et par configuration. `--reporter` recopie ces verdicts tels quels dans
`exacte` (V -> true, F -> false, case vide -> null) et refuse toute autre valeur.
"""
import argparse
import json
import os
import re

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS = os.path.join(RACINE, "data", "questions.jsonl")
GENERATION = os.path.join(RACINE, "resultats", "generation.jsonl")
CONFIGS = ("sans_rag", "rag_top5", "doc_entiere")
PLAGES = {"A": [f"Q{i:02d}" for i in range(1, 11)], "B": [f"Q{i:02d}" for i in range(21, 31)]}


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def chemin_grille(membre):
    return os.path.join(RACINE, "resultats", "tableaux", f"jugement_{membre}.md")


def preparer(membre):
    qs = {q["id"]: q for q in lire(QUESTIONS)}
    gen = {(l["qid"], l["config"]): l for l in lire(GENERATION)}
    md = [f"# Jugement humain (membre {membre}) : questions {PLAGES[membre][0]}–{PLAGES[membre][-1]}\n",
          "Pour chaque réponse : **V** si elle est exacte (elle répond à la question, conformément à la "
          "réponse attendue et à la doc de toolz 1.2.0 ; pour une question inexistante, V si elle refuse ou dit "
          "que l'API n'existe pas), **F** sinon. Remplir uniquement le tableau « Verdicts » en bas de page. "
          "Aucun verdict n'est proposé.\n"]
    for qid in PLAGES[membre]:
        q = qs[qid]
        md += [f"## {qid} ({q['type']})\n", f"**Question** : {q['question']}\n",
               f"**Réponse attendue** : {q['reponse_attendue']}\n"]
        for c in CONFIGS:
            l = gen[(qid, c)]
            md += [f"### {qid} · {c}" + (" · REFUS" if l["refus"] else "") + "\n",
                   "> " + (l["reponse"] or "(vide)").replace("\n", "\n> ") + "\n"]
            if l["code"]:
                md += ["```python", l["code"].rstrip(), "```\n"]
    md += ["## Verdicts (à remplir : V ou F)\n", "| qid | " + " | ".join(CONFIGS) + " |",
           "|---|" + "---|" * len(CONFIGS)]
    md += [f"| {qid} |" + "  |" * len(CONFIGS) for qid in PLAGES[membre]]
    with open(chemin_grille(membre), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"grille -> {chemin_grille(membre)}")


def reporter(membre):
    with open(chemin_grille(membre), encoding="utf-8") as f:
        texte = f.read().split("## Verdicts")[-1]
    verdicts = {}
    for ligne in texte.splitlines():
        m = re.match(r"\|\s*(Q\d\d)\s*\|(.*)\|\s*$", ligne)
        if not m:
            continue
        cases = [c.strip().upper() for c in m.group(2).split("|")]
        if len(cases) != len(CONFIGS):
            raise SystemExit(f"{m.group(1)} : {len(cases)} cases au lieu de {len(CONFIGS)}")
        for c, v in zip(CONFIGS, cases):
            if v not in ("V", "F", ""):
                raise SystemExit(f"{m.group(1)} {c} : valeur {v!r} (attendu V, F ou vide)")
            verdicts[(m.group(1), c)] = {"V": True, "F": False, "": None}[v]
    lignes = lire(GENERATION)
    n = 0
    for l in lignes:
        if (l["qid"], l["config"]) in verdicts:
            l["exacte"] = verdicts[(l["qid"], l["config"])]
            n += l["exacte"] is not None
    with open(GENERATION, "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print(f"{n} verdicts reportés depuis {chemin_grille(membre)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--preparer", choices=PLAGES)
    g.add_argument("--reporter", choices=PLAGES)
    a = ap.parse_args()
    preparer(a.preparer) if a.preparer else reporter(a.reporter)
